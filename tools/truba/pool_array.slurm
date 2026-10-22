#!/bin/bash
# KITE2 Plan 4 Görev 3: PDBbind eğitim havuzu üretimi, TRUBA iş dizisi (dizi öğesi = bir parça, 1 GPU).
# Yalnız Görev 2 eşdeğerliği geçtikten sonra gönderilir. Dosya sayısı kotası nedeniyle (sync_train_cases.sh) parça
# arşivi /dev/shm'ye açılır, havuz orada üretilir; her tohum bitince sonuç tek arşiv olarak OUT'a yazılır
# (pool_s<tohum>_shard<i>.tar.gz). Süre sonu ya da iptal sinyalinde (USR1, 10 dk önce) yarım tohum da arşivlenir
# (`.partial`); yeniden gönderilen öğe tamamlanmış tohumları atlar. Model öğe başına bir kez yüklenir.
# Kullanım ($TROOT/KITE2 içinde):
#   sbatch --array=0-7 tools/truba/pool_array.slurm DATA_DIR OUT_DIR
#SBATCH -J kite2_pool
#SBATCH -p akya-cuda
#SBATCH -N 1
#SBATCH -n 1
#SBATCH -c 10
#SBATCH --gres=gpu:1
#SBATCH -t 3-00:00:00
#SBATCH --signal=B:USR1@600
#SBATCH -o logs/kite2_pool_%A_%a.out
set -uo pipefail
DATA="${1:?DATA_DIR}"
OUT="${2:?OUT_DIR}"
I=${SLURM_ARRAY_TASK_ID:?}
cd "${SLURM_SUBMIT_DIR:?}"
export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK
mkdir -p "$OUT"
W=/dev/shm/kite2_${SLURM_JOB_ID}_$I
mkdir -p "$W"
cleanup() { rm -rf "$W"; }
pack() {  # $1 tohum, $2 ek
  tar -C "$W/out" -czf "$OUT/pool_s$1_shard$I.tar.gz$2" "s$1" && sha256sum "$OUT/pool_s$1_shard$I.tar.gz$2" > "$OUT/pool_s$1_shard$I.tar.gz$2.sha256"
}
CUR=""
trap 'echo "SINYAL: yarım tohum $CUR arşivleniyor"; [ -n "$CUR" ] && pack "$CUR" .partial; cleanup; exit 99' USR1 TERM
nvidia-smi --query-gpu=name,driver_version --format=csv,noheader
( cd "$DATA" && sha256sum -c --quiet <(grep -E "shard_$I\.(tar\.gz|txt)$" SHA256SUMS) ) || { echo "HATA: parça SHA256"; cleanup; exit 4; }
tar -C "$W" -xzf "$DATA/shard_$I.tar.gz"
echo "açıldı: $(ls "$W/cases" | wc -l) vaka $(date +%T)"
for SEED in 20261101 20261102; do
  if [ -f "$OUT/pool_s${SEED}_shard$I.tar.gz" ]; then echo "tohum $SEED tamam, atlandı"; continue; fi
  CUR=$SEED
  PYTHONPATH=src:tools ~/kite2_wsl/boltz_venv/bin/python tools/pool_run.py --cases "$W/cases" --ids "$DATA/shard_$I.txt" \
    --config configs/kite2_v1_nokernels.json --seed "$SEED" --out "$W/out/s$SEED" --shard 0/1 &
  wait $!
  echo "tohum $SEED çıkış $? $(date +%T)"
  pack "$SEED" ""
  CUR=""
done
cleanup
echo "OGE_BITTI $I"
