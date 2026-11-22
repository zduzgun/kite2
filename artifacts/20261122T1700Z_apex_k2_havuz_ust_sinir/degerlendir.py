"""Birlesik secim sinamasi, adim 3: dondurulmus secimlerin degerlendirilmesi (ONKAYIT_BIRLESIK_SECIM.md).

Once secimler.json'in SHA256'si denetlenir; sonra kristal ligand okunur. Tek degerlendirici: kite2.eval (mapped_rmsd, PBChecker).
KITE2 pozlari: mevcut poses_eval.jsonl (ayni sira). Apex birinci pozu: arsiv poses.sdf blok 0, iki varyant: arsivdeki gibi (birincil) ve
hidrojensiz (duyarlilik). Cikti: degerlendirme.json, ekrana ozet.
"""
import csv
import hashlib
import json
import math
import statistics as st
import sys
import tarfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

KITE2 = Path("/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2")
sys.path.insert(0, str(KITE2 / "src"))
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
DELIV = ROOT / "KITE3_PRODUCT/deliveries"
DUAL = DELIV / "apex-truba-dual-fbench-20261120"
PANEL = {r["id"]: r for r in json.loads((DELIV / "fbench-full-combos-20261121/panel.json").read_text(encoding="utf-8"))}
INPUTS = KITE2 / "data/bench_f/inputs"
EVAL = HERE.parent / "20261022T122838Z_pool_ceiling_kite2_v1/result/poses_eval.jsonl"
CSV = DELIV / "fbench-full-combos-20261121/per-case.csv"
SEEDS = (20261201, 20261202, 20261203)
OK = 2.0
_PB = None


def pb():
    global _PB
    if _PB is None:
        from kite2.eval.pb import PBChecker
        _PB = PBChecker()
    return _PB


def eval_apex_top1(cid):
    from rdkit import Chem, RDLogger
    from kite2.eval.rmsd import mapped_rmsd
    RDLogger.DisableLog("rdApp.*")
    sh = PANEL[cid]["shard"]
    with tarfile.open(DUAL / f"results/linux/shard-{sh:04}.tar.gz") as t:
        block = t.extractfile(f"cases/{cid}/poses.sdf").read().split(b"$$$$")[0].decode()
    case = INPUTS / cid.upper()
    mol = Chem.MolFromMolBlock(block, removeHs=False)
    heavy = Chem.RemoveHs(mol)
    res = {"n_atoms": mol.GetNumAtoms(), "n_heavy": heavy.GetNumAtoms()}
    for name, m in (("as", mol), ("heavy", heavy)):
        try:
            res[f"rmsd_{name}"] = round(float(mapped_rmsd(m, case / "kristal_ligand.sdf")), 4)
        except ValueError:
            res[f"rmsd_{name}"] = None
        try:
            res[f"pb_{name}"] = bool(pb().valid(m, case / "reseptor_hazirlanmis.pdb"))
        except Exception as e:  # noqa: BLE001
            res[f"pb_{name}"] = None
            res[f"pb_err_{name}"] = str(e)[:80]
    return cid, res


def mcnemar(a, b):
    """a: taban basarisi, b: yeni basari (eslesik listeler). (kazanilan, kaybedilen, iki yonlu kesin p)"""
    w = sum(1 for x, y in zip(a, b) if (not x) and y)
    l = sum(1 for x, y in zip(a, b) if x and not y)
    n = w + l
    if n == 0:
        return w, l, 1.0
    k = min(w, l)
    p = min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) * 0.5 ** n)
    return w, l, p


