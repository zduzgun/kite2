"""Plan 5 B4 tani 2: donmasiz eslesik kontrol (T2, lr 3e-4, 3.600 adim, tohum 20261201) egitim gunlugu karsilastirmasi.

Uc kol: yeni kontrol (ham/train_log.jsonl), pilot gorev 6 (ilk 3.600 adim, tani klasorundeki gz gunluk), donuk kol
(ham/donuk_train_log.jsonl). Ayni tohum, ayni kompleks ve sigma sirasi. Gradyan alani: kontrol ve gorev 6'da `grad_norm`
tam norm, donuk kolda `grad_norm_full` tam norm (grad_norm donmus parametreler cikarilmis normdur).
Patlama olcutu tani klasorundeki ile ayni: tam norm > 100.
"""
import gzip, json, math, statistics as st
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HAM = Path(__file__).resolve().parent / "ham"
ctl = [json.loads(l) for l in open(HAM / "train_log.jsonl", encoding="utf-8") if l.strip()]
t6 = [json.loads(l) for l in gzip.open(ROOT / "20261118T0100Z_plan5_tani" / "log" / "task_6.jsonl.gz", "rt", encoding="utf-8") if l.strip()]
t6 = [r for r in t6 if "grad_norm" in r][:3600]
frz = [json.loads(l) for l in open(HAM / "donuk_train_log.jsonl", encoding="utf-8") if l.strip()]
frz = [r for r in frz if "grad_norm" in r]
print("kayit: kontrol", len(ctl), "gorev6", len(t6), "donuk", len(frz))

def gfull(r):
    return r.get("grad_norm_full", r["grad_norm"])

print("\n== eslesme (ayni adimda ayni kompleks ve sigma) ==")
for ad, b in (("gorev6", t6), ("donuk", frz)):
    same_id = sum(1 for x, y in zip(ctl, b) if x["id"] == y["id"])
    same_sig = sum(1 for x, y in zip(ctl, b) if abs(x["sigma_median"] - y["sigma_median"]) < 1e-6)
    print(f"kontrol/{ad}: ayni id {same_id}/{len(ctl)}, ayni sigma_median {same_sig}/{len(ctl)}")

print("\n== kontrol ile pilot gorev 6 kayip farki (bit duzeyi tekrar uretim sinamasi) ==")
d = [abs(a["loss"] - b["loss"]) / max(abs(b["loss"]), 1e-12) for a, b in zip(ctl, t6)]
print("ortanca goreli fark", f"{st.median(d):.2e}", " en buyuk", f"{max(d):.2e}", " ilk adim >1e-3 fark:", next((i + 1 for i, x in enumerate(d) if x > 1e-3), None))
for lo, hi in ((1, 500), (501, 1500), (1501, 2500), (2501, 3600)):
    dd = d[lo - 1:hi]
    print(f"  adim {lo}-{hi}: ortanca {st.median(dd):.2e}, en buyuk {max(dd):.2e}")

print("\n== patlama (tam gradyan norm > 100) ==")
def spk(rows):
    return [r["step"] for r in rows if gfull(r) > 100]
S = {"kontrol": spk(ctl), "gorev6": spk(t6), "donuk": spk(frz)}
for k, v in S.items():
    print(f"{k}: {len(v)} patlama, ilk adim {v[0] if v else '-'}")
print("kontrol ve gorev 6 ortak patlama adimi:", len(set(S['kontrol']) & set(S['gorev6'])))

print("\n== pencere ortancalari: kayip ve tam gradyan ==")
print("pencere        kayip: kontrol  gorev6  donuk | tam grad: kontrol gorev6 donuk | patlama: kontrol gorev6 donuk")
for lo, hi in ((1, 200), (201, 500), (501, 1000), (1001, 1500), (1501, 2000), (2001, 2500), (2501, 3000), (3001, 3600)):
    row = []
    for rows in (ctl, t6, frz):
        w = [r for r in rows if lo <= r["step"] <= hi]
        row.append((st.median(r["loss"] for r in w), st.median(gfull(r) for r in w), sum(1 for r in w if gfull(r) > 100)))
    print(f"{lo:5d}-{hi:5d}      " + "  ".join(f"{r[0]:.4f}" for r in row) + "   |  " + "  ".join(f"{r[1]:6.2f}" for r in row) + "   |  " + "  ".join(f"{r[2]:3d}" for r in row))

print("\n== son 720 adim ve geneli ==")
for ad, rows in (("kontrol", ctl), ("gorev6", t6), ("donuk", frz)):
    print(f"{ad}: ilk 200 ortanca kayip {st.median(r['loss'] for r in rows[:200]):.4f}, son 720 {st.median(r['loss'] for r in rows[-720:]):.4f}, "
          f"son 200 {st.median(r['loss'] for r in rows[-200:]):.4f}, ortanca tam grad (son 720) {st.median(gfull(r) for r in rows[-720:]):.2f}, "
          f"kirpilan (tam norm > 10) {sum(1 for r in rows if gfull(r) > 10)}")
print("\nkontrol adim 3.000 sonrasi patlama sayisi", sum(1 for s in S["kontrol"] if s > 3000), "ve en buyuk tam gradyan", f"{max(gfull(r) for r in ctl):.1f}")
