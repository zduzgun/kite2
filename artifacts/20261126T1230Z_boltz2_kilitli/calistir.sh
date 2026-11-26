#!/usr/bin/env bash
# Kilitli kume Boltz-2 yeniden degerlendirmesi (ON KAYIT: ONKAYIT.md). Yalniz CPU.
set -u
P=/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2
A=$P/artifacts/20261126T1230Z_boltz2_kilitli
W=$HOME/kite2_wsl/work/20261126T1230Z_boltz2_kilitli
cd "$P" || exit 1
mkdir -p "$W"
sha256sum "$A/boltz2_kilitli.py" "$P/tools/boltz2_reeval.py" "$P/tools/boltz_api_eval.py" "$P/tools/kayit24_rmsd.py" "$P/splits/holdout_ids.txt" > "$A/girdi_sha256.txt"
PYTHONPATH=src:tools $HOME/kite2_wsl/eval_venv/bin/python -I "$A/boltz2_kilitli.py" --ids splits/holdout_ids.txt --work "$W" --out "$A/rows_boltz2_kilitli.tsv" --workers 24 > "$A/calistir_log.txt" 2>&1
echo "RUN_EXIT=$?" >> "$A/calistir_log.txt"
