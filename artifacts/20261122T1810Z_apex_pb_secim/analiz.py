"""PB'ye duyarli secim, adim 2: P0/P1/P2 kurallari ve onkayitli karar kurali (ONKAYIT.md).

Girdi: havuz.json.gz (CNN skorlari ve RMSD), pb10.json (ilk 10 pozun PB sonucu). Basari: RMSD <= 2 A ve PB gecerli.
Kural benimsenmez; cikti tani raporudur.
"""
import gzip
import json
import math
import statistics as st
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
OK = 2.0
ALPHA = 0.05 / 2  # iki kural (P1, P2)
NET = 6

data = json.load(gzip.open(HERE.parent / "20261122T1803Z_apex_secim_farki/havuz.json.gz", "rt", encoding="utf-8"))
pb10 = json.loads((HERE / "pb10.json").read_text(encoding="utf-8"))
ids = sorted(data)
N = len(ids)


def order(cid):
    return [p["i"] for p in sorted(data[cid]["poses"], key=lambda p: (-p["cnn"], p["pi"]))]


def rmsd(cid, i):
    return data[cid]["poses"][i]["rmsd"]


PB = {cid: {r["i"]: r["pb"] for r in rows} for cid, rows in pb10.items()}
BAD = {cid: {r["i"]: r["bad"] for r in rows} for cid, rows in pb10.items()}


def ok(cid, i):
    r = rmsd(cid, i)
    return bool(r is not None and r <= OK and PB[cid].get(i) is True)


def pick(cid, rule):
    o = order(cid)
    if rule == "P0":
        return o[0]
    w = o[:10] if rule == "P1" else o[:3]
    for i in w:
        if PB[cid].get(i) is True:
            return i
    return o[0]


def mcnemar(a, b):
    w = sum(1 for x, y in zip(a, b) if (not x) and y)
    l = sum(1 for x, y in zip(a, b) if x and not y)
    n = w + l
    if n == 0:
        return w, l, 1.0
    k = min(w, l)
    return w, l, min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) * 0.5 ** n)


print(f"vaka {N}; PB hesaplanan poz {sum(len(v) for v in PB.values())}; PB hatasi (None) {sum(1 for c in ids for v in PB[c].values() if v is None)}")
sel = {r: [pick(c, r) for c in ids] for r in ("P0", "P1", "P2")}
succ = {r: [ok(c, i) for c, i in zip(ids, sel[r])] for r in sel}
print(f"\n== basari (RMSD <= 2 A ve PB gecerli) ==")
print(f"P0 (birinci poz, mevcut): {sum(succ['P0'])}/{N} ({100 * sum(succ['P0']) / N:.1f}%)")
for r in ("P1", "P2"):
    w, l, p = mcnemar(succ["P0"], succ[r])
    flag = "  <- on kayitli esigi saglar" if (w - l >= NET and p < ALPHA) else ""
    print(f"{r}: {sum(succ[r])}/{N} ({100 * sum(succ[r]) / N:.1f}%), kazanilan {w}, kaybedilen {l}, net {w - l:+d}, p = {p:.4f}{flag}")
print(f"(onkayitli esik: net >= +{NET} ve p < {ALPHA})")

# betimleyiciler
first_valid = []
none_valid = []
for c in ids:
    o = order(c)[:10]
    v = next((k + 1 for k, i in enumerate(o) if PB[c].get(i) is True), None)
    if v is None:
        none_valid.append(c)
    else:
        first_valid.append(v)
print(f"\n== betimleyiciler ==")
print(f"ilk 10 pozda PB gecerli poz yok: {len(none_valid)} vaka")
print(f"ilk PB gecerli pozun sirasi: 1 -> {sum(1 for v in first_valid if v == 1)}, 2 -> {sum(1 for v in first_valid if v == 2)}, "
      f"3 -> {sum(1 for v in first_valid if v == 3)}, 4-10 -> {sum(1 for v in first_valid if v >= 4)}; ortanca {st.median(first_valid)}")
n_pbfail_top = sum(1 for c in ids if PB[c].get(order(c)[0]) is not True)
print(f"birinci poz PB gecersiz: {n_pbfail_top} vaka; bunlarin {sum(1 for c in ids if PB[c].get(order(c)[0]) is not True and rmsd(c, order(c)[0]) is not None and rmsd(c, order(c)[0]) <= OK)} tanesinde birinci poz <= 2 A idi")
for r in ("P1", "P2"):
    sw = [c for c, i in zip(ids, sel[r]) if i != order(c)[0]]
    gain = [c for c, a, b in zip(ids, succ["P0"], succ[r]) if (not a) and b]
    loss = [c for c, a, b in zip(ids, succ["P0"], succ[r]) if a and not b]
    print(f"{r}: birinci pozdan farkli secim {len(sw)} vaka; kazanilan {gain}; kaybedilen {loss}")
cnt = Counter()
for c in ids:
    for i, b in BAD[c].items():
        for x in b:
            cnt[x] += 1
print("\nPB dusme nedenleri (ilk 10 pozdaki butun basarisizliklar):", dict(cnt.most_common(8)))
top_bad = Counter()
for c in ids:
    i = order(c)[0]
    for x in BAD[c].get(i, []):
        top_bad[x] += 1
print("birinci pozun dusme nedenleri:", dict(top_bad.most_common(8)))

# RMSD'siz (yalniz PB) ve PB'siz (yalniz RMSD) ayrim
r_only = {r: sum(1 for c, i in zip(ids, sel[r]) if rmsd(c, i) is not None and rmsd(c, i) <= OK) for r in sel}
print(f"\nyalniz RMSD <= 2 A (PB'siz): P0 {r_only['P0']}, P1 {r_only['P1']}, P2 {r_only['P2']}")
(HERE / "analiz.json").write_text(json.dumps({"n": N, "success": {r: sum(v) for r, v in succ.items()},
                                              "rmsd_only": r_only, "no_valid_in_top10": none_valid}, indent=1), encoding="utf-8")
