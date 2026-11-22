"""Secim farki tanisi, adim 2: A1-A4 analizleri (ONKAYIT.md). Yeni kural benimsenmez; kurallar onkayitta sabit.

Girdi: havuz.json.gz (havuz_rmsd.py), KITE2 poses_eval.jsonl (yalniz betimleyici karsilastirma). Basari: RMSD <= 2 A (PB'siz tani).
"""
import gzip
import json
import math
import statistics as st
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
OK = 2.0
BONF = 0.05 / 6
data = json.load(gzip.open(HERE / "havuz.json.gz", "rt", encoding="utf-8"))
ids = sorted(data)
N = len(ids)


def correct(p):
    return p["rmsd"] is not None and p["rmsd"] <= OK


def pick(case, rule):
    ps = case["poses"]
    key_tie = lambda p: p["pi"]  # esitlikte pool_index kucuk
    if rule == "R0":
        return max(ps, key=lambda p: (p["cnn"], -key_tie(p)))
    if rule in ("R1", "R2", "R3"):
        k = int(rule[1]) - 1
        return max(ps, key=lambda p: (p["m"][k], -key_tie(p)))
    if rule == "R4":
        return max(ps, key=lambda p: (min(p["m"]), -key_tie(p)))
    if rule in ("R5", "R6"):
        if not case["consistent_atoms"]:
            return pick(case, "R0")  # komsu sayisi yok: R0'a geri dus
        if rule == "R5":
            top = max(p["cnn"] for p in ps)
            band = [p for p in ps if p["cnn"] >= 0.9 * top]
            return max(band, key=lambda p: (p["nb"], p["cnn"], -key_tie(p)))
        return max(ps, key=lambda p: (p["nb"], p["cnn"], -key_tie(p)))
    raise KeyError(rule)


def mcnemar(a, b):
    w = sum(1 for x, y in zip(a, b) if (not x) and y)
    l = sum(1 for x, y in zip(a, b) if x and not y)
    n = w + l
    if n == 0:
        return w, l, 1.0
    k = min(w, l)
    return w, l, min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) * 0.5 ** n)


print(f"vaka {N}; toplam poz {sum(data[c]['n'] for c in ids)}; atom sirasi tutarsiz (yogunluk kurali R0'a duser) {sum(1 for c in ids if not data[c]['consistent_atoms'])}")
has_correct = {c: any(correct(p) for p in data[c]["poses"]) for c in ids}
r0 = {c: correct(pick(data[c], "R0")) for c in ids}
n_pool = sum(has_correct.values())
n_r0 = sum(r0.values())
lost = [c for c in ids if has_correct[c] and not r0[c]]
print(f"\n== A1 kayip anatomisi (R0 = uc CNN ortalamasi) ==")
print(f"havuzda <= 2 A poz {n_pool}/{N} ({100 * n_pool / N:.1f}%); R0 birinci poz <= 2 A {n_r0}/{N} ({100 * n_r0 / N:.1f}%); havuzda doguru poz yok {N - n_pool}; secim kaybi {len(lost)}")
bins = Counter()
ranks, gaps, ncorr, fcorr, eng_top, eng_best = [], [], [], [], Counter(), Counter()
for c in lost:
    ps = sorted(data[c]["poses"], key=lambda p: (-p["cnn"], p["pi"]))
    top = pick(data[c], "R0")
    r = top["rmsd"]
    bins["rmsd yok" if r is None else "2-3 A" if r < 3 else "3-5 A" if r < 5 else ">=5 A"] += 1
    best = next(i for i, p in enumerate(ps) if correct(p))
    ranks.append(best + 1)
    gaps.append(top["cnn"] - ps[best]["cnn"])
    nc = sum(1 for p in ps if correct(p))
    ncorr.append(nc)
    fcorr.append(nc / len(ps))
    eng_top[top["eng"]] += 1
    eng_best[ps[best]["eng"]] += 1
print("(a) secilen (yanlis) pozun RMSD'si:", dict(bins))
print(f"(b) en iyi dogru pozun CNN sirasi: ortanca {st.median(ranks)}, 1. ceyrek {sorted(ranks)[len(ranks) // 4]}, 3. ceyrek {sorted(ranks)[3 * len(ranks) // 4]}, "
      f"en buyuk {max(ranks)}; sira 2: {sum(1 for r in ranks if r == 2)}, 2-3: {sum(1 for r in ranks if r <= 3)}, 2-5: {sum(1 for r in ranks if r <= 5)}, 2-10: {sum(1 for r in ranks if r <= 10)}, >10: {sum(1 for r in ranks if r > 10)}")
