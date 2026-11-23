#!/usr/bin/env bash
# Hiz Kademe 0 olcumu (commit 0fdacc5, n=30): P0'daki 20 dev vakasi, tohum 20261201, dizustu, GPU'da tek isci, gorev basina ayri surec (G-HIZ duzeni).
#  A: configs/kite2_v1_n30.json        (yalniz paralel cila; cikti eski kodla ayni olmali)
#  B: configs/kite2_v1_n30_hizli.json  (paralel cila + guven modulu atlama)
# Referans: n=30 sinamasinin P1 kosusu (eski kod), ayni 20 vaka: artifacts/20261123T0950Z_n30_dev/20261123T0950Z_n30dev_p1_run
set -uo pipefail
P=/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2
E=~/kite2_wsl
SEED=20261201
TAG=20261123T1545Z
BASE=artifacts/${TAG}_hiz_kademe0
cd "$P" || exit 1
export XDG_CACHE_HOME=$E/cache/xdg TORCH_HOME=$E/cache/torch TRITON_CACHE_DIR=$E/cache/triton BOLTZ_CACHE=$E/cache/boltz CUDA_CACHE_PATH=$E/cache/nv

if pgrep -f 'boltz predict|gnina-1.3.3/gnina|kite2.engine|startup_probe|kite2_run|speed_profile|pytest|ranker_train|pool_labels|ft_eval|ft_train|dev_features_run' >/dev/null; then echo "HATA: baska kosu var"; exit 9; fi
[ -z "$(git status --porcelain -- src tools configs splits)" ] || { echo "HATA: commitlenmemis degisiklik var"; exit 7; }
mkdir -p "$BASE"
git rev-parse HEAD > "$BASE/git_head.txt"
sha256sum configs/kite2_v1_n30.json configs/kite2_v1_n30_hizli.json configs/truba_equiv20_ids.txt tools/kite2_run.py src/kite2/engine/rerank.py src/kite2/engine/dock.py src/kite2/engine/driver.py "$0" > "$BASE/sha256.txt"

quiet=0; waited=0
while [ $quiet -lt 3 ]; do
  l=$(cut -d' ' -f1 /proc/loadavg)
  if awk -v l="$l" 'BEGIN{exit !(l < 1.0)}'; then quiet=$((quiet+1)); else quiet=0; fi
  waited=$((waited+1)); sleep 30
done
echo "yuk sakin $(date -u +%H:%M:%S) bekleme=$waited"

for V in a b; do
  if [ $V = a ]; then CFG=configs/kite2_v1_n30.json; else CFG=configs/kite2_v1_n30_hizli.json; fi
  R="$BASE/${TAG}_hiz_${V}_run"
  echo "== $V basladi $(date -u +%H:%M:%S) yuk $(cut -d' ' -f1 /proc/loadavg)"
  PYTHONPATH=src:tools $E/boltz_venv/bin/python tools/kite2_run.py --ids configs/truba_equiv20_ids.txt --config "$CFG" \
    --seed $SEED --out "$R" > "$BASE/run_${V}.log" 2>&1
  echo "RUN_${V}_EXIT=$? $(date -u +%H:%M:%S)"
done
echo BITTI
