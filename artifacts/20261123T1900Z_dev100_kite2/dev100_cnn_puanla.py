"""DEV100 CNN bakisi, adim 1: kosunun poses.sdf kayitlarini Apex urun ikilisiyle puanla (ONKAYIT.md). cnn_puanla.py uyarlamasi.

Kristal ligand, RMSD ve PB bu adimda OKUNMAZ. Girdi: P1 kosu klasoru (rows.jsonl ve <ID>_<tohum>/poses.sdf).
Cikti: puanlar.json: vaka -> {"n", "kind", "chemplp", "scores"}; scores = kayit basina uc modelin skoru.
Alici: vaka klasorundeki reseptor_hazirlanmis.pdb (--cases); poz ikilisi: Apex teslimatinin linux-x86_64/kite3 (salt okunur).
Poz kayitlari olduklari gibi (agir atomlu, hidrojen eklenmeden) puanlanir; 22.11.2026 birlesik secim calismasiyla ayni yol.

  dev100_cnn_puanla.py --run RUN_DIR --cases CASES_DIR --work DIR --out puanlar.json [--workers N] [--limit N] [--repeat K]
"""
import argparse
import json
import re
import shutil
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent  # KITE_project
DELIV = ROOT / "KITE3_PRODUCT/deliveries"
DUAL = DELIV / "apex-truba-dual-fbench-20261120"
BIN = DUAL / "linux-x86_64/kite3"
MODELS = ("dense_1_3", "dense_1_3_PT_KD_3", "crossdock_default2018_KD_4")


def prop(block: str, name: str):
    m = re.search(r"> *<%s>[^\n]*\n([^\n]*)\n" % re.escape(name), block)
    return m.group(1).strip() if m else None


def run_case(args):
    cid, run_dir, work, cases = args
    cdir = Path(work) / cid
    cdir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(Path(cases) / cid / "reseptor_hazirlanmis.pdb", cdir / "receptor.pdb")
    text = (Path(run_dir) / "poses.sdf").read_bytes()
    shutil.copyfile(Path(run_dir) / "poses.sdf", cdir / "in.sdf")
    blocks = [b for b in text.decode("utf-8").split("$$$$") if b.strip()]
    out = subprocess.check_output([str(BIN), "score-reference", "receptor.pdb", "in.sdf", cid], cwd=cdir)
    poses = json.loads(out)["cases"][0]["poses"]
    assert len(poses) == len(blocks), (cid, len(poses), len(blocks))
    return cid, {
        "n": len(blocks),
        "kind": [prop(b, "KITE2_KIND") for b in blocks],
        "chemplp": [prop(b, "KITE2_CHEMPLP") for b in blocks],
        "scores": [p["scores"] for p in poses],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--cases", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--repeat", type=int, default=8, help="belirlenimcilik denetimi: ilk K vaka ikinci kez puanlanir")
    a = ap.parse_args()
    rows = [json.loads(l) for l in (Path(a.run) / "rows.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    tasks, not_in_panel, no_poses = [], [], []
    for r in rows:
        cid = r["pdb_id"].lower()
        if r.get("status") != "ok":
            continue
        if not (Path(a.cases) / cid / "reseptor_hazirlanmis.pdb").is_file():
            not_in_panel.append(cid)
        elif not (Path(r["run_dir"]) / "poses.sdf").is_file():
            no_poses.append(cid)
        else:
            tasks.append((cid, r["run_dir"], a.work, a.cases))
    tasks.sort()
    if a.limit:
        tasks = tasks[:a.limit]
    print(f"vaka {len(tasks)} (panelde olmayan {len(not_in_panel)}, poses.sdf yok {len(no_poses)})", flush=True)
    cases = {}
    with ProcessPoolExecutor(a.workers) as ex:
        for n, (cid, res) in enumerate(ex.map(run_case, tasks), 1):
            cases[cid] = res
            if n % 20 == 0:
                print(f"  {n}/{len(tasks)}", flush=True)
    diffs = []
    for cid, run_dir, work, case_root in tasks[:a.repeat]:
        _, res2 = run_case((cid, run_dir, str(Path(work) / "_tekrar"), case_root))
        diffs.append(max(abs(x - y) for s1, s2 in zip(cases[cid]["scores"], res2["scores"]) for x, y in zip(s1, s2)))
    out = {"models": MODELS, "not_in_panel": not_in_panel, "no_poses": no_poses,
           "repeat_max_abs_diff": max(diffs) if diffs else None, "cases": cases}
    Path(a.out).write_text(json.dumps(out), encoding="utf-8")
    print(f"yazildi {a.out}; poz sayisi {sum(c['n'] for c in cases.values())}; tekrar farki en buyuk {out['repeat_max_abs_diff']}")


if __name__ == "__main__":
    main()
