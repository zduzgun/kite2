#!/usr/bin/env bash
set -u
P=/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2
A=$P/artifacts/20261126T1230Z_boltz2_kilitli
W=$HOME/kite2_wsl/work/20261126T1230Z_boltz2_kilitli_deneme
cd "$P" || exit 1
PYTHONPATH=src:tools $HOME/kite2_wsl/eval_venv/bin/python -I "$A/boltz2_kilitli.py" --ids splits/holdout_ids.txt --work "$W" --out "$W/deneme.tsv" --workers 6 --limit 8
echo "EXIT=$?"
cat "$W/deneme.tsv" | cut -c1-260
