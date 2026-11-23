#!/usr/bin/env bash
# DEV100 üzerinde kite2_v1 (n=10, tohum 20261201): girdileri bir klasörde topla, koşucuyu dondurulmuş haliyle sarmalayıcıdan çalıştır.
# Hazırlanamayan 10 kimlik de listede kalır (E_INPUT_MISSING, payda 100). Başka iş çalıştırılmaz; yük bekleme: ardışık 3 x 30 s yük < 1,0.
set -uo pipefail
P=/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2
E=~/kite2_wsl
SEED=20261201
TAG=20261123T1900Z
H=$P/artifacts/${TAG}_dev100_kite2
CASES=$E/work/${TAG}_dev100_cases
TP=$E/work/20261022T134919Z_train_prep
NP=$E/work/${TAG}_dev100_prep
cd "$P" || exit 1
export XDG_CACHE_HOME=$E/cache/xdg TORCH_HOME=$E/cache/torch TRITON_CACHE_DIR=$E/cache/triton BOLTZ_CACHE=$E/cache/boltz CUDA_CACHE_PATH=$E/cache/nv
if pgrep -f 'boltz predict|gnina-1.3.3/gnina|kite2.engine|startup_probe|kite2_run|speed_profile|pytest|ranker_train|pool_labels|ft_eval|ft_train|dev_features_run' >/dev/null; then echo "HATA: baska kosu var"; exit 9; fi
[ -z "$(git status --porcelain -- src tools configs splits)" ] || { echo "HATA: commitlenmemis degisiklik var"; exit 7; }
rm -rf "$CASES"; mkdir -p "$CASES"
n=0
while read -r id; do
  [ -z "$id" ] && continue
  if [ -d "$TP/cases/$id" ]; then ln -s "$TP/cases/$id" "$CASES/$id"; n=$((n+1));
  elif [ -d "$NP/cases/$id" ]; then ln -s "$NP/cases/$id" "$CASES/$id"; n=$((n+1)); fi
done < "$H/dev100_ids.txt"
echo "girdisi hazir vaka: $n / $(wc -l < $H/dev100_ids.txt)"
git rev-parse HEAD > "$H/git_head.txt"
sha256sum configs/kite2_v1.json tools/kite2_run.py "$H/dev100_ids.txt" "$H/dev100_run.py" "$0" > "$H/sha256_kos.txt"
quiet=0
while [ $quiet -lt 3 ]; do
  l=$(cut -d' ' -f1 /proc/loadavg)
  if awk -v l="$l" 'BEGIN{exit !(l < 1.0)}'; then quiet=$((quiet+1)); else quiet=0; fi
  sleep 30
done
R="$H/${TAG}_dev100_run"
echo "== basladi $(date -u +%H:%M:%S) yuk $(cut -d' ' -f1 /proc/loadavg)"
PYTHONPATH=src:tools $E/boltz_venv/bin/python "$H/dev100_run.py" --cases "$CASES" --ids "$H/dev100_ids.txt" --config configs/kite2_v1.json \
  --seed $SEED --out "$R" > "$H/run.log" 2>&1
echo "RUN_EXIT=$? $(date -u +%H:%M:%S)"
echo BITTI
