"""Nihai küme (holdout) MN5 parça koşucusu (boltz_venv; ACC düğümünde tek GPU işi).

Dondurulmuş protokolü (`protocol_freeze_final.json`, ADR-K2-24) uygular: motor `kite2_v1` (configs/kite2_v1.json),
tohumlar 20261201/20261202/20261203, her görev ayrı süreç (`python -m kite2.engine.cli dock`). Dondurulmuş koşucudaki
`kite2_run.dock_cmd` ve `kite2_run.run_task` DEĞİŞTİRİLMEDEN içe aktarılır (900 s görev zaman aşımı, aynı komut). Farklar
yalnız organizasyon: bu parçanın vakaları (dev yerine holdout listesi), yeniden başlatılabilirlik (biten görev atlanır),
yük denetiminin olmaması (düğüm GPU başına paylaşımlıdır) ve süre bütçesi. Hız ölçümü değildir (G-HIZ yalnız dizüstünde).

Önce ön denetim, holdout vakasına dokunmadan:
  1. dondurulmuş dosyaların SHA256'sı (src, configs, tools, splits, third_party; docs ve baselines MN5'e aktarılmaz),
  2. hızlı yükleme önbelleğinin tam SHA256 denetimi,
  3. DEV vakası (`--preflight-id`, tohum 20261201) üzerinde uçtan uca bir koşu: durum ok ve poses.sdf olmalı.
Bunlardan biri tutmazsa holdout görevi başlamaz (çıkış 3). Ardından tohum-önce sırayla (önce 20261201'in bütün vakaları)
görevler koşulur; sonuç dizini görevin `result.json`'u varsa BİTMİŞ sayılır ve yeniden koşulmaz (çöken ya da zaman aşımına
uğrayan görev de paydada başarısızdır; sessizce yeniden denenmez). `result.json`'u olmayan yarım dizin silinip yeniden
koşulur. Art arda 5 görevde "bilimsel olmayan" durum (ok, E_NO_VALID_SAMPLE ve E_INPUT_MISSING dışında) görülürse ortam
bozuk sayılır: o 5 görev `quarantine/` altına taşınır (bitmiş sayılmaz) ve iş durur (çıkış 4).

Çıkış kodları: 0 hepsi bitti, 10 süre bütçesi doldu (kalanlar için aynı komut yeniden koşulur), 3 ön denetim, 4 ortam bozuk.

  holdout_shard.py --shard-ids S.txt --cases DIR --freeze protocol_freeze_final.json --out DIR [--stop-after-s 9800]
"""
import argparse
import hashlib
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import time
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools")]

import boltz_profile as bp  # noqa: E402
import kite2_run as kr  # noqa: E402  (dondurulmuş koşucu: dock_cmd, run_task)

SEEDS = (20261201, 20261202, 20261203)
CONFIG = ROOT / "configs/kite2_v1.json"
FROZEN_PREFIXES = ("src/", "configs/", "tools/", "splits/", "third_party/")
SCIENTIFIC = {"ok", "E_NO_VALID_SAMPLE", "E_INPUT_MISSING"}
STREAK = 5
_STOP = {"flag": False}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def verify_frozen(freeze: dict, root: Path) -> dict:
    """Dondurulmuş SHA256'lar; ön ekleri burada olması gereken dosya eksik ya da farklıysa hata listesine girer."""
    bad, skipped, ok = [], [], 0
    for rel, want in freeze["frozen_sha256"].items():
        p = root / rel
        if not p.is_file():
            (bad if rel.startswith(FROZEN_PREFIXES) else skipped).append(rel)
        elif sha256(p) != want:
            bad.append(rel)
        else:
            ok += 1
    return {"ok": ok, "bad": bad, "not_transferred": skipped}


def gpu_info() -> str:
    try:
        return subprocess.run(["nvidia-smi", "--query-gpu=name,driver_version,memory.total,compute_cap",
                               "--format=csv,noheader"], capture_output=True, text=True, timeout=60).stdout.strip()
    except Exception as e:  # noqa: BLE001
        return f"nvidia-smi yok: {e}"


def torch_info(env: dict) -> str:
    r = subprocess.run([sys.executable, "-c", "import torch;print(torch.__version__, torch.version.cuda, "
                        "torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else '-')"],
                       env=env, capture_output=True, text=True, timeout=300)
    return (r.stdout or r.stderr).strip()


