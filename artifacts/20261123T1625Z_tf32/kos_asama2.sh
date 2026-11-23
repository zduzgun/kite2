#!/usr/bin/env bash
# TF32 ön kaydı, aşama 2: dev 228 doğruluk koşusu (yalnız aşama 1 hız kapısı geçtiyse). Kol T = configs/kite2_v1_hizli_tf32.json, tohum 20261201.
set -uo pipefail
P=/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2
E=~/kite2_wsl
SEED=20261201
TAG=20261123T1625Z
BASE=artifacts/${TAG}_tf32
A_ROWS=artifacts/20261022T065252Z_dev_gate_kite2_v1/report_s20261201/rows_kite2_v1.tsv
cd "$P" || exit 1
export XDG_CACHE_HOME=$E/cache/xdg TORCH_HOME=$E/cache/torch TRITON_CACHE_DIR=$E/cache/triton BOLTZ_CACHE=$E/cache/boltz CUDA_CACHE_PATH=$E/cache/nv
$E/eval_venv/bin/python -I -c "import json,sys; sys.exit(0 if json.load(open('$BASE/asama1_sonuc.json'))['hiz_kapisi_gecti'] else 1)" || { echo "DUR: asama 1 hiz kapisi gecmedi ya da yok"; exit 10; }
if pgrep -f 'boltz predict|gnina-1.3.3/gnina|kite2.engine|startup_probe|kite2_run|speed_profile|pytest|ranker_train|pool_labels|ft_eval|ft_train|dev_features_run' >/dev/null; then echo "HATA: baska kosu var"; exit 9; fi
[ -z "$(git status --porcelain -- src tools configs splits)" ] || { echo "HATA: commitlenmemis degisiklik var"; exit 7; }
git rev-parse HEAD > "$BASE/git_head_asama2.txt"
sha256sum configs/kite2_v1_hizli_tf32.json splits/dev_ids.txt tools/kite2_run.py tools/pilot_report.py "$A_ROWS" "$BASE/tf32_degerlendir.py" "$0" > "$BASE/sha256_asama2.txt"
quiet=0
while [ $quiet -lt 3 ]; do
  l=$(cut -d' ' -f1 /proc/loadavg)
  if awk -v l="$l" 'BEGIN{exit !(l < 1.0)}'; then quiet=$((quiet+1)); else quiet=0; fi
  sleep 30
done
R="$BASE/${TAG}_a2_t_run"
echo "== asama 2 basladi $(date -u +%H:%M:%S) yuk $(cut -d' ' -f1 /proc/loadavg)"
PYTHONPATH=src:tools $E/boltz_venv/bin/python tools/kite2_run.py --ids splits/dev_ids.txt --config configs/kite2_v1_hizli_tf32.json \
  --seed $SEED --out "$R" > "$BASE/run_a2_t.log" 2>&1
echo "RUN_A2_EXIT=$? $(date -u +%H:%M:%S)"
$E/eval_venv/bin/python -I tools/pilot_report.py --runs "$R" --arms kite2_v1_hizli_tf32 --out "$BASE/report_t" > "$BASE/report_t.log" 2>&1
echo "REPORT_EXIT=$? $(date -u +%H:%M:%S)"
$E/eval_venv/bin/python -I "$BASE/tf32_degerlendir.py" --a "$A_ROWS" --t "$BASE/report_t/rows_kite2_v1_hizli_tf32.tsv" --t-run "$R" \
  --out "$BASE/asama2_sonuc.json" | tee "$BASE/asama2_cikti.txt"
echo "DEGERLENDIR_EXIT=$?"
echo BITTI
