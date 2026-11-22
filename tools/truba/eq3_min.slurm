#!/bin/bash
# Eq. 3 sinamasi: Apex havuzunun GNINA 1.3.3 minimizasyonu (CPU, debug bolumu, parcali dizi). Yol, kullanici ve ana makine
# adi bu dosyada YOKTUR; gonderirken ortamdan verilir (ADR-K2-16):
#   sbatch --export=ALL,ROOT=<is koku>,BENCH=<GNINA koku> tools/truba/eq3_min.slurm
#   ROOT icinde girdi/<vaka>/{receptor.pdb,apex_input.sdf,k2_input.sdf} ve girdi/manifest.json bulunur; cikti ROOT/cikti/<vaka>/.
# BENCH: GNINA 1.3.3 konteyneri ve ikilisi (salt okunur) koku: containers/gnina_1.3.3.sif, bin/gnina-1.3.3/gnina, lib/gnina_deps.
# Komut DEV20 `matcha_apex_rescore.py` ile ayni: --no_gpu --cpu 4 --cnn_scoring rescore --minimize (bayrak degismez).
#SBATCH --job-name=k2_eq3
#SBATCH --partition=debug
#SBATCH --constraint=orfoz
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem-per-cpu=1900M
#SBATCH --time=03:55:00
#SBATCH --array=0-3
#SBATCH --output=%x-%A_%a.out
set -u
: "${ROOT:?ROOT gerekli}" "${BENCH:?BENCH gerekli}"
SHARDS=${SLURM_ARRAY_TASK_COUNT:-4}
SHARD=${SLURM_ARRAY_TASK_ID:-0}
IMAGE="$BENCH/containers/gnina_1.3.3.sif"
LIBS=/bench/lib/gnina_deps/nvidia/cudnn/lib:/bench/lib/gnina_deps/nvidia/cublas/lib:/usr/local/cuda/lib64
mkdir -p "$ROOT/cikti"
cd "$ROOT" || exit 1

run_case() {
  c="$1"
  in="$ROOT/girdi/$c"; out="$ROOT/cikti/$c"
  [ -e "$out/DONE" ] && { echo "$c: zaten bitmis"; return 0; }
  mkdir -p "$out"; t0=$(date +%s)
  for kind in apex k2; do
    [ -s "$in/${kind}_input.sdf" ] || continue
    n_in=$(grep -c '^\$\$\$\$' "$in/${kind}_input.sdf")
    apptainer exec --bind "$ROOT:$ROOT" --bind "$BENCH:/bench:ro" "$IMAGE" env LD_LIBRARY_PATH="$LIBS" \
      OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4 \
      /bench/bin/gnina-1.3.3/gnina --no_gpu --cpu 4 --receptor "$in/receptor.pdb" --ligand "$in/${kind}_input.sdf" \
      --device 0 --cnn_scoring rescore --minimize -o "$out/${kind}_min.sdf" > "$out/${kind}_gnina.log" 2>&1
    rc=$?
    n_out=$(grep -c '^\$\$\$\$' "$out/${kind}_min.sdf" 2>/dev/null || echo 0)
    if [ "$rc" -ne 0 ] || [ "$n_in" != "$n_out" ]; then
      echo "$c $kind: HATA rc=$rc girdi=$n_in cikti=$n_out"; return 1
    fi
  done
  echo "$(( $(date +%s) - t0 ))" > "$out/DONE"
  echo "$c: bitti $(cat "$out/DONE") sn"
}
export -f run_case
export ROOT BENCH IMAGE LIBS

# vakalari sirala: V1 (dev20_*) once; parca = sira mod SHARDS
python3 - "$ROOT" "$SHARD" "$SHARDS" > "$ROOT/cikti/liste_$SHARD.txt" <<'PY'
import json, sys
root, shard, shards = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
cases = json.load(open(f"{root}/girdi/manifest.json"))["cases"]
order = sorted(cases, key=lambda c: (not c.startswith("dev20_"), c))
for i, c in enumerate(order):
    if i % shards == shard:
        print(c)
PY
echo "parca $SHARD/$SHARDS: $(wc -l < "$ROOT/cikti/liste_$SHARD.txt") vaka, baslangic $(date -u +%FT%TZ)"
# iki GNINA sureci, her biri 4 is parcacigi (8 cekirdek)
xargs -a "$ROOT/cikti/liste_$SHARD.txt" -P 2 -I{} bash -c 'run_case {}'
echo "parca $SHARD bitis $(date -u +%FT%TZ)"
