"""Eq. 3 sinamasi, adim 3: dondurulmus secimlerin degerlendirilmesi (ONKAYIT.md).

Once secimler.json SHA256'si denetlenir; sonra kristal okunur. Degerlendirici: kite2.eval (mapped_rmsd, PBChecker tam 22 denetim).
Taban R0 (Apex arsiv birinci poz): onceki hesaplanmis RMSD (havuz.json.gz) ve PB (pb10.json); sayisi 131/213 olmali.

  eq3_degerlendir.py --work DIR
"""
import argparse
import gzip
import hashlib
import json
import math
import statistics as st
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

KITE2 = Path("/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2")
sys.path.insert(0, str(KITE2 / "src"))
HERE = Path(__file__).resolve().parent
INPUTS = KITE2 / "data/bench_f/inputs"
HAVUZ = HERE.parent / "20261122T1803Z_apex_secim_farki/havuz.json.gz"
PB10 = HERE.parent / "20261122T1810Z_apex_pb_secim/pb10.json"
OK = 2.0
RULES = ("E3PB", "E3", "MC", "MA")
_PB = None


def pb():
    global _PB
    if _PB is None:
        from kite2.eval.pb import PBChecker
        _PB = PBChecker()
    return _PB


def eval_case(args):
    cid, work, sel = args
    from rdkit import Chem, RDLogger
    from kite2.eval.rmsd import mapped_rmsd
    RDLogger.DisableLog("rdApp.*")
    case = INPUTS / cid.upper()
    ref, rec = case / "kristal_ligand.sdf", case / "reseptor_hazirlanmis.pdb"
    d = Path(work) / "cikti" / cid

    def load(p):
        return list(Chem.SDMolSupplier(str(p), removeHs=False))

    a = load(d / "apex_min.sdf")
    k = load(d / "k2_min.sdf") if (d / "k2_min.sdf").is_file() else []

    def r(m):
        try:
            return round(float(mapped_rmsd(m, ref)), 4)
        except ValueError:
            return None

    out = {"rmsd_apex_min": [r(m) for m in a], "rmsd_k2_min": [r(m) for m in k], "sel": {}}
    for rule, s in sel.items():
        if rule == "R0":
            continue
        m = (a if s["src"] == "a" else k)[s["index"]]
        try:
            ok = bool(pb().valid(m, rec))
        except Exception as e:  # noqa: BLE001
            ok = None
        out["sel"][rule] = {"rmsd": r(m), "pb": ok, "src": s["src"], "index": s["index"]}
    return cid, out


