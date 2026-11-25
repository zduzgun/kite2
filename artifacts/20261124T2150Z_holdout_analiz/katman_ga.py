import json
import sys
from pathlib import Path

ROOT = Path("/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2")
sys.path.insert(0, str(ROOT / "src"))
import numpy as np  # noqa: E402
from kite2.eval import compare  # noqa: E402

rows = [l.split("\t") for l in (ROOT / "artifacts/20261124T2150Z_holdout_analiz/birincil/vaka_degerleri.tsv").read_text(encoding="utf-8").splitlines()[1:]]
out = {}
for name in ("known_target_new_ligand", "new_target", "similar"):
    sel = [r for r in rows if r[1] == name]
    k = np.array([float(r[3]) for r in sel])
    v = np.array([float(r[4]) for r in sel])
    out[name] = {"n": len(sel), **compare.paired_bootstrap(k, v)}
allk = np.array([float(r[3]) for r in rows])
allv = np.array([float(r[4]) for r in rows])
out["tum"] = {"n": len(rows), **compare.paired_bootstrap(allk, allv)}
print(json.dumps(out, indent=1))
