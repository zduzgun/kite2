"""Secim farki tanisi, adim 1: Apex havuzunun BUTUN pozlari icin RMSD (kristale) ve komsu sayisi (ONKAYIT.md).

Girdi (salt okunur): Apex 4 motorlu havuz arsivi, KITE2 kristal ligand ve hazirlanmis reseptor (RMSD icin; secim kurali yok).
Cikti: havuz.json.gz (poz basina skorlar, motor, rmsd, <= 2 A komsu sayisi). PB bu adimda hesaplanmaz.

  havuz_rmsd.py --out havuz.json.gz [--workers N] [--limit N]
"""
import argparse
import gzip
import json
import sys
import tarfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

KITE2 = Path("/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2")
sys.path.insert(0, str(KITE2 / "src"))
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
DELIV = ROOT / "KITE3_PRODUCT/deliveries"
DUAL = DELIV / "apex-truba-dual-fbench-20261120"
PANEL = {r["id"]: r for r in json.loads((DELIV / "fbench-full-combos-20261121/panel.json").read_text(encoding="utf-8"))}
INPUTS = KITE2 / "data/bench_f/inputs"
EVAL = HERE.parent / "20261022T122838Z_pool_ceiling_kite2_v1/result/poses_eval.jsonl"


def run_case(cid):
    from rdkit import Chem, RDLogger
    from kite2.eval.rmsd import mapped_rmsd
    RDLogger.DisableLog("rdApp.*")
    row = PANEL[cid]
    with tarfile.open(DUAL / f"results/linux/shard-{row['shard']:04}.tar.gz") as t:
        run = json.load(t.extractfile(f"cases/{cid}/run.json"))
        sdf = t.extractfile(f"cases/{cid}/poses.sdf").read().split(b"$$$$")
    sdf = [b.decode().lstrip("\r\n") for b in sdf if b.strip()]  # basliklar bos degil (kontrol edildi)
    rp = run["ranked_poses"]
    assert len(rp) == len(sdf)
    ref = INPUTS / cid.upper() / "kristal_ligand.sdf"
    rm, xyz, z0 = [], [], None
    consistent = True
    for blk, p in zip(sdf, rp):
        mol = Chem.MolFromMolBlock(blk, removeHs=False)
        try:
            rm.append(round(float(mapped_rmsd(mol, ref)), 4))
        except ValueError:
            rm.append(None)
        h = Chem.RemoveHs(mol)
        z = [a.GetAtomicNum() for a in h.GetAtoms()]
        if z0 is None:
            z0 = z
        if z != z0:
            consistent = False
        xyz.append(h.GetConformer().GetPositions() if z == z0 else None)
    nb = None
    if consistent:
        X = np.stack(xyz)  # (n, atoms, 3)
        n = X.shape[0]
        flat = X.reshape(n, -1, 3)
        d2 = ((flat[:, None, :, :] - flat[None, :, :, :]) ** 2).sum(-1).mean(-1)  # (n, n) ortalama kare uzaklik
        r = np.sqrt(d2)
        nb = [int((r[i] <= 2.0).sum()) - 1 for i in range(n)]  # kendisi haric
    poses = []
    for i, p in enumerate(rp):
        poses.append({"i": i, "cnn": p["cnn_score"], "m": [p["model_scores"][k] for k in ("dense_1_3", "dense_1_3_PT_KD_3", "crossdock_default2018_KD_4")],
                      "eng": p["source_engine"], "er": p["engine_rank"], "pi": p["pool_index"], "rmsd": rm[i], "nb": (nb[i] if nb else None)})
    return cid, {"torsions": row["torsions"], "band": row["band"], "n": len(rp), "consistent_atoms": consistent, "poses": poses}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    ev = set()
    for line in EVAL.read_text(encoding="utf-8").splitlines():
        if line.strip():
            ev.add(json.loads(line)["pdb_id"].lower())
    ids = sorted(i for i in ev if i in PANEL)
    if a.limit:
        ids = ids[:a.limit]
    print("vaka", len(ids), flush=True)
    out = {}
    with ProcessPoolExecutor(a.workers) as ex:
        for n, (cid, r) in enumerate(ex.map(run_case, ids), 1):
            out[cid] = r
            if n % 20 == 0:
                print(f"  {n}/{len(ids)}", flush=True)
    with gzip.open(a.out, "wt", encoding="utf-8") as f:
        json.dump(out, f)
    print("yazildi", a.out, "poz", sum(r["n"] for r in out.values()), "atom sirasi tutarsiz vaka", sum(1 for r in out.values() if not r["consistent_atoms"]))


if __name__ == "__main__":
    main()
