"""Apex (KITE3 + QVina2 + GNINA + KITE-GA, dört motorlu arşiv) F_Bench birinci poz başarısının BAĞIMSIZ yeniden hesabı (eval_venv, GPU yok).

Kaynak: Apex teslimatının sonuç arşivleri (`results/linux/shard-*.tar.gz`, `cases/<id>/poses.sdf` blok 0 = Apex'in birinci pozu).
Değerlendirici KITE2'nin kendisi (`kite2.eval.mapped_rmsd`, `PBChecker`), referans BENCH_F kristal ligandı (`data/bench_f/inputs/<ID>/kristal_ligand.sdf`),
reseptör `reseptor_hazirlanmis.pdb`. KITE3'ün RMSD'si, rapor sayıları ya da `per-case.csv` HESABA KATILMAZ; yalnız sonradan karşılaştırılır.

  apex_bagimsiz.py --out FILE.json [--workers N] [--limit N]
"""
import argparse
import csv
import json
import statistics as st
import sys
import tarfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
KITE2 = HERE.parent.parent
sys.path.insert(0, str(KITE2 / "src"))
DELIV = KITE2.parent / "KITE3_PRODUCT/deliveries"
DUAL = DELIV / "apex-truba-dual-fbench-20261120"
PANEL = DELIV / "fbench-full-combos-20261121/panel.json"
PERCASE = DELIV / "fbench-full-combos-20261121/per-case.csv"
INPUTS = KITE2 / "data/bench_f/inputs"
OK = 2.0
_PB = None


def _pb():
    global _PB
    if _PB is None:
        from kite2.eval.pb import PBChecker
        _PB = PBChecker()
    return _PB


def shard_task(args):
    from rdkit import Chem, RDLogger
    from kite2.eval.rmsd import mapped_rmsd

    RDLogger.DisableLog("rdApp.*")
    shard, ids = args
    out = {}
    with tarfile.open(DUAL / f"results/linux/shard-{shard:04}.tar.gz") as t:
        for cid in ids:
            case = INPUTS / cid.upper()
            try:
                block = t.extractfile(f"cases/{cid}/poses.sdf").read().split(b"$$$$")[0].decode()
                run = json.load(t.extractfile(f"cases/{cid}/run.json"))
            except KeyError:
                out[cid] = {"err": "E_NO_POSES"}
                continue
            mol = Chem.MolFromMolBlock(block, removeHs=False)
            row = {"n_poses": len(run.get("ranked_poses", [])), "cnn_top1": run["ranked_poses"][0].get("cnn_score") if run.get("ranked_poses") else None}
            if mol is None or not (case / "kristal_ligand.sdf").is_file():
                row["err"] = "E_PARSE_OR_REF"
                out[cid] = row
                continue
            try:
                row["rmsd"] = round(float(mapped_rmsd(mol, case / "kristal_ligand.sdf")), 4)
            except ValueError:
                row["err"] = "E_MAPPING"
                out[cid] = row
                continue
            try:
                row["pb"] = bool(_pb().valid(mol, case / "reseptor_hazirlanmis.pdb"))
            except Exception as e:  # noqa: BLE001
                row["pb"], row["pb_err"] = None, str(e)[:80]
            out[cid] = row
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    panel = json.loads(PANEL.read_text(encoding="utf-8"))
    by_shard = {}
    for r in panel:
        by_shard.setdefault(r["shard"], []).append(r["id"])
    shards = sorted(by_shard)[: a.limit] if a.limit else sorted(by_shard)
    res = {}
    with ProcessPoolExecutor(a.workers) as ex:
        for n, part in enumerate(ex.map(shard_task, [(s, by_shard[s]) for s in shards]), 1):
            res.update(part)
            if n % 10 == 0:
                print(f"  {n}/{len(shards)} arsiv", flush=True)
    Path(a.out).write_text(json.dumps(res), encoding="utf-8")
    print(f"yazildi {a.out}; vaka {len(res)}")


if __name__ == "__main__":
    main()
