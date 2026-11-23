"""DEV100 kıyası, adım 4 (eval_venv, GPU yok): KITE2 `kite2_v1` birinci poz, havuz kapsamı, üç CNN seçim kolları ve karşılaştırma modelleri.

Önce secimler.json'un SHA256'sı denetlenir (RMSD ve PB'den önce dondurulmuş seçimler). Tek değerlendirici: kite2.eval (mapped_rmsd, PBChecker).
Başarı iki tanımla verilir: yalnız RMSD <= 2 A (KITE3 raporlarının tanımı) ve RMSD <= 2 A ve PB geçerli (KITE2 tanımı). Payda = kimlik listesi (100);
girdisi olmayan, çöken ya da pozu olmayan vaka başarısız. Karşılaştırma modelleri: --comparators JSON {ad: {kimlik: 0/1}} (yalnız RMSD tanımı olanlar için).

  dev100_degerlendir.py --cases CASES --run RUN --ids IDS --secimler S.json --refined DIR --puanlar P.json [--comparators C.json] --out OUT.json
"""
import argparse
import hashlib
import json
import math
import statistics as st
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
KITE2 = HERE.parent.parent
sys.path.insert(0, str(KITE2 / "src"))
RULES = ("C0", "C1", "C2", "C3")
OK = 2.0
_PB = None


def _pb():
    global _PB
    if _PB is None:
        from kite2.eval.pb import PBChecker
        _PB = PBChecker()
    return _PB


def eval_sdf(task):
    """task: (cid, sdf, cases) -> [{"i", "rmsd", "pb"}] (her kayıt)."""
    from rdkit import Chem, RDLogger
    from kite2.eval.rmsd import mapped_rmsd

    RDLogger.DisableLog("rdApp.*")
    cid, sdf, cases = task
    case = Path(cases) / cid
    out = []
    for i, mol in enumerate(Chem.SDMolSupplier(str(sdf), removeHs=False)):
        if mol is None:
            out.append({"i": i, "rmsd": None, "pb": None})
            continue
        try:
            rmsd = round(float(mapped_rmsd(mol, case / "kristal_ligand.sdf")), 4)
        except ValueError:
            out.append({"i": i, "rmsd": None, "pb": None, "err": "E_MAPPING"})
            continue
        out.append({"i": i, "rmsd": rmsd, "pb": bool(_pb().valid(mol, case / "reseptor_hazirlanmis.pdb"))})
    return cid, str(sdf), out


