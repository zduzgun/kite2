"""Eq. 3 sinamasi, adim 1: GNINA minimizasyonu girdilerini hazirla (ONKAYIT.md). Kristal okunmaz.

Her vaka icin: receptor.pdb, apex_input.sdf (havuzun tum pozlari, DEV20 ile ayni donusum), k2_input.sdf (KITE2 tohum 20261201 pozlari).
Ek olarak V1 icin iki DEV20 vakasi (dev20_<vaka>): ayni donusum, ayni girdi dosyalari.
Cikti agaci yerel is dizinine yazilir (git disi); ardindan tek tar.gz.

  eq3_hazirla.py --out DIR
"""
import argparse
import glob
import json
import os
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent  # KITE_project
DELIV = ROOT / "KITE3_PRODUCT/deliveries"
DUAL = DELIV / "apex-truba-dual-fbench-20261120"
PANEL = {r["id"]: r for r in json.loads((DELIV / "fbench-full-combos-20261121/panel.json").read_text(encoding="utf-8"))}
EVAL = HERE.parent / "20261022T122838Z_pool_ceiling_kite2_v1/result/poses_eval.jsonl"
DEV20 = DELIV / "truba-dev20-cpu-challengers-20261120"
DEV20_FIX = DELIV / "apex-dev20-crossplatform-20261120/fixtures"
V1_CASES = ("3kku", "5a3q")
SEED = 20261201


def records(sdf_bytes: bytes, prefix: str) -> str:
    """DEV20 matcha_apex_rescore.py ile ayni donusum: baslik <prefix>_<sira>, etiketler atilir."""
    blocks = sdf_bytes.decode().replace("\r\n", "\n").split("$$$$\n")
    out = []
    rank = 0
    for block in blocks:
        if not block.strip():
            continue
        rank += 1
        first, rest = block.split("\n", 1)
        mdl, marker, _tags = rest.partition("M  END")
        assert marker, (prefix, rank)
        out.append(f"{prefix}_{rank}\n{mdl}M  END\n$$$$\n")
    return "".join(out), rank


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    ev = set()
    for line in EVAL.read_text(encoding="utf-8").splitlines():
        if line.strip():
            ev.add(json.loads(line)["pdb_id"].lower())
    ids = sorted(i for i in ev if i in PANEL)
    manifest = {"cases": {}, "v1": list(V1_CASES)}
    # 213 vaka
    import tarfile as tf
    for cid in ids:
        sh = PANEL[cid]["shard"]
        d = out / cid
        d.mkdir(parents=True, exist_ok=True)
        with tf.open(DUAL / f"inputs/shards/shard-{sh:03}.tar.gz") as t:
            (d / "receptor.pdb").write_bytes(t.extractfile(f"fixtures/{cid}/receptor.pdb").read())
        with tf.open(DUAL / f"results/linux/shard-{sh:04}.tar.gz") as t:
            txt, n = records(t.extractfile(f"cases/{cid}/poses.sdf").read(), cid)
        (d / "apex_input.sdf").write_text(txt)
        g = glob.glob(os.path.expanduser(f"~/kite2_wsl/work/*kite2_v1_s{SEED}_run/{cid.upper()}_{SEED}/poses.sdf"))
        n2 = 0
        if g:
            txt2, n2 = records(Path(g[0]).read_bytes(), f"{cid}_k2")
            (d / "k2_input.sdf").write_text(txt2)
        manifest["cases"][cid] = {"apex_poses": n, "k2_poses": n2}
    # V1: DEV20 vakalari
    for cid in V1_CASES:
        d = out / f"dev20_{cid}"
        d.mkdir(parents=True, exist_ok=True)
        (d / "receptor.pdb").write_bytes((DEV20_FIX / cid / "receptor.pdb").read_bytes())
        txt, n = records((DEV20 / "results/apex" / cid / "apex/poses.sdf").read_bytes(), cid)
        (d / "apex_input.sdf").write_text(txt)
        manifest["cases"][f"dev20_{cid}"] = {"apex_poses": n, "k2_poses": 0}
    (out / "manifest.json").write_text(json.dumps(manifest))
    tot = sum(v["apex_poses"] for v in manifest["cases"].values())
    k2 = sum(v["k2_poses"] for v in manifest["cases"].values())
    print(f"vaka {len(manifest['cases'])} (213 + V1 2); Apex poz {tot}; KITE2 poz {k2}")


if __name__ == "__main__":
    main()
