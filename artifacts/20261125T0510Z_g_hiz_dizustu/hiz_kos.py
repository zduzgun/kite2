"""G-HIZ dizüstü koşucu (boltz_venv): dondurulmuş motor `kite2_v1`, yalnız süre. RMSD, PB ve poz değerlendirmesi YOKTUR.

Dondurulmuş koşucunun parçalarını (`kite2_run.dock_cmd`, `run_task`, `_monitor`) değiştirmeden kullanır; tek fark,
`kite2_run.py` yalnız dev kimlikleri kabul ettiği için burada kimlik kümesi `--allowed holdout` (nihai küme) ya da `dev` (yalnız duman denemesi)
olarak denetlenir. Adil hız v2 düzeni: görev başına ayrı süreç, sırayla, GPU'da tek işçi, `wall_s` süreç başlangıcından çıkışa
(model yükleme dahil), 900 s zaman aşımı, 30 s aralıklı yük kaydı. Dondurulmuş dosya SHA256'ları başta denetlenir, uyuşmazlıkta durur.
Görev sonrası GPU durumu (ısı, SM saati, kısıtlama nedeni) satıra yazılır (betimleyici; görev süresine girmez).
Koşu kesilirse aynı `--out` ile yeniden başlatılınca biten görevler atlanır, kalanlar aynı sırayla sürer.

  hiz_kos.py --ids hiz_ids.txt --freeze protocol_freeze_final.json --out artifacts/<damga>_g_hiz_dizustu/koşu --allowed holdout
"""
import argparse
import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools"), str(ROOT / "tools/mn5")]

import boltz_profile as bp  # noqa: E402
import holdout_shard as hs  # noqa: E402  (yalnız verify_frozen ve sha256)
import kite2_run as kr  # noqa: E402

CONFIG = ROOT / "configs/kite2_v1.json"
SEED = 20261201


def gpu_state() -> dict:
    q = "temperature.gpu,clocks.sm,clocks.max.sm,power.draw,clocks_throttle_reasons.active,memory.used"
    try:
        out = subprocess.run(["nvidia-smi", f"--query-gpu={q}", "--format=csv,noheader,nounits"], capture_output=True,
                             text=True, timeout=30).stdout.strip()
        return dict(zip(q.split(","), [x.strip() for x in out.split(",")]))
    except Exception as e:  # noqa: BLE001
        return {"hata": str(e)}


def _tree_pids(root_pid: int, table: list) -> set:
    """`table` = [(pid, ppid, pcpu, comm)]; kök sürecin soyundakiler (kendi koşumuz: motor, ps, nvidia-smi...)."""
    kids = {root_pid}
    grew = True
    while grew:
        grew = False
        for pid, ppid, _c, _n in table:
            if ppid in kids and pid not in kids:
                kids.add(pid)
                grew = True
    return kids


def foreign_busy() -> list:
    """Süreç ağacımız DIŞINDA, `ps` dışında ve pcpu >= 25 olan süreçler (python dahil; yalnız tekrar koşusunda kullanılır)."""
    try:
        out = subprocess.run(["ps", "-eo", "pid,ppid,pcpu,comm", "--sort=-pcpu", "--no-headers"], capture_output=True,
                             text=True, timeout=30).stdout.splitlines()
        table = []
        for line in out:
            p = line.split(None, 3)
            if len(p) == 4:
                table.append((int(p[0]), int(p[1]), float(p[2]), p[3].strip()))
        mine = _tree_pids(os.getpid(), table)
        return [f"{c} {n}" for pid, _pp, c, n in table if pid not in mine and c >= 25 and n != "ps"][:6]
    except Exception as e:  # noqa: BLE001
        return [f"izleme hatasi {e}"]


