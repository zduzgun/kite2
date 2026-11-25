"""Post hoc duyarlılık: birincil G_DOGRULUK farkının KÜME düzeyinde bootstrap GA'sı (karar vermez; kapı vaka düzeyinde dondurulmuştu).

Birim `cluster_id` (BENCH_F bölme birimi); her tekrarda kümeler yerine koyarak örneklenir, farkın ortalaması örneklenen kümelerdeki
bütün vakalar üzerinden alınır (oran tahmincisi). 10000 tekrar, tohum 20261004, %2,5 ve %97,5 yüzdelikler (vaka düzeyiyle aynı ayarlar).
Girdi: `birincil/vaka_degerleri.tsv` (vaka değeri = tohum ortalaması) ve `data/bench_f/selection/selected.jsonl` (küme kimliği).
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path("/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2")
BOOT_N, BOOT_SEED = 10000, 20261004

rows = [l.split("\t") for l in (ROOT / "artifacts/20261124T2150Z_holdout_analiz/birincil/vaka_degerleri.tsv").read_text(encoding="utf-8").splitlines()[1:]]
cl = {}
for line in (ROOT / "data/bench_f/selection/selected.jsonl").read_text(encoding="utf-8").splitlines():
    d = json.loads(line)
    cl[d["pdb_id"]] = d["cluster_id"]
missing = [r[0] for r in rows if r[0] not in cl]
if missing:
    sys.exit(f"E_KUME_YOK: {len(missing)} vaka kümeye eşlenemedi, ilk: {missing[:5]}")
ids = [r[0] for r in rows]
diff = np.array([float(r[3]) - float(r[4]) for r in rows])
cid = np.array([cl[i] for i in ids])


def boot(groups_to_idx, n_boot=BOOT_N, seed=BOOT_SEED):
    keys = list(groups_to_idx)
    sums = np.array([diff[groups_to_idx[k]].sum() for k in keys])
    cnts = np.array([len(groups_to_idx[k]) for k in keys], dtype=float)
    rng = np.random.default_rng(seed)
    m = len(keys)
    means = np.empty(n_boot)
    for b in range(n_boot):
        pick = rng.integers(0, m, m)
        means[b] = sums[pick].sum() / cnts[pick].sum()
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


by_cluster = {}
for k, c in enumerate(cid):
    by_cluster.setdefault(c, []).append(k)
sizes = np.array([len(v) for v in by_cluster.values()])
lo, hi = boot(by_cluster)
# vaka düzeyi (kontrol: birincille aynı yöntem)
by_case = {k: [k] for k in range(len(ids))}
lo_c, hi_c = boot(by_case)
out = {"n_vaka": len(ids), "n_kume": len(by_cluster), "kume_boyutu_ortalama": round(float(sizes.mean()), 3), "kume_boyutu_en_cok": int(sizes.max()),
       "fark": float(diff.mean()), "vaka_duzeyi_ci95_kontrol": [lo_c, hi_c], "kume_duzeyi_ci95": [lo, hi],
       "not": "post hoc duyarlılık; kapı kararı vaka düzeyinde dondurulmuştu"}
print(json.dumps(out, indent=1, ensure_ascii=False))
