"""Plan 5 B4 tanı 2, bölüm A: pilot eğitim günlüklerinde patlama örnekten mi durumdan mı geliyor? (GPU yok, dev yok)

Girdi: artifacts/20261118T0100Z_plan5_tani/log/task_K.jsonl.gz. Çalıştırma: python3 -I artifacts/20261120T150000Z_plan5_tani2/tani2_gunluk.py
"""
import gzip
import json
import math
import statistics as st
from pathlib import Path

LOG = Path(__file__).resolve().parents[2] / "artifacts/20261118T0100Z_plan5_tani/log"
SP = 100.0


def load(k):
    with gzip.open(LOG / f"task_{k}.jsonl.gz", "rt", encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def rank(x):
    o = sorted(range(len(x)), key=lambda i: x[i])
    r = [0] * len(x)
    for p, i in enumerate(o):
        r[i] = p
    return r


def spearman(x, y):
    a, b = rank(x), rank(y)
    n = len(a)
    ma, mb = sum(a) / n, sum(b) / n
    num = sum((p - ma) * (q - mb) for p, q in zip(a, b))
    return num / (math.sqrt(sum((p - ma) ** 2 for p in a)) * math.sqrt(sum((q - mb) ** 2 for q in b)))


d = {k: load(k) for k in range(8)}
n = len(d[0])
spk = {k: {r["step"] for r in d[k] if r["grad_norm"] > SP} for k in range(8)}

print("1) Sekiz koşuda aynı adımda aynı kompleks ve aynı sigma ortancası mı?")
for a, b in ((4, 5), (4, 6), (1, 2), (0, 4), (1, 4)):
    same = sum(1 for x, y in zip(d[a], d[b]) if x["id"] == y["id"] and abs(x["sigma_median"] - y["sigma_median"]) < 1e-6)
    print(f"  görev {a} ve {b}: {same}/{n} adımda ikisi de aynı")

print("\n2) Aynı örnek, farklı durum: patlama adımlarının çakışması (grad > 100)")
for a, b in ((1, 3), (4, 5), (4, 6), (5, 6), (1, 2)):
    inter = len(spk[a] & spk[b])
    print(f"  görev {a} ve {b}: ortak {inter}, bağımsızlıkta beklenen {len(spk[a]) * len(spk[b]) / n:.1f}")

print("\n3) Zamansal öbekleşme")
for k in (1, 2, 4, 5, 6):
    s = spk[k]
    base = len(s) / n
    nxt = sum(1 for t in s if t + 1 in s) / len(s)
    w10 = sum(1 for t in s if any(t + j in s for j in range(1, 11))) / len(s)
    print(f"  görev {k}: taban oran {base:.3f}; patlamadan sonraki adım patlıyor {nxt:.3f}; 10 adım içinde yeni patlama {w10:.3f} (bağımsızlıkta {1 - (1 - base) ** 10:.3f})")

print("\n4) 3000 adımlık pencerelerde patlama % / ortanca grad / ortanca kayıp")
for k in (0, 1, 2, 4, 5, 6):
    row = []
    for i in range(0, n, 3000):
        c = d[k][i:i + 3000]
        row.append(f"{100 * sum(1 for r in c if r['grad_norm'] > SP) / len(c):.0f}%/{st.median(r['grad_norm'] for r in c):.1f}/{st.median(r['loss'] for r in c):.3f}")
    print(f"  görev {k}: " + " | ".join(row))

print("\n5) Görev 4, adım 12000-24000: patlayan (grad > 1000) ile patlamayan adımların özellikleri")
c = [r for r in d[4] if 12000 <= r["step"] <= 24000]
A = [r for r in c if r["grad_norm"] > 1000]
B = [r for r in c if r["grad_norm"] <= 1000]
for f in ("sigma_median", "n_atom", "n_lig", "n_sym", "frame_dist", "loss"):
    print(f"  {f:13s} patlayan ortanca {st.median(r[f] for r in A):9.3f}  patlamayan ortanca {st.median(r[f] for r in B):9.3f}")
g = [math.log10(r["grad_norm"]) for r in c]
print("  Spearman(log grad, kayıp) = %+.3f; sigma_median %+.3f; n_lig %+.3f" % (
    spearman(g, [r["loss"] for r in c]), spearman(g, [r["sigma_median"] for r in c]), spearman(g, [r["n_lig"] for r in c])))
