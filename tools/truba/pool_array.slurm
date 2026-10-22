#!/bin/bash
# KITE2 Plan 4 Görev 3: PDBbind eğitim havuzu üretimi, TRUBA iş dizisi (dizi öğesi başına 1 GPU, bir parça).
# Yalnız Görev 2 eşdeğerliği geçtikten sonra gönderilir. Model öğe başına bir kez yüklenir; parça içinde iki tohum
# sırayla. Kesilen öğe aynı komutla yeniden gönderilirse kayıtlı görevleri atlar.
# Kullanım ($TROOT/KITE2 içinde):
#   sbatch --array=0-N-1 tools/truba/pool_array.slurm CASES_DIR IDS_FILE OUT_DIR N
#SBATCH -J kite2_pool
#SBATCH -p akya-cuda
#SBATCH -N 1
#SBATCH -n 1
#SBATCH -c 10
#SBATCH --gres=gpu:1
#SBATCH -t 3-00:00:00
#SBATCH -o logs/kite2_pool_%A_%a.out
set -euo pipefail
CASES="${1:?CASES_DIR}"
IDS="${2:?IDS_FILE}"
OUT="${3:?OUT_DIR}"
N="${4:?N_SHARDS}"
cd "${SLURM_SUBMIT_DIR:?}"
export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK
nvidia-smi --query-gpu=name,driver_version --format=csv,noheader
for SEED in 20261101 20261102; do
  PYTHONPATH=src:tools ~/kite2_wsl/boltz_venv/bin/python tools/pool_run.py --cases "$CASES" --ids "$IDS" \
    --config configs/kite2_v1_nokernels.json --seed "$SEED" --out "$OUT/s$SEED" --shard "$SLURM_ARRAY_TASK_ID/$N"
done
echo "OGE_BITTI $SLURM_ARRAY_TASK_ID"
