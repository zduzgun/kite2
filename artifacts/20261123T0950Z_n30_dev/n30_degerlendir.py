"""n=30 sinamasi degerlendirmesi (ONKAYIT.md; sonuca bakilmadan once yazildi ve itildi). eval_venv, GPU yok.

Birincil kural (ONKAYIT): net fark >= +6 vaka VE kesin iki yonlu McNemar p < 0,05 => "kanit var";
net >= +6 ama p >= 0,05 => "isaret var, kanit yok"; net < +6 => "etki yok". Payda 228 (cokenler, girdisiz vakalar basarisiz).
Ikincil (betimleyici): bootstrap GA, katman, kapsam ve secim kaybi, n etkisi egrisi (rastgele alt kume), sure ve G-HIZ, yuk, hatalar.

  n30_degerlendir.py --a ROWS_A.tsv --b ROWS_B.tsv --p0 ROWS_P0.tsv --b-run RUN_DIR_B --b-poses POSES_EVAL_B.jsonl [--out FILE]
Girdi tsv: tools/pilot_report.py cikti satirlari (basari_2A, pb_gecerli, rmsd_A, wall_s, durum, katman).
"""
import argparse
import json
import math
import statistics as st
from collections import Counter
from pathlib import Path

import numpy as np

N_EXPECT = 228
BOOT_SEED = 20261123
BOOT_N = 10000
DRAWS = 200


def load_rows(path):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    head = lines[0].split("\t")
    rows = {}
    for l in lines[1:]:
        c = l.split("\t")
        if len(c) == len(head):
            d = dict(zip(head, c))
            rows[d["pdb_id"]] = d
    return rows


def succ(r):
    return bool(r) and r.get("basari_2A", "").strip() == "1" and r.get("pb_gecerli", "").strip() == "1"


