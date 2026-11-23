"""n=30 sinamasi: bir koşunun `poses.sdf` kayitlarinin hepsini docking kollariyla ayni yoldan degerlendirir (eval_venv, GPU yok).

`artifacts/20261022T122838Z_pool_ceiling_kite2_v1/code/pool_ceiling.py` ile ayni degerlendirme (`mapped_rmsd`, `PBChecker`);
yalnizca tek kosu klasoru ve yeni proje yolu. Cikti: poses_eval.jsonl (kayit basina i, kind, chemplp, rmsd, pb).

  n30_poz_degerlendir.py --run RUN_DIR --out poses_eval.jsonl [--workers N]
"""
import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path("/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2")
sys.path.insert(0, str(ROOT / "src"))
INPUTS = ROOT / "data/bench_f/inputs"
_PB = None


def _pb():
    global _PB
    if _PB is None:
        from kite2.eval.pb import PBChecker
        _PB = PBChecker()
    return _PB


def eval_task(r: dict) -> dict:
    from rdkit import Chem
    from kite2.eval.rmsd import mapped_rmsd

    out = {"pdb_id": r["pdb_id"], "seed": r["seed"], "status": r.get("status"), "poses": []}
    run_dir = Path(r["run_dir"])
    res = run_dir / "result.json"
    status = json.loads(res.read_text(encoding="utf-8")).get("status") if res.is_file() else "E_NO_RESULT"
    out["status"] = status
    if status != "ok" or not (run_dir / "poses.sdf").is_file():
        return out
    case = INPUTS / r["pdb_id"]
    for i, mol in enumerate(Chem.SDMolSupplier(str(run_dir / "poses.sdf"), removeHs=False)):
        if mol is None:
            out["poses"].append({"i": i, "err": "parse"})
            continue
        kind = mol.GetProp("KITE2_KIND") if mol.HasProp("KITE2_KIND") else ""
        chemplp = float(mol.GetProp("KITE2_CHEMPLP")) if mol.HasProp("KITE2_CHEMPLP") else None
        try:
            rmsd = float(mapped_rmsd(mol, case / "kristal_ligand.sdf"))
        except ValueError:
            out["poses"].append({"i": i, "kind": kind, "err": "E_MAPPING"})
            continue
        valid = bool(_pb().valid(mol, case / "reseptor_hazirlanmis.pdb"))
        out["poses"].append({"i": i, "kind": kind, "chemplp": chemplp, "rmsd": round(rmsd, 4), "pb": valid})
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args(argv)
    out = Path(a.out)
    if out.exists():
        raise SystemExit("E_VAR: cikti dosyasi zaten var")
    tasks = [json.loads(l) for l in (Path(a.run) / "rows.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    with ProcessPoolExecutor(a.workers) as ex:
        res = list(ex.map(eval_task, tasks, chunksize=2))
    with out.open("w", encoding="utf-8") as f:
        for x in res:
            f.write(json.dumps(x) + "\n")
    print(f"{len(res)} gorev, {sum(len(x['poses']) for x in res)} poz degerlendirildi -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