print(f"    skor farki (birinci eksi en iyi dogru): ortanca {st.median(gaps):.3f}, ortalama {st.mean(gaps):.3f}, <0.05: {sum(1 for g in gaps if g < 0.05)}, <0.1: {sum(1 for g in gaps if g < 0.1)}, >0.3: {sum(1 for g in gaps if g > 0.3)}")
print(f"(c) havuzdaki dogru poz sayisi: ortanca {st.median(ncorr)}, en az {min(ncorr)}; dogru poz orani ortanca {st.median(fcorr):.3f}")
print("(d) motor: secilen yanlis poz", dict(eng_top), "| en iyi dogru poz", dict(eng_best))
all_eng = Counter(data[c]["poses"][0]["eng"] for c in ids)  # CNN siras 1 (R0) motoru
print("    tum vakalarda R0 birinci pozun motoru:", dict(Counter(pick(data[c], "R0")["eng"] for c in ids)))

print("\n== A2 CNN sirasina gore ilk k pozdan en az biri dogru (vaka) ==")
for k in (1, 2, 3, 5, 10):
    n = sum(1 for c in ids if any(correct(p) for p in sorted(data[c]["poses"], key=lambda p: (-p["cnn"], p["pi"]))[:k]))
    print(f"k={k:2d}: {n}/{N} ({100 * n / N:.1f}%)")

print(f"\n== A3 tek sinyal kurallari (RMSD <= 2 A, R0'a gore eslesik; Bonferroni esigi {BONF:.4f}) ==")
res = {}
for rule in ("R0", "R1", "R2", "R3", "R4", "R5", "R6"):
    s = {c: correct(pick(data[c], rule)) for c in ids}
    res[rule] = s
    if rule == "R0":
        print(f"{rule}: {sum(s.values())}/{N}")
        continue
    w, l, p = mcnemar([r0[c] for c in ids], [s[c] for c in ids])
    flag = "  <- on kayitli esigi saglar" if (w - l >= 6 and p < BONF) else ""
    print(f"{rule}: {sum(s.values())}/{N}, kazanilan {w}, kaybedilen {l}, net {w - l:+d}, p = {p:.4f}{flag}")
pool_only = sum(1 for c in ids if has_correct[c])
print(f"(her kuralin tavani = havuzda dogru poz olan vaka {pool_only}/{N})")
orc = {c: any(res[r][c] for r in res) for c in ids}
print(f"yedi kuraldan en az biri dogru secen vaka {sum(orc.values())}/{N} (kural kumesi kahini; kazanc degil)")

print("\n== A4 katmanlama: secim kaybi burulma sayisina gore (havuzda dogru poz olan vakalar) ==")
tors = sorted(data[c]["torsions"] for c in ids)
t1, t2 = tors[N // 3], tors[2 * N // 3]
print(f"burulma ucte birleri: <= {t1}, {t1 + 1}-{t2}, > {t2}")
for name, f in (("dusuk", lambda t: t <= t1), ("orta", lambda t: t1 < t <= t2), ("yuksek", lambda t: t > t2)):
    g = [c for c in ids if f(data[c]["torsions"])]
    gp = [c for c in g if has_correct[c]]
    gl = [c for c in gp if not r0[c]]
    print(f"{name:7s} vaka {len(g):3d}, havuzda dogru {len(gp):3d}, R0 dogru {sum(r0[c] for c in g):3d}, secim kaybi {len(gl):3d} (havuzda dogru olanlarin %{100 * len(gl) / max(1, len(gp)):.0f}'i)")
print("secim kaybi, R0 birinci pozun motoruna gore (havuzda dogru olan vakalar icinde):")
for e in sorted({pick(data[c], 'R0')['eng'] for c in ids}):
    g = [c for c in ids if has_correct[c] and pick(data[c], "R0")["eng"] == e]
    print(f"  {e:8s} birinci poz motoru: {len(g)} vaka, bunlarin {sum(1 for c in g if not r0[c])} tanesi yanlis ({100 * sum(1 for c in g if not r0[c]) / max(1, len(g)):.0f}%)")

print("\n== ek: KITE2 havuzunda seçim kaybi (ayni 213 vaka, RMSD <= 2 A, PB'siz) ==")
ev = {}
for line in (HERE.parent / "20261022T122838Z_pool_ceiling_kite2_v1/result/poses_eval.jsonl").read_text(encoding="utf-8").splitlines():
    if line.strip():
        d = json.loads(line)
        ev[(d["pdb_id"].lower(), d["seed"])] = d
for seed in (20261201, 20261202, 20261203):
    pool = top = 0
    for c in ids:
        d = ev.get((c, seed))
        if not d or d.get("status") != "ok":
            continue
        ps = [p for p in d["poses"] if "rmsd" in p]
        if any(p["rmsd"] <= OK for p in ps):
            pool += 1
        if ps and ps[0]["i"] == 0 and ps[0]["rmsd"] <= OK:
            top += 1
    print(f"tohum {seed}: KITE2 havuzunda dogru {pool}/{N}, KITE2 birinci poz dogru {top}/{N}, secim kaybi {pool - top}")

(HERE / "analiz.json").write_text(json.dumps({"n": N, "pool_correct": n_pool, "r0_correct": n_r0, "lost": lost,
                                              "rules": {r: sum(v.values()) for r, v in res.items()}}, indent=1), encoding="utf-8")
