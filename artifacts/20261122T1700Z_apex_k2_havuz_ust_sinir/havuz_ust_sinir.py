"""KITE2 pozlarini Apex havuzuna eklemenin UST SINIRI (yeni docking yok, yalniz kayitli sonuclar okunur).

Girdiler (salt okunur):
  * Apex (kite3 + qvina2 + gnina + kite_ga) F_Bench kayitlari: KITE3_PRODUCT/deliveries/fbench-full-combos-20261121/per-case.csv
    (id, havuz = havuzdaki en iyi poz RMSD'si, top = birinci poz RMSD'si, pb = birinci pozun PoseBusters sonucu).
  * KITE2 `kite2_v1` dev kapisi (228 vaka, 3 tohum) poz basina RMSD ve PB: artifacts/20261022T122838Z_pool_ceiling_kite2_v1/result/poses_eval.jsonl
    (i = 0 KITE2'nin sectigi birinci poz).
Olculer: yalniz kayitli sayilar; skor ya da secici yok. Bu yuzden sonuc bir UST SINIRDIR: "havuza KITE2 pozlari girerse en cok kac vaka
kurtulabilir", gercek kazanc secicinin o pozu secmesine baglidir. Basari: RMSD <= 2 A (simetri duzeltmeli, iki taraf kendi degerlendiricisiyle)
ve birinci poz icin PoseBusters gecerli.
"""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent  # KITE_project
APEX_CSV = ROOT / "KITE3_PRODUCT/deliveries/fbench-full-combos-20261121/per-case.csv"
K2_EVAL = HERE.parent / "20261022T122838Z_pool_ceiling_kite2_v1/result/poses_eval.jsonl"
COMBO = "kite3+qvina2+gnina+kite_ga"
SEEDS = (20261201, 20261202, 20261203)
OK = 2.0

apex = {}
for r in csv.DictReader(open(APEX_CSV, encoding="utf-8")):
    if r["combo"] != COMBO:
        continue
    apex[r["id"].upper()] = dict(pool=float(r["pool"]), top=float(r["top"]), pb=(r["pb"] == "True"), init300=(r["initial300"] == "True"))

k2 = {}  # (id, seed) -> dict
for line in open(K2_EVAL, encoding="utf-8"):
    if not line.strip():
        continue
    d = json.loads(line)
    k2[(d["pdb_id"].upper(), d["seed"])] = d

ids = sorted({i for i, _ in k2})
common = [i for i in ids if i in apex]
print(f"KITE2 dev vaka {len(ids)}, Apex F_Bench kaydi {len(apex)}, ortak {len(common)}; Apex'te olmayan KITE2 dev vakasi {len(ids) - len(common)}")
print(f"Apex birimi: {COMBO}. Ortak vakalarda 'ilk 300' (Apex mod secimine katilan) sayisi: {sum(apex[i]['init300'] for i in common)}")


def k2_stats(i, seed):
    d = k2.get((i, seed))
    if not d or d["status"] != "ok" or not d["poses"]:
        return dict(has=False, pool2=False, pool2pb=False, top1=False)
    ps = d["poses"]
    top = next((p for p in ps if p["i"] == 0), ps[0])
    return dict(has=True,
                pool2=any(p["rmsd"] <= OK for p in ps),
                pool2pb=any(p["rmsd"] <= OK and p["pb"] for p in ps),
                top1=(top["rmsd"] <= OK and top["pb"]))


def pct(n, d):
    return f"{n}/{d} ({100 * n / d:.1f}%)"


N = len(common)
a_pool = [apex[i]["pool"] <= OK for i in common]
a_top = [apex[i]["top"] <= OK and apex[i]["pb"] for i in common]
print(f"\n== Apex (ortak {N} vaka) ==")
print("havuzda <= 2 A poz:", pct(sum(a_pool), N))
print("birinci poz (<= 2 A ve PB):", pct(sum(a_top), N))
print("birinci poz yanlis ama havuzda dogru poz var (secim kaybi):", sum(1 for p, t in zip(a_pool, a_top) if p and not t))
print("havuzda hic dogru poz yok:", sum(1 for p in a_pool if not p))

print("\n== KITE2 + Apex, tohum basina (ortak vakalar) ==")
hdr = ("tohum", "K2 poz var", "K2 havuz<=2", "K2 top1", "birlesik havuz", "kurtarilan", "K2'den kazanilabilir top1", "iki top1'in birlesimi")
print(" | ".join(hdr))
res_all = []
for seed in SEEDS:
    ks = [k2_stats(i, seed) for i in common]
    has = sum(s["has"] for s in ks)
    kp = [s["pool2"] for s in ks]
    kt = [s["top1"] for s in ks]
    union_pool = [a or k for a, k in zip(a_pool, kp)]
    rescued = [i for i, a, k in zip(common, a_pool, kp) if (not a) and k]
    two_top = [a or k for a, k in zip(a_top, kt)]
    gain_two = sum(1 for a, k in zip(a_top, kt) if (not a) and k)
    print(f"{seed} | {pct(has, N)} | {pct(sum(kp), N)} | {pct(sum(kt), N)} | {pct(sum(union_pool), N)} | +{len(rescued)} vaka | "
          f"+{gain_two} vaka | {pct(sum(two_top), N)}")
    res_all.append((seed, rescued, gain_two, sum(two_top), sum(union_pool)))

print("\n== kurtarilan vakalar (Apex havuzunda dogru poz yok, KITE2 havuzunda var) ==")
for seed, rescued, _, _, _ in res_all:
    print(seed, len(rescued), " ".join(rescued))
cons = set.intersection(*[set(r[1]) for r in res_all]) if res_all else set()
anyr = set.union(*[set(r[1]) for r in res_all]) if res_all else set()
print(f"her uc tohumda kurtarilan: {len(cons)} ({' '.join(sorted(cons))}); en az bir tohumda: {len(anyr)}")

print("\n== kahin-secici ust siniri (secici yok sayilir) ==")
base = sum(a_top)
for seed, rescued, gain_two, two_top, union_pool in res_all:
    print(f"tohum {seed}: Apex birinci poz {base}/{N} -> en fazla {two_top}/{N} (iki birinci pozdan dogruyu secen kahin; +{gain_two}); "
          f"havuz kapsami {sum(a_pool)}/{N} -> {union_pool}/{N} (+{len(rescued)})")
print("\nUyari: bu sayilar ust sinirdir. Apex'in kendi sirasi, Eq. 3 ya da bir ChemPLP/CNN secici KITE2 pozunu birinci secmezse kazanc olusmaz.")
print("Iki ayri degerlendirici (KITE3 grafik RMSD, KITE2 mapped_rmsd) kullanildi; sinira yakin vakalarda <= 2 A karari farkli cikabilir.")
