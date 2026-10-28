#!/usr/bin/env bash
# Dizüstü: aynı 20 vaka, taban ağırlık, aynı gürültü (ft_eval varsayılanları dışında 8 örnek); önbellek: $1 (ad) $2 (klasör)
cd /mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE2
O=artifacts/20261028T193706Z_truba_prova
PYTHONPATH=src:tools ~/kite2_wsl/boltz_venv/bin/python tools/ft_eval.py --ids $O/ids_laptop20.txt \
  --cases $HOME/kite2_wsl/work/20261022T134919Z_train_prep/cases --cache "$2" \
  --targets artifacts/20261028T122236Z_ft_data/targets.npz --n-noise 8 --weights base --out $O/eval_$1.json \
  2>&1 | grep -v "empty MSA" | tail -6
echo "$1 cikis ${PIPESTATUS[0]}"
