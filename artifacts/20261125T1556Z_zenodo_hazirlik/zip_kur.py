"""Hazırlanan Zenodo paketinden yükleme zip'ini ve özetini üretir (yükleme yapmaz)."""
import collections
import csv
import hashlib
import os
import pathlib
import sys
import zipfile

sys.stdout.reconfigure(encoding="utf-8")
HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE / "paket" / "kite2_supporting_data"
rows = list(csv.DictReader(open(BASE / "MANIFEST_SHA256.tsv", encoding="utf-8"), delimiter="\t"))
c = collections.Counter()
s = collections.Counter()
for r in rows:
    k = r["path"].split("/")[0] if "/" in r["path"] else "(kök)"
    c[k] += 1
    s[k] += int(r["bytes"])
for k in c:
    print(f"{k:22} {c[k]:4} {s[k] / 1e6:7.2f} MB")
print("toplam", len(rows), "dosya", round(sum(s.values()) / 1e6, 2), "MB")
z = HERE / "kite2_supporting_data_v1.0.0.zip"
with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
    for p in sorted(BASE.rglob("*")):
        if p.is_file():
            zf.write(p, "kite2_supporting_data/" + p.relative_to(BASE).as_posix())
h = hashlib.sha256(z.read_bytes()).hexdigest()
print(z.name, round(os.path.getsize(z) / 1e6, 2), "MB", h)
(HERE / "ZIP_SHA256.txt").write_text(f"{h}  {z.name}\n", encoding="utf-8")
