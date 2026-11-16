#!/bin/bash
# KITE2 Plan 5 B2: ACC hesaplama düğümünde ortam duman işi (veri yok, eğitim yok, dev'e bakılmaz).
# Denetler: GPU ve sürücü, torch CUDA derlemesi, cuEquivariance çekirdekleri (yükleme ve model bayrağı), hızlı yükleme
# önbelleğiyle model yükleme, motor testlerinin veri gerektirmeyen kısmı. Hız ölçümü değildir (ölçümler yalnız dizüstünde).
# Kullanım ($MN5ROOT/KITE2 içinde; hesap ve QOS izlenen dosyaya yazılmaz, ADR-K2-16):
#   mkdir -p logs && sbatch -A "$MN5_ACCOUNT" -q acc_debug -t 00:30:00 tools/mn5/smoke_acc.slurm
#SBATCH -J kite2_duman
#SBATCH -N 1
#SBATCH -n 1
#SBATCH -c 20
#SBATCH --gres=gpu:1
#SBATCH -o logs/kite2_duman_%j.out
set -uo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK PYTHONPATH=src:tools
PY=$HOME/kite2_wsl/boltz_venv/bin/python
step() { echo "== $1 $(date -u +%FT%TZ)"; }
step "baslangic $(hostname)"
nvidia-smi --query-gpu=name,driver_version,memory.total,compute_cap --format=csv
cat SYNC.json; cat "$HOME/kite2_wsl/ORTAM.json"; sha256sum "$0"

step "1 torch"
"$PY" - <<'PYEOF'
import torch, sys
print("python", sys.version.split()[0], "torch", torch.__version__, "cuda", torch.version.cuda)
assert torch.cuda.is_available(), "CUDA gorunmuyor"
print("gpu", torch.cuda.get_device_name(0), torch.cuda.get_device_capability(0), "sayisi", torch.cuda.device_count())
x = torch.randn(4096, 4096, device="cuda", dtype=torch.bfloat16)
print("matmul ok", float((x @ x).float().abs().mean()) > 0)
PYEOF
echo "torch cikis $?"

step "2 cekirdek ve motor testleri"
"$PY" -m pytest tests/engine/test_kernels.py tests/engine/test_fastload.py -q -p no:cacheprovider -m "gpu or not gpu" -rs
echo "pytest (cekirdek, fastload) cikis $?"
"$PY" -m pytest tests/engine -q -p no:cacheprovider -m "not gpu" -rs
echo "pytest (motor, gpu disi) cikis $?"
step "bitti"
