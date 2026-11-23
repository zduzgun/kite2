#!/usr/bin/env bash
# n=30 adayi (ADR-K2-21), dev bakisi 2/12. ONKAYIT.md'e bagli; aday ve kural sonuca bakilarak degismez.
# Sira: denetimler, yuk bekleme, P0 tutarlilik yoklamasi (20 vaka, n=10), P1 (228 vaka, n=30).
set -uo pipefail
P=/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2
E=~/kite2_wsl
SEED=20261201
TAG=20261123T0950Z
BASE=artifacts/${TAG}_n30_dev
cd "$P" || exit 1
export XDG_CACHE_HOME=$E/cache/xdg TORCH_HOME=$E/cache/torch TRITON_CACHE_DIR=$E/cache/triton BOLTZ_CACHE=$E/cache/boltz CUDA_CACHE_PATH=$E/cache/nv

if pgrep -f 'boltz predict|gnina-1.3.3/gnina|kite2.engine|startup_probe|kite2_run|speed_profile|pytest|ranker_train|pool_labels|ft_eval|ft_train|dev_features_run' >/dev/null; then echo "HATA: baska kosu var"; exit 9; fi
[ -z "$(git status --porcelain -- src tools configs splits)" ] || { echo "HATA: commitlenmemis degisiklik var"; exit 7; }
diff <(sed 's/"diffusion_samples": 30/"diffusion_samples": 10/' configs/kite2_v1_n30.json) configs/kite2_v1.json || { echo "HATA: n30 yapilandirmasi yalniz diffusion_samples farki tasimiyor"; exit 6; }

mkdir -p "$BASE"
cp "$0" "$BASE/kos.sh"
git rev-parse HEAD > "$BASE/git_head.txt"
sha256sum configs/kite2_v1.json configs/kite2_v1_n30.json splits/dev_ids.txt configs/truba_equiv20_ids.txt \
  tools/kite2_run.py tools/pilot_report.py "$BASE/ONKAYIT.md" "$0" > "$BASE/sha256.txt"

# Yuk bekleme: 1 dk yuk ortalamasi < 1,0 ardisik 5 dakika (baska oturumun CPU isleri bitene dek)
quiet=0; waited=0
while [ $quiet -lt 5 ]; do
  l=$(cut -d' ' -f1 /proc/loadavg)
  if awk -v l="$l" 'BEGIN{exit !(l < 1.0)}'; then quiet=$((quiet+1)); else quiet=0; fi
  waited=$((waited+1))
  [ $((waited % 10)) -eq 0 ] && echo "bekleme dk=$waited yuk=$l $(date -u +%H:%M:%S)"
  sleep 60
done
echo "yuk sakin, basliyor $(date -u +%H:%M:%S) bekleme_dk=$waited"

R0="$BASE/${TAG}_n30dev_p0_run"
echo "== P0 basladi $(date -u +%H:%M:%S) yuk $(cut -d' ' -f1 /proc/loadavg)"
PYTHONPATH=src:tools $E/boltz_venv/bin/python tools/kite2_run.py --ids configs/truba_equiv20_ids.txt --config configs/kite2_v1.json \
  --seed $SEED --out "$R0" > "$BASE/run_p0.log" 2>&1
echo "RUN_P0_EXIT=$? $(date -u +%H:%M:%S)"

R1="$BASE/${TAG}_n30dev_p1_run"
echo "== P1 basladi $(date -u +%H:%M:%S) yuk $(cut -d' ' -f1 /proc/loadavg)"
PYTHONPATH=src:tools $E/boltz_venv/bin/python tools/kite2_run.py --ids splits/dev_ids.txt --config configs/kite2_v1_n30.json \
  --seed $SEED --out "$R1" > "$BASE/run_p1.log" 2>&1
echo "RUN_P1_EXIT=$? $(date -u +%H:%M:%S)"
echo BITTI