def mcnemar(a, b):
    w = sum(1 for x, y in zip(a, b) if (not x) and y)
    l = sum(1 for x, y in zip(a, b) if x and not y)
    n = w + l
    if n == 0:
        return w, l, 1.0
    kk = min(w, l)
    return w, l, min(1.0, 2 * sum(math.comb(n, i) for i in range(kk + 1)) * 0.5 ** n)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    text = (HERE / "secimler.json").read_text(encoding="utf-8")
    sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
    want = (HERE / "secimler_sha256.txt").read_text().split()[0]
    assert sha == want, f"secimler.json degismis: {sha} != {want}"
    print("secimler.json SHA256 dogrulandi:", sha)
    sel = json.loads(text)["cases"]
    ids = sorted(sel)
    N = len(ids)
    with ProcessPoolExecutor(a.workers) as ex:
        ev = dict(ex.map(eval_case, [(c, a.work, {k: v for k, v in sel[c].items() if isinstance(v, dict)}) for c in ids]))

    havuz = json.load(gzip.open(HAVUZ, "rt", encoding="utf-8"))
    pb10 = json.loads(PB10.read_text(encoding="utf-8"))

    def r0_ok(cid):
        ps = havuz[cid]["poses"]
        i0 = sorted(ps, key=lambda p: (-p["cnn"], p["pi"]))[0]["i"]
        pbv = {x["i"]: x["pb"] for x in pb10[cid]}.get(i0)
        rm = ps[i0]["rmsd"]
        return bool(rm is not None and rm <= OK and pbv is True)

    base = [r0_ok(c) for c in ids]
    print(f"\nR0 (Apex arsiv birinci poz, <= 2 A ve PB): {sum(base)}/{N} (beklenen 131)")
    succ, rm_only = {}, {}
    for rule in RULES + ("UNION_E3PB",):
        succ[rule] = [bool(ev[c]["sel"][rule]["rmsd"] is not None and ev[c]["sel"][rule]["rmsd"] <= OK and ev[c]["sel"][rule]["pb"] is True) for c in ids
                      if rule in ev[c]["sel"]]
    print(f"\n== basari (<= 2 A ve PB), R0'a gore eslesik, McNemar ==")
    for rule in RULES:
        s = succ[rule]
        w, l, p = mcnemar(base, s)
        tag = "  (BIRINCIL)" if rule == "E3PB" else ""
        print(f"{rule}: {sum(s)}/{N} ({100 * sum(s) / N:.1f}%), kazanilan {w}, kaybedilen {l}, net {w - l:+d}, p = {p:.4f}{tag}")
    prim = succ["E3PB"]
    w, l, p = mcnemar(base, prim)
    verdict = ("IYI" if (w - l >= 6 and p < 0.05) else "KOTU" if (l - w >= 6 and p < 0.05) else "gosterilmis fark yok")
    print(f"\nONKAYITLI KARAR (net >= +/-6 ve p < 0,05): {verdict}")
    # betimleyiciler
    print("\n== betimleyiciler ==")
    cov_after = sum(1 for c in ids if any(x is not None and x <= OK for x in ev[c]["rmsd_apex_min"]))
    cov_before = sum(1 for c in ids if any(p["rmsd"] is not None and p["rmsd"] <= OK for p in havuz[c]["poses"]))
    gained = [c for c in ids if any(x is not None and x <= OK for x in ev[c]["rmsd_apex_min"]) and not any(p["rmsd"] is not None and p["rmsd"] <= OK for p in havuz[c]["poses"])]
    lostc = [c for c in ids if not any(x is not None and x <= OK for x in ev[c]["rmsd_apex_min"]) and any(p["rmsd"] is not None and p["rmsd"] <= OK for p in havuz[c]["poses"])]
    print(f"havuz kapsami (<= 2 A poz olan vaka): minimizasyon oncesi {cov_before}/{N}, sonrasi {cov_after}/{N}; yeni {len(gained)} {gained}; kaybolan {len(lostc)} {lostc}")
    rmo = {rule: sum(1 for c in ids if ev[c]["sel"][rule]["rmsd"] is not None and ev[c]["sel"][rule]["rmsd"] <= OK) for rule in RULES}
    print("yalniz RMSD <= 2 A (PB'siz, minimize koordinat): " + ", ".join(f"{k} {v}" for k, v in rmo.items()) +
          f"; R0 {sum(1 for c in ids if (lambda ps: ps[sorted(ps, key=lambda p: (-p['cnn'], p['pi']))[0]['i']]['rmsd'])(havuz[c]['poses']) is not None and (lambda ps: ps[sorted(ps, key=lambda p: (-p['cnn'], p['pi']))[0]['i']]['rmsd'])(havuz[c]['poses']) <= OK)}")
    # secimin orijinal koordinatlarda RMSD'si (duyarlilik, PB'siz)
    for rule in ("E3PB",):
        o = sum(1 for c in ids if havuz[c]["poses"][ev[c]["sel"][rule]["index"]]["rmsd"] is not None and havuz[c]["poses"][ev[c]["sel"][rule]["index"]]["rmsd"] <= OK)
        print(f"{rule} secilen pozun minimizasyon ONCESI koordinatlarinda <= 2 A: {o}/{N} (PB'siz)")
    lost_sel = [c for c in ids if any(x is not None and x <= OK for x in ev[c]["rmsd_apex_min"]) and not prim[ids.index(c)]]
    print(f"E3PB birinci poz basarisiz iken havuzda (minimize) dogru poz var: {len(lost_sel)} vaka (R0: 58 = 51 secim + 7 PB)")
    sw = sum(1 for c in ids if sel[c]["E3PB"]["index"] != 0)
    print(f"E3PB birinci pozdan farkli secim: {sw}/{N} vaka")
    # birlesim
    u = [c for c in ids if "UNION_E3PB" in ev[c]["sel"]]
    if u:
        su = [bool(ev[c]["sel"]["UNION_E3PB"]["rmsd"] is not None and ev[c]["sel"]["UNION_E3PB"]["rmsd"] <= OK and ev[c]["sel"]["UNION_E3PB"]["pb"] is True) for c in u]
        b = [base[ids.index(c)] for c in u]
        w2, l2, p2 = mcnemar(b, su)
        e3 = [succ["E3PB"][ids.index(c)] for c in u]
        w3, l3, p3 = mcnemar(e3, su)
        ks = sum(1 for c in u if ev[c]["sel"]["UNION_E3PB"]["src"] == "k")
        print(f"UNION_E3PB (Apex + KITE2 tohum 201, {len(u)} vaka): {sum(su)}/{len(u)}; R0'a gore kazanilan {w2}, kaybedilen {l2}, p = {p2:.4f}; "
              f"E3PB'ye gore kazanilan {w3}, kaybedilen {l3}, p = {p3:.4f}; KITE2 pozu secilen vaka {ks}")
    (HERE / "eq3_degerlendirme.json").write_text(json.dumps({"n": N, "r0": sum(base), "success": {k: sum(v) for k, v in succ.items()}, "verdict": verdict,
                                                              "primary": {"win": w, "loss": l, "p": p}}, indent=1), encoding="utf-8")
    (HERE / "eq3_ev.json").write_text(json.dumps(ev), encoding="utf-8")


if __name__ == "__main__":
    main()
