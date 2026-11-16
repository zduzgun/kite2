#!/usr/bin/env bash
# KITE2 Plan 5 Görev 3 pilot eğitimi: 8 bağımsız tek GPU'lu iş (T1, T2 x dört ayar; tools/ft_pilot_gate.py grid-args).
# TASLAK (A7, 28.10.2026): MN5'te hiç koşturulmadı. Hesap, QOS ve bölüm adları probe_mn5.sh sonrası doldurulur.
# Pilot koşuları birbirinden bağımsızdır; DDP gerekmez, ölçekleme işler arasıdır (2 ACC düğümü x 4 GPU).
#
# Kesinti ve süre sınırı (A3): ft_train.py --max-minutes ile süre bitmeden kontrol noktası yazar ve 75 ile çıkar;
# SLURM ayrıca bitişten 10 dk önce SIGUSR1 gönderir (--signal). 75 ile çıkan görev kendini yeniden kuyruğa alır ve
# --resume ile sürer (kontrol noktası yoksa baştan). İmza değişmişse ft_train.py devamı reddeder.
#
#   sbatch -A HESAP -q QOS --array=0-7 --export=ALL,MN5ROOT=...,FREEZE=...,STEPS=...,RUN=...,CACHE=...,CASES=... \
#     tools/mn5/ft_pilot_array.slurm
# Hesap, QOS ve bölüm gönderim komutunda verilir (dosyada sabit değil; aynı dosya TRUBA provasında da koşar).
#
#SBATCH --job-name=kite2_pilot
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=20
#SBATCH --time=24:00:00
#SBATCH --signal=B:USR1@600
#SBATCH --requeue
#SBATCH --output=%x_%A_%a.out
set -uo pipefail

MN5ROOT="${MN5ROOT:?}"
CODE="$MN5ROOT/KITE2"
FREEZE="${FREEZE:?protocol_freeze.json yolu}"
STEPS="${STEPS:?olculen adim suresinden (protocol_freeze.json train.steps_rule)}"
RUN="${RUN:?ciktilarin koku, ornek: $CODE/artifacts/<damga>_pilot}"
CACHE="${CACHE:?govde onbellegi}"
CASES="${CASES:?acilmis vaka klasoru}"
K="${SLURM_ARRAY_TASK_ID:?dizi isi olarak gonderin}"
LIMIT_MIN="${LIMIT_MIN:-1380}"  # 24 sa - 60 dk pay: kontrol noktası yazımı ve çıkış için

PY="$HOME/kite2_wsl/boltz_venv/bin/python"
cd "$CODE"
export PYTHONPATH=src:tools
# Triton çekirdek başlatıcısı C derleyicisi ister; MN5'te sistem gcc'si (B2 duman işi, 16.11.2026).
export CC="${CC:-$(command -v gcc)}"
ARGS=$("$PY" tools/ft_pilot_gate.py grid-args --freeze "$FREEZE" --task "$K")
OUT="$RUN/task_$K"
WORK="$RUN/work/task_$K"
mkdir -p "$RUN/work"
{ echo "task $K host $(hostname) gpu $(nvidia-smi --query-gpu=name,driver_version --format=csv,noheader | head -1)"
  echo "git $(cat SYNC.json)"; echo "args $ARGS --steps $STEPS"; sha256sum tools/ft_train.py "$FREEZE"; } \
  >> "$RUN/receipt_task_$K.txt"

"$PY" tools/ft_train.py $ARGS --steps "$STEPS" --cases "$CASES" --cache "$CACHE" \
  --targets artifacts/20261028T122236Z_ft_data/targets.npz --out "$OUT" --work "$WORK" \
  --ckpt-every 500 --resume --max-minutes "$LIMIT_MIN" &
PID=$!
trap 'kill -USR1 $PID 2>/dev/null' USR1  # SLURM sinyalini eğitime ilet: kontrol noktası ve 75
wait $PID; RC=$?
[ $RC -gt 128 ] && { wait $PID; RC=$?; }  # trap wait'i böldüyse asıl çıkışı bekle
echo "task $K cikis $RC $(date -u +%FT%TZ)" >> "$RUN/receipt_task_$K.txt"
if [ $RC -eq 75 ]; then
  scontrol requeue "${SLURM_ARRAY_JOB_ID}_${K}"
fi
exit $RC
