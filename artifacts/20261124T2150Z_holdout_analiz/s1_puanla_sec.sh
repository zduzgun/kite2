#!/usr/bin/env bash
# Nihai küme S1, adım 3-4 (ON KAYIT sırası): CNN puanlama -> seçimleri dondur -> iyileştir. Kristal ligand, RMSD ve PB OKUNMAZ.
# Dondurulmuş betikler DEĞİŞTİRİLMEDEN, her tohum için ayrı çağrılır (--run = WORK/seed_<tohum>, mutlak run_dir).
set -uo pipefail
P=/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2
E=~/kite2_wsl
STAMP=20261124T2150Z
W=$E/work/${STAMP}_holdout_analiz
A=$P/artifacts/${STAMP}_holdout_analiz
H=$P/artifacts/20261123T1900Z_dev100_kite2
H0=$P/artifacts/20261123T1235Z_n30_cnn_hakem
PY="$E/eval_venv/bin/python -I"
WORKERS=${WORKERS:-8}
cd "$P" || exit 1
for S in 20261201 20261202 20261203; do
  mkdir -p "$W/s1/seed_$S"
  echo "== puanla $S $(date -u +%T)"
  $PY "$H/dev100_cnn_puanla.py" --run "$W/seed_$S" --cases "$W/cases" --work "$W/s1/seed_$S/is" \
      --out "$W/s1/seed_$S/puanlar.json" --workers "$WORKERS" --repeat 4 > "$W/s1/seed_$S/puanla_log.txt" 2>&1
  echo "PUANLA_EXIT=$? $(tail -n 1 "$W/s1/seed_$S/puanla_log.txt")"
  $PY "$H0/cnn_sec.py" --puanlar "$W/s1/seed_$S/puanlar.json" --out "$W/s1/seed_$S/secimler.json" | tee "$W/s1/seed_$S/sec_cikti.txt"
  mkdir -p "$A/s1_secimler/seed_$S"
  cp "$W/s1/seed_$S/secimler.json" "$W/s1/seed_$S/secimler_sha256.txt" "$W/s1/seed_$S/sec_cikti.txt" "$A/s1_secimler/seed_$S/"
done
echo "== SECIMLER DONDURULDU $(date -u +%T)"
cat "$A"/s1_secimler/seed_*/secimler_sha256.txt
echo "== iyilestir"
for S in 20261201 20261202 20261203; do
  ( CUDA_VISIBLE_DEVICES= PYTHONPATH=src $E/boltz_venv/bin/python "$H/dev100_rafine.py" --secimler "$W/s1/seed_$S/secimler.json" \
      --run "$W/seed_$S" --cases "$W/cases" --out "$W/s1/seed_$S/final" > "$W/s1/seed_$S/rafine_log.txt" 2>&1; echo "RAFINE_EXIT_$S=$? $(tail -n 1 "$W/s1/seed_$S/rafine_log.txt")" ) &
done
wait
echo "BITTI $(date -u +%T)"
