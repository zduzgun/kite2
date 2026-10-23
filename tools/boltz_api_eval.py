"""Boltz API (boltz-2.1) çıktılarının dondurulmuş Boltz-2 koluyla aynı yoldan değerlendirilmesi (eval_venv, ADR-K2-12).

Yol (`legacy_kite/tools/bench_f/f3_rows_boltz.py` `evaluate_task` ile aynı adımlar):
  1. Tahmin, kristal ligand ağır atomlarına 10 Å içindeki kristal cep CA'ları üzerinden Kabsch ile kristal
     reseptör çerçevesine taşınır (kristal ligand yalnız değerlendirmede kullanılır).
  2. Ligand tahmin yapısından alınır, bağ dereceleri girdi SMILES şablonundan atanır.
  3. RMSD `kite2.eval.rmsd.mapped_rmsd`, PoseBusters `kite2.eval.pb.PBChecker` (tahmin edilen protein, PDB).
Kristal zincirle girdi zinciri eşlemesi dizi hizalamasıyla (gemmi) yapılır; dondurulmuş koldaki numaralandırma
makbuzlarının yerine geçer.

Top-1 = API'nin güvene göre sıraladığı ilk örnek (sample_0). Havuz tavanı = örneklerden herhangi biri başarılı.

Kullanım:
  python tools/boltz_api_eval.py --runs RUNS_DIR --inputs INPUTS_DIR --variant pocket_template --seed 20261201 \
      --ids IDS --out rows.tsv
"""
import argparse
import csv
import json
import math
from pathlib import Path

import gemmi
import numpy as np
from rdkit import Chem, RDLogger
from rdkit.Chem import AllChem

ROOT = Path(__file__).resolve().parents[1]
INPUTS = ROOT / "data/bench_f/inputs"
POCKET_CA_A = 10.0  # f3_rows_boltz.pocket_positions ile aynı
MIN_IDENTITY = 0.9
COLUMNS = ("pdb_id", "katman", "birincil_1478", "kol", "poz_ureten_motor", "tohum", "durum", "rmsd_A", "basari_2A",
           "pb_gecerli", "skor", "n_ornek", "havuz_basari", "havuz_min_rmsd", "pocket_ca", "prediction_id")


class EvalFailure(Exception):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


def _align_map(seq: str, chain: gemmi.Chain) -> tuple[dict, float]:
    """Polimer kalıntı indisi -> girdi dizisi konumu (1 tabanlı) ve kimlik oranı."""
    polymer = chain.get_polymer()
    aln = gemmi.align_sequence_to_polymer(gemmi.expand_one_letter_sequence(seq, gemmi.ResidueKind.AA),
                                          polymer, gemmi.PolymerType.PeptideL)
    num, ops = "", []
    for ch in aln.cigar_str():
        if ch.isdigit():
            num += ch
        else:
            ops.append((ch, int(num)))
            num = ""
    out, si, pi = {}, 0, 0
    for op, n in ops:
        for _ in range(n):
            if op == "M":
                out[pi] = si + 1
                si += 1
                pi += 1
            elif op == "I":
                si += 1
            else:
                pi += 1
    return out, aln.match_count / max(1, polymer.length())


def crystal_ca(crystal: gemmi.Structure, entities: list[dict], lig_xyz: np.ndarray) -> dict:
    """(girdi zinciri, konum) -> kristal CA. Her girdi zinciri kimliği yeterli, ligand çevresinde en çok CA'sı
    olan kullanılmamış kristal zincire eşlenir."""
    model = crystal[0]
    chains = [ch for ch in model if ch.get_polymer().length() > 0]
    out, used = {}, set()
    for ent in entities:
        if ent["type"] != "protein":
            continue
        for cid in ent["chain_ids"]:
            best = None
            for ch in chains:
                if ch.name in used:
                    continue
                amap, ident = _align_map(ent["value"], ch)
                if ident < MIN_IDENTITY:
                    continue
                cas = {}
                for k, res in enumerate(ch.get_polymer()):
                    a = res.find_atom("CA", "*")
                    if a and k in amap:
                        cas[(cid, amap[k])] = np.array(a.pos.tolist())
                near = sum(1 for p in cas.values() if np.min(np.sum((lig_xyz - p) ** 2, axis=1)) <= POCKET_CA_A ** 2)
                if best is None or near > best[0]:
                    best = (near, ch.name, cas)
            if best is not None:
                used.add(best[1])
                out.update(best[2])
    return out


