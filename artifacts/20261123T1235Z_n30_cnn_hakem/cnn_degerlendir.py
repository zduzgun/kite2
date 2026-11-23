"""n=30 CNN ikinci hakem sinamasi, adim 4 (eval_venv): dondurulmus secimlerin degerlendirilmesi (ONKAYIT.md).

Once secimler.json'in SHA256'si denetlenir; sonra kristal ligand okunur. Tek degerlendirici: kite2.eval (mapped_rmsd, PBChecker).
Basari = RMSD <= 2,0 A ve PB gecerli. Payda: splits/dev_ids.txt (228); P1'de poses.sdf'i olmayan vakalar tum kurallarda basarisiz.
C0 = kayit 0 (motorun birinci pozu). Diger kurallar C0'a karsi esleşik: kazanilan, kaybedilen, kesin iki yonlu McNemar.
Karar (ONKAYIT.md): alfa = 0,05 / 3; "kanit var" net >= +6 ve p < alfa; "isaret var" net >= +6, p >= alfa; "fark yok" |net| < 6;
"kotu yonde isaret" net <= -6, p >= alfa; "kotu" net <= -6 ve p < alfa.

  cnn_degerlendir.py --secimler secimler.json --run RUN_DIR --refined DIR --rows-b ROWS.tsv
                     [--puanlar puanlar.json --poses-eval poses_eval.jsonl] --out degerlendirme.json [--workers N]
"""
import argparse
import csv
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
INPUTS = KITE2 / "data/bench_f/inputs"
RULES = ("C1", "C2", "C3")
ALPHA = 0.05 / 3
OK = 2.0
_PB = None


def _pb():
    global _PB
    if _PB is None:
        from kite2.eval.pb import PBChecker
        _PB = PBChecker()
    return _PB


def eval_one(task):
    from rdkit import Chem, RDLogger
    from kite2.eval.rmsd import mapped_rmsd

    RDLogger.DisableLog("rdApp.*")
    cid, idx, sdf, rec_index = task
    case = INPUTS / cid.upper()
    mol = list(Chem.SDMolSupplier(str(sdf), removeHs=False))[rec_index]
    if mol is None:
        return cid, idx, {"rmsd": None, "pb": None, "err": "parse"}
    try:
        rmsd = round(float(mapped_rmsd(mol, case / "kristal_ligand.sdf")), 4)
    except ValueError:
        return cid, idx, {"rmsd": None, "pb": None, "err": "E_MAPPING"}
    pb = bool(_pb().valid(mol, case / "reseptor_hazirlanmis.pdb"))
    return cid, idx, {"rmsd": rmsd, "pb": pb}


