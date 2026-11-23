"""G6 (ON KAYITTA YOK, sonuc gorulduktan sonra eklendi, betimleyici): uc tohumun cilali pozlarini tek havuzda ChemPLP ile secmek.

Soru: kapsam %64 -> %75 (10 -> 30 poz) birinci poz basarisini artiriyor mu? Basari: <= 2 A ve PB. Yeni docking yok.
Secici: havuzdaki en dusuk ChemPLP (KITE2'nin kendi seciciyle ayni olcut). Taban: tohumun kendi birinci pozu (i = 0, cakisma gidericili).
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ART = HERE.parent
SEEDS = (20261201, 20261202, 20261203)
OK = 2.0
ev = {}
for line in (ART / "20261022T122838Z_pool_ceiling_kite2_v1/result/poses_eval.jsonl").read_text(encoding="utf-8").splitlines():
    if line.strip():
        d = json.loads(line)
        ev[(d["pdb_id"], d["seed"])] = d
ids = sorted({k[0] for k in ev})
import gzip
havuz = json.load(gzip.open(ART / "20261122T1803Z_apex_secim_farki/havuz.json.gz", "rt", encoding="utf-8"))
ids = [i for i in ids if i.lower() in havuz]  # ayni 213 vaka
N = len(ids)


def poses(cid, seed):
    d = ev.get((cid, seed))
    if not d or d.get("status") != "ok":
        return []
    return [p for p in d["poses"] if "rmsd" in p and p.get("chemplp") is not None]


def ok(p):
    return bool(p is not None and p["rmsd"] <= OK and p["pb"])


def mcnemar(a, b):
    w = sum(1 for x, y in zip(a, b) if (not x) and y)
    l = sum(1 for x, y in zip(a, b) if x and not y)
    n = w + l
    if n == 0:
        return w, l, 1.0
    k = min(w, l)
    return w, l, min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) * 0.5 ** n)


def own_top1(cid, seed):
    d = ev.get((cid, seed))
    if not d or d.get("status") != "ok":
        return False
    ps = d["poses"]
    return bool(ps and "rmsd" in ps[0] and ps[0]["i"] == 0 and ok(ps[0]))


def pooled(cid, seeds):
    allp = [p for s in seeds for p in poses(cid, s)]
    return min(allp, key=lambda p: p["chemplp"]) if allp else None


print(f"vaka {N}")
for s in SEEDS:
    print(f"tohum {s}: kendi birinci poz {sum(own_top1(c, s) for c in ids)}/{N}")
base = [own_top1(c, SEEDS[0]) for c in ids]
print("\n== havuz buyutunce ChemPLP ile secim (<= 2 A ve PB) ==")
pairs = [(0, 1), (0, 2), (1, 2)]
for name, sets in (("20 poz (iki tohum, uc cift)", [[SEEDS[a], SEEDS[b]] for a, b in pairs]), ("30 poz (uc tohum)", [list(SEEDS)])):
    for ss in sets:
        succ = [ok(pooled(c, ss)) for c in ids]
        # taban: ilk tohumun kendi birinci pozu
        w, l, p = mcnemar(base, succ)
        print(f"{name} {ss[0] % 100}+{[x % 100 for x in ss[1:]]}: {sum(succ)}/{N} ({100 * sum(succ) / N:.1f}%), tohum 1 kendi birinci pozuna gore kazanilan {w}, kaybedilen {l}, net {w - l:+d}, p = {p:.3f}")
cov = {c: any(p["rmsd"] <= OK for s in SEEDS for p in poses(c, s)) for c in ids}
sel_fail = [c for c in ids if cov[c] and not ok(pooled(c, SEEDS))]
print(f"\n30 pozda <= 2 A poz olan vaka {sum(cov.values())}/{N}; ChemPLP birinci poz basarisiz (secim kaybi): {len(sel_fail)} vaka")
print(f"tek tohumda ortalama secim kaybi: {sum(1 for s in SEEDS for c in ids if any(p['rmsd'] <= OK for p in poses(c, s)) and not own_top1(c, s)) / 3:.1f} vaka")
