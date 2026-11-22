"""Birlesik secim sinamasi, adim 1: KITE2 pozlarini Apex'in urun ikilisiyle puanla (ONKAYIT_BIRLESIK_SECIM.md).

Kristal ligand, RMSD ve PB bu adimda OKUNMAZ. Cikti: puanlar.json (poz basina uc model skoru).
Her vaka icin tek SDF: [Apex birinci poz (arsivdeki gibi)] + [ayni poz, hidrojensiz] + [KITE2 pozlari: tohum 201, 202, 203].
Ikili: Apex teslimatinin linux-x86_64/kite3 (salt okunur). Alici: ayni teslimatin inputs/shards.

  puanla.py --work DIR --out puanlar.json [--workers N] [--limit N]
"""
import argparse
import glob
import json
import os
import subprocess
import tarfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from rdkit import Chem, RDLogger

RDLogger.DisableLog("rdApp.*")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent  # KITE_project
DELIV = ROOT / "KITE3_PRODUCT/deliveries"
DUAL = DELIV / "apex-truba-dual-fbench-20261120"
BIN = DUAL / "linux-x86_64/kite3"
PANEL = {r["id"]: r for r in json.loads((DELIV / "fbench-full-combos-20261121/panel.json").read_text(encoding="utf-8"))}
EVAL = HERE.parent / "20261022T122838Z_pool_ceiling_kite2_v1/result/poses_eval.jsonl"
SEEDS = (20261201, 20261202, 20261203)
MODELS = ("dense_1_3", "dense_1_3_PT_KD_3", "crossdock_default2018_KD_4")


def blocks(text: bytes):
    return [b.strip(b"\r\n") + b"\n$$$$\n" for b in text.split(b"$$$$") if b.strip()]


def k2_poses(pdb_id: str, seed: int):
    g = glob.glob(os.path.expanduser(f"~/kite2_wsl/work/*kite2_v1_s{seed}_run/{pdb_id}_{seed}/poses.sdf"))
    return blocks(Path(g[0]).read_bytes()) if g else []


def run_case(args):
    cid, work = args
    cdir = Path(work) / cid
    cdir.mkdir(parents=True, exist_ok=True)
    row = PANEL[cid]
    sh = row["shard"]
    with tarfile.open(DUAL / f"inputs/shards/shard-{sh:03}.tar.gz") as t:
        (cdir / "receptor.pdb").write_bytes(t.extractfile(f"fixtures/{cid}/receptor.pdb").read())
    with tarfile.open(DUAL / f"results/linux/shard-{sh:04}.tar.gz") as t:
        run = json.load(t.extractfile(f"cases/{cid}/run.json"))
        apex_sdf = blocks(t.extractfile(f"cases/{cid}/poses.sdf").read())
    rp = run["ranked_poses"]
    assert len(rp) == len(apex_sdf), (cid, len(rp), len(apex_sdf))
    top = apex_sdf[0]
    mol = Chem.MolFromMolBlock(top.decode().split("$$$$")[0], removeHs=False)
    heavy = Chem.MolToMolBlock(Chem.RemoveHs(mol)).encode() + b"$$$$\n"
    chunks = [top, heavy]
    owner = [("apex_top1", 0), ("apex_top1_heavy", 0)]
    for seed in SEEDS:
        ps = k2_poses(cid.upper(), seed)
        for i, b in enumerate(ps):
            chunks.append(b)
            owner.append((f"k2_{seed}", i))
    (cdir / "in.sdf").write_bytes(b"".join(chunks))
    out = subprocess.check_output([str(BIN), "score-reference", "receptor.pdb", "in.sdf", cid], cwd=cdir)
    poses = json.loads(out)["cases"][0]["poses"]
    assert len(poses) == len(chunks), (cid, len(poses), len(chunks))
    res = {"apex_n": len(rp), "apex_top1_archive": [rp[0]["model_scores"][m] for m in MODELS], "apex_top1_cnn_archive": rp[0]["cnn_score"],
           "apex_scores_archive": [p["cnn_score"] for p in rp]}
    for (kind, i), p in zip(owner, poses):
        if kind in ("apex_top1", "apex_top1_heavy"):
            res[kind] = p["scores"]
        else:
            res.setdefault(kind, []).append(p["scores"])
    return cid, res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    ev = set()
    for line in EVAL.read_text(encoding="utf-8").splitlines():
        if line.strip():
            ev.add(json.loads(line)["pdb_id"].lower())
    ids = sorted(i for i in ev if i in PANEL)
    if a.limit:
        ids = ids[:a.limit]
    print(f"vaka {len(ids)}", flush=True)
    out = {}
    with ProcessPoolExecutor(a.workers) as ex:
        for n, (cid, res) in enumerate(ex.map(run_case, [(i, a.work) for i in ids]), 1):
            out[cid] = res
            if n % 20 == 0:
                print(f"  {n}/{len(ids)}", flush=True)
    Path(a.out).write_text(json.dumps({"models": MODELS, "cases": out}), encoding="utf-8")
    print("yazildi", a.out)


if __name__ == "__main__":
    main()
