"""DEV100 CNN bakisi, adim 3 (boltz_venv, yalniz CPU; cnn_rafine.py uyarlamasi, vaka klasoru --cases): secilen kayit 0 degilse motorun son adimini uygula (ONKAYIT.md).

Motorun `rerank.chemplp_flip` sonundaki islem aynen: refine_clash, repair_pseudo_stereo, check; suzgec bozulursa iyilestirilmemis poz kalir.
Kristal ligand OKUNMAZ (yalniz sorgu ligandi ve hazirlanmis reseptor). Girdi: secimler.json (SHA256 denetlenir), P1 kosu klasoru.
Cikti: DIR/<vaka>_i<indeks>.sdf (tek kayit) ve DIR/rafine.json.

  CUDA_VISIBLE_DEVICES= PYTHONPATH=src boltz_venv/bin/python cnn_rafine.py --secimler secimler.json --run RUN_DIR --out DIR
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KITE2 = HERE.parent.parent
sys.path.insert(0, str(KITE2 / "src"))
RULES = ("C1", "C2", "C3")


def main():
    from rdkit import Chem, RDLogger
    from kite2.engine import filters, refine
    from kite2.engine import inputs as inp

    RDLogger.DisableLog("rdApp.*")
    ap = argparse.ArgumentParser()
    ap.add_argument("--secimler", required=True)
    ap.add_argument("--run", required=True)
    ap.add_argument("--cases", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    text = Path(a.secimler).read_text(encoding="utf-8")
    want = Path(a.secimler).with_name("secimler_sha256.txt").read_text(encoding="utf-8").split()[0]
    if hashlib.sha256(text.encode("utf-8")).hexdigest() != want:
        raise SystemExit("E_SHA: secimler.json dondurulmus ozetle uyusmuyor")
    sel = json.loads(text)["cases"]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rows = {r["pdb_id"].lower(): r for r in
            (json.loads(l) for l in (Path(a.run) / "rows.jsonl").read_text(encoding="utf-8").splitlines() if l.strip())}
    info = {}
    ids = sorted(sel)[:a.limit] if a.limit else sorted(sel)
    for n, cid in enumerate(ids, 1):
        need = sorted({sel[cid][k] for k in RULES if sel[cid][k] != 0})
        if not need:
            continue
        case = inp.from_case_dir(Path(a.cases) / cid)
        query = inp.read_query(case.query_sdf)
        rec_atoms = refine.receptor_atoms(case.receptor_pdb)
        mols = list(Chem.SDMolSupplier(str(Path(rows[cid]["run_dir"]) / "poses.sdf"), removeHs=False))
        for i in need:
            mol = mols[i]
            rmol, rinfo = refine.refine_clash(mol, rec_atoms)
            rmol = filters.repair_pseudo_stereo(query, rmol)
            ok, reason = filters.check(query, rmol)
            if not ok:
                rinfo["reverted"] = reason
                rmol = mol
            w = Chem.SDWriter(str(out / f"{cid}_i{i}.sdf"))
            w.write(rmol)
            w.close()
            info.setdefault(cid, {})[str(i)] = {k: v for k, v in rinfo.items() if isinstance(v, (str, int, float, bool))}
        if n % 20 == 0:
            print(f"  {n}/{len(ids)}", flush=True)
    (out / "rafine.json").write_text(json.dumps(info, sort_keys=True), encoding="utf-8")
    print(f"rafine edilen kayit {sum(len(v) for v in info.values())}, vaka {len(info)} -> {out}")


if __name__ == "__main__":
    main()
