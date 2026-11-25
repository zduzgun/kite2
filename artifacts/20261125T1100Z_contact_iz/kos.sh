#!/usr/bin/env bash
# Contact guidance izi: kos.sh [oznitelik|tam]  (oznitelik: yalnız bölüm 1, GPU yok; tam: bölüm 1 ve 2, 2 dev vakası)
set -uo pipefail
P=/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2
E=~/kite2_wsl
TAG=20261125T1100Z
BASE=artifacts/${TAG}_contact_iz
MODE=${1:-tam}
cd "$P" || exit 1
export XDG_CACHE_HOME=$E/cache/xdg TORCH_HOME=$E/cache/torch TRITON_CACHE_DIR=$E/cache/triton BOLTZ_CACHE=$E/cache/boltz CUDA_CACHE_PATH=$E/cache/nv
if pgrep -f 'boltz predict|gnina-1.3.3/gnina|kite2.engine|startup_probe|kite2_run|hiz_kos|speed_profile|pytest|ranker_train|pool_labels|ft_eval|ft_train|dev_features_run|holdout_shard' >/dev/null; then echo "HATA: baska kosu var"; exit 9; fi
[ -z "$(git status --porcelain -- src tools configs splits)" ] || { echo "HATA: commitlenmemis degisiklik var (src tools configs splits)"; exit 7; }
git rev-parse HEAD > "$BASE/git_head_${MODE}.txt"
sha256sum configs/kite2_v1.json "$BASE/contact_iz.py" "$0" > "$BASE/sha256_${MODE}.txt"
if [ "$MODE" = "oznitelik" ]; then
  PYTHONPATH=src:tools $E/boltz_venv/bin/python "$BASE/contact_iz.py" --cases 10QH --out "$BASE/oznitelik" --no-gpu
else
  PYTHONPATH=src:tools $E/boltz_venv/bin/python "$BASE/contact_iz.py" --cases 10QH 10QV --out "$BASE/tam"
fi
echo "EXIT=$?"
