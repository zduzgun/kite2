#!/usr/bin/env bash
# CNN ikinci hakem betiklerinin kuru denemesi: tarihsel kite2_v1 n=10 havuzu (tohum 20261201), 3 vaka. B (n=30) verisine dokunmaz.
# Ciktilar ~/kite2_wsl/work/20261123T1235Z_n30_cnn_hakem_kuru altinda (projeye yazilmaz; gercek secimler.json ile karismasin).
set -uo pipefail
P=/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2
E=~/kite2_wsl
H=$P/artifacts/20261123T1235Z_n30_cnn_hakem
HIST=$P/artifacts/20261022T065252Z_dev_gate_kite2_v1/20261022T065253Z_kite2_v1_s20261201_run
ROWS_A=$P/artifacts/20261022T065252Z_dev_gate_kite2_v1/report_s20261201/rows_kite2_v1.tsv
W=$E/work/20261123T1235Z_n30_cnn_hakem_kuru
rm -rf "$W"; mkdir -p "$W"
cd "$P" || exit 1
echo "== puanla $(date -u +%H:%M:%S)"
$E/eval_venv/bin/python -I "$H/cnn_puanla.py" --run "$HIST" --work "$W/is" --out "$W/puanlar.json" --limit 3 --repeat 2 --workers 3
echo "PUANLA_EXIT=$?"
echo "== sec"
$E/eval_venv/bin/python -I "$H/cnn_sec.py" --puanlar "$W/puanlar.json" --out "$W/secimler.json"
echo "SEC_EXIT=$?"
echo "== rafine"
CUDA_VISIBLE_DEVICES= $E/boltz_venv/bin/python "$H/cnn_rafine.py" --secimler "$W/secimler.json" --run "$HIST" --out "$W/final"
echo "RAFINE_EXIT=$?"
echo "== degerlendir"
$E/eval_venv/bin/python -I "$H/cnn_degerlendir.py" --secimler "$W/secimler.json" --run "$HIST" --refined "$W/final" --rows-b "$ROWS_A" --puanlar "$W/puanlar.json" --out "$W/degerlendirme.json" --workers 3
echo "DEGERLENDIR_EXIT=$?"
echo BITTI