def monitor_strict(stop, log):
    """kite2_run._monitor ile aynı kayıt biçimi (`top` alanı; ön kayıtlı kirli tanımı bunu okur) + süreç ağacına duyarlı `yabanci`."""
    while not stop.is_set():
        try:
            la = open("/proc/loadavg").read().split()[:3]
            top = subprocess.run(["ps", "-eo", "pcpu,comm", "--sort=-pcpu"], capture_output=True, text=True).stdout.splitlines()[1:8]
            log.append({"t": round(time.time(), 1), "load": la, "top": [x.strip() for x in top], "yabanci": foreign_busy()})
        except Exception:  # noqa: BLE001
            pass
        stop.wait(30)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--bekle-yabanci", action="store_true",
                    help="her görevden ÖNCE yabancı yük (ağaç dışı, python dahil, pcpu >= 25) varsa 15 s aralıkla bekle (görev başına en çok 1800 s)")
    ap.add_argument("--ids", required=True)
    ap.add_argument("--freeze", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--allowed", choices=("holdout", "dev"), required=True)
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--timeout", type=float, default=kr.TIMEOUT_S)
    ap.add_argument("--max-load", type=float, default=2.0)
    a = ap.parse_args(argv)

    ids = Path(a.ids).read_text(encoding="utf-8").split()
    allowed = set((ROOT / "splits/holdout_ids.txt").read_text(encoding="utf-8").split()) if a.allowed == "holdout" \
        else set(bp.dev_ids())
    if not ids or len(set(ids)) != len(ids) or not set(ids) <= allowed:
        raise SystemExit(f"E_KIMLIK: liste bos, kopyali ya da {a.allowed} disi kimlik iceriyor")
    freeze = json.loads(Path(a.freeze).read_text(encoding="utf-8"))
    fz = hs.verify_frozen(freeze, ROOT)
    if fz["bad"]:
        raise SystemExit(f"E_DONDURMA: {fz['bad'][:10]}")

    out = Path(a.out)
    resume = (out / "rows.jsonl").is_file()
    out.mkdir(parents=True, exist_ok=True)
    work = bp.ENVROOT / "work" / out.parent.name / out.name
    env = dict(os.environ, **bp.CHILD_ENV, PYTHONPATH=f"{ROOT / 'src'}:{ROOT / 'tools'}")
    for d in bp.CHILD_ENV.values():
        Path(d).mkdir(parents=True, exist_ok=True)

    la1 = float(open("/proc/loadavg").read().split()[0])
    pre = subprocess.run(["ps", "-eo", "pcpu,etime,cmd", "--sort=-pcpu"], capture_output=True, text=True).stdout.splitlines()[:15]
    info = {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "ids_file": a.ids, "ids_sha256": hs.sha256(Path(a.ids)),
            "n": len(ids), "allowed": a.allowed, "config": str(CONFIG), "config_sha256": hs.sha256(CONFIG), "seed": a.seed,
            "timeout_s": a.timeout, "load1_start": la1, "ps_start": pre, "python": sys.executable, "work": str(work),
            "frozen_check": {"ok": fz["ok"], "not_transferred": fz["not_transferred"]}, "freeze_git_head": freeze["git_head"],
            "git_head": subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
            "gpu_start": gpu_state(), "resume": resume, "harness_sha256": hs.sha256(Path(__file__)),
            "kite2_run_sha256": hs.sha256(Path(kr.__file__)),
            "engine_sha256": {str(f.relative_to(ROOT)): hs.sha256(f) for f in sorted((ROOT / "src/kite2/engine").glob("*.py"))}}
    (out / ("run_devam.json" if resume else "run.json")).write_text(json.dumps(info, indent=1), encoding="utf-8")
    if la1 > a.max_load:
        raise SystemExit(f"E_MAKINE_MESGUL: yuk {la1}")
    check = subprocess.run([sys.executable, "-c", "from kite2.engine import fastload; fastload.verify_weight_cache()"], env=env,
                           capture_output=True, text=True)
    if check.returncode != 0:
        raise SystemExit(f"E_WEIGHT_CACHE: {check.stderr[-500:]}")

    done = set()
    if resume:
        done = {json.loads(l)["pdb_id"] for l in (out / "rows.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()}
    load_log, stop = [], threading.Event()
    if resume and (out / "load_log.json").is_file():
        load_log = json.loads((out / "load_log.json").read_text(encoding="utf-8"))
    th = threading.Thread(target=monitor_strict if a.bekle_yabanci else kr._monitor, args=(stop, load_log), daemon=True)
    th.start()
    t0 = time.time()
    with (out / "rows.jsonl").open("a", encoding="utf-8") as f:
        for ident in ids:
            if ident in done:
                continue
            case = bp.INPUTS / ident
            dest = work / f"{ident}_{a.seed}"
            row = {"pdb_id": ident, "seed": a.seed, "no_input": not (case / kr.QUERY).is_file(), "run_dir": str(dest)}
            if a.bekle_yabanci:
                waited, seen = 0.0, []
                t_w = time.time()
                while time.time() - t_w < 1800:
                    busy = foreign_busy()
                    if not busy:
                        break
                    seen = busy
                    time.sleep(15)
                waited = round(time.time() - t_w, 1)
                row.update(bekleme_s=waited if waited >= 1.0 else 0.0, bekleme_yabanci=seen if waited >= 1.0 else [])
            row.update(kr.run_task(kr.dock_cmd(case, CONFIG, a.seed, dest), dest, env, a.timeout))
            res = json.loads((dest / "result.json").read_text(encoding="utf-8"))
            row.update(n_valid=res.get("n_valid"), timings_s=res.get("timings_s"), wall_s_in_process=res.get("wall_s_in_process"),
                       tokens=(res.get("crop") or {}).get("tokens_after"), gpu_after=gpu_state())
            f.write(json.dumps(row) + "\n")
            f.flush()
            (out / "load_log.json").write_text(json.dumps(list(load_log)), encoding="utf-8")
            print(json.dumps({k: row[k] for k in ("pdb_id", "status", "rc", "wall_s")}), flush=True)
    stop.set()
    th.join(timeout=5)
    (out / "load_log.json").write_text(json.dumps(load_log), encoding="utf-8")
    (out / "done.json").write_text(json.dumps({"total_s": round(time.time() - t0, 1)}), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
