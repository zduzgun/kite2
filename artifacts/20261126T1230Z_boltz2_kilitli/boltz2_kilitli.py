"""Kilitli kümede (1284 vaka x 3 tohum) saklı BENCH_F Boltz-2 pozlarının KITE2 değerlendiricisiyle yeniden değerlendirilmesi.

ON KAYIT: ONKAYIT.md (bu klasör). Yeni docking ve yeni Boltz-2 tahmini yoktur; yalnız CPU.
Ağır işi `tools/boltz2_reeval.evaluate` yapar (değişmez); bu betik yalnız
  - Kayıt 24 fosfor kuralını açar (E.KAYIT24 = True),
  - PoseBusters'ı birincil olarak HAZIRLANMIŞ reseptöre karşı koşturur (diğer kollarla aynı alıcı),
    ve Boltz-2'nin kendi tahmin ettiği proteine karşı sonucu duyarlılık olarak yanına yazar,
  - görevleri işlemlere böler ve tek TSV yazar.

  PYTHONPATH=src:tools ~/kite2_wsl/eval_venv/bin/python -I artifacts/20261126T1230Z_boltz2_kilitli/boltz2_kilitli.py \
      --ids splits/holdout_ids.txt --work ~/kite2_wsl/work/20261126T1230Z_boltz2_kilitli --out OUT.tsv --workers 24
"""
import argparse
import csv
import multiprocessing as mp
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools")]

import boltz2_reeval as R  # noqa: E402
import boltz_api_eval as E  # noqa: E402

SEEDS = ("20261201", "20261202", "20261203")
COLUMNS = ("pdb_id", "katman", "birincil_1478", "tohum", "dondurulmus_durum", "bag_kaynagi", "skor",
           "sym_durum", "sym_rmsd", "sym_pb_hazirlanmis", "sym_pb_tahmin", "sym_pocket_ca",
           "fixed_durum", "fixed_rmsd", "fixed_pb_hazirlanmis", "fixed_pb_tahmin", "fixed_pocket_ca")

_SIDE = {}
_PB = None
_ORIG_PB = E._pb


def _pb_prepared(st, mol, prot_chains, pb, protein_out):
    """Birincil: hazırlanmış reseptör. Duyarlılık: tahmin edilen protein (özgün `_pb`)."""
    stem, tag = protein_out.name.split(".")[0], protein_out.name.split(".")[1]  # <PDB>_<tohum>.<tag>.pdb
    pdb_id, seed = stem.split("_")
    predicted = bool(_ORIG_PB(st, mol, prot_chains, pb, protein_out))
    _SIDE[(pdb_id, seed, tag)] = predicted
    return bool(pb.valid(mol, E.INPUTS / pdb_id / "reseptor_hazirlanmis.pdb"))


def _init(work):
    global _PB
    from rdkit import RDLogger
    from kite2.eval.pb import PBChecker
    RDLogger.DisableLog("rdApp.*")
    E.KAYIT24 = True
    E._pb = _pb_prepared
    _PB = PBChecker()
    Path(work).mkdir(parents=True, exist_ok=True)


def _task(job):
    pdb_id, seed, work, frozen = job
    _SIDE.clear()
    try:
        if not (E.INPUTS / pdb_id / "boltz_girdi.yaml").is_file():
            both = {"sym": {"status": "E_NO_BOLTZ_INPUT"}}
        else:
            try:
                both = R.evaluate(pdb_id, seed, _PB, Path(work))
            except E.EvalFailure as e:
                both = {"sym": {"status": e.code}}
            if "sym" not in both:
                both = {"sym": both}
    except Exception as e:  # beklenmeyen hata görevi düşürmez, nedeniyle kaydedilir
        both = {"sym": {"status": "E_EXC_" + type(e).__name__}}
    both.setdefault("fixed", both["sym"])
    row = {"pdb_id": pdb_id, "katman": frozen["katman"], "birincil_1478": frozen["birincil_1478"], "tohum": seed,
           "dondurulmus_durum": frozen["durum"], "bag_kaynagi": both["sym"].get("bag", ""),
           "skor": "" if both["sym"].get("score") is None else f"{both['sym']['score']:.4f}"}
    for tag in ("sym", "fixed"):
        r = both[tag]
        ok = r["status"] == "ok"
        row[f"{tag}_durum"] = r["status"]
        row[f"{tag}_rmsd"] = "" if not ok or r.get("rmsd") is None else f"{r['rmsd']:.4f}"
        row[f"{tag}_pb_hazirlanmis"] = int(bool(ok and r.get("pb")))
        # `sym`, sabit eşlemeyle aynıysa PB yalnız `fixed` için koşar; sonuç ortaktır
        side = _SIDE.get((pdb_id, seed, tag), _SIDE.get((pdb_id, seed, "fixed"), False) if tag == "sym" else False)
        row[f"{tag}_pb_tahmin"] = int(bool(ok and side))
        row[f"{tag}_pocket_ca"] = r.get("pocket_ca", "") if ok else ""
    return row


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--ids", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--limit", type=int, default=0, help="yalnız deneme: ilk N vaka")
    a = ap.parse_args(argv)
    ids = Path(a.ids).read_text().split()
    if a.limit:
        ids = ids[: a.limit]
    frozen = {}
    with open(R.FROZEN, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["kol"] == "boltz2":
                frozen[(r["pdb_id"], r["tohum"])] = r
    jobs = [(i, s, a.work, frozen[(i, s)]) for i in ids for s in SEEDS]
    t0 = time.time()
    rows = []
    with mp.get_context("fork").Pool(a.workers, initializer=_init, initargs=(a.work,)) as pool:
        for k, row in enumerate(pool.imap(_task, jobs, chunksize=2), 1):
            rows.append(row)
            if k % 100 == 0:
                print(f"{k}/{len(jobs)} {time.time() - t0:.0f}s", flush=True)
    with open(a.out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"BITTI {len(rows)} satir {time.time() - t0:.0f}s -> {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
