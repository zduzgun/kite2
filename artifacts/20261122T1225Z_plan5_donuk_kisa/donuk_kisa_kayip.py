"""Plan 5 B4 tani 2: kisa donuk kosu (T2, lr 3e-5, 8.000 adim, donma acik, skip-spike 0) egitim gunlugu karsilastirmasi.

Kollar: yeni kisa donuk kosu (ham/train_log.jsonl), pilot gorev 4 (lr 3e-5, donmasiz, ilk 8.000 adim; tani klasorundeki
gz gunluk) ve donuk lr 3e-4 kosusu (ilk 3.600 adim; tani 2 klasorundeki gz gunluk). Ayni tohum ve ayni kompleks/sigma
sirasi beklenir; eslesme asagida sayilarak gosterilir, varsayilmaz.
Gradyan alani: yeni kosuda ve donuk lr 3e-4 kolunda `grad_norm_full` tam norm (`grad_norm` donmus parametreler
cikarilmis norm); gorev 4'te `grad_norm` tam norm. Patlama olcutu tani klasorundeki ile ayni: tam norm > 100.
"""
import gzip, json, statistics as st
from pathlib import Path

ART = Path(__file__).resolve().parent.parent
HAM = Path(__file__).resolve().parent / "ham"


def load(p, opener=open):
    with opener(p, "rt", encoding="utf-8") as f:
        rows = [json.loads(l) for l in f if l.strip()]
    return [r for r in rows if "grad_norm" in r]


new = load(HAM / "train_log.jsonl")
t4 = load(ART / "20261118T0100Z_plan5_tani" / "log" / "task_4.jsonl.gz", gzip.open)
frz = load(ART / "20261120T150000Z_plan5_tani2" / "donuk_log.jsonl.gz", gzip.open)
print("kayit: yeni", len(new), "gorev4", len(t4), "donuk lr3e-4", len(frz))
t4 = t4[:len(new)]


def gfull(r):
    return r.get("grad_norm_full", r["grad_norm"])


print("\n== eslesme (ayni adimda ayni kompleks ve sigma) ==")
for ad, b in (("gorev4", t4), ("donuk lr3e-4", frz)):
    n = min(len(new), len(b))
    same_id = sum(1 for x, y in zip(new, b) if x["id"] == y["id"])
    same_sig = sum(1 for x, y in zip(new, b) if abs(x["sigma_median"] - y["sigma_median"]) < 1e-6)
    print(f"yeni/{ad}: ayni id {same_id}/{n}, ayni sigma_median {same_sig}/{n}")

print("\n== patlama (tam gradyan norm > 100) ==")
for ad, rows in (("yeni donuk lr3e-5", new), ("gorev4 donmasiz lr3e-5", t4), ("donuk lr3e-4", frz)):
    sp = [r["step"] for r in rows if gfull(r) > 100]
    print(f"{ad}: {len(sp)} patlama (adim {rows[0]['step']}-{rows[-1]['step']}), ilk patlama adimi {sp[0] if sp else '-'}, "
          f"en buyuk tam grad {max(gfull(r) for r in rows):.1f}, kirpilan (>10) {sum(1 for r in rows if gfull(r) > 10)}")

print("\n== pencere ortancalari: kayip ve tam gradyan ==")
print("pencere        kayip: yeni  gorev4  donuk3e-4 | tam grad: yeni gorev4 donuk3e-4 | patlama: yeni gorev4 donuk3e-4")
wins = ((1, 200), (201, 500), (501, 1000), (1001, 1500), (1501, 2000), (2001, 2500), (2501, 3000), (3001, 3600),
        (3601, 4500), (4501, 5500), (5501, 6500), (6501, 7500), (7501, 8000))
for lo, hi in wins:
    row = []
    for rows in (new, t4, frz):
        w = [r for r in rows if lo <= r["step"] <= hi]
        if w:
            row.append((st.median(r["loss"] for r in w), st.median(gfull(r) for r in w), sum(1 for r in w if gfull(r) > 100)))
        else:
            row.append(None)
    a = "  ".join(f"{r[0]:.4f}" if r else "   -  " for r in row)
    b = "  ".join(f"{r[1]:6.2f}" if r else "   -  " for r in row)
    c = "  ".join(f"{r[2]:3d}" if r else " - " for r in row)
    print(f"{lo:5d}-{hi:5d}      {a}   |  {b}   |  {c}")

print("\n== uclar ==")
for ad, rows in (("yeni", new), ("gorev4", t4), ("donuk lr3e-4", frz)):
    print(f"{ad}: ilk 200 ortanca kayip {st.median(r['loss'] for r in rows[:200]):.4f}, son 200 "
          f"{st.median(r['loss'] for r in rows[-200:]):.4f}, son 1.600 {st.median(r['loss'] for r in rows[-1600:]):.4f}, "
          f"ortanca tam grad (son 720) {st.median(gfull(r) for r in rows[-720:]):.2f}")

print("\n== patlama ayrintisi (yeni donuk kosu) ==")
print("NOT: train_report.json'daki n_spike yalniz `--skip-spike` ile atlanan adimlari sayar; skip-spike 0 iken hep 0 cikar."
      " Gercek sayi gunlukten (tam norm > 100) okunur.")
sp = [r for r in new if gfull(r) > 100]
print(f"patlama {len(sp)}: adim {sp[0]['step']}-{sp[-1]['step']}, yeni donmus-sonrasi norm (kirpmadan once, guncellemeye giren) en buyuk "
      f"{max(r['grad_norm'] for r in sp):.1f}, ortanca {st.median(r['grad_norm'] for r in sp):.1f}")
print("donmus-sonrasi norm > 100 olan adim:", sum(1 for r in new if r["grad_norm"] > 100),
      " ortanca (donmus-sonrasi / tam):", f"{st.median(r['grad_norm'] / r['grad_norm_full'] for r in sp):.2f}")
print("patlamadan once ortanca (donmus-sonrasi / tam), adim 1-6000:",
      f"{st.median(r['grad_norm'] / r['grad_norm_full'] for r in new[:6000]):.2f}")
t4all = load(ART / "20261118T0100Z_plan5_tani" / "log" / "task_4.jsonl.gz", gzip.open)
s4 = [r["step"] for r in t4all if gfull(r) > 100]
print(f"gorev4 tum kosu ({len(t4all)} adim): {len(s4)} patlama, ilk {s4[0] if s4 else '-'}")
print("gorev4'te ayni 6367-6479 penceresinde patlama:", sum(1 for s in s4 if 6367 <= s <= 6479),
      " en buyuk tam grad:", f"{max(gfull(r) for r in t4all if 6367 <= r['step'] <= 6479):.1f}")

print("\n== donma bekcisi ==")
rep = json.load(open(HAM / "train_report.json", encoding="utf-8"))
print("freeze_massive:", {k: rep["freeze_massive"][k] for k in ("channels", "tensors", "elements", "max_abs_change")})
print("n_spike", rep["n_spike"], " steps_done", rep["steps_done"], " n_oom", rep["n_oom"], " resumed_at", rep["resumed_at"])
