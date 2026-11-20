"""Donuk koşunun (T2, lr 3e-4, 3.600 adım, --freeze-massive) doğrulama bölmesi ölçümünü tabanla ve eski koşularla karşılaştırır.

Girdi: ft_eval çıktıları (JSON). Hepsi aynı 530 doğrulama kompleksi, sigma 0,5/2/8/32, n_noise 4.
Kullanım: python froz_karsilastir.py FROZ_DIR   (FROZ_DIR: eval_T2_task_froz*.json dosyalarının klasörü)
"""
import json
import sys
from pathlib import Path

KOK = Path("D:/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2/artifacts")
SEC = KOK / "20261117T000500Z_plan5_select/eval"
DOG = KOK / "20261120T0800Z_plan5_dogrulama_olcum"
GUR = DOG / "gurultu"
SEEDS = ("20261201", "20261202", "20261203")


def oku(p):
    s = Path(p).read_text(encoding="utf-8")
    return json.loads(s[s.index("{"):])


def sig(p):
    d = oku(p)
    (_, res), = list(d["results"].items())[:1]
    return {k: v["ratio"] for k, v in res["by_sigma"].items()}, d["n"], res.get("skipped", d.get("skipped"))


def yol(ad, seed):
    s = "" if seed == "20261201" else f"_s{seed}"
    if ad == "base":
        return (SEC / "eval_T2_base.json") if seed == "20261201" else GUR / f"eval_T2_base{s}.json"
    if ad == "dog":
        return (DOG / "eval_T2_dogrulama.json") if seed == "20261201" else GUR / f"eval_T2_task_dog{s}.json"
    raise KeyError(ad)


def ort(d):
    return sum(d.values()) / len(d)


froz_dir = Path(sys.argv[1])
satir = {}
for seed in SEEDS:
    s = "" if seed == "20261201" else f"_s{seed}"
    base, n_b, _ = sig(yol("base", seed))
    froz, n_f, atl = sig(froz_dir / f"eval_T2_task_froz{s}.json")
    print(f"=== tohum {seed}: n taban {n_b}, donuk {n_f}, atlanan {atl}")
    print(f"{'sigma':>6} {'taban':>8} {'donuk':>8} {'fark':>8}")
    for k in base:
        print(f"{k:>6} {base[k]:8.4f} {froz[k]:8.4f} {100 * (froz[k] / base[k] - 1):+7.1f}%")
    a, c = ort(base), ort(froz)
    print(f"{'ort':>6} {a:8.4f} {c:8.4f} {100 * (c / a - 1):+7.1f}%")
    satir[seed] = (a, c, 100 * (c / a - 1), {k: 100 * (froz[k] / base[k] - 1) for k in base})
print()
print("ozet (donuk / taban, ortalama oran):", {s: f"{v[2]:+.2f}%" for s, v in satir.items()})
print("her tohumda tum sigmalar tabandan iyi mi:",
      {s: all(x < 0 for x in v[3].values()) for s, v in satir.items()})

print("\n=== ayni tohumda (20261201) eski kosularla yan yana ===")
base, _, _ = sig(yol("base", "20261201"))
cols = [("taban", base),
        ("donuk3600", sig(froz_dir / "eval_T2_task_froz.json")[0]),
        ("atlamali37k", sig(yol("dog", "20261201"))[0]),
        ("gorev4", sig(SEC / "eval_T2_task_4.json")[0]),
        ("gorev5", sig(SEC / "eval_T2_task_5.json")[0]),
        ("gorev6", sig(SEC / "eval_T2_task_6.json")[0]),
        ("gorev7", sig(SEC / "eval_T2_task_7.json")[0])]
print(f"{'sigma':>6} " + " ".join(f"{n:>12}" for n, _ in cols))
for k in base:
    print(f"{k:>6} " + " ".join(f"{d[k]:12.4f}" for _, d in cols))
print(f"{'ort':>6} " + " ".join(f"{ort(d):12.4f}" for _, d in cols))
print(f"{'/taban':>6} " + " ".join(f"{100 * (ort(d) / ort(base) - 1):+11.1f}%" for _, d in cols))
