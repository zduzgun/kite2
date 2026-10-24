#!/bin/bash
# KITE2 Plan 4 Görev 3: PDBbind eğitim havuzu üretimi, TRUBA iş dizisi (dizi öğesi = bir parça, 1 GPU).
# Yalnız Görev 2 eşdeğerliği geçtikten sonra gönderilir. Dosya sayısı kotası nedeniyle (sync_train_cases.sh) parça
# arşivi /dev/shm'ye açılır, havuz orada üretilir; her tohum bitince sonuç tek arşiv olarak OUT'a yazılır
# (pool_s<tohum>_shard<i>.tar.gz). Süre sınırı 1 gün (kısa iş, boşluk doldurmaya uygun). Süre bitmeden 10 dk önce
# (USR1) koşu durdurulur, yarım tohum `.partial` olarak arşivlenir ve öğe kendini yeniden kuyruğa alır (en çok
# MAX_REQUEUE kez); iptal (TERM) yalnız arşivler. Yeniden başlayan öğe tamamlanmış tohumları atlar, yarım arşivi açıp
# `pool_run.py` satır kaydından sürdürür. Model öğe başına bir kez yüklenir.
# Birden çok dizi aynı OUT'u paylaşabilir (ör. akya ve barbun): parça kilidi `OUT/lock_shard<i>` (atomik mkdir) ilk
# başlayan dizinin kimliğini taşır; başka dizinin aynı öğesi iş yapmadan çıkar, sahibinin yeniden kuyruğa alınan öğesi
# sürer. Hata ya da iptal çıkışında kilit bırakılır (parça elle yeniden gönderilir).
# Kullanım ($TROOT/KITE2 içinde; barbun-cuda için `-p barbun-cuda -c 20`):
#   sbatch --array=0-7 tools/truba/pool_array.slurm DATA_DIR OUT_DIR
#SBATCH -J kite2_pool
#SBATCH -p akya-cuda
#SBATCH -N 1
#SBATCH -n 1
#SBATCH -c 10
#SBATCH --gres=gpu:1
#SBATCH -t 1-00:00:00
#SBATCH --signal=B:USR1@600
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH -o logs/kite2_pool_%A_%a.out
set -uo pipefail
DATA="${1:?DATA_DIR}"
OUT="${2:?OUT_DIR}"
I=${SLURM_ARRAY_TASK_ID:?}
MAX_REQUEUE=${MAX_REQUEUE:-6}
cd "${SLURM_SUBMIT_DIR:?}"
export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK
mkdir -p "$OUT"
LOCK="$OUT/lock_shard$I"
ME=${SLURM_ARRAY_JOB_ID:?}
if mkdir "$LOCK" 2>/dev/null; then
  echo "$ME $(hostname) $(date '+%F %T')" > "$LOCK/owner"
elif [ "$(cut -d' ' -f1 "$LOCK/owner" 2>/dev/null)" != "$ME" ]; then
  echo "ATLANDI: parça $I başka dizide ($(cat "$LOCK/owner" 2>/dev/null))"
  exit 0
fi
W=/dev/shm/kite2_${SLURM_JOB_ID}_$I
mkdir -p "$W"
echo "== başlangıç $(date '+%F %T') düğüm $(hostname) yeniden başlatma ${SLURM_RESTART_COUNT:-0}"
release() { rm -rf "$LOCK"; echo "KILIT_BIRAKILDI $I"; }
cleanup() { rm -rf "$W"; }
pack() {  # $1 tohum, $2 ek; önce geçici dosyaya, sonra yerine (yarım paketleme eski arşivi bozmasın)
  local f="$OUT/pool_s$1_shard$I.tar.gz$2"
  tar -C "$W/out" -czf "$f.tmp" "s$1" && mv -f "$f.tmp" "$f" \
    && ( cd "$OUT" && sha256sum "$(basename "$f")" > "$(basename "$f").sha256" )  # göreli ad: dizüstünde de denetlenir
}
CUR=""
PID=""
stop_and_pack() {  # $1 neden
  echo "SINYAL $1 $(date +%T): yarım tohum ${CUR:-yok}"
  [ -n "$PID" ] && kill "$PID" 2>/dev/null && wait "$PID" 2>/dev/null
  [ -n "$CUR" ] && pack "$CUR" .partial
  CUR=""
  cleanup
}
on_usr1() {
  stop_and_pack USR1
  if [ "${SLURM_RESTART_COUNT:-0}" -lt "$MAX_REQUEUE" ]; then
    scontrol requeue "${SLURM_ARRAY_JOB_ID}_${I}" && echo "yeniden kuyruğa alındı"
  else
    echo "HATA: yeniden kuyruk sınırı ($MAX_REQUEUE) doldu"
    release
  fi
  exit 99
}
trap on_usr1 USR1
trap 'stop_and_pack TERM; release; exit 98' TERM
nvidia-smi --query-gpu=name,driver_version --format=csv,noheader
( cd "$DATA" && sha256sum -c --quiet <(grep -E "shard_$I\.(tar\.gz|txt)$" SHA256SUMS) ) || { echo "HATA: parça SHA256"; cleanup; release; exit 4; }
tar -C "$W" -xzf "$DATA/shard_$I.tar.gz"
echo "açıldı: $(ls "$W/cases" | wc -l) vaka $(date +%T)"
for SEED in 20261101 20261102; do
  F="$OUT/pool_s${SEED}_shard$I.tar.gz"
  if [ -f "$F" ]; then echo "tohum $SEED tamam, atlandı"; continue; fi
  mkdir -p "$W/out"
  if [ -f "$F.partial" ]; then
    ( cd "$OUT" && sha256sum -c --quiet "$(basename "$F").partial.sha256" ) || { echo "HATA: yarım arşiv SHA256"; cleanup; release; exit 5; }
    tar -C "$W/out" -xzf "$F.partial"
    echo "tohum $SEED yarım arşivden sürdürülüyor: $(cat "$W/out/s$SEED"/rows_*.jsonl 2>/dev/null | wc -l) kayıt"
  fi
  CUR=$SEED
  PYTHONPATH=src:tools ~/kite2_wsl/boltz_venv/bin/python tools/pool_run.py --cases "$W/cases" --ids "$DATA/shard_$I.txt" \
    --config configs/kite2_v1_nokernels.json --seed "$SEED" --out "$W/out/s$SEED" --shard 0/1 &
  PID=$!
  wait $PID
  RC=$?
  PID=""
  echo "tohum $SEED çıkış $RC $(date +%T)"
  if [ $RC -ne 0 ]; then pack "$SEED" .partial; CUR=""; cleanup; release; exit $RC; fi
  pack "$SEED" "" && rm -f "$F.partial" "$F.partial.sha256"
  CUR=""
done
cleanup
echo "OGE_BITTI $I"
