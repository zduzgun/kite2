#!/usr/bin/env bash
# KITE2 Plan 5 B4 tanı doğrulaması: tek GPU'lu tek koşu, patlayan adımları atlayarak.
# B4 tanısı (artifacts/20261118T0100Z_plan5_tani/TANI.md): pilotun sekiz koşusundan yedisinde gradyan normu
# 12.449 ile 342.011 arasına çıktı ve kırpma büyüklük bilgisini silerek modeli rastgele yürüyüşe soktu.
# Bu koşu aynı ızgara ayarını `--skip-spike` ile yeniden koşar; eşiği aşan adımda optimizasyon adımı
# ve EMA güncellemesi atlanır, adım sayacı ve lr takvimi aynı kalır (veri sırası pilotla birebir).
#
# Pilotun kendisi değildir ve seçime girmez: dondurulmuş ızgara, eşik ve seçim kuralı değişmedi.
#
#   sbatch -A HESAP -q QOS --export=ALL,MN5ROOT=...,STEPS=...,RUN=...,CACHE=...,CASES=...,\
#     FORM=T2,LR=3e-5,SKIP=50,NAME=t2_lr3e-5_skip50 tools/mn5/ft_dogrulama.slurm
#   NOEMA=1 verilirse --no-ema eklenir. FREEZE=1 verilirse --freeze-massive eklenir (s kanal 259 ve 601 okuyan ağırlıklar donar).
#
#SBATCH --job-name=kite2_dog
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=20
#SBATCH --time=24:00:00
#SBATCH --signal=B:USR1@600
#SBATCH --requeue
#SBATCH --output=%x_%j.out
set -uo pipefail

MN5ROOT="${MN5ROOT:?}"
CODE="$MN5ROOT/KITE2"
STEPS="${STEPS:?pilotla ayni adim sayisi}"
RUN="${RUN:?ciktilarin koku}"
CACHE="${CACHE:?govde onbellegi}"
CASES="${CASES:?acilmis vaka klasoru}"
FORM="${FORM:?T1 ya da T2}"
LR="${LR:?ogrenme hizi}"
SKIP="${SKIP:?gradyan atlama esigi}"
NAME="${NAME:?cikti klasor adi}"
NOEMA="${NOEMA:-0}"
LIMIT_MIN="${LIMIT_MIN:-1380}"

PY="$HOME/kite2_wsl/boltz_venv/bin/python"
cd "$CODE"
export PYTHONPATH=src:tools
export CC="${CC:-$(command -v gcc)}"
OUT="$RUN/$NAME"
WORK="$RUN/work/$NAME"
mkdir -p "$RUN/work"
EXTRA=""
[ "$NOEMA" = "1" ] && EXTRA="--no-ema"
[ "${FREEZE:-0}" = "1" ] && EXTRA="$EXTRA --freeze-massive"   # B4 tanı 2 nedensellik sınaması (varsayılan kapalı)
ARGS="--formulation $FORM --lr $LR --warmup 1000 --multiplicity 32 --seed 20261201 \
--ids artifacts/20261028T175549Z_ft_frame_scan/train_ids_ok2.txt $EXTRA --skip-spike $SKIP"
{ echo "$NAME host $(hostname) gpu $(nvidia-smi --query-gpu=name,driver_version --format=csv,noheader | head -1)"
  echo "git $(cat SYNC.json)"; echo "args $ARGS --steps $STEPS"; sha256sum tools/ft_train.py; } \
  >> "$RUN/receipt_$NAME.txt"

"$PY" tools/ft_train.py $ARGS --steps "$STEPS" --cases "$CASES" --cache "$CACHE" \
  --targets artifacts/20261028T122236Z_ft_data/targets.npz --out "$OUT" --work "$WORK" \
  --ckpt-every 500 --resume --max-minutes "$LIMIT_MIN" &
PID=$!
trap 'kill -USR1 $PID 2>/dev/null' USR1
wait $PID; RC=$?
[ $RC -gt 128 ] && { wait $PID; RC=$?; }
echo "$NAME cikis $RC $(date -u +%FT%TZ)" >> "$RUN/receipt_$NAME.txt"
if [ $RC -eq 75 ]; then
  scontrol requeue "$SLURM_JOB_ID"
fi
exit $RC
