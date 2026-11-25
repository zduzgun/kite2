"""Ham çıktı zip'ini bağımsız doğrular: SHA256 listesi, JSON geçerliliği, durum sayıları, yasak iz taraması."""
import collections
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
z = zipfile.ZipFile(HERE / "kite2_locked_set_raw_outputs_v1.0.0.zip")
top = "kite2_locked_set_raw_outputs/"
names = [n for n in z.namelist() if not n.endswith("/")]
sums = {}
for line in z.read(top + "SHA256SUMS").decode().splitlines():
    h, p = line.split("  ", 1)
    sums[p] = h
bad = [n for n in names if n[len(top):] in sums and hashlib.sha256(z.read(n)).hexdigest() != sums[n[len(top):]]]
missing = [p for p in sums if top + p not in names]
extra = [n[len(top):] for n in names if n[len(top):] not in sums and n[len(top):] not in ("SHA256SUMS", "MANIFEST_SHA256.tsv")]
forbid = re.compile(r"gire\d|etur\d|/gpfs/|/home/gire|zekeriya|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}", re.I)
trace = [n for n in names if not n.endswith(".sdf") and forbid.search(z.read(n).decode("utf-8", "replace"))]
status = collections.Counter()
badjson = 0
for n in names:
    if n.endswith(".json"):
        try:
            d = json.loads(z.read(n))
        except Exception:
            badjson += 1
            continue
        if n.endswith("/result.json"):
            status[d.get("status")] += 1
sdf = sum(1 for n in names if n.endswith("poses.sdf"))
print(json.dumps({"dosya": len(names), "sha_uyusmayan": len(bad), "listede_olmayan_dosya": len(missing), "listesiz_dosya": len(extra),
                  "iz_bulunan_dosya": len(trace), "gecersiz_json": badjson, "poses_sdf": sdf, "durumlar": dict(status)}, ensure_ascii=False))
sm = z.read(top + "SANITIZE_MAP.tsv").decode().splitlines()
print("SANITIZE_MAP satırı:", len(sm) - 1)
ex = [n for n in names if n.endswith("/result.json")][0]
d = json.loads(z.read(ex))
print(ex, {k: d[k] for k in d if "pdb" in k or "box" in k or "sdf" in k})
sys.exit(1 if (bad or missing or extra or trace or badjson) else 0)
