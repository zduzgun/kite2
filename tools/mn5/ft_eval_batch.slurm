#!/usr/bin/env bash
# KITE2 Plan 5 Görev 3 pilot seçimi, toplu sürüm: tek işte sırayla birkaç ağırlığı değerlendirir.
# ft_eval_array.slurm ile aynı ölçüm (dondurulmuş `select`: val_ids_ok2.txt, sigma 0,5/2/8/32, n_noise 4,
# tohum 20261201); tek farkı zamanlama. Dizi işleri acc_ehpc kuyruğunda saatlerce beklediği için eklendi;
# her ağırlık ayrı JSON'a yazılır, var olan çıktı atlanır, yani iş yeniden kuyruğa alınırsa kaldığı yerden sürer.
#
#   sbatch -A HESAP -q acc_debug --export=ALL,MN5ROOT=...,RUN=...,EVAL=...,CACHE=...,CASES=...,SPECS="T1:1 T2:base" \
#     tools/mn5/ft_eval_batch.slurm
#   SPECS ögesi FORMÜLASYON:AĞIRLIK; ağırlık "base" ya da pilot görev numarası (0 ile 7).
#
#SBATCH --job-name=kite2_sec2
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=20
#SBATCH --time=02:00:00
#SBATCH --output=%x_%j.out
set -uo pipefail

MN5ROOT="${MN5ROOT:?}"
CODE="$MN5ROOT/KITE2"
RUN="${RUN:?pilot kosularinin koku}"
EVAL="${EVAL:?degerlendirme ciktilarinin koku}"
CACHE="${CACHE:?govde onbellegi}"
CASES="${CASES:?acilmis vaka klasoru}"
SPECS="${SPECS:?FORM:AGIRLIK listesi}"

PY="$HOME/kite2_wsl/boltz_venv/bin/python"
cd "$CODE"
export PYTHONPATH=src:tools
export CC="${CC:-$(command -v gcc)}"
mkdir -p "$EVAL"
RC=0
# SEEDS (bosluklu liste, varsayilan dondurulmus 20261201): gurultu kontrolu icin; varsayilan disindaki tohumlarda cikti ve
# makbuz adlari "_s<tohum>" son eki alir, boylece dondurulmus secim ciktilari ve adlari degismez.
SEEDS="${SEEDS:-20261201}"
for SEED in $SEEDS; do
for SPEC in $SPECS; do
  FORM="${SPEC%%:*}"; T="${SPEC##*:}"
  if [ "$T" = "base" ]; then NAME=base; W=base; else NAME="task_$T"; W="$RUN/work/task_$T/weights"; fi
  SUF=""; [ "$SEED" != "20261201" ] && SUF="_s${SEED}"
  OUT="$EVAL/eval_${FORM}_${NAME}${SUF}.json"
  if [ -s "$OUT" ]; then echo "ATLANDI $SPEC tohum $SEED (cikti var)"; continue; fi
  { echo "spec $SPEC form $FORM weights $NAME seed $SEED host $(hostname) is $SLURM_JOB_ID"
    echo "git $(cat SYNC.json)"; sha256sum tools/ft_eval.py; } >> "$EVAL/receipt_eval_${FORM}_${NAME}${SUF}.txt"
  "$PY" tools/ft_eval.py --ids artifacts/20261028T175549Z_ft_frame_scan/val_ids_ok2.txt \
    --cases "$CASES" --cache "$CACHE" --targets artifacts/20261028T122236Z_ft_data/targets.npz \
    --weights "$W" --formulation "$FORM" --sigmas 0.5,2.0,8.0,32.0 --n-noise 4 --seed "$SEED" --out "$OUT"
  R=$?
  echo "spec $SPEC tohum $SEED cikis $R $(date -u +%FT%TZ)" >> "$EVAL/receipt_eval_${FORM}_${NAME}${SUF}.txt"
  [ "$R" -eq 0 ] || RC=$R
done
done
exit $RC
