"""Paketteki motor kaynagini (runtime/worker/src ve configs) git etiketindeki kopyayla karsilastirir.

Kullanim: python kaynak.py <depo koku> <paket worker klasoru> <etiket>
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

repo, worker, tag = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]


def tag_blob(rel):
    r = subprocess.run(["git", "-C", str(repo), "show", f"{tag}:{rel}"], capture_output=True)
    return r.stdout if r.returncode == 0 else None


same, diff, extra = [], [], []
for sub in ("src", "configs"):
    base = worker / sub
    for p in sorted(base.rglob("*")):
        if not p.is_file() or "__pycache__" in p.parts or p.suffix == ".pyc":
            continue
        rel = f"{sub}/{p.relative_to(base).as_posix()}"
        b = tag_blob(rel)
        if b is None:
            extra.append(rel)
        elif hashlib.sha256(b).hexdigest() == hashlib.sha256(p.read_bytes()).hexdigest():
            same.append(rel)
        else:
            diff.append(rel)
# etiketteki motor dosyalari paketten eksik mi (yalniz src/kite2 ve configs/kite2_v1.json)
tree = subprocess.run(["git", "-C", str(repo), "ls-tree", "-r", "--name-only", tag, "--", "src/kite2", "src/legacy_eval", "configs/kite2_v1.json"],
                      capture_output=True, text=True).stdout.split()
missing = [t for t in tree if not (worker / t).is_file()]
print(json.dumps({"etiket": tag, "ayni_dosya": len(same), "farkli_dosya": diff, "etikette_olmayan_dosya": extra,
                  "etiketteki_ama_pakette_olmayan": missing[:30], "etiketteki_ama_pakette_olmayan_sayi": len(missing)},
                 ensure_ascii=False, indent=1))
