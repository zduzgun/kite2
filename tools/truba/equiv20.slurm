#!/bin/bash
# KITE2 Plan 4 Görev 2: TRUBA eşdeğerlik koşusu (20 dev vakası, tohum 20261201, kite2_v1 çekirdeksiz).
# Kullanım ($TROOT/KITE2 içinde): sbatch tools/truba/equiv20.slurm IDS_FILE OUT_DIR
#SBATCH -J kite2_equiv20
#SBATCH -p akya-cuda
#SBATCH -N 1
#SBATCH -n 1
#SBATCH -c 10
#SBATCH --gres=gpu:1
#SBATCH -t 04:00:00
#SBATCH -o kite2_equiv20_%j.out
set -euo pipefail
IDS="${1:?IDS_FILE}"
OUT="${2:?OUT_DIR}"
cd "${SLURM_SUBMIT_DIR:?}"
export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK
mkdir -p "$(dirname "$OUT")"
nvidia-smi --query-gpu=name,memory.total,driver_version,compute_cap --format=csv > "$OUT.gpu.csv"
hostname >> "$OUT.gpu.csv"
# Doğruluk koşusu; hız ölçülmez (ADR-K2-4). Paylaşımlı düğüm yükü koşuyu durdurmasın diye yük sınırı kapalı.
PYTHONPATH=src:tools ~/kite2_wsl/boltz_venv/bin/python tools/kite2_run.py --ids "$IDS" \
  --config configs/kite2_v1_nokernels.json --seed 20261201 --out "$OUT" --max-load 1000000
echo "RUN_EXIT=$?"