def mcnemar_p(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2.0 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", required=True)
    ap.add_argument("--run", required=True)
    ap.add_argument("--ids", required=True)
    ap.add_argument("--secimler", required=True)
    ap.add_argument("--refined", required=True)
    ap.add_argument("--puanlar", required=True)
    ap.add_argument("--comparators")
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()

    text = Path(a.secimler).read_text(encoding="utf-8")
    want = Path(a.secimler).with_name("secimler_sha256.txt").read_text(encoding="utf-8").split()[0]
    if hashlib.sha256(text.encode("utf-8")).hexdigest() != want:
        raise SystemExit("E_SHA: secimler.json dondurulmus ozetle uyusmuyor")
    sel = json.loads(text)["cases"]
    ids = Path(a.ids).read_text(encoding="utf-8").split()
    rows = {r["pdb_id"].lower(): r for r in
            (json.loads(l) for l in (Path(a.run) / "rows.jsonl").read_text(encoding="utf-8").splitlines() if l.strip())}
    pj = json.loads(Path(a.puanlar).read_text(encoding="utf-8"))["cases"]
    refined = Path(a.refined)

    tasks = []
    for cid in ids:
        r = rows.get(cid)
        if r and r["status"] == "ok" and cid in sel:
            tasks.append((cid, Path(r["run_dir"]) / "poses.sdf", a.cases))
            for k in RULES[1:]:
                i = sel[cid][k]
                if i != 0:
                    p = refined / f"{cid}_i{i}.sdf"
                    if p.is_file():
                        tasks.append((cid, p, a.cases))
    pool, final = {}, {}
    with ProcessPoolExecutor(a.workers) as ex:
        for cid, sdf, res in ex.map(eval_sdf, tasks, chunksize=2):
            if sdf.endswith("poses.sdf"):
                pool[cid] = res
            else:
                idx = int(Path(sdf).stem.rsplit("_i", 1)[1])
                final[(cid, idx)] = res[0]

    def rec(cid, rule):
        """Kuralın seçtiği son pozun {rmsd, pb} değeri (kayıt 0 ya da iyileştirilmiş kayıt)."""
        i = sel[cid][rule]
        if i == 0:
            return pool[cid][0] if pool.get(cid) else None
        return final.get((cid, i))

    succ = {"rmsd": {k: {} for k in RULES}, "pb": {k: {} for k in RULES}}
    for cid in ids:
        for k in RULES:
            r = rec(cid, k) if cid in pool else None
            ok_r = bool(r and r["rmsd"] is not None and r["rmsd"] <= OK)
            succ["rmsd"][k][cid] = ok_r
            succ["pb"][k][cid] = bool(ok_r and r["pb"])
    n = len(ids)
    res = {"payda": n, "kosulan_vaka": len(pool),
           "durum": {s: sum(1 for c in ids if (rows.get(c) or {}).get("status") == s) for s in {(rows.get(c) or {}).get("status") for c in ids}},
           "basari": {t: {k: sum(succ[t][k].values()) for k in RULES} for t in ("rmsd", "pb")}}
    cov_r = {c: any(p["rmsd"] is not None and p["rmsd"] <= OK for p in pool.get(c, [])) for c in ids}
    cov_p = {c: any(p["rmsd"] is not None and p["rmsd"] <= OK and p["pb"] for p in pool.get(c, [])) for c in ids}
    res["kapsam"] = {"rmsd_en_az_bir_kayit": sum(cov_r.values()), "rmsd_ve_pb_en_az_bir_kayit": sum(cov_p.values())}
    # sira bazli ilk k (yalnız RMSD, iyileştirmesiz kayıtlar): CNN sırası ve ChemPLP sırası (kayıt indeksi)
    topk = {"cnn": {}, "chemplp": {}}
    for kk in (1, 3, 5, 10):
        tc = tp = 0
        for c in ids:
            if c not in pool or c not in pj:
                continue
            m = [sum(s) / 3.0 for s in pj[c]["scores"]]
            order = sorted(range(len(m)), key=lambda i: (-m[i], i))
            good = {p["i"] for p in pool[c] if p["rmsd"] is not None and p["rmsd"] <= OK}
            tc += int(any(i in good for i in order[:kk]))
            tp += int(any(i in good for i in range(min(kk, len(m)))))
        topk["cnn"][kk], topk["chemplp"][kk] = tc, tp
    res["ilk_k_rmsd_iyilestirmesiz"] = topk
    res["sure_ortanca_s"] = round(st.median([rows[c]["wall_s"] for c in ids if c in rows and rows[c]["status"] == "ok"]), 2) if pool else None
    # karsilastirma modelleri (yalnız RMSD tanimi)
    comp = {}
    if a.comparators:
        cj = json.loads(Path(a.comparators).read_text(encoding="utf-8"))
        for name, flags in sorted(cj.items()):
            common = [c for c in ids if c in flags]
            row = {"n": len(common), "model": sum(int(flags[c]) for c in common)}
            for k in RULES:
                w = sum(1 for c in common if succ["rmsd"][k][c] and not flags[c])
                l = sum(1 for c in common if flags[c] and not succ["rmsd"][k][c])
                row[k] = {"kite2": sum(int(succ["rmsd"][k][c]) for c in common), "kazanilan": w, "kaybedilen": l, "p": round(mcnemar_p(w, l), 4)}
            comp[name] = row
    res["karsilastirma_rmsd"] = comp
    Path(a.out).write_text(json.dumps(res, indent=1, sort_keys=True), encoding="utf-8")

    print(f"payda {n}; kosulan {len(pool)}; durum {res['durum']}; ortanca sure {res['sure_ortanca_s']} s")
    print("KITE2 basari (yalnız RMSD <= 2 A):", res["basari"]["rmsd"])
    print("KITE2 basari (RMSD <= 2 A ve PB):  ", res["basari"]["pb"])
    print("kapsam (en az bir kayit <= 2 A):", res["kapsam"])
    print("ilk k (RMSD, iyilestirmesiz):", topk)
    for name, row in comp.items():
        s = " | ".join(f"{k}: {row[k]['kite2']} (+{row[k]['kazanilan']}/-{row[k]['kaybedilen']}, p={row[k]['p']})" for k in RULES)
        print(f"karsi {name} ({row['model']}/{row['n']}): {s}")


if __name__ == "__main__":
    main()
