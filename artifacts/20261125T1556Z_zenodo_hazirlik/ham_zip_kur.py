"""Nihai küme ham çıktılarından Zenodo yardımcı zip'ini kurar. WSL içinde çalışır (python3), ağ kullanmaz, yükleme yapmaz.

Alınan: shard_*/runs/<görev>/{result.json,poses.sdf}, shard_*/{rows,done,receipt}_*, mn5_logs/*.out.
Alınmayan: stdout.log (kütüphane uyarıları, küme yolları), preflight, preflight makbuzları (receipt_*_x.json).
Yalnız result.json ve makbuzlarda küme yolu önekleri yer tutucuyla değiştirilir; özgün ve yeni SHA256 SANITIZE_MAP.tsv'ye yazılır.
"""
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = Path.home() / "kite2_wsl/work/20261123T2336Z_holdout_mn5"
ZIP = HERE / "kite2_locked_set_raw_outputs_v1.0.0.zip"
TOP = "kite2_locked_set_raw_outputs/"

REPL = [
    (re.compile(r"/gpfs/scratch/[A-Za-z0-9_]+/[A-Za-z0-9_]+"), "<MN5_SCRATCH>"),
    (re.compile(r"/home/gire/[A-Za-z0-9_]+"), "<MN5_HOME>"),
    (re.compile(r"gire\d+"), "<MN5_USER>"),
    (re.compile(r"etur\d+"), "<MN5_PROJECT>"),
]
FORBID = re.compile(r"gire\d|etur\d|/gpfs/|/home/gire|zekeriya", re.I)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def sanitize(b):
    t = b.decode("utf-8")
    for rx, rep in REPL:
        t = rx.sub(rep, t)
    return t.encode("utf-8")


files = []
for shard in sorted(SRC.glob("shard_*")):
    for run in sorted((shard / "runs").iterdir()):
        for name in ("result.json", "poses.sdf"):
            if (run / name).exists():
                files.append((run / name, f"{shard.name}/runs/{run.name}/{name}", name == "result.json"))
    for pat in ("rows_*.jsonl", "done_*.json", "receipt_*.json"):
        for p in sorted(shard.glob(pat)):
            if p.name.endswith("_x.json"):
                continue
            files.append((p, f"{shard.name}/{p.name}", p.name.startswith("receipt_")))
for p in sorted((SRC / "mn5_logs").glob("*.out")):
    files.append((p, f"slurm_logs/{p.name}", False))

n_result = sum(1 for _, a, _ in files if a.endswith("result.json"))
n_pose = sum(1 for _, a, _ in files if a.endswith("poses.sdf"))
assert n_result == 3852 and n_pose == 3460, (n_result, n_pose)

manifest, smap = [], []
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as zf:
    for p, arc, san in files:
        raw = p.read_bytes()
        out = sanitize(raw) if san else raw
        if san and out != raw:
            smap.append((arc, sha(raw), sha(out)))
        if FORBID.search(out.decode("utf-8", errors="replace")):
            sys.exit(f"yasak iz kaldı: {arc}")
        manifest.append((sha(out), len(out), arc))
        zf.writestr(TOP + arc, out)
    docs = HERE / "kayit_belgeleri"
    readme = (docs / "README_RAW.md").read_bytes()
    smap_b = ("path\tsha256_original\tsha256_published\n" + "".join(f"{a}\t{b}\t{c}\n" for a, b, c in smap)).encode("utf-8")
    zf.writestr(TOP + "README_RAW.md", readme)
    zf.writestr(TOP + "SANITIZE_MAP.tsv", smap_b)
    manifest.append((sha(readme), len(readme), "README_RAW.md"))
    manifest.append((sha(smap_b), len(smap_b), "SANITIZE_MAP.tsv"))
    zf.writestr(TOP + "MANIFEST_SHA256.tsv", "sha256\tbytes\tpath\n" + "".join(f"{h}\t{n}\t{a}\n" for h, n, a in manifest))
    zf.writestr(TOP + "SHA256SUMS", "".join(f"{h}  {a}\n" for h, n, a in manifest))
h = sha(ZIP.read_bytes())
(HERE / "RAW_ZIP_SHA256.txt").write_text(f"{h}  {ZIP.name}\n", encoding="utf-8")
(HERE / "RAW_MANIFEST_SHA256.tsv").write_text("sha256\tbytes\tpath\n" + "".join(f"{h2}\t{n}\t{a}\n" for h2, n, a in manifest), encoding="utf-8")
print(json.dumps({"dosya": len(manifest), "result_json": n_result, "poses_sdf": n_pose, "degisen_dosya": len(smap), "zip_MB": round(ZIP.stat().st_size / 1e6, 2), "sha256": h}))
