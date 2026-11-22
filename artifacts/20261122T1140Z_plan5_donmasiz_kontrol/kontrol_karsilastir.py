"""Donmasiz eslesik kontrolun (T2, lr 3e-4, 3.600 adim, EMA) dogrulama bolmesi olcumunu tabanla ve donuk kosuyla karsilastirir.

Girdi: ft_eval ciktilari (JSON). Hepsi ayni 530 dogrulama kompleksi, sigma 0,5/2/8/32, n_noise 4, formulasyon T2.
Kullanim: python3 -I kontrol_karsilastir.py
"""
import json
from pathlib import Path

HAM = Path(__file__).resolve().parent / "ham"
KOK = Path(__file__).resolve().parent.parent
SEC = KOK / "20261117T000500Z_plan5_select/eval"
DOG = KOK / "20261120T0800Z_plan5_dogrulama_olcum"
GUR = DOG / "gurultu"
FRZ = KOK / "20261120T1830Z_plan5_donuk_olcum" / "ham"
SEEDS = ("20261201", "20261202", "20261203")


def oku(p):
    s = Path(p).read_text(encoding="utf-8")
    return json.loads(s[s.index("{"):])


def sig(p):
    d = oku(p)
    (_, res), = list(d["results"].items())[:1]
    return {k: v["ratio"] for k, v in res["by_sigma"].items()}, d["n"], res.get("skipped", d.get("skipped"))


def ek(seed):
    return "" if seed == "20261201" else f"_s{seed}"


def yol(ad, seed):
    s = ek(seed)
    if ad == "base":
        return (SEC / "eval_T2_base.json") if seed == "20261201" else GUR / f"eval_T2_base{s}.json"
    if ad == "froz":
        return FRZ / f"eval_T2_task_froz{s}.json"
    if ad == "kontrol":
        return HAM / f"eval_T2_task_kontrol{s}.json"
    if ad == "dog":
        return (DOG / "eval_T2_dogrulama.json") if seed == "20261201" else GUR / f"eval_T2_task_dog{s}.json"
    raise KeyError(ad)


def ort(d):
    return sum(d.values()) / len(d)


ozet = {}
for seed in SEEDS:
    base, n_b, _ = sig(yol("base", seed))
    froz, n_f, a_f = sig(yol("froz", seed))
    kon, n_k, a_k = sig(yol("kontrol", seed))
    print(f"=== tohum {seed}: n taban {n_b}, donuk {n_f} (atlanan {a_f}), kontrol {n_k} (atlanan {a_k})")
    print(f"{'sigma':>6} {'taban':>8} {'donuk':>8} {'kontrol':>8} {'donuk/t':>9} {'kontrol/t':>10}")
    for k in base:
        print(f"{k:>6} {base[k]:8.4f} {froz[k]:8.4f} {kon[k]:8.4f} {100 * (froz[k] / base[k] - 1):+8.1f}% {100 * (kon[k] / base[k] - 1):+9.1f}%")
    a, f, c = ort(base), ort(froz), ort(kon)
    print(f"{'ort':>6} {a:8.4f} {f:8.4f} {c:8.4f} {100 * (f / a - 1):+8.1f}% {100 * (c / a - 1):+9.1f}%")
    ozet[seed] = (100 * (f / a - 1), 100 * (c / a - 1), a, f, c)

print()
print("ozet (ortalama oran, taban 'a gore fark):")
for s, (df, dk, a, f, c) in ozet.items():
    print(f"  tohum {s}: donuk {df:+.1f}%, kontrol {dk:+.1f}%, kontrol/donuk {c / f:.2f}x")
print("her tohumda kontrol tabandan kotu:", all(v[1] > 0 for v in ozet.values()))
print("her tohumda donuk kontrolden iyi:", all(v[3] < v[4] for v in ozet.values()))

print("\n=== ayni tohumda (20261201) diger kosularla yan yana ===")
base, _, _ = sig(yol("base", "20261201"))
cols = [("taban", base),
        ("donuk3600", sig(yol("froz", "20261201"))[0]),
        ("kontrol3600", sig(yol("kontrol", "20261201"))[0]),
        ("atlamali37k", sig(yol("dog", "20261201"))[0]),
        ("gorev6_37k", sig(SEC / "eval_T2_task_6.json")[0])]
print(f"{'sigma':>6} " + " ".join(f"{n:>12}" for n, _ in cols))
for k in base:
    print(f"{k:>6} " + " ".join(f"{d[k]:12.4f}" for _, d in cols))
print(f"{'ort':>6} " + " ".join(f"{ort(d):12.4f}" for _, d in cols))
print(f"{'/taban':>6} " + " ".join(f"{100 * (ort(d) / ort(base) - 1):+11.1f}%" for _, d in cols))