def mcnemar(a, b):
    w = sum(1 for x, y in zip(a, b) if (not x) and y)  # B kazanilan
    l = sum(1 for x, y in zip(a, b) if x and not y)  # B kaybedilen
    n = w + l
    if n == 0:
        return w, l, 1.0
    k = min(w, l)
    return w, l, min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) * 0.5 ** n)


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", required=True)
    ap.add_argument("--b", required=True)
    ap.add_argument("--p0", default=None)
    ap.add_argument("--b-run", required=True)
    ap.add_argument("--b-poses", required=True)
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    A, B = load_rows(a.a), load_rows(a.b)
    ids = sorted(A)
    N = len(ids)
    res = {"n": N}
    print(f"vaka {N} (beklenen {N_EXPECT}); B satirlari {len(B)}")
    sa = [succ(A.get(i)) for i in ids]
    sb = [succ(B.get(i)) for i in ids]
    ka, kb = sum(sa), sum(sb)
    print(f"A (kite2_v1 n=10, kayitli) {ka}/{N}; B (n=30) {kb}/{N}" + ("" if ka == 111 else "  UYARI: A beklenen 111 degil"))
    w, l, p = mcnemar(sa, sb)
    net = kb - ka
    cls = "kanit var" if (net >= 6 and p < 0.05) else ("isaret var, kanit yok" if net >= 6 else "etki yok")
    print(f"\n== BIRINCIL ==\nB kazanilan {w}, B kaybedilen {l}, net {net:+d}, McNemar p = {p:.4f}\nSINIF (onkayitli kural): {cls}")
    res["primary"] = {"A": ka, "B": kb, "win": w, "lose": l, "net": net, "p": p, "class": cls}

    rng = np.random.default_rng(BOOT_SEED)
    va, vb = np.array(sa, float), np.array(sb, float)
    idx = rng.integers(0, N, size=(BOOT_N, N))
    d = (vb[idx].mean(1) - va[idx].mean(1)) * 100
    lo, hi = np.percentile(d, [2.5, 97.5])
    print(f"eslesik bootstrap GA (n={BOOT_N}, tohum {BOOT_SEED}): fark {100 * (vb.mean() - va.mean()):+.2f} puan, %95 [{lo:+.2f}, {hi:+.2f}]")
    res["bootstrap_ci_points"] = [float(lo), float(hi)]

    print("\n== katman ==")
    for k in ("similar", "known_target_new_ligand", "new_target"):
        g = [i for i in ids if A[i].get("katman") == k]
        ga, gb = sum(succ(A[i]) for i in g), sum(succ(B.get(i)) for i in g)
        gw, gl, gp = mcnemar([succ(A[i]) for i in g], [succ(B.get(i)) for i in g])
        print(f"{k:25s} n={len(g):3d}  A {ga:3d}  B {gb:3d}  kazanilan {gw} kaybedilen {gl}  p = {gp:.3f}")

    # ---- P0 tutarlilik
    if a.p0:
        P0 = load_rows(a.p0)
        same = 0
        diffs = []
        for i in P0:
            ra, rp = A.get(i), P0[i]
            da, dp = num(ra.get("rmsd_A")) if ra else None, num(rp.get("rmsd_A"))
            same_succ = succ(ra) == succ(rp)
            close = (da is None and dp is None) or (da is not None and dp is not None and abs(da - dp) <= 0.01)
            same += bool(same_succ and close)
            if not (same_succ and close):
                diffs.append((i, da, dp))
        print(f"\n== P0 tutarlilik (n={len(P0)}) ==\naynı başarı ve ilk poz RMSD farki <= 0,01 A olan vaka: {same}/{len(P0)}; kural: >= 19/20 tutarli, degilse kontrol kolu")
        print("tutarsiz vakalar (id, A rmsd, P0 rmsd):", diffs)
        res["p0"] = {"same": same, "n": len(P0), "consistent": same >= 19, "diffs": diffs}

    # ---- sure, yuk, hatalar
    rows_jsonl = [json.loads(x) for x in (Path(a.b_run) / "rows.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    stat = Counter(r["status"] for r in rows_jsonl)
    bad = sum(v for k, v in stat.items() if k not in ("ok", "E_INPUT_MISSING"))
    print(f"\n== sure ve hata ==\nB durum sayilari {dict(stat)}; cokan/zaman asimi/OOM benzeri: {bad}" + ("  -> OLCUM KUSURLU (>5)" if bad > 5 else ""))

    def timed(R):
        return [num(R[i].get("wall_s")) for i in R if R[i].get("durum") != "E_INPUT_MISSING" and num(R[i].get("wall_s")) is not None]

    tb, ta = timed(B), timed(A)
    q = lambda v: (st.median(v), sorted(v)[len(v) // 4], sorted(v)[3 * len(v) // 4])
    mb, mA = q(tb), q(ta)
    print(f"B ortanca uctan uca sure {mb[0]:.1f} s (ceyrekler {mb[1]:.1f}-{mb[2]:.1f}, n={len(tb)}); A tohum 1 ortanca {mA[0]:.1f} s ({mA[1]:.1f}-{mA[2]:.1f}, n={len(ta)}); A uc tohum kapi ortancasi 26,523 s")
    ll = json.loads((Path(a.b_run) / "load_log.json").read_text(encoding="utf-8")) if (Path(a.b_run) / "load_log.json").is_file() else []
    l1 = [float(x["load"][0]) for x in ll if x.get("load")]

    def dirty_sample(x):
        # kirli ornek: en yuksek CPU'lu surec 'python' degilse ve >= %25 ise, ya da ondan sonra gelen herhangi bir surec >= %25 ise
        ent = []
        for t in x.get("top", []):
            p = t.split(None, 1)
            if len(p) == 2:
                ent.append((float(p[0]), p[1]))
        if not ent:
            return False
        if ent[0][1] != "python" and ent[0][0] >= 25.0:
            return True
        return any(v >= 25.0 for v, _ in ent[1:])

    dirty = (sum(1 for x in ll if dirty_sample(x)) / len(ll)) if ll else None
    print(f"yuk gunlugu: {len(l1)} ornek, 1 dk yuk ortanca {st.median(l1) if l1 else '-'}, en yuksek {max(l1) if l1 else '-'} (kendi isi yuku yukseltir); baska surec bulasma orani (kirli ornek) {dirty}")
    clean = dirty is not None and dirty <= 0.05
    ghiz = mb[0] < 30.0
    print(f"G-HIZ (ortanca < 30 s): {'saglandi' if ghiz else 'saglanmadi'}; sure olcumu {'gecerli' if clean else 'KIRLI (baska surec bulasma orani > %5 ya da gunluk yok), G-HIZ kararinda kullanilmaz'}")
    res["time"] = {"B_median": mb[0], "A_seed1_median": mA[0], "ghiz": ghiz, "clean": clean, "dirty_fraction": dirty, "bad_tasks": bad}
    stages = {}
    for r in rows_jsonl:
        for k, v in (r.get("timings_s") or {}).items():
            if isinstance(v, (int, float)):
                stages.setdefault(k, []).append(v)
    print("asama ortancalari (s):", {k: round(st.median(v), 2) for k, v in stages.items()})

    # ---- kapsam, secim kaybi, n etkisi
    ev = {}
    for x in Path(a.b_poses).read_text(encoding="utf-8").splitlines():
        if x.strip():
            d = json.loads(x)
            ev[d["pdb_id"]] = d

    def ok(p):
        return "rmsd" in p and p["rmsd"] <= 2.0 and p["pb"]

    cov = cov2 = selloss = 0
    sizes = []
    pools = {}
    for i in ids:
        ps = [p for p in ev.get(i, {}).get("poses", []) if "rmsd" in p]
        sizes.append(len(ps))
        has = any(ok(p) for p in ps)
        cov += has
        cov2 += any(p["rmsd"] <= 2.0 for p in ps)
        selloss += bool(has and not (ps and ps[0]["i"] == 0 and ok(ps[0])))
        pools[i] = [p for p in ps if p["i"] != 0 and p.get("chemplp") is not None]
    print(f"\n== kapsam ve n etkisi (B, poses.sdf kayitlari) ==\nkayit sayisi ortanca {st.median(sizes)} (en az {min(sizes)}, en cok {max(sizes)})")
    print(f"<= 2 A ve PB poz iceren vaka {cov}/{N}; yalniz <= 2 A {cov2}/{N}; kapsam var ama motorun birinci pozu yanlis (secim kaybi) {selloss}")
    rng2 = np.random.default_rng(BOOT_SEED)
    curve = {}
    # Egri olcutu: secilen pozun RMSD <= 2 A (PB'siz). Cakisma gidericisiz kayitlarin PB gecerliligi motorun son adimina
    # bagli oldugu icin (i = 0 kaydi cakisma gidericili) egri iki olcutle de verilir.
    for k in (10, 20, 30):
        tot, tot_pb = [], []
        for _ in range(DRAWS):
            c = cpb = 0
            for i in ids:
                pl = pools[i]
                if not pl:
                    continue
                sel = pl if len(pl) <= k else [pl[j] for j in rng2.choice(len(pl), size=k, replace=False)]
                best = min(sel, key=lambda p: p["chemplp"])
                c += best["rmsd"] <= 2.0
                cpb += ok(best)
            tot.append(c)
            tot_pb.append(cpb)
        curve[k] = {"rmsd_only": [float(np.mean(tot)), float(np.std(tot))], "rmsd_pb": [float(np.mean(tot_pb)), float(np.std(tot_pb))]}
        print(f"rastgele {k} kayit, ChemPLP ile secim ({DRAWS} cekim; cilasiz kayitlar, cakisma gidericisiz): yalniz <= 2 A ortalama {np.mean(tot):.1f}/{N} (sd {np.std(tot):.1f}); <= 2 A ve PB {np.mean(tot_pb):.1f}/{N}")
    full = sum(bool(pools[i]) and ok(min(pools[i], key=lambda p: p["chemplp"])) for i in ids)
    full2 = sum(bool(pools[i]) and min(pools[i], key=lambda p: p["chemplp"])["rmsd"] <= 2.0 for i in ids)
    print(f"tum kayitlar, ChemPLP ile secim (cakisma gidericisiz): yalniz <= 2 A {full2}/{N}, <= 2 A ve PB {full}/{N}; motorun birinci pozu (cakisma gidericili, <= 2 A ve PB): {kb}/{N}")
    res["coverage"] = {"cov_ok": cov, "cov_2A": cov2, "selection_loss": selloss, "curve": curve, "all_records_chemplp_pb": full, "all_records_chemplp_rmsd": full2}
    if a.out:
        Path(a.out).write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")


if __name__ == "__main__":
    main()
