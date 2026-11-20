#!/usr/bin/env bash
# KITE2 Plan 5 B4 tanı 2, bölüm B: gradyan sondası (eğitim yok, ağırlık yazılmaz).
# `tools/ft_gradprobe.py`: taban ve patlayan iki kontrol noktasının ham parametreleriyle, aynı sabit örneklerde
# bf16 / s_fp32 / fp32 kiplerinde gradyan normu. Karar ölçütü: artifacts/20261120T150000Z_plan5_tani2/TANI2.md bölüm 7.
#
#   sbatch -A HESAP -p acc -q acc_debug -t 01:00:00 --export=ALL,MN5ROOT=...,PILOT=...,DOG=...,OUT=...,CACHE=...,CASES=... \
#     tools/mn5/ft_gradprobe.slurm
#   PILOT: pilot koşularının kökü (work/task_4/ckpt/last.pt); DOG: atlamalı doğrulama koşusunun kökü.
#
#SBATCH --job-name=kite2_sonda
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=20
#SBATCH --time=01:00:00
#SBATCH --output=%x_%j.out
set -uo pipefail

MN5ROOT="${MN5ROOT:?}"
CODE="$MN5ROOT/KITE2"
PILOT="${PILOT:?pilot koşularının kökü}"
DOG="${DOG:?doğrulama koşusunun kökü}"
OUT="${OUT:?çıktı klasörü}"
CACHE="${CACHE:?gövde önbelleği}"
CASES="${CASES:?açılmış vaka klasörü}"
N="${N:-24}"

PY="$HOME/kite2_wsl/boltz_venv/bin/python"
cd "$CODE"
export PYTHONPATH=src:tools
export CC="${CC:-$(command -v gcc)}"
mkdir -p "$OUT"
{ echo "host $(hostname) gpu $(nvidia-smi --query-gpu=name,driver_version --format=csv,noheader | head -1) is $SLURM_JOB_ID"
  echo "git $(cat SYNC.json)"; sha256sum tools/ft_gradprobe.py tools/ft_train.py; } >> "$OUT/receipt.txt"
"$PY" -u tools/ft_gradprobe.py --cases "$CASES" --cache "$CACHE" --targets artifacts/20261028T122236Z_ft_data/targets.npz \
  --out "$OUT" --ids-from-ckpt "$PILOT/work/task_4/ckpt/last.pt" --n "$N" --formulation T2 --multiplicity 32 --chunk 8 \
  --states base task4="$PILOT/work/task_4/ckpt/last.pt" skip="$DOG/work/t2_lr3e-5_skip50/ckpt/last.pt"
RC=$?
echo "cikis $RC $(date -u +%FT%TZ)" >> "$OUT/receipt.txt"
exit $RC
