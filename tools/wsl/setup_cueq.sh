#!/usr/bin/env bash
# KITE2 Plan 2, Görev 10 (isteğe bağlı): Boltz-2 hızlandırılmış üçgen çekirdekleri (cuEquivariance).
# Boltz 2.2.1 `cuda` ekstrası cu12 paketlerini ister (`cuequivariance_ops_cu12>=0.5.0`, ...); boltz_venv'deki
# torch 2.14.1+cu130 olduğu için aynı paketlerin CUDA 13 yapıları kurulur. Sürümler sabit, `--no-deps`;
# eksik tek bağımlılık opt-einsum. Boltz kaynağı değişmez (`verify_boltz_base` yine geçer). Yalnız
# `use_kernels=True` ile kullanılır; varsayılan motor çekirdeksiz kalır.
# Kayıt: $PROJECT/artifacts/<damga>_cueq_env/{setup.log, packages.txt, import_check.txt}
set -euo pipefail
ENVROOT="${ENVROOT:-$HOME/kite2_wsl}"
PROJECT="${PROJECT:-/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE2}"
UV="$ENVROOT/uv/uv"
export UV_CACHE_DIR="$ENVROOT/cache/uv"
PY="$ENVROOT/boltz_venv/bin/python"
PKGS=(cuequivariance==0.13.0 cuequivariance-torch==0.13.0 cuequivariance-ops-cu13==0.13.0
      cuequivariance-ops-torch-cu13==0.13.0 opt-einsum==3.4.0)
STAMP=$(date -u +%Y%m%dT%H%M%SZ)
REC="$PROJECT/artifacts/${STAMP}_cueq_env"
mkdir -p "$REC"
{
  echo "torch: $("$PY" -c 'import torch; print(torch.__version__, torch.version.cuda)')"
  "$UV" pip install --python "$PY" --no-deps --only-binary=:all: "${PKGS[@]}"
} 2>&1 | tee "$REC/setup.log"
LIST=$("$UV" pip list --python "$PY" --format freeze)
echo "$LIST" > "$REC/packages.txt"
for spec in "${PKGS[@]}"; do
  echo "$LIST" | grep -qix "$spec" || { echo "HATA: $spec yok"; exit 3; }
done
"$PY" - <<'EOF' 2>&1 | tee "$REC/import_check.txt"
import torch
from cuequivariance_torch.primitives.triangle import triangle_attention, triangle_multiplicative_update
print("import ok; cc", torch.cuda.get_device_capability())
EOF
cd "$PROJECT" && PYTHONPATH=src:tools "$PY" -c "from kite2.engine import base; base.verify_boltz_base(); print('boltz base ok')" | tee -a "$REC/import_check.txt"
du -sh "$ENVROOT/boltz_venv" | tee -a "$REC/setup.log"
