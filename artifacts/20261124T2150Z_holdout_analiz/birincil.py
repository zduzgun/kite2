"""Nihai küme birincil değerlendirme (eval_venv; dondurulmuş kodla): G_DOGRULUK ve betimleyici dökümler.

Ölçüt ve istatistik DEĞİŞMEZ: görev başına `kite2.eval.kite2_rows.evaluate` (mapped_rmsd, PBChecker), rapor
`tools/pilot_report.summarize` (vaka değeri = tohum ortalaması, eşleşik bootstrap 10000 tekrar, tohum 20261004).
Bu dosyada yalnız birleştirme, paralel yürütme (görevler bağımsız), devam dosyası ve yazım vardır.

  PYTHONPATH=src:tools python -I birincil.py --out DIR [--rows R ...] [--workers N] [--arm kite2_v1] [--limit N]
"""
import argparse
import collections
import dataclasses
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path("/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2")
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))
WORK = Path.home() / "kite2_wsl/work/20261124T2150Z_holdout_analiz"
SEEDS = (20261201, 20261202, 20261203)
_PB = None
_META = None


def _init(meta):
    global _PB, _META
    from kite2.eval.pb import PBChecker

    _PB, _META = PBChecker(), meta


def _task(args):
    """(anahtar, r, arm) -> (anahtar, satır sözlüğü, wall) ya da (anahtar, None, hata)."""
    from kite2.eval.kite2_rows import evaluate

    key, r, arm = args
    try:
        stratum, primary = _META[r["pdb_id"]]
        row, wall = evaluate(r["pdb_id"], Path(r["run_dir"]), r["seed"], arm, ROOT / "data/bench_f/inputs" / r["pdb_id"],
                             stratum, primary, pb_checker=_PB, wall_s=r["wall_s"])
        return key, dataclasses.asdict(row), wall
    except Exception as e:  # noqa: BLE001 - hata kaydedilir, sonuç sayılmaz
        return key, None, f"{type(e).__name__}: {e}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--rows", nargs="+", default=[str(WORK / f"seed_{s}/rows.jsonl") for s in SEEDS])
    ap.add_argument("--arm", default="kite2_v1")
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--limit", type=int, default=0, help="yalnız duman denemesi için")
    ap.add_argument("--expect-cases", type=int, default=1284)
    a = ap.parse_args()

    from kite2.eval import compare
    from kite2.eval.baselines import BaselineRow, load_rows, success_pb
    from kite2.eval.kite2_rows import write_tsv
    import pilot_report

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    baseline = load_rows(pilot_report.BASELINE)
    meta = {}
    for (pdb, _arm, _seed), row in baseline.items():
        meta.setdefault(pdb, (row.stratum, row.primary_1478))
    tasks = []
    for p in a.rows:
        for line in Path(p).read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                tasks.append(((r["pdb_id"], int(r["seed"])), r))
    tasks.sort(key=lambda t: t[0])
    if a.limit:
        tasks = tasks[:a.limit]
    keys = [k for k, _ in tasks]
    if len(set(keys)) != len(keys):
        raise SystemExit("E_KOPYA_GOREV")

    done_path = out / "rows_done.jsonl"
    done = {}
    if done_path.is_file():
        for line in done_path.read_text(encoding="utf-8").splitlines():
            d = json.loads(line)
            done[(d["key"][0], d["key"][1])] = d
    todo = [(k, r, a.arm) for k, r in tasks if k not in done]
    print(f"gorev {len(tasks)}, hazir {len(done)}, yapilacak {len(todo)}", flush=True)
    errors = []
    with done_path.open("a", encoding="utf-8") as f, ProcessPoolExecutor(a.workers, initializer=_init, initargs=(meta,)) as ex:
        for n, (key, row, wall) in enumerate(ex.map(_task, todo, chunksize=4), 1):
            if row is None:
                errors.append({"gorev": list(key), "hata": wall})
                continue
            d = {"key": list(key), "row": row, "wall": wall}
            f.write(json.dumps(d) + "\n")
            done[key] = d
            if n % 200 == 0:
                f.flush()
                print(f"  {n}/{len(todo)}", flush=True)
    if errors:
        (out / "hatalar.json").write_text(json.dumps(errors, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"HATA: {len(errors)} gorev degerlendirilemedi (hatalar.json); sonuc uretilmedi", flush=True)
        return 4

    evaluated = []
    for k, r in tasks:
        d = done[k]
        row = BaselineRow(**d["row"])
        evaluated.append((row, d["wall"], r))
    write_tsv(out / f"rows_{a.arm}.tsv", [(row, wall) for row, wall, _ in evaluated])
    report = pilot_report.summarize(evaluated, a.arm, baseline)
    if report["n_cases"] != a.expect_cases and not a.limit:
        raise SystemExit(f"E_PAYDA: {report['n_cases']} != {a.expect_cases}")

    rows = {(row.pdb_id, row.arm, row.seed): row for row, _, _ in evaluated}
    ids = sorted({row.pdb_id for row, _, _ in evaluated})
    seeds = tuple(sorted({row.seed for row, _, _ in evaluated}))
    arm = a.arm
    k2 = compare.case_values(rows, ids, arm, success_pb, seeds)

    # --- önceden bildirilmiş karar: G_DOGRULUK (summarize içindeki vina karşılaştırması) ---
    vina = report["paired_same_seed"][f"{arm}-vina"]
    report["G_DOGRULUK"] = {"fark": vina["diff"], "ci95": vina["ci95"], "kite2": vina["rate_a"], "vina": vina["rate_b"],
                            "gecti": bool(vina["ci95"][0] > 0)}

    # --- betimleyici (karar vermez): diğer rakipler, girdili alt küme, katman, tohum, hata ayrışımı ---
    desc = {"diger_rakipler_eslesik": {}, "tohum_basina": {}, "katman": {}, "girdili_vakalar": {}, "gorev_ayrisimi": {}}
    for other in ("gnina", "gnina_pool", "h2", "h0", "boltz2"):
        b = compare.case_values(baseline, ids, other, success_pb, seeds)
        desc["diger_rakipler_eslesik"][other] = compare.paired_bootstrap(k2, b)
    for s in seeds:
        kk = compare.case_values(rows, ids, arm, success_pb, (s,))
        vv = compare.case_values(baseline, ids, "vina", success_pb, (s,))
        desc["tohum_basina"][str(s)] = {"kite2": float(kk.mean()), "vina": float(vv.mean()), "kite2_basarili_vaka": int(kk.sum()),
                                        "vina_basarili_vaka": int(vv.sum())}
    no_input = {k[0] for k, r in tasks if r["no_input"]}
    with_in = [i for i in ids if i not in no_input]
    kb = compare.case_values(rows, with_in, arm, success_pb, seeds)
    vb = compare.case_values(baseline, with_in, "vina", success_pb, seeds)
    desc["girdili_vakalar"] = {"n_girdili": len(with_in), "n_girdisiz": len(no_input),
                               "kite2_girdili": compare.paired_bootstrap(kb, vb),
                               "vina_girdisiz_vakalarda": float(compare.case_values(baseline, sorted(no_input), "vina", success_pb,
                                                                                   seeds).mean()) if no_input else None}
    by_stratum = collections.defaultdict(list)
    for i, v in zip(ids, k2):
        by_stratum[meta[i][0]].append(i)
    for stname, sids in sorted(by_stratum.items()):
        kk = compare.case_values(rows, sids, arm, success_pb, seeds)
        vv = compare.case_values(baseline, sids, "vina", success_pb, seeds)
        desc["katman"][stname] = {"n": len(sids), "kite2": float(kk.mean()), "vina": float(vv.mean()), "fark": float((kk - vv).mean())}
    c = collections.Counter()
    for row, _, _ in evaluated:
        if row.status != "ok":
            c[row.status] += 1
        elif row.rmsd is None:
            c["ok_rmsd_yok"] += 1
        elif not row.success_2a:
            c["ok_rmsd_2A_ustu"] += 1
        elif not row.pb_valid:
            c["ok_rmsd_2A_icinde_PB_gecersiz"] += 1
        else:
            c["basari"] += 1
    desc["gorev_ayrisimi"] = {k: v for k, v in sorted(c.items())} | {"toplam": sum(c.values())}
    report["betimleyici_karar_vermez"] = desc

    (out / "report.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    with (out / "vaka_degerleri.tsv").open("w", encoding="utf-8") as f:
        f.write("pdb_id\tkatman\tgirdisiz\tkite2\tvina\n")
        vv = compare.case_values(baseline, ids, "vina", success_pb, seeds)
        for i, x, y in zip(ids, k2, vv):
            f.write(f"{i}\t{meta[i][0]}\t{int(i in no_input)}\t{x:.6f}\t{y:.6f}\n")
    print(json.dumps({"G_DOGRULUK": report["G_DOGRULUK"], "status": report["status"], "gorev_ayrisimi": desc["gorev_ayrisimi"]},
                     indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