def predicted_ca(pred: gemmi.Structure, entities: list[dict]) -> dict:
    seqs = {cid: e["value"] for e in entities if e["type"] == "protein" for cid in e["chain_ids"]}
    out = {}
    for ch in pred[0]:
        if ch.name not in seqs:
            continue
        for res in ch:
            pos = res.seqid.num
            if not 1 <= pos <= len(seqs[ch.name]):
                raise EvalFailure("E_RESIDUE_MAP")
            if gemmi.find_tabulated_residue(res.name).one_letter_code.upper() != seqs[ch.name][pos - 1]:
                raise EvalFailure("E_RESIDUE_MAP")
            a = res.find_atom("CA", "*")
            if a:
                out[(ch.name, pos)] = np.array(a.pos.tolist())
    return out


def kabsch(x: np.ndarray, y: np.ndarray):
    cx, cy = x.mean(axis=0), y.mean(axis=0)
    a, b = x - cx, y - cy
    if np.linalg.matrix_rank(a) != 3 or np.linalg.matrix_rank(b) != 3:
        raise EvalFailure("E_POCKET_ALIGN")
    u, _, vt = np.linalg.svd(a.T @ b)
    corr = np.eye(3)
    corr[-1, -1] = np.linalg.det(u @ vt)
    rot = u @ corr @ vt
    return rot, cy - cx @ rot


def transformed(st: gemmi.Structure, rot, tr) -> gemmi.Structure:
    out = st.clone()
    for ch in out[0]:
        for res in ch:
            for atom in res:
                atom.pos = gemmi.Position(*(np.array(atom.pos.tolist()) @ rot + tr))
    return out


def ligand_mol(st: gemmi.Structure, protein_chains: set, smiles: str):
    residues = [res for ch in st[0] if ch.name not in protein_chains for res in ch
                if any(not a.element.is_hydrogen for a in res)]
    if len(residues) != 1:
        raise EvalFailure("E_MAPPING")
    lig = gemmi.Structure()
    model = gemmi.Model("1")
    chain = gemmi.Chain("L")
    res = residues[0].clone()
    res.seqid = gemmi.SeqId(1, " ")
    res.name = "LIG"
    chain.add_residue(res)
    model.add_chain(chain)
    lig.add_model(model)
    try:
        mol = Chem.MolFromPDBBlock(lig.make_pdb_string(), sanitize=False, removeHs=False, proximityBonding=True)
        tmpl = Chem.MolFromSmiles(smiles)
        if mol is None or tmpl is None:
            raise ValueError("load")
        mol.UpdatePropertyCache(strict=False)
        mol = AllChem.AssignBondOrdersFromTemplate(tmpl, mol)
        Chem.SanitizeMol(mol)
        Chem.AssignStereochemistryFrom3D(mol, replaceExistingTags=True)
        return mol
    except Exception as e:
        raise EvalFailure("E_MAPPING") from e


def sample_files(pred_dir: Path) -> list[Path]:
    files = []
    for k in range(10):
        p = pred_dir / f"sample_{k}_predicted_structure.cif"
        if k == 0 and not p.is_file():
            cand = sorted(pred_dir.glob("sab_pred_*_predicted.cif"))
            p = cand[0] if len(cand) == 1 else p
        if not p.is_file():
            break
        files.append(p)
    return files


def eval_sample(path: Path, entities, smiles, ref_sdf, cryst_ca, keys, pb, protein_out: Path | None):
    pred = gemmi.read_structure(str(path))
    pred.remove_hydrogens()
    pca = predicted_ca(pred, entities)
    matched = [k for k in keys if k in pca]
    if len(matched) < 3:
        raise EvalFailure("E_POCKET_ALIGN")
    rot, tr = kabsch(np.array([pca[k] for k in matched]), np.array([cryst_ca[k] for k in matched]))
    st = transformed(pred, rot, tr)
    prot_chains = {cid for e in entities if e["type"] == "protein" for cid in e["chain_ids"]}
    mol = ligand_mol(st, prot_chains, smiles)
    from kite2.eval.rmsd import mapped_rmsd
    try:
        rmsd = float(mapped_rmsd(mol, ref_sdf))
    except Exception as e:
        raise EvalFailure("E_MAPPING") from e
    valid = None
    if pb is not None:
        prot = st.clone()
        for n in reversed(range(len(prot[0]))):
            if prot[0][n].name not in prot_chains:
                del prot[0][n]
        # PDB biçimi zincir adını tek karaktere sınırlar; yeniden adlandırma geçerliliği etkilemez
        for i, ch in enumerate(prot[0]):
            ch.name = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[i]
        prot.setup_entities()
        protein_out.write_text(prot.make_pdb_string(gemmi.PdbWriteOptions(minimal=True)))
        valid = bool(pb.valid(mol, protein_out))
    return rmsd, valid, len(matched)


