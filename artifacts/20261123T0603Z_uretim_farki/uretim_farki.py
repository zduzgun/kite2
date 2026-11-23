"""Uretim farki tanisi: G1-G5 (ONKAYIT.md). Yeni docking yok; kayitli sonuclar okunur. Betimleyici.

  uretim_farki.py
"""
import glob
import gzip
import json
import math
import os
import statistics as st
from collections import Counter
from pathlib import Path

import numpy as np
from rdkit import Chem, RDLogger

RDLogger.DisableLog("rdApp.*")
HERE = Path(__file__).resolve().parent
ART = HERE.parent
KITE2 = ART.parent
ROOT = KITE2.parent
SEEDS = (20261201, 20261202, 20261203)
OK = 2.0

# ---- veri
ev = {}
for line in (ART / "20261022T122838Z_pool_ceiling_kite2_v1/result/poses_eval.jsonl").read_text(encoding="utf-8").splitlines():
    if line.strip():
        d = json.loads(line)
        ev[(d["pdb_id"], d["seed"])] = d
diag = {}
for line in (ART / "20261022T065252Z_dev_gate_kite2_v1/diag_s20261201/diag_rows.jsonl").read_text(encoding="utf-8").splitlines():
    if line.strip():
        d = json.loads(line)
        diag[d["pdb_id"]] = d
strata = {}
for line in (ART / "20261022T065252Z_dev_gate_kite2_v1/report_s20261201/rows_kite2_v1.tsv").read_text(encoding="utf-8").splitlines()[1:]:
    c = line.split("\t")
    strata[c[0]] = c[1]
havuz = json.load(gzip.open(ART / "20261122T1803Z_apex_secim_farki/havuz.json.gz", "rt", encoding="utf-8"))
panel = {r["id"]: r for r in json.loads((ROOT / "KITE3_PRODUCT/deliveries/fbench-full-combos-20261121/panel.json").read_text(encoding="utf-8"))}
ids = sorted(i.upper() for i in havuz)  # 213 ortak vaka (KITE2 buyuk harf)
N = len(ids)


def hits(cid, seed):
    d = ev.get((cid, seed))
    if not d or d.get("status") != "ok":
        return [], 0
    ps = [p for p in d["poses"] if "rmsd" in p]
    return [p["rmsd"] for p in ps], len(d["poses"])


def pct(a, b):
    return f"{a}/{b} ({100 * a / b:.1f}%)"


print(f"vaka {N}")
# ---------------- G1
print("\n== G1 kapsam egrisi (<= 2 A poz iceren vaka) ==")
print("(a) ham Boltz ornekleri, tohum 1: rastgele k ornek icin beklenen kapsam")
raw = {}
for cid in ids:
    d = diag.get(cid)
    s = [x["rmsd_A"] for x in d["samples"]] if d and d.get("samples") else []
    raw[cid] = s
curve = []
for k in range(1, 11):
    tot = 0.0
    for cid in ids:
        s = raw[cid]
        n = len(s)
        h = sum(1 for x in s if x <= OK)
        kk = min(k, n)
        if n == 0 or h == 0:
            continue
        tot += 1.0 - math.comb(n - h, kk) / math.comb(n, kk)
    curve.append(tot / N)
print("   k=1..10: " + " ".join(f"{100 * c:.1f}%" for c in curve))
raw_cov = sum(1 for cid in ids if any(x <= OK for x in raw[cid]))
print(f"   10 ornegin hepsi (gozlenen): {pct(raw_cov, N)}")
per_seed = {s: {cid: any(r <= OK for r in hits(cid, s)[0]) for cid in ids} for s in SEEDS}
print("(b) cilali havuz (ornek basina en iyi ChemPLP adayi):")
for s in SEEDS:
    print(f"   tohum {s} (10 poz): {pct(sum(per_seed[s].values()), N)}")
