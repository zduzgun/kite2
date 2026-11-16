#!/usr/bin/env bash
# KITE2 Plan 5 B3 (Görev 1 MN5 payı): gövde önbelleği, parça başına bir tek GPU'lu iş (dizi öğesi k = sync_to_mn5.sh cases
# parçası k). Her öğe: parça arşivinin SHA256'sı, vakaları ortak vaka klasörüne açma (parçalar ayrık kimlik kümeleri),
# `ft_cache.py build` kendi parça klasörüne (cache_report.json çakışmasın diye). Parçalar sonra merge_cache_parts.sh ile
# tek önbellek klasöründe birleştirilir. Dev'e bakılmaz, kilitli küme yok (yalnız eğitim ve doğrulama vakaları).
#
#   sbatch -A "$MN5_ACCOUNT" -p acc -q acc_ehpc -t 03:00:00 --array=0-15 \
#     --export=ALL,DATA=<parça klasörü>,CASESROOT=<vaka kökü>,OUTROOT=<önbellek parça kökü>[,LIMIT=20] \
#     tools/mn5/ft_cache_array.slurm
# ($MN5ROOT/KITE2 içinden; hesap ve QOS izlenen dosyaya yazılmaz, ADR-K2-16.)
#SBATCH -J kite2_onbellek
#SBATCH -N 1
#SBATCH -n 1
#SBATCH -c 20
#SBATCH --gres=gpu:1
#SBATCH -o logs/kite2_onbellek_%A_%a.out
set -uo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
DATA="${DATA:?parca klasoru}"; CASESROOT="${CASESROOT:?vaka koku}"; OUTROOT="${OUTROOT:?onbellek parca koku}"
K="${SLURM_ARRAY_TASK_ID:?dizi isi olarak gonderin}"
export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK PYTHONPATH=src:tools
export CC="${CC:-$(command -v gcc)}"  # Triton başlatıcısı (B2)
PY=$HOME/kite2_wsl/boltz_venv/bin/python
step() { echo "== $1 $(date -u +%FT%TZ)"; }
step "baslangic oge $K $(hostname) $(nvidia-smi --query-gpu=name,driver_version --format=csv,noheader | head -1)"
cat SYNC.json; sha256sum tools/ft_cache.py "$0"

step "1 parca SHA256 ve acma"
( cd "$DATA" && grep -E " (shard_$K\.(txt|tar\.gz)|ids\.txt)$" SHA256SUMS | sha256sum -c --quiet - ) \
  || { echo "HATA: parca $K SHA256"; exit 4; }
mkdir -p "$CASESROOT"
n_ids=$(wc -l < "$DATA/shard_$K.txt")
n_have=$(sed 's#^#'"$CASESROOT"'/cases/#' "$DATA/shard_$K.txt" | xargs -r ls -d 2>/dev/null | wc -l)
[ "$n_have" -eq "$n_ids" ] || tar -C "$CASESROOT" -xzf "$DATA/shard_$K.tar.gz"
echo "vaka $n_ids, acik $(sed 's#^#'"$CASESROOT"'/cases/#' "$DATA/shard_$K.txt" | xargs -r ls -d 2>/dev/null | wc -l)"

step "2 onbellek"
LIM=()
[ -n "${LIMIT:-}" ] && LIM=(--limit "$LIMIT")
"$PY" tools/ft_cache.py build --ids "$DATA/shard_$K.txt" --cases "$CASESROOT/cases" --out "$OUTROOT/part_$K" \
  --progress 50 "${LIM[@]}"
echo "onbellek cikis $?"
step "bitti"