def on_signal(signum, _frame):
    _STOP["flag"] = True
    print(f"sinyal {signum}: yeni gorev baslatilmayacak", flush=True)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--shard-ids", required=True)
    ap.add_argument("--cases", required=True, help="acilmis girdi klasoru: <KIMLIK>/reseptor_hazirlanmis.pdb, docking_girdileri/")
    ap.add_argument("--freeze", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--preflight-id", default="10QH", help="ON DENETIM icin DEV vakasi (holdout degil)")
    ap.add_argument("--stop-after-s", type=float, default=9800.0, help="bu sureden sonra yeni gorev baslatilmaz")
    ap.add_argument("--check-only", action="store_true", help="yalniz SHA256 denetimi ve girdi varligi; GPU gerekmez")
    ap.add_argument("--preflight-only", action="store_true")
    a = ap.parse_args(argv)
    t_start = time.time()
    cases = Path(a.cases)
    out = Path(a.out)
    ids = Path(a.shard_ids).read_text(encoding="utf-8").split()
    holdout = set((ROOT / "splits/holdout_ids.txt").read_text(encoding="utf-8").split())
    dev = set((ROOT / "splits/dev_ids.txt").read_text(encoding="utf-8").split())
    if not ids or len(ids) != len(set(ids)) or not set(ids) <= holdout:
        raise SystemExit("E_PARCA: parca bos, tekrarli ya da holdout disi kimlik iceriyor")
    if a.preflight_id not in dev or a.preflight_id in holdout:
        raise SystemExit("E_ON_DENETIM: on denetim vakasi dev listesinde olmali")

    freeze = json.loads(Path(a.freeze).read_text(encoding="utf-8"))
    fz = verify_frozen(freeze, ROOT)
    print("dondurulmus SHA256:", json.dumps({k: (v if k == "ok" else v[:12]) for k, v in fz.items()}), flush=True)
    if fz["bad"]:
        raise SystemExit(f"E_DONDURMA: dondurulmus dosya farkli ya da eksik: {fz['bad'][:10]}")
    have = sum(1 for i in ids if (cases / i / "docking_girdileri/query.sdf").is_file())
    print(f"parca {len(ids)} vaka, girdisi olan {have}", flush=True)
    if a.check_only:
        return 0

    env = dict(os.environ, **bp.CHILD_ENV, PYTHONPATH=f"{ROOT / 'src'}:{ROOT / 'tools'}")
    for d in bp.CHILD_ENV.values():
        Path(d).mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    runs = out / "runs"
    runs.mkdir(exist_ok=True)
    job = os.environ.get("SLURM_JOB_ID", "yerel")
    tag = f"{job}_{os.environ.get('SLURM_ARRAY_TASK_ID', 'x')}"
    sync = ROOT / "SYNC.json"
    receipt = {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "host": socket.gethostname(), "slurm_job": job,
               "array_task": os.environ.get("SLURM_ARRAY_TASK_ID"), "gpu": gpu_info(),
               "cuda_visible": os.environ.get("CUDA_VISIBLE_DEVICES"), "torch": torch_info(env),
               "python": sys.version.split()[0], "sync_json": json.loads(sync.read_text()) if sync.is_file() else None,
               "freeze_git_head": freeze["git_head"], "frozen_check": {"ok": fz["ok"], "not_transferred": fz["not_transferred"]},
               "config_sha256": sha256(CONFIG), "shard_ids_sha256": sha256(Path(a.shard_ids)), "n_ids": len(ids),
               "seeds": list(SEEDS), "stop_after_s": a.stop_after_s,
               "runner_sha256": {"holdout_shard.py": sha256(Path(__file__)), "kite2_run.py": sha256(ROOT / "tools/kite2_run.py")},
               "packages": sorted(f"{d.metadata['Name']}=={d.version}" for d in metadata.distributions())}
    receipt["packages_sha256"] = hashlib.sha256("\n".join(receipt["packages"]).encode()).hexdigest()

    chk = subprocess.run([sys.executable, "-c", "from kite2.engine import fastload; r=fastload.verify_weight_cache(); "
                          "import json; print(json.dumps({k: v for k, v in r.items() if k != 'files'}, default=str)); "
                          "print('FILES', json.dumps({k: v['sha256'] for k, v in r['files'].items()}))"],
                         env=env, capture_output=True, text=True)
    if chk.returncode != 0:
        raise SystemExit(f"E_WEIGHT_CACHE: {chk.stderr[-600:]}")
    receipt["weight_cache"] = chk.stdout.strip().splitlines()
    (out / f"receipt_{tag}.json").write_text(json.dumps(receipt, indent=1), encoding="utf-8")
    print("makbuz yazildi; GPU:", receipt["gpu"], "| torch:", receipt["torch"], flush=True)

    # ON DENETIM: dev vakasi, holdout'a dokunmadan; sonuc okunmaz (yalniz durum ve poses.sdf varligi)
    pdest = out / "preflight" / f"{a.preflight_id}_{SEEDS[0]}_{tag}"
    if pdest.exists():
        shutil.rmtree(pdest)
    pres = kr.run_task(kr.dock_cmd(cases / a.preflight_id, CONFIG, SEEDS[0], pdest), pdest, env, kr.TIMEOUT_S)
    pj = json.loads((pdest / "result.json").read_text(encoding="utf-8"))
    print("on denetim:", json.dumps({**pres, "n_valid": pj.get("n_valid"), "timings_s": pj.get("timings_s")}), flush=True)
    if pres["status"] != "ok" or not (pdest / "poses.sdf").is_file():
        print("E_ON_DENETIM: ortam hazir degil, holdout gorevi baslatilmadi", flush=True)
        return 3
    if a.preflight_only:
        return 0

    signal.signal(signal.SIGUSR1, on_signal)
    signal.signal(signal.SIGTERM, on_signal)
    rows_path = out / f"rows_{tag}.jsonl"
    tasks = [(s, i) for s in SEEDS for i in ids]
    done = skipped = ran = 0
    counts: dict = {}
    streak: list = []
    t0 = time.time()
    with rows_path.open("a", encoding="utf-8") as rows:
        for seed, ident in tasks:
            dest = runs / f"{ident}_{seed}"
            if (dest / "result.json").is_file():
                skipped += 1
                continue
            if _STOP["flag"] or time.time() - t_start > a.stop_after_s:
                break
            if dest.exists():
                shutil.rmtree(dest)  # yarim kalmis (result.json yok): bastan
            case = cases / ident
            row = {"pdb_id": ident, "seed": seed, "no_input": not (case / kr.QUERY).is_file(), "run_dir": f"runs/{dest.name}",
                   "host": receipt["host"], "slurm_job": job}
            row.update(kr.run_task(kr.dock_cmd(case, CONFIG, seed, dest), dest, env, kr.TIMEOUT_S))
            res = json.loads((dest / "result.json").read_text(encoding="utf-8"))
            row.update(n_valid=res.get("n_valid"), timings_s=res.get("timings_s"),
                       wall_s_in_process=res.get("wall_s_in_process"), tokens=(res.get("crop") or {}).get("tokens_after"))
            rows.write(json.dumps(row) + "\n")
            rows.flush()
            ran += 1
            counts[row["status"]] = counts.get(row["status"], 0) + 1
            print(json.dumps({k: row[k] for k in ("pdb_id", "seed", "status", "rc", "wall_s")}), flush=True)
            if row["no_input"] or row["status"] in SCIENTIFIC:
                streak.clear()
            else:
                streak.append(dest)
                if len(streak) >= STREAK:
                    q = out / "quarantine"
                    q.mkdir(exist_ok=True)
                    for d in streak:
                        shutil.move(str(d), str(q / d.name))
                    print(f"E_ORTAM: art arda {STREAK} bilimsel olmayan durum; gorevler quarantine/'e tasindi, is durdu", flush=True)
                    return 4
    left = sum(1 for s, i in tasks if not (runs / f"{i}_{s}" / "result.json").is_file())
    summary = {"tag": tag, "ran": ran, "skipped_already_done": skipped, "left": left, "status_counts_this_run": counts,
               "elapsed_loop_s": round(time.time() - t0, 1), "elapsed_total_s": round(time.time() - t_start, 1),
               "complete": left == 0}
    (out / f"done_{tag}.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print("OZET", json.dumps(summary), flush=True)
    return 0 if left == 0 else 10


if __name__ == "__main__":
    sys.exit(main())