pairs = [(0, 1), (0, 2), (1, 2)]
pc = [sum(1 for cid in ids if per_seed[SEEDS[a]][cid] or per_seed[SEEDS[b]][cid]) for a, b in pairs]
print(f"   iki tohum birlesimi (20 poz): {', '.join(pct(x, N) for x in pc)}; ortalama {100 * sum(pc) / len(pc) / N:.1f}%")
all3 = {cid: any(per_seed[s][cid] for s in SEEDS) for cid in ids}
print(f"   uc tohum birlesimi (30 poz): {pct(sum(all3.values()), N)}")
single = sum(sum(v.values()) for v in per_seed.values()) / 3
gain = 100 * (sum(all3.values()) - single) / N
print(f"   30 poz eksi 10 poz (tek tohum ortalamasi {single:.1f}): {gain:+.1f} puan; ONKAYITLI KURAL (>= 5 puan = 'daha cok ornek yardimci'): {'saglandi' if gain >= 5 else 'saglanmadi: ornek sayisi artirmak sinirli'}")

# ---------------- G2
print("\n== G2 kalici basarisizlik ==")
pf = [cid for cid in ids if not all3[cid]]
best = {}
for cid in ids:
    b = [r for s in SEEDS for r in hits(cid, s)[0]]
    best[cid] = min(b) if b else None
bins = Counter()
for cid in pf:
    b = best[cid]
    bins["poz yok" if b is None else "2-3 A" if b < 3 else "3-5 A" if b < 5 else ">=5 A"] += 1
print(f"30 pozdan hicbiri <= 2 A olmayan vaka: {pct(len(pf), N)}; en iyi RMSD: {dict(bins)}")
mism_a = [cid for cid in ids if any(x <= OK for x in raw[cid]) and not per_seed[SEEDS[0]][cid]]
mism_b = [cid for cid in ids if (not any(x <= OK for x in raw[cid])) and per_seed[SEEDS[0]][cid]]
print(f"tohum 1: ham ornekte <= 2 A var ama cilali havuzda yok: {len(mism_a)} {mism_a}; cilali havuzda var ama hamda yok: {len(mism_b)} {mism_b}")

# ---------------- G3
print("\n== G3 kalici basarisizliklarin ozellikleri ==")


def nheavy(cid):
    m = Chem.SDMolSupplier(str(KITE2 / f"data/bench_f/inputs/{cid}/kristal_ligand.sdf"), removeHs=True)[0]
    return m.GetNumHeavyAtoms() if m else None


apex_cov = {cid: any(p["rmsd"] is not None and p["rmsd"] <= OK for p in havuz[cid.lower()]["poses"]) for cid in ids}
rest = [c for c in ids if all3[c]]
for name, g in (("kalici basarisiz", pf), ("diger", rest)):
    nh = [nheavy(c) for c in g]
    tors = [panel[c.lower()]["torsions"] for c in g]
    sc = Counter(strata.get(c, "?") for c in g)
    print(f"{name:17s} n={len(g):3d} katman {dict(sc)}; agir atom ortanca {st.median(nh)} (ceyrekler {sorted(nh)[len(nh) // 4]}-{sorted(nh)[3 * len(nh) // 4]}); burulma ortanca {st.median(tors)} ({sorted(tors)[len(tors) // 4]}-{sorted(tors)[3 * len(tors) // 4]}); Apex havuzunda <= 2 A: {sum(apex_cov[c] for c in g)}/{len(g)}")
for k in ("similar", "known_target_new_ligand", "new_target"):
    tot = [c for c in ids if strata.get(c) == k]
    f = [c for c in tot if not all3[c]]
    print(f"   katman {k:25s}: {len(tot)} vaka, kalici basarisiz {len(f)} ({100 * len(f) / max(1, len(tot)):.0f}%)")

# ---------------- G4
print("\n== G4 ornek cesitliligi (10 cilali pozun 2 A'da acgozlu kumelenmesi) ==")


