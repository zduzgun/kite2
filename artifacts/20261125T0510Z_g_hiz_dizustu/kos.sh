#!/usr/bin/env bash
# G-HIZ dizüstü ölçümü (ön kayıt ONKAYIT.md): 150 holdout vakası, kite2_v1, tohum 20261201, yalnız süre.
# Kullanım: kos.sh [duman]   duman: 1 dev vakası, holdout'a dokunmaz, sonuç sayılmaz.
set -uo pipefail
P=/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2
E=~/kite2_wsl
TAG=20261125T0510Z
BASE=artifacts/${TAG}_g_hiz_dizustu
FREEZE=artifacts/20261123T1900Z_final_freeze/donmus_protokol/protocol_freeze_final.json
MODE=${1:-gercek}
cd "$P" || exit 1
export XDG_CACHE_HOME=$E/cache/xdg TORCH_HOME=$E/cache/torch TRITON_CACHE_DIR=$E/cache/triton BOLTZ_CACHE=$E/cache/boltz CUDA_CACHE_PATH=$E/cache/nv
if pgrep -f 'boltz predict|gnina-1.3.3/gnina|kite2.engine|startup_probe|kite2_run|hiz_kos|speed_profile|pytest|ranker_train|pool_labels|ft_eval|ft_train|dev_features_run|holdout_shard' >/dev/null; then echo "HATA: baska kosu var"; exit 9; fi
[ -z "$(git status --porcelain -- src tools configs splits)" ] || { echo "HATA: commitlenmemis degisiklik var (src tools configs splits)"; exit 7; }
EXTRA=""
if [ "$MODE" = "duman" ]; then
  head -1 splits/dev_ids.txt > "$BASE/duman_ids.txt"
  IDS="$BASE/duman_ids.txt"; OUT="$BASE/duman"; ALLOWED=dev
elif [ "$MODE" = "tekrar" ]; then
  # ONKAYIT Ek 1: ilk koşu geçersiz çıktı; aynı 150 kimlik, aynı motor, yabancı yük bekletmesi ve sıkı izleme açık, yeni klasör
  IDS="$BASE/hiz_ids.txt"; OUT="$BASE/kosu_tekrar"; ALLOWED=holdout; EXTRA="--bekle-yabanci"
  [ ! -e "$OUT/rows.jsonl" ] || { echo "HATA: $OUT zaten var (en cok bir tekrar)"; exit 8; }
else
  IDS="$BASE/hiz_ids.txt"; OUT="$BASE/kosu"; ALLOWED=holdout
  [ ! -e "$OUT/rows.jsonl" ] || { echo "HATA: $OUT zaten var (yeniden kosu yeni klasore)"; exit 8; }
fi
git rev-parse HEAD > "$BASE/git_head_${MODE}.txt"
sha256sum configs/kite2_v1.json splits/holdout_ids.txt tools/kite2_run.py "$IDS" "$BASE/hiz_kos.py" "$BASE/hiz_degerlendir.py" "$BASE/hiz_sec.py" "$FREEZE" "$0" > "$BASE/sha256_${MODE}.txt"
powershell.exe -NoProfile -Command "Get-CimInstance Win32_Battery | Select-Object BatteryStatus,EstimatedChargeRemaining | ConvertTo-Json -Compress; Get-CimInstance Win32_Processor | Select-Object Name,LoadPercentage | ConvertTo-Json -Compress; powercfg /getactivescheme" > "$BASE/guc_durumu_${MODE}_once.txt" 2>&1
quiet=0
while [ $quiet -lt 3 ]; do
  l=$(cut -d' ' -f1 /proc/loadavg)
  if awk -v l="$l" 'BEGIN{exit !(l < 1.0)}'; then quiet=$((quiet+1)); else quiet=0; fi
  sleep 30
done
echo "== ${MODE} basladi $(date -u +%H:%M:%S) yuk $(cut -d' ' -f1 /proc/loadavg)"
PYTHONPATH=src:tools $E/boltz_venv/bin/python "$BASE/hiz_kos.py" --ids "$IDS" --freeze "$FREEZE" --out "$OUT" --allowed $ALLOWED $EXTRA > "$BASE/run_${MODE}.log" 2>&1
echo "RUN_EXIT=$? $(date -u +%H:%M:%S)"
powershell.exe -NoProfile -Command "Get-CimInstance Win32_Battery | Select-Object BatteryStatus,EstimatedChargeRemaining | ConvertTo-Json -Compress; Get-CimInstance Win32_Processor | Select-Object LoadPercentage | ConvertTo-Json -Compress" > "$BASE/guc_durumu_${MODE}_sonra.txt" 2>&1
N=150; [ "$MODE" = "duman" ] && N=1
$E/eval_venv/bin/python -I "$BASE/hiz_degerlendir.py" --run "$OUT" --out "$BASE/sonuc_${MODE}.json" --expect $N | tee "$BASE/degerlendir_${MODE}.txt"
echo "DEGERLENDIR_EXIT=$?"
echo BITTI
