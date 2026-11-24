"""Nihai küme ikincil analizler S1 (üç CNN seçimi) ve S2 (ilk PB geçerli poz); KARAR VERMEZ (eval_venv).

Dondurulmuş parçalar: `dev100_degerlendir.eval_sdf` (mapped_rmsd + PBChecker, kayıt başına), `secimler.json` (SHA256'sı
RMSD ve PB'den ÖNCE dondurulmuş ve burada yeniden denetlenir), `kite2.eval.compare` (vaka değeri = tohum ortalaması,
eşleşik bootstrap). Başarı = RMSD <= 2 Å ve PB geçerli; girdisi olmayan, çöken ya da pozu olmayan görev başarısız ve paydada.
C0 = kayıt 0 (birincil sonuçla aynı olmalıdır; kesişim denetimi birincil satırlarıyla yapılır).
S2 = ilk 10 kayıtta ilk PB geçerli kayıt (hiçbiri geçerli değilse kayıt 0).

  python -I havuz.py --out DIR --primary-rows DIR/rows_kite2_v1.tsv [--workers N]
"""
import argparse
import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path("/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "artifacts/20261123T1900Z_dev100_kite2"))
WORK = Path.home() / "kite2_wsl/work/20261124T2150Z_holdout_analiz"
SEEDS = (20261201, 20261202, 20261203)
RULES = ("C1", "C2", "C3")
OK = 2.0


def _task(args):
    import dev100_degerlendir as dd

    key, sdf, cases = args
    try:
        cid, _, res = dd.eval_sdf((key[1], sdf, cases))
        return key, res, None
    except Exception as e:  # noqa: BLE001
        return key, None, f"{type(e).__name__}: {e}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--primary-rows", required=True)
    ap.add_argument("--workers", type=int, default=16)
    a = ap.parse_args()
    from kite2.eval import compare
    from kite2.eval.baselines import load_rows, success_pb
    from kite2.eval.kite2_rows import read_tsv

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    cases = str(WORK / "cases")
    sel, rows, refined = {}, {}, {}
    for s in SEEDS:
        sd = WORK / f"s1/seed_{s}"
        text = (sd / "secimler.json").read_text(encoding="utf-8")
        want = (sd / "secimler_sha256.txt").read_text(encoding="utf-8").split()[0]
        # donmuş kopya (artifacts) ile çalışma kopyası aynı olmalı
        frozen = (HERE / f"s1_secimler/seed_{s}/secimler_sha256.txt").read_text(encoding="utf-8").split()[0]
        if hashlib.sha256(text.encode("utf-8")).hexdigest() != want or want != frozen:
            raise SystemExit(f"E_SHA: secimler {s}")
        sel[s] = json.loads(text)["cases"]
        rows[s] = {json.loads(l)["pdb_id"].lower(): json.loads(l) for l in
                   (WORK / f"seed_{s}/rows.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()}
        refined[s] = sd / "final"

    tasks = []  # (anahtar, sdf, cases); anahtar = (tür, küçük kimlik, tohum, indeks)
    for s in SEEDS:
        for cid, r in sorted(rows[s].items()):
            if r["status"] != "ok":
                continue
            tasks.append((("havuz", cid, s, -1), str(Path(r["run_dir"]) / "poses.sdf"), cases))
            need = sorted({sel[s][cid][k] for k in RULES if sel[s][cid][k] != 0}) if cid in sel[s] else []
            for i in need:
                tasks.append((("rafine", cid, s, i), str(refined[s] / f"{cid}_i{i}.sdf"), cases))
    done_path = out / "havuz_done.jsonl"
    done = {}
    if done_path.is_file():
        for line in done_path.read_text(encoding="utf-8").splitlines():
            d = json.loads(line)
            done[tuple(d["key"])] = d["res"]
    todo = [t for t in tasks if t[0] not in done]
    print(f"gorev {len(tasks)}, hazir {len(done)}, yapilacak {len(todo)}", flush=True)
    errors = []
    with done_path.open("a", encoding="utf-8") as f, ProcessPoolExecutor(a.workers) as ex:
        for n, (key, res, err) in enumerate(ex.map(_task, todo, chunksize=2), 1):
            if res is None:
                errors.append({"anahtar": list(key), "hata": err})
                continue
            f.write(json.dumps({"key": list(key), "res": res}) + "\n")
            done[key] = res
            if n % 200 == 0:
                f.flush()
                print(f"  {n}/{len(todo)}", flush=True)
    if errors:
        (out / "havuz_hatalar.json").write_text(json.dumps(errors, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"HATA: {len(errors)} gorev; sonuc uretilmedi", flush=True)
        return 4

    ids_upper = (ROOT / "splits/holdout_ids.txt").read_text(encoding="utf-8").split()
    baseline = load_rows(ROOT / "baselines/bench_f/results/tum_gorevler.tsv")
    prim = {k: v[0] for k, v in read_tsv(Path(a.primary_rows)).items()}

    def rec_c(s, cid, rule):
        i = sel[s][cid][rule]
        if i == 0:
            p = done.get(("havuz", cid, s, -1))
            return p[0] if p else None
        r = done.get(("rafine", cid, s, i))
        return r[0] if r else None

    rules = ("C0",) + RULES + ("S2",)
    succ = {m: {r: {} for r in rules} for m in ("rmsd", "pb")}
    cover = {"rmsd": {}, "pb": {}}
    n_diff = {r: 0 for r in rules}
    cross = {"karsilastirilan": 0, "uymayan": []}
    for s in SEEDS:
        for cid_u in ids_upper:
            cid = cid_u.lower()
            r = rows[s].get(cid)
            pool = done.get(("havuz", cid, s, -1)) if r and r["status"] == "ok" else None
            for rule in rules:
                rec = None
                if pool:
                    if rule == "S2":
                        j = next((p["i"] for p in pool if p["pb"]), 0)
                        rec = pool[j] if pool else None
                        n_diff[rule] += int(j != 0)
                    elif rule == "C0":
                        rec = pool[0]
                    else:
                        rec = rec_c(s, cid, rule)
                        n_diff[rule] += int(sel[s][cid][rule] != 0)
                ok_r = bool(rec and rec["rmsd"] is not None and rec["rmsd"] <= OK)
                succ["rmsd"][rule][(cid_u, s)] = ok_r
                succ["pb"][rule][(cid_u, s)] = bool(ok_r and rec["pb"])
            cover["rmsd"][(cid_u, s)] = bool(pool and any(p["rmsd"] is not None and p["rmsd"] <= OK for p in pool))
            cover["pb"][(cid_u, s)] = bool(pool and any(p["rmsd"] is not None and p["rmsd"] <= OK and p["pb"] for p in pool))
            # birincil satırla kesişim denetimi (C0)
            pr = prim.get((cid_u, "kite2_v1", s))
            if pr is not None and pr.status == "ok" and pool:
                cross["karsilastirilan"] += 1
                if (pool[0]["rmsd"] != pr.rmsd) or (bool(pool[0]["pb"]) != pr.pb_valid):
                    cross["uymayan"].append([cid_u, s, pool[0]["rmsd"], pr.rmsd, pool[0]["pb"], pr.pb_valid])

    def case_vec(d):
        import numpy as np

        return np.array([sum(d[(i, s)] for s in SEEDS) / len(SEEDS) for i in ids_upper], dtype=float)

    vina = compare.case_values(baseline, ids_upper, "vina", success_pb, SEEDS)
    vec = {m: {r: case_vec(succ[m][r]) for r in rules} for m in succ}
    cov_vec = {m: case_vec(cover[m]) for m in cover}
    rep = {"payda_vaka": len(ids_upper), "payda_gorev": len(ids_upper) * len(SEEDS),
           "secim_kaydi_0dan_farkli_gorev": n_diff, "kesisim_denetimi_C0": {"karsilastirilan": cross["karsilastirilan"],
                                                                         "uymayan_sayi": len(cross["uymayan"]),
                                                                         "uymayan_ilk20": cross["uymayan"][:20]},
           "kapsam_vaka_degeri": {m: float(v.mean()) for m, v in cov_vec.items()},
           "kapsam_gorev": {m: int(sum(cover[m].values())) for m in cover}, "kural": {}}
    for m in ("pb", "rmsd"):
        for r in rules:
            d = {"vaka_degeri_orani": float(vec[m][r].mean()),
                 "basarili_gorev": int(sum(succ[m][r].values())),
                 "tohum_basina_gorev": {str(s): int(sum(succ[m][r][(i, s)] for i in ids_upper)) for s in SEEDS}}
            if m == "pb":
                d["C0_a_gore_fark_ve_ga"] = compare.paired_bootstrap(vec[m][r], vec[m]["C0"]) if r != "C0" else None
                d["vina_ya_gore_fark_ve_ga"] = compare.paired_bootstrap(vec[m][r], vina)
            rep["kural"].setdefault(m, {})[r] = d
    (out / "havuz_report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")
    with (out / "havuz_vaka_degerleri.tsv").open("w", encoding="utf-8") as f:
        f.write("pdb_id\t" + "\t".join(f"{r}_pb" for r in rules) + "\tkapsam_pb\tvina\n")
        for k, i in enumerate(ids_upper):
            f.write(f"{i}\t" + "\t".join(f"{vec['pb'][r][k]:.6f}" for r in rules) + f"\t{cov_vec['pb'][k]:.6f}\t{vina[k]:.6f}\n")
    print(json.dumps({"kural_pb": {r: {"oran": v["vaka_degeri_orani"], "C0a_fark": v["C0_a_gore_fark_ve_ga"]}
                                   for r, v in rep["kural"]["pb"].items()},
                      "kapsam": rep["kapsam_vaka_degeri"], "kesisim": rep["kesisim_denetimi_C0"]}, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