def evaluate_case(pdb_id, run_dir: Path, inp: dict, pb, work: Path) -> dict:
    case = INPUTS / pdb_id
    ref_sdf = case / "kristal_ligand.sdf"
    entities = inp["entities"]
    smiles = next(e["value"] for e in entities if e["type"] == "ligand_smiles")
    run = json.loads((run_dir / "run.json").read_text())
    if run.get("status") not in (None, "succeeded", "completed", "SUCCEEDED", "COMPLETED") or run.get("error"):
        return {"status": "E_BOLTZ_FAILED", "prediction_id": run.get("id", "")}
    pred_dir = run_dir / "outputs/files/prediction"
    files = sample_files(pred_dir)
    if not files:
        return {"status": "E_BOLTZ_NO_MODEL", "prediction_id": run.get("id", "")}
    metrics = json.loads((pred_dir / "metrics.json").read_text())
    score = metrics["best_sample"]["metrics"]["structure_confidence"]
    ref = next(Chem.ForwardSDMolSupplier(str(ref_sdf), removeHs=False))
    lig_xyz = np.array([list(ref.GetConformer().GetAtomPosition(a.GetIdx())) for a in ref.GetAtoms()
                        if a.GetAtomicNum() > 1])
    cryst = gemmi.read_structure(str(case / "protein_kristal.pdb"))
    cryst.remove_hydrogens()
    cca = crystal_ca(cryst, entities, lig_xyz)
    keys = [k for k, p in cca.items() if np.min(np.sum((lig_xyz - p) ** 2, axis=1)) <= POCKET_CA_A ** 2]
    out = {"status": "ok", "score": score, "n": len(files), "prediction_id": run.get("id", ""),
           "pool": [], "rmsd": None, "pb": False, "pocket_ca": len(keys)}
    for k, f in enumerate(files):
        try:
            r, v, n = eval_sample(f, entities, smiles, ref_sdf, cca, keys, pb, work / f"{pdb_id}_s{k}.pdb")
        except EvalFailure as e:
            if k == 0:
                out["status"] = e.code
            out["pool"].append((None, False))
            continue
        out["pool"].append((r, v))
        if k == 0:
            out["rmsd"], out["pb"], out["pocket_ca"] = r, v, n
    return out


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("--runs", required=True, help="CLI run dizinlerinin kökü (her vaka için <key>/)")
    p.add_argument("--inputs", required=True, help="boltz_api_inputs.py çıktısı")
    p.add_argument("--variant", required=True)
    p.add_argument("--samples", type=int, required=True)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--ids", required=True)
    p.add_argument("--strata", default=str(ROOT / "baselines/bench_f/results/tum_gorevler.tsv"))
    p.add_argument("--work", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--no-pb", action="store_true")
    a = p.parse_args(argv)
    RDLogger.DisableLog("rdApp.*")
    from kite2.eval.pb import PBChecker
    pb = None if a.no_pb else PBChecker()
    work = Path(a.work)
    work.mkdir(parents=True, exist_ok=True)
    strata = {}
    with open(a.strata, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            strata[r["pdb_id"]] = (r["katman"], r["birincil_1478"])
    arm = f"boltz21_{a.variant}_s{a.samples}"
    rows = []
    for pdb_id in Path(a.ids).read_text().split():
        key = f"kite2-boltz21-{a.variant}-s{a.samples}-seed{a.seed}-{pdb_id}"
        run_dir = Path(a.runs) / key
        inp_path = Path(a.inputs) / f"{pdb_id}.{a.variant}.json"
        if not inp_path.is_file():
            res = {"status": "E_NO_BOLTZ_INPUT"}
        elif not (run_dir / "run.json").is_file():
            res = {"status": "E_NOT_RUN"}
        else:
            res = evaluate_case(pdb_id, run_dir, json.loads(inp_path.read_text()), pb, work)
        ok = res["status"] == "ok"
        rmsd = res.get("rmsd")
        pool = res.get("pool", [])
        pool_ok = any(r is not None and r <= 2.0 and (v or pb is None) for r, v in pool)
        pool_min = min((r for r, _ in pool if r is not None), default=None)
        st, prim = strata.get(pdb_id, ("", "0"))
        rows.append([pdb_id, st, prim, arm, "Boltz-2.1 API", a.seed, res["status"],
                     "" if rmsd is None else f"{rmsd:.4f}", int(ok and rmsd is not None and rmsd <= 2.0),
                     int(bool(ok and res.get("pb"))), "" if res.get("score") is None else f"{res['score']:.4f}",
                     res.get("n", 0), int(pool_ok), "" if pool_min is None else f"{pool_min:.4f}",
                     res.get("pocket_ca", ""), res.get("prediction_id", "")])
        print("\t".join(map(str, rows[-1])), flush=True)
    with open(a.out, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(COLUMNS)
        w.writerows(rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
