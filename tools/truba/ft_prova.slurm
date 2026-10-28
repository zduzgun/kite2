#!/bin/bash
# KITE2 Plan 5: MN5 öncesi TRUBA provası, iş 1 (B listesi zincirinin küçük ölçekli denemesi; dev'e bakılmaz).
# 1. IDS'deki vakalar Plan 4 parçalarından (DATA) PR/cases altına açılır (dosya sayısı kotası: yalnız gerekenler).
# 2. Gövde önbelleği PR/cache (KITE2_NO_KERNELS=1: TRUBA'da cuEquivariance yok, Plan 4'teki sapmanın aynısı).
# 3. Maliyet ölçümü: ft_train.py T1, çokluk 32, EMA açık (GPU'da), kaynak lr ve ısınma, STEPS adım,
#    --ckpt-every 100 (paylaşımlı dosya sisteminde kontrol noktası yazımı da ölçülür).
# 4. ft_eval.py: doğrulama dilimi (VAL_IDS), taban ve 3. adımın ağırlığı (yalnız çalıştığını görmek için).
# Kullanım ($TROOT/KITE2 içinde):
#   sbatch -p debug -C akya-cuda -t 01:30:00 --mem=60G tools/truba/ft_prova.slurm DATA PR IDS VAL_IDS [STEPS]
#SBATCH -J kite2_prova
#SBATCH -N 1
#SBATCH -n 1
#SBATCH -c 10
#SBATCH --gres=gpu:1
#SBATCH -o logs/kite2_prova_%j.out
set -uo pipefail
DATA="${1:?DATA}"; PR="${2:?PR}"; IDS="${3:?IDS}"; VAL="${4:?VAL_IDS}"; STEPS="${5:-200}"
cd "${SLURM_SUBMIT_DIR:?}"
export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK PYTHONPATH=src:tools KITE2_NO_KERNELS=1
PY=$HOME/kite2_wsl/boltz_venv/bin/python
D=artifacts/20261028T122236Z_ft_data
mkdir -p "$PR/cases"
step() { echo "== $1 $(date -u +%FT%TZ)"; }
step "baslangic $(hostname) $(nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader | head -1)"
cat SYNC.json; sha256sum tools/ft_train.py tools/ft_cache.py tools/ft_eval.py "$0"

step "1 vakalar"
( cd "$DATA" && sha256sum -c --quiet SHA256SUMS ) || { echo "HATA: parça SHA256"; exit 4; }
for k in $(seq 0 7); do
  want=$(grep -x -F -f "$IDS" "$DATA/shard_$k.txt" | sed 's#^#cases/#' || true)
  [ -n "$want" ] && tar -C "$PR" -xzf "$DATA/shard_$k.tar.gz" $want
done
echo "acilan $(ls "$PR/cases" | wc -l) / $(wc -l < "$IDS")"

step "2 onbellek"
"$PY" tools/ft_cache.py build --ids "$IDS" --cases "$PR/cases" --out "$PR/cache" --progress 20
echo "onbellek cikis $?"

step "3 maliyet"
"$PY" tools/ft_train.py --ids "$IDS" --cases "$PR/cases" --cache "$PR/cache" --targets $D/targets.npz \
  --out "$PR/train_m32" --work "$PR/work_m32" --steps "$STEPS" --multiplicity 32 --ckpt-every 100 --log-every 20
echo "egitim cikis $?"

step "4 ft_eval"
"$PY" tools/ft_eval.py --ids "$VAL" --cases "$PR/cases" --cache "$PR/cache" --targets $D/targets.npz \
  --weights base "$PR/work_m32/weights" --out "$PR/eval_val.json"
echo "eval cikis $?"
step "bitti"
