"""Kisa donuk kosunun (T2, lr 3e-5, 8.000 adim, donma acik, skip-spike 0, EMA) dogrulama bolmesi olcumunu tabanla ve
onceki kosularla karsilastirir.

Girdi: ft_eval ciktilari (JSON). Hepsi ayni 530 dogrulama kompleksi, sigma 0,5/2/8/32, n_noise 4, formulasyon T2.
Yorum kurali ONKAYIT.md'de koşudan once yazildi: ortalama oran tabandan dusukse (negatif fark) onkosul gorunur, yuksekse
tam olcekli donuk aday bu kanitla gerekcelendirilemez. Burada yeni esik yoktur.
Kullanim: python3 -I donuk_kisa_karsilastir.py
"""
import json
from pathlib import Path

HAM = Path(__file__).resolve().parent / "ham"
KOK = Path(__file__).resolve().parent.parent
SEC = KOK / "20261117T000500Z_plan5_select/eval"
DOG = KOK / "20261120T0800Z_plan5_dogrulama_olcum"
GUR = DOG / "gurultu"
FRZ = KOK / "20261120T1830Z_plan5_donuk_olcum" / "ham"
KON = KOK / "20261122T1140Z_plan5_donmasiz_kontrol" / "ham"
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
        return KON / f"eval_T2_task_kontrol{s}.json"
    if ad == "kisa":
        return HAM / f"eval_T2_task_froz8k{s}.json"
    if ad == "dog":
        return (DOG / "eval_T2_dogrulama.json") if seed == "20261201" else GUR / f"eval_T2_task_dog{s}.json"
    raise KeyError(ad)


def ort(d):
    return sum(d.values()) / len(d)


ozet = {}
for seed in SEEDS:
    base, n_b, _ = sig(yol("base", seed))
    kis, n_s, a_s = sig(yol("kisa", seed))
    print(f"=== tohum {seed}: n taban {n_b}, kisa donuk 8k {n_s} (atlanan {a_s})")
    print(f"{'sigma':>6} {'taban':>8} {'kisa8k':>8} {'kisa/t':>9}")
    for k in base:
        print(f"{k:>6} {base[k]:8.4f} {kis[k]:8.4f} {100 * (kis[k] / base[k] - 1):+8.1f}%")
    a, s = ort(base), ort(kis)
    print(f"{'ort':>6} {a:8.4f} {s:8.4f} {100 * (s / a - 1):+8.1f}%")
    ozet[seed] = (100 * (s / a - 1), a, s)

print()
print("ozet (ortalama oran, taban'a gore fark):")
for s, (d, a, k) in ozet.items():
    print(f"  tohum {s}: kisa donuk 8k {d:+.1f}%  (taban {a:.4f}, kisa {k:.4f})")
print("her tohumda kisa donuk tabandan iyi:", all(v[0] < 0 for v in ozet.values()))
fk = [v[0] for v in ozet.values()]
print(f"tohumlar arasi ortalama fark {sum(fk) / len(fk):+.1f}%, en kucuk {min(fk):+.1f}%, en buyuk {max(fk):+.1f}%")

print("\n=== ayni tohumda (20261201) diger kosularla yan yana ===")
base, _, _ = sig(yol("base", "20261201"))
cols = [("taban", base),
        ("kisa8k_3e-5", sig(yol("kisa", "20261201"))[0]),
        ("donuk3600_3e-4", sig(yol("froz", "20261201"))[0]),
        ("kontrol3600", sig(yol("kontrol", "20261201"))[0]),
        ("atlamali37k", sig(yol("dog", "20261201"))[0])]
t4 = SEC / "eval_T2_task_4.json"
if t4.exists():
    cols.append(("gorev4_37k", sig(t4)[0]))
print(f"{'sigma':>6} " + " ".join(f"{n:>14}" for n, _ in cols))
for k in base:
    print(f"{k:>6} " + " ".join(f"{d[k]:14.4f}" for _, d in cols))
print(f"{'ort':>6} " + " ".join(f"{ort(d):14.4f}" for _, d in cols))
print(f"{'/taban':>6} " + " ".join(f"{100 * (ort(d) / ort(base) - 1):+13.1f}%" for _, d in cols))