def mcnemar_p(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2.0 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def klass(net, p):
    if net >= 6:
        return "kanit var" if p < ALPHA else "isaret var, kanit yok"
    if net <= -6:
        return "kotu" if p < ALPHA else "kotu yonde isaret"
    return "fark yok"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--secimler", required=True)
    ap.add_argument("--run", required=True)
    ap.add_argument("--refined", required=True)
    ap.add_argument("--rows-b", required=True)
    ap.add_argument("--puanlar")
    ap.add_argument("--poses-eval")
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()

    text = Path(a.secimler).read_text(encoding="utf-8")
    want = Path(a.secimler).with_name("secimler_sha256.txt").read_text(encoding="utf-8").split()[0]
    if hashlib.sha256(text.encode("utf-8")).hexdigest() != want:
        raise SystemExit("E_SHA: secimler.json dondurulmus ozetle uyusmuyor")
    sel = json.loads(text)["cases"]
    dev = [x.strip().lower() for x in (KITE2 / "splits/dev_ids.txt").read_text(encoding="utf-8").split() if x.strip()]
    rows = {r["pdb_id"].lower(): r for r in
            (json.loads(l) for l in (Path(a.run) / "rows.jsonl").read_text(encoding="utf-8").splitlines() if l.strip())}
    refined = Path(a.refined)

    tasks = []
    for cid in sorted(sel):
        idxs = {0} | {sel[cid][k] for k in RULES}
        for i in sorted(idxs):
            if i == 0:
                tasks.append((cid, 0, Path(rows[cid]["run_dir"]) / "poses.sdf", 0))
            else:
                tasks.append((cid, i, refined / f"{cid}_i{i}.sdf", 0))
    res = {}
    with ProcessPoolExecutor(a.workers) as ex:
        for n, (cid, idx, r) in enumerate(ex.map(eval_one, tasks, chunksize=4), 1):
            res[(cid, idx)] = r
            if n % 100 == 0:
                print(f"  {n}/{len(tasks)}", flush=True)

    def ok(cid, idx):
        r = res.get((cid, idx))
        return bool(r and r["rmsd"] is not None and r["rmsd"] <= OK and r["pb"])

    # C0 capraz denetimi: P1 birincil satirlariyla (rows_kite2_v1_n30.tsv)
    tsv = {r["pdb_id"].lower(): r for r in csv.DictReader(open(a.rows_b, encoding="utf-8"), delimiter="\t")}
    mism, maxd = [], 0.0
    for cid in sel:
        t = tsv.get(cid)
        if not t or not t.get("rmsd_A"):
            continue
        d = abs(float(t["rmsd_A"]) - (res[(cid, 0)]["rmsd"] if res[(cid, 0)]["rmsd"] is not None else 1e9))
        maxd = max(maxd, d)
        t_ok = float(t["rmsd_A"]) <= OK and str(t.get("pb_gecerli")) in ("1", "True", "true")
        if t_ok != ok(cid, 0):
            mism.append(cid)

    out = {"alpha": ALPHA, "payda": len(dev), "c0_capraz": {"rmsd_en_buyuk_fark": maxd, "basari_uyusmayan": mism}}
    succ = {"C0": {cid: (cid in sel and ok(cid, 0)) for cid in dev}}
    for k in RULES:
        succ[k] = {cid: (cid in sel and ok(cid, sel[cid][k])) for cid in dev}
    out["basari"] = {k: sum(v.values()) for k, v in succ.items()}
    out["kurallar"] = {}
    for k in RULES:
        win = sorted(c for c in dev if succ[k][c] and not succ["C0"][c])
        loss = sorted(c for c in dev if succ["C0"][c] and not succ[k][c])
        p = mcnemar_p(len(win), len(loss))
        net = len(win) - len(loss)
        out["kurallar"][k] = {"basari": out["basari"][k], "kazanilan": len(win), "kaybedilen": len(loss), "net": net,
                              "p": p, "sinif": klass(net, p), "kazanilan_vakalar": win, "kaybedilen_vakalar": loss,
                              "kayit0dan_farkli_secilen": sum(1 for c in sel if sel[c][k] != 0)}
    # rafine istatistikleri
    rj = json.loads((refined / "rafine.json").read_text(encoding="utf-8")) if (refined / "rafine.json").is_file() else {}
    flat = [v for d in rj.values() for v in d.values()]
    ref_ids = [(c, int(i)) for c, d in rj.items() for i in d]
    out["rafine"] = {"kayit": len(flat), "geri_alinan": sum(1 for v in flat if "reverted" in v),
                     "pb_gecerli": sum(1 for c, i in ref_ids if res.get((c, i), {}).get("pb")),
                     "rmsd_en_fazla_2": sum(1 for c, i in ref_ids if (res.get((c, i), {}).get("rmsd") or 99) <= OK)}

    # betimleyici: kapsam, secim kaybi, dogru pozun siralamadaki yeri (rafinesiz kayit RMSD'leriyle)
    if a.puanlar and a.poses_eval:
        pj = json.loads(Path(a.puanlar).read_text(encoding="utf-8"))["cases"]
        pe = {}
        for line in Path(a.poses_eval).read_text(encoding="utf-8").splitlines():
            if line.strip():
                x = json.loads(line)
                pe[x["pdb_id"].lower()] = x["poses"]
        cov, rank_cnn, rank_cp = {}, [], []
        for cid in sel:
            poses = [p for p in pe.get(cid, []) if p.get("rmsd") is not None]
            correct = {p["i"] for p in poses if p["rmsd"] <= OK}
            cov[cid] = bool(correct)
            if correct:
                m = [sum(s) / 3.0 for s in pj[cid]["scores"]]
                order = sorted(range(len(m)), key=lambda i: (-m[i], i))
                rank_cnn.append(1 + min(r for r, i in enumerate(order) if i in correct))
                rank_cp.append(1 + min(correct))
        def dist(v):
            return {"ortanca": st.median(v), "<=1": sum(1 for x in v if x <= 1), "<=3": sum(1 for x in v if x <= 3),
                    "<=5": sum(1 for x in v if x <= 5), "n": len(v)} if v else None
        out["kapsam_rafinesiz_en_fazla_2A"] = sum(cov.values())
        out["dogru_poz_sirasi"] = {"cnn": dist(rank_cnn), "chemplp": dist(rank_cp)}
        out["secim_kaybi"] = {k: sum(1 for c in sel if cov[c] and not succ[k][c]) for k in ("C0",) + RULES}

    Path(a.out).write_text(json.dumps(out, indent=1, sort_keys=True), encoding="utf-8")
    print(f"payda {out['payda']}; C0 capraz: en buyuk RMSD farki {maxd:.4f}, basari uyusmayan {len(mism)}")
    print("basari:", out["basari"])
    for k in RULES:
        r = out["kurallar"][k]
        print(f"{k}: {r['basari']} kazanilan {r['kazanilan']} kaybedilen {r['kaybedilen']} net {r['net']:+d} p={r['p']:.4f} -> {r['sinif']}; "
              f"kayit 0'dan farkli {r['kayit0dan_farkli_secilen']}")
    print("rafine:", out["rafine"])
    for key in ("kapsam_rafinesiz_en_fazla_2A", "dogru_poz_sirasi", "secim_kaybi"):
        if key in out:
            print(key, out[key])


if __name__ == "__main__":
    main()
