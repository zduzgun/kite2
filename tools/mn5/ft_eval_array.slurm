#!/usr/bin/env bash
# KITE2 Plan 5 Görev 3 pilot seçimi: doğrulama bölmesinde gürültü giderme değerlendirmesi (dev'e BAKMADAN).
# Dondurulmuş protokolün `select` bölümü: val_ids_ok2.txt, sigma 0,5/2/8/32, n_noise 4, tohum 20261201, limit yok.
# 10 bağımsız tek GPU işi: her formülasyon için taban ve dört ağırlık.
#   K 0..4  -> T1 (0 taban, 1..4 pilot görevleri 0..3)
#   K 5..9  -> T2 (5 taban, 6..9 pilot görevleri 4..7)
#
#   sbatch -A HESAP -q QOS --array=0-9 --export=ALL,MN5ROOT=...,RUN=...,EVAL=...,CACHE=...,CASES=... \
#     tools/mn5/ft_eval_array.slurm
#
#SBATCH --job-name=kite2_sec
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=20
#SBATCH --time=06:00:00
#SBATCH --output=%x_%A_%a.out
set -uo pipefail

MN5ROOT="${MN5ROOT:?}"
CODE="$MN5ROOT/KITE2"
RUN="${RUN:?pilot kosularinin koku (task_K klasorleri)}"
EVAL="${EVAL:?degerlendirme ciktilarinin koku}"
CACHE="${CACHE:?govde onbellegi}"
CASES="${CASES:?acilmis vaka klasoru}"
K="${SLURM_ARRAY_TASK_ID:?dizi isi olarak gonderin}"

if [ "$K" -lt 5 ]; then FORM=T1; T=$((K - 1)); else FORM=T2; T=$((K - 2)); fi
if [ "$K" -eq 0 ] || [ "$K" -eq 5 ]; then NAME=base; W=base; else NAME="task_$T"; W="$RUN/work/task_$T/weights"; fi

PY="$HOME/kite2_wsl/boltz_venv/bin/python"
cd "$CODE"
export PYTHONPATH=src:tools
export CC="${CC:-$(command -v gcc)}"
mkdir -p "$EVAL"
OUT="$EVAL/eval_${FORM}_${NAME}.json"
{ echo "task $K form $FORM weights $NAME host $(hostname)"
  echo "git $(cat SYNC.json)"; sha256sum tools/ft_eval.py; } >> "$EVAL/receipt_eval_$K.txt"

"$PY" tools/ft_eval.py --ids artifacts/20261028T175549Z_ft_frame_scan/val_ids_ok2.txt \
  --cases "$CASES" --cache "$CACHE" --targets artifacts/20261028T122236Z_ft_data/targets.npz \
  --weights "$W" --formulation "$FORM" --sigmas 0.5,2.0,8.0,32.0 --n-noise 4 --seed 20261201 --out "$OUT"
RC=$?
echo "task $K cikis $RC $(date -u +%FT%TZ)" >> "$EVAL/receipt_eval_$K.txt"
exit $RC
