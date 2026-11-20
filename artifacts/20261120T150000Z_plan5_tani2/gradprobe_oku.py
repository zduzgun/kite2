"""Gradyan sondası ölçümlerinin özeti (tani2_gunluk.py ile aynı klasör). Çalıştırma: python3 -X utf8 -I gradprobe_oku.py"""
from pathlib import Path
import json, statistics as st, math
rows = [json.loads(l) for l in open(Path(__file__).with_name("gradprobe.jsonl"), encoding="utf-8")]
bad = [r for r in rows if "oom" in r or "frame_error" in r]
rows = [r for r in rows if "grad_norm" in r]
print("olcum", len(rows), "oom/cerceve", len(bad))
def q(xs, p): xs = sorted(xs); return xs[int(p * (len(xs) - 1))]
print("\ndurum  kip     n  ortanca      p10      p90       max   >50 >1000  kayip_ort  buyuk-kanal payi")
for s in ("base", "task4", "skip"):
    for m in ("bf16", "s_fp32", "fp32"):
        rs = [r for r in rows if r["state"] == s and r["mode"] == m]
        g = [r["grad_norm"] for r in rs]
        ms = st.median(r["massive_in_norm"] / (r["massive_in_norm"] + r["other_in_norm"] + 1e-30) for r in rs)
        print(f"{s:5s} {m:7s} {len(g):3d} {st.median(g):9.2f} {q(g,.1):8.2f} {q(g,.9):9.1f} {max(g):9.1f} {sum(x>50 for x in g):4d} {sum(x>1000 for x in g):5d}  {st.median(r['loss'] for r in rs):8.4f}  {ms:.3f}")
print("\neslesik oran fp32/bf16 (ayni ornek): grad_norm")
for s in ("base", "task4", "skip"):
    b = {r["i"]: r for r in rows if r["state"] == s and r["mode"] == "bf16"}
    f = {r["i"]: r for r in rows if r["state"] == s and r["mode"] == "fp32"}
    rat = [f[i]["grad_norm"] / b[i]["grad_norm"] for i in b if i in f]
    print(f"  {s}: fp32/bf16 ortanca {st.median(rat):.3f} min {min(rat):.3f} max {max(rat):.3f}")
print("\ngrup gradyan normu ortancalari (bf16)")
groups = sorted({g for r in rows for g in r["group_norm"]})
print("  " + " ".join(f"{g:>18s}" for g in ["grup"] + ["base", "task4", "skip"]))
for g in groups:
    vals = []
    for s in ("base", "task4", "skip"):
        rs = [r for r in rows if r["state"] == s and r["mode"] == "bf16"]
        vals.append(st.median(r["group_norm"].get(g, 0.0) for r in rs))
    print(f"  {g:24s} " + " ".join(f"{v:12.3f}" for v in vals))
print("\nsigma_min ile grad_norm (bf16) Spearman, durum basina")
def rank(x):
    o = sorted(range(len(x)), key=lambda i: x[i]); r = [0] * len(x)
    for p, i in enumerate(o): r[i] = p
    return r
def sp(x, y):
    a, b = rank(x), rank(y); n = len(a); ma = sum(a) / n; mb = sum(b) / n
    num = sum((p - ma) * (q - mb) for p, q in zip(a, b)); da = sum((p - ma) ** 2 for p in a) ** .5; db = sum((q - mb) ** 2 for q in b) ** .5
    return num / (da * db)
for s in ("base", "task4", "skip"):
    rs = [r for r in rows if r["state"] == s and r["mode"] == "bf16"]
    print(f"  {s}: sigma_min {sp([r['sigma_min'] for r in rs],[math.log(r['grad_norm']) for r in rs]):+.2f}; sigma_median {sp([r['sigma_median'] for r in rs],[math.log(r['grad_norm']) for r in rs]):+.2f}; n_lig {sp([r['n_lig'] for r in rs],[math.log(r['grad_norm']) for r in rs]):+.2f}; kayip {sp([r['loss'] for r in rs],[math.log(r['grad_norm']) for r in rs]):+.2f}")
print("\nkanal buyuklukleri (ortalama |aktivasyon|, ilk gecis, bf16): s[259], s[601], s ortanca; a katman 0/11/23 [168],[610],[224], ortanca")
for s in ("base", "task4", "skip"):
    rs = [r for r in rows if r["state"] == s and r["mode"] == "bf16"]
    def avg(path):
        vals = []
        for r in rs:
            d = r["acts"]
            for k in path[:-1]: d = d.get(k, {}) if isinstance(d, dict) else {}
            if isinstance(d, dict) and path[-1] in d: vals.append(d[path[-1]])
        return st.mean(vals) if vals else float("nan")
    sv = (avg(["s", "ch", "259"]), avg(["s", "ch", "601"]), avg(["s", "median"]), avg(["s", "max"]))
    print(f"  {s}: s[259] {sv[0]:.2f} s[601] {sv[1]:.2f} ortanca {sv[2]:.3f} max {sv[3]:.2f}")
    for L in (0, 11, 23):
        print(f"     a{L}: [168] {avg([f'a{L}','ch','168']):.2f} [610] {avg([f'a{L}','ch','610']):.2f} [224] {avg([f'a{L}','ch','224']):.2f} ortanca {avg([f'a{L}','median']):.3f} max {avg([f'a{L}','max']):.2f}")
