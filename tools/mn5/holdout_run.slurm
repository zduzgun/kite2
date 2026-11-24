#!/bin/bash
# KITE2 nihai küme (holdout, 1284 vaka) MN5 koşusu: 40 dakikalık tek GPU işleri (dizi 0-9 = parça), her biri kendi vaka parçasını üç tohumla
# koşar (tools/mn5/holdout_plan.py dağıtımı). Dondurulmuş protokol: artifacts/20261123T1900Z_final_freeze (ADR-K2-24).
# Ön denetim (dondurulmuş SHA256, ağırlık önbelleği, DEV vakasıyla uçtan uca koşu) tutmazsa holdout'a dokunulmaz.
# Biten görev yeniden koşulmaz; aynı parça için birden çok kopya (ayrı sbatch) gönderilebilir, görevler kilitle paylaşılır.
# 24.11.2026: 3 saatlik ilk dizi 19 saat beklediği için (tahmini başlangıç 10 gün) kullanıcı kararıyla 40 dakikalık parçalara geçildi.
# Kullanım ($MN5ROOT/KITE2 içinde; hesap ve QOS izlenen dosyaya yazılmaz, ADR-K2-16):
#   mkdir -p logs && sbatch -A "$MN5_ACCOUNT" -p acc -q acc_ehpc --array=0-9 \
#     --export=ALL,MN5ROOT=...,PLAN=artifacts/<damga>_holdout_mn5,CASES=...,OUT=... tools/mn5/holdout_run.slurm
#   PREFLIGHT_ONLY=1 ile yalnız ön denetim (SLURM_ARRAY_TASK_ID yoksa parça 0'ın listesi kullanılır, holdout koşulmaz).
#SBATCH -J kite2_holdout
#SBATCH -N 1
#SBATCH -n 1
#SBATCH -c 20
#SBATCH --gres=gpu:1
#SBATCH --time=00:40:00
#SBATCH -o logs/kite2_holdout_%A_%a.out
set -uo pipefail
MN5ROOT="${MN5ROOT:?}"
PLAN="${PLAN:?plan klasoru (shard_k.txt, protocol_freeze_final.json)}"
CASES="${CASES:?acilmis girdi klasoru}"
OUT="${OUT:?parca ciktilarinin koku}"
K="${SLURM_ARRAY_TASK_ID:-0}"
cd "$MN5ROOT/KITE2" || exit 1
export OMP_NUM_THREADS="${SLURM_CPUS_PER_TASK:-20}" PYTHONPATH=src:tools
export CC="${CC:-$(command -v gcc)}"
PY="$HOME/kite2_wsl/boltz_venv/bin/python"
echo "== baslangic $(hostname) is ${SLURM_JOB_ID:-yok} parca $K $(date -u +%FT%TZ)"
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader
cat SYNC.json; sha256sum "$0" tools/mn5/holdout_shard.py "$PLAN/shard_$K.txt" "$PLAN/protocol_freeze_final.json"
EXTRA=()
[ "${PREFLIGHT_ONLY:-0}" = "1" ] && EXTRA+=(--preflight-only)
"$PY" tools/mn5/holdout_shard.py --shard-ids "$PLAN/shard_$K.txt" --cases "$CASES" --freeze "$PLAN/protocol_freeze_final.json" \
  --out "$OUT/shard_$K" --budget-s "${BUDGET_S:-2340}" "${EXTRA[@]}"
R=$?
echo "== bitti cikis $R $(date -u +%FT%TZ)"
# 10 (sure doldu, kalan gorev var) ve 11 (kalanlar baska kopyada) normal sayilir; Slurm yalniz gercek hatalari (3 on denetim, 4 ortam) FAILED gosterir
[ "$R" -eq 10 ] || [ "$R" -eq 11 ] && exit 0
exit $R