def main():
    sel_text = (HERE / "secimler.json").read_text(encoding="utf-8")
    sha = hashlib.sha256(sel_text.encode("utf-8")).hexdigest()
    want = (HERE / "secimler_sha256.txt").read_text().split()[0]
    assert sha == want, f"secimler.json degismis: {sha} != {want}"
    print("secimler.json SHA256 dogrulandi:", sha)
    sel = json.loads(sel_text)["cases"]
    ids = sorted(sel)
    with ProcessPoolExecutor(6) as ex:
        apex = dict(ex.map(eval_apex_top1, ids))

    ev = {}
    for line in EVAL.read_text(encoding="utf-8").splitlines():
        if line.strip():
            d = json.loads(line)
            ev[(d["pdb_id"].lower(), d["seed"])] = d

    csvrow = {}
    for r in csv.DictReader(open(CSV, encoding="utf-8")):
        if r["combo"] == "kite3+qvina2+gnina+kite_ga":
            csvrow[r["id"]] = r

    # V3: degerlendirici ve cerceve uyumu
    diffs, agree, pbagree, nomap = [], 0, 0, 0
    for cid in ids:
        a = apex[cid]
        if a["rmsd_as"] is None:
            nomap += 1
            continue
        c = csvrow[cid]
        diffs.append(abs(a["rmsd_as"] - float(c["top"])))
        agree += int((a["rmsd_as"] <= OK) == (float(c["top"]) <= OK))
        pbagree += int(a["pb_as"] == (c["pb"] == "True"))
    print(f"V3: Apex birinci poz, KITE2 degerlendiricisi ile per-case.csv: ortanca |RMSD farki| {st.median(diffs):.4f} A, en buyuk {max(diffs):.3f} A, "
          f"<=2 A karari uyusan {agree}/{len(diffs)}, PB karari uyusan {pbagree}/{len(diffs)}, eslesmeyen (RMSD yok) {nomap}")

    def apex_ok(cid, variant="as"):
        a = apex[cid]
        r, p = a[f"rmsd_{variant}"], a[f"pb_{variant}"]
        return bool(r is not None and p is not None and r <= OK and p)

    def k2_ok(cid, seed, i):
        d = ev.get((cid, seed))
        if not d or d.get("status") != "ok" or i >= len(d["poses"]):
            return False
        p = d["poses"][i]
        return bool("rmsd" in p and p["rmsd"] <= OK and p["pb"])

    out = {"v3": {"median_abs_rmsd_diff": st.median(diffs), "max": max(diffs), "agree_2A": agree, "n": len(diffs), "pb_agree": pbagree}, "per_seed": {}}
    N = len(ids)
    base = [apex_ok(c) for c in ids]
    base_h = [apex_ok(c, "heavy") for c in ids]
    print(f"\nApex birinci poz (KITE2 degerlendiricisiyle): arsivdeki gibi {sum(base)}/{N}; hidrojensiz PB {sum(base_h)}/{N}; "
          f"KITE3 degerlendirici (per-case.csv) {sum(1 for c in ids if float(csvrow[c]['top']) <= OK and csvrow[c]['pb'] == 'True')}/{N}")
    for seed in SEEDS:
        row = {}
        for name in ("union", "union_p02", "union_m02"):
            succ, sw, swok, swbad_lost = [], 0, 0, []
            for cid in ids:
                s = sel[cid][f"{name}_{seed}"]
                if s["source"] == "apex":
                    succ.append(apex_ok(cid))
                else:
                    sw += 1
                    ok = k2_ok(cid, seed, s["index"])
                    swok += int(ok)
                    succ.append(ok)
                    if base[ids.index(cid)] and not ok:
                        swbad_lost.append(cid)
            w, l, p = mcnemar(base, succ)
            # hidrojensiz Apex PB varyantinda ayni karsilastirma
            succ_h = [(apex_ok(cid, "heavy") if sel[cid][f"{name}_{seed}"]["source"] == "apex" else succ[i]) for i, cid in enumerate(ids)]
            w2, l2, p2 = mcnemar(base_h, succ_h)
            row[name] = {"success": sum(succ), "win": w, "loss": l, "p": p, "net": w - l, "switched": sw, "switched_ok": swok, "lost_cases": swbad_lost,
                         "heavy_variant": {"base": sum(base_h), "success": sum(succ_h), "win": w2, "loss": l2, "p": p2}}
        # S1 ve KITE2'nin kendi secimi
        k2_cnn, k2_own = [], []
        for cid in ids:
            c = sel[cid][f"k2_cnn_{seed}"]
            k2_cnn.append(bool(c and k2_ok(cid, seed, c["index"])))
            k2_own.append(k2_ok(cid, seed, 0))
        wc, lc, pc = mcnemar(k2_own, k2_cnn)
        row["k2_own"] = sum(k2_own)
        row["k2_cnn"] = {"success": sum(k2_cnn), "win_vs_own": wc, "loss_vs_own": lc, "p": pc}
        out["per_seed"][seed] = row
        u = row["union"]
        print(f"\n== tohum {seed} ==")
        print(f"Apex birinci poz {sum(base)}/{N} -> birlesik secim {u['success']}/{N}: kazanilan {u['win']}, kaybedilen {u['loss']}, net {u['net']:+d}, McNemar p = {u['p']:.3f}")
        print(f"  KITE2 pozu secilen vaka {u['switched']}, bunlardan dogru {u['switched_ok']}; Apex dogruyken kaybedilen: {u['lost_cases']}")
        h = u["heavy_variant"]
        print(f"  (Apex PB hidrojensiz varyant: taban {h['base']}/{N} -> {h['success']}/{N}, kazanilan {h['win']}, kaybedilen {h['loss']}, p = {h['p']:.3f})")
        for nm in ("union_p02", "union_m02"):
            r = row[nm]
            print(f"  duyarlilik {nm}: {r['success']}/{N}, kazanilan {r['win']}, kaybedilen {r['loss']}, net {r['net']:+d}, p = {r['p']:.3f}, KITE2 pozu secilen {r['switched']}")
        print(f"  S1: KITE2 kendi secimi {sum(k2_own)}/{N}; ayni havuzda CNN ile secim {sum(k2_cnn)}/{N} (kazanilan {wc}, kaybedilen {lc}, p = {pc:.3f})")
    (HERE / "degerlendirme.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")


if __name__ == "__main__":
    main()