def clusters(cid, seed):
    g = glob.glob(os.path.expanduser(f"~/kite2_wsl/work/*kite2_v1_s{seed}_run/{cid}_{seed}/poses.sdf"))
    if not g:
        return None
    mols = [m for m in Chem.SDMolSupplier(g[0], removeHs=True) if m is not None]
    if len(mols) < 2:
        return len(mols)
    z = [a.GetAtomicNum() for a in mols[0].GetAtoms()]
    X = [m.GetConformer().GetPositions() for m in mols if [a.GetAtomicNum() for a in m.GetAtoms()] == z]
    if len(X) < 2:
        return len(X)
    X = np.stack(X)
    n = len(X)
    rm = np.sqrt(((X[:, None] - X[None, :]) ** 2).sum(-1).mean(-1))
    unassigned = list(range(n))
    k = 0
    while unassigned:
        c = unassigned[0]
        unassigned = [i for i in unassigned if rm[c, i] > OK]
        k += 1
    return k


cl = {}
for cid in ids:
    for s in SEEDS:
        c = clusters(cid, s)
        if c is not None:
            cl[(cid, s)] = c
vals = list(cl.values())
q = sorted(vals)
print(f"vaka x tohum {len(vals)}: kume sayisi ortanca {st.median(vals)}, ceyrekler {q[len(q) // 4]}-{q[3 * len(q) // 4]}, en az {min(vals)}, en cok {max(vals)}; dagilim {dict(sorted(Counter(vals).items()))}")
for lo, hi in ((1, 2), (3, 4), (5, 6), (7, 10)):
    g = [(c, s) for (c, s), v in cl.items() if lo <= v <= hi]
    print(f"   kume {lo}-{hi}: {len(g)} gozlem, tohum icinde <= 2 A poz olan {sum(1 for (c, s) in g if per_seed[s][c])} ({100 * sum(1 for (c, s) in g if per_seed[s][c]) / max(1, len(g)):.0f}%)")
pfc = [cl[(c, s)] for c in pf for s in SEEDS if (c, s) in cl]
print(f"kalici basarisiz vakalarda kume sayisi ortanca {st.median(pfc) if pfc else '-'}; <= 3 kume: {sum(1 for v in pfc if v <= 3)}/{len(pfc)} ({100 * sum(1 for v in pfc if v <= 3) / max(1, len(pfc)):.0f}%)")
div = st.median(vals) < 4 or (len(pfc) and sum(1 for v in pfc if v <= 3) / len(pfc) >= 0.5)
print(f"ONKAYITLI KURAL ('cesitlilik sorunu': ortanca kume < 4 ya da basarisizlarin >= %50'si <= 3 kume): {'saglandi' if div else 'saglanmadi'}")
rate = []
for cid in ids:
    for s in SEEDS:
        r, n = hits(cid, s)
        if n and any(x <= OK for x in r):
            rate.append(sum(1 for x in r if x <= OK) / n)
print(f"tohum icinde en az bir isabet olan {len(rate)} gozlemde poz basina dogru orani: ortanca {st.median(rate):.2f}, ceyrekler {sorted(rate)[len(rate) // 4]:.2f}-{sorted(rate)[3 * len(rate) // 4]:.2f}; tek isabetli (<= 0.1): {sum(1 for x in rate if x <= 0.1)}")

# ---------------- G5
print("\n== G5 Apex ve KITE2 (uc tohum) ikisinin de kapsamadigi vakalar ==")
both = [c for c in ids if not apex_cov[c] and not all3[c]]
print(f"Apex havuzunda <= 2 A yok: {N - sum(apex_cov.values())}; KITE2 uc tohumda yok: {len(pf)}; ikisinde de yok: {len(both)} {both}")
only_k2 = [c for c in ids if not apex_cov[c] and all3[c]]
only_apex = [c for c in ids if apex_cov[c] and not all3[c]]
print(f"yalniz KITE2 kapsiyor: {len(only_k2)}; yalniz Apex kapsiyor: {len(only_apex)}; birlesik kapsam {N - len(both)}/{N}")
for c in both:
    print(f"   {c}: katman {strata.get(c)}, agir atom {nheavy(c)}, burulma {panel[c.lower()]['torsions']}, KITE2 en iyi RMSD {best[c]}, Apex en iyi {min(p['rmsd'] for p in havuz[c.lower()]['poses'] if p['rmsd'] is not None):.2f}")
