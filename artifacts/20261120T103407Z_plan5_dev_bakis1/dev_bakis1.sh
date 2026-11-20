#!/usr/bin/env bash
# Plan 5 pilot: ADR-K2-19 adayi, dev bakisi 1 (tek tohum 20261201, 228 vaka). Karar: ft_pilot_gate.py check, kapi >= 117.
# kite2_v1 kapisinin betigiyle (dev_gate_v2.sh) ayni adimlar; aday ve kural sonuca bakilarak degismez.
set -uo pipefail
P=/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2
E=~/kite2_wsl
ARM=kite2_v2
CAND="$E/work/20261120T1000Z_plan5_aday_atlamali"
CFG="$CAND/config.json"
FREEZE=artifacts/20261116T121826Z_plan5_pilot_freeze_v2/protocol_freeze.json
BEKLENEN=fed706a43b835c95570c976c734e8c657cc6df2e807e11db415db51d83199363
SEED=20261201
cd "$P" || exit 1
export XDG_CACHE_HOME=$E/cache/xdg TORCH_HOME=$E/cache/torch TRITON_CACHE_DIR=$E/cache/triton BOLTZ_CACHE=$E/cache/boltz CUDA_CACHE_PATH=$E/cache/nv

if pgrep -f 'boltz predict|gnina-1.3.3/gnina|kite2.engine|startup_probe|kite2_run|speed_profile|pytest|ranker_train|pool_labels|ft_eval|ft_train|dev_features_run' >/dev/null; then echo "HATA: baska kosu var"; exit 9; fi
[ -f "$CFG" ] || { echo "HATA: $CFG yok"; exit 8; }
[ -z "$(git status --porcelain -- src tools configs splits)" ] || { echo "HATA: commitlenmemis degisiklik var"; exit 7; }
CFGSHA=$(PYTHONPATH=src:tools $E/boltz_venv/bin/python -c "import json,sys; print(json.load(open(sys.argv[1]))['weights_sha256'])" "$CFG")
FILESHA=$(sha256sum "$CAND/weights/state_dict.pt" | cut -d' ' -f1)
echo "config weights_sha256: $CFGSHA"; echo "dosya SHA256:          $FILESHA"; echo "ADR-K2-19 ozeti:       $BEKLENEN"
[ "$CFGSHA" = "$BEKLENEN" ] && [ "$FILESHA" = "$BEKLENEN" ] || { echo "HATA: agirlik ozeti ADR-K2-19 ile uyusmuyor"; exit 6; }
echo "OZET_ESLESTI"

for i in $(seq 90); do awk -v l="$(cut -d' ' -f1 /proc/loadavg)" 'BEGIN{exit !(l < 1.0)}' && break; sleep 10; done
BASE="$P/artifacts/$(date -u +%Y%m%dT%H%M%SZ)_plan5_dev_bakis1"
mkdir -p "$BASE"
echo "BASE=$BASE"
cp "$0" "$BASE/dev_bakis1.sh"
git rev-parse HEAD > "$BASE/git_head.txt"
cp "$CFG" "$BASE/config.json"
sha256sum "$CFG" "$CAND/weights/state_dict.pt" splits/dev_ids.txt tools/kite2_run.py tools/pilot_report.py tools/ft_pilot_gate.py \
  "$FREEZE" "$0" > "$BASE/sha256.txt"

STAMP=$(date -u +%Y%m%dT%H%M%SZ)
RUN="$BASE/${STAMP}_${ARM}_s${SEED}_run"
echo "== seed $SEED basladi $(date -u +%H:%M:%S) yuk $(cut -d' ' -f1 /proc/loadavg)"
PYTHONPATH=src:tools $E/boltz_venv/bin/python tools/kite2_run.py --ids splits/dev_ids.txt --config "$CFG" \
  --seed $SEED --out "$RUN" > "$BASE/run_s${SEED}.log" 2>&1
echo "RUN_EXIT=$? $(date -u +%H:%M:%S)"
PYTHONPATH=src:tools $E/eval_venv/bin/python tools/pilot_report.py --runs "$RUN" --arms $ARM \
  --out "$BASE/report_s${SEED}" > "$BASE/report_s${SEED}.log" 2>&1
echo "REPORT_EXIT=$?"
RCFG="$RUN/config.json"; [ -f "$RCFG" ] || RCFG="$CFG"
PYTHONPATH=src:tools $E/eval_venv/bin/python tools/ft_pilot_gate.py check --freeze "$FREEZE" \
  --rows "$BASE/report_s${SEED}/rows_${ARM}.tsv" --arm $ARM --look 1 --config "$RCFG" > "$BASE/check.json" 2> "$BASE/check.err"
CE=$?
if [ $CE -ne 0 ] && [ ! -s "$BASE/check.json" ]; then
  PYTHONPATH=src:tools $E/boltz_venv/bin/python tools/ft_pilot_gate.py check --freeze "$FREEZE" \
    --rows "$BASE/report_s${SEED}/rows_${ARM}.tsv" --arm $ARM --look 1 --config "$RCFG" > "$BASE/check.json" 2> "$BASE/check.err"
  CE=$?
fi
echo "CHECK_EXIT=$CE"
cat "$BASE/check.json"
echo "BITTI $(date -u +%H:%M:%S)"
