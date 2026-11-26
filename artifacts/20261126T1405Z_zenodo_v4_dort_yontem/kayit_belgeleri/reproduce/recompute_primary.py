"""Recompute the primary result of the KITE2 locked-set run from this archive alone.

Uses only files of this archive: the frozen evaluation code (code/src), the per-task KITE2 rows
(locked_set_analysis/birincil/rows_kite2_v1.tsv), the stored comparator rows (comparators/tum_gorevler_vina_gnina_boltz2.tsv),
and the locked-set identifiers (splits/holdout_ids.txt). The case value is the mean over the three seeds,
the interval is the paired percentile bootstrap over complexes (10,000 resamples, seed 20261004), both as in the
frozen evaluation code. The result is compared with the value recorded in locked_set_analysis/birincil/report.json.

  python reproduce/recompute_primary.py            (run from the archive root, or pass the archive root as an argument)

Tested environment: Python 3.13.15, NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3, RDKit 2025.9.4.
Exit code 0 if the recomputed values equal the recorded values, 1 otherwise.
"""
import json
import sys
from pathlib import Path

Z = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Z / "code" / "src"))
sys.path.insert(0, str(Z / "code" / "tools"))

from kite2.eval import compare  # noqa: E402
from kite2.eval.baselines import load_rows, success_pb  # noqa: E402

SEEDS = (20261201, 20261202, 20261203)
baseline = load_rows(Z / "comparators" / "tum_gorevler_vina_gnina_boltz2.tsv")
kite2_rows = load_rows(Z / "locked_set_analysis" / "birincil" / "rows_kite2_v1.tsv")
ids = sorted((Z / "splits" / "holdout_ids.txt").read_text(encoding="utf-8").split())
print(f"locked-set complexes {len(ids)}, KITE2 task rows {len(kite2_rows)}, comparator rows {len(baseline)}")

k2 = compare.case_values(kite2_rows, ids, "kite2_v1", success_pb, SEEDS)
vina = compare.case_values(baseline, ids, "vina", success_pb, SEEDS)
res = compare.paired_bootstrap(k2, vina)
print(f"KITE2 success rate {k2.mean():.4f}, AutoDock Vina {vina.mean():.4f}, "
      f"difference {res['diff']:+.4f}, 95% CI [{res['ci95'][0]:+.4f}, {res['ci95'][1]:+.4f}]")

rec = json.loads((Z / "locked_set_analysis" / "birincil" / "report.json").read_text(encoding="utf-8"))["G_DOGRULUK"]
ok = (abs(res["diff"] - rec["fark"]) < 1e-12 and all(abs(a - b) < 1e-12 for a, b in zip(res["ci95"], rec["ci95"]))
      and abs(float(k2.mean()) - rec["kite2"]) < 1e-12 and abs(float(vina.mean()) - rec["vina"]) < 1e-12)
print("recorded     :", f"difference {rec['fark']:+.6f}, 95% CI [{rec['ci95'][0]:+.6f}, {rec['ci95'][1]:+.6f}]")
print("MATCH" if ok else "MISMATCH")
sys.exit(0 if ok else 1)
