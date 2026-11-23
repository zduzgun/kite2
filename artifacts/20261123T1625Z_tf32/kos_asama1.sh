#!/usr/bin/env bash
# TF32 ön kaydı, aşama 1: hız kapısı (kristal okunmaz). Aynı oturumda B' (TF32 yok) sonra T (TF32), 20 dev vakası, tohum 20261201, n=10.
# Koşu sırasında başka iş (ps, wsl denetimi, ağır işlem) çalıştırılmaz; yük bekleme: ardışık 3 x 30 s yük < 1,0.
set -uo pipefail
P=/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2
E=~/kite2_wsl
SEED=20261201
TAG=20261123T1625Z
BASE=artifacts/${TAG}_tf32
cd "$P" || exit 1
export XDG_CACHE_HOME=$E/cache/xdg TORCH_HOME=$E/cache/torch TRITON_CACHE_DIR=$E/cache/triton BOLTZ_CACHE=$E/cache/boltz CUDA_CACHE_PATH=$E/cache/nv
if pgrep -f 'boltz predict|gnina-1.3.3/gnina|kite2.engine|startup_probe|kite2_run|speed_profile|pytest|ranker_train|pool_labels|ft_eval|ft_train|dev_features_run' >/dev/null; then echo "HATA: baska kosu var"; exit 9; fi
[ -z "$(git status --porcelain -- src tools configs splits)" ] || { echo "HATA: commitlenmemis degisiklik var"; exit 7; }
git rev-parse HEAD > "$BASE/git_head_asama1.txt"
sha256sum configs/kite2_v1_hizli.json configs/kite2_v1_hizli_tf32.json configs/truba_equiv20_ids.txt tools/kite2_run.py src/kite2/engine/driver.py src/kite2/engine/dock.py src/kite2/engine/config.py "$0" > "$BASE/sha256_asama1.txt"
quiet=0
while [ $quiet -lt 3 ]; do
  l=$(cut -d' ' -f1 /proc/loadavg)
  if awk -v l="$l" 'BEGIN{exit !(l < 1.0)}'; then quiet=$((quiet+1)); else quiet=0; fi
  sleep 30
done
echo "yuk sakin $(date -u +%H:%M:%S)"
for V in b t; do
  if [ $V = b ]; then CFG=configs/kite2_v1_hizli.json; else CFG=configs/kite2_v1_hizli_tf32.json; fi
  R="$BASE/${TAG}_a1_${V}_run"
  echo "== $V basladi $(date -u +%H:%M:%S) yuk $(cut -d' ' -f1 /proc/loadavg)"
  PYTHONPATH=src:tools $E/boltz_venv/bin/python tools/kite2_run.py --ids configs/truba_equiv20_ids.txt --config "$CFG" \
    --seed $SEED --out "$R" > "$BASE/run_a1_${V}.log" 2>&1
  echo "RUN_${V}_EXIT=$? $(date -u +%H:%M:%S)"
done
$E/eval_venv/bin/python -I "$BASE/tf32_asama1.py" --b "$BASE/${TAG}_a1_b_run" --t "$BASE/${TAG}_a1_t_run" --out "$BASE/asama1_sonuc.json" | tee "$BASE/asama1_cikti.txt"
echo "ASAMA1_EXIT=$?"
echo BITTI
