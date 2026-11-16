#!/usr/bin/env bash
# B3 çapraz denetimi, dizüstü: aynı 20 vaka, taban ağırlık, aynı gürültü (8 örnek, tohum 20261201); önbellek: $1 (ad) $2 (klasör)
cd "$(dirname "${BASH_SOURCE[0]}")/../.."
O=artifacts/20261116T112949Z_mn5_b3
PYTHONPATH=src:tools ~/kite2_wsl/boltz_venv/bin/python tools/ft_eval.py \
  --ids artifacts/20261028T193706Z_truba_prova/ids_laptop20.txt \
  --cases $HOME/kite2_wsl/work/20261022T134919Z_train_prep/cases --cache "$2" \
  --targets artifacts/20261028T122236Z_ft_data/targets.npz --n-noise 8 --weights base --out $O/eval_$1.json \
  2>&1 | grep -v "empty MSA" | tail -6
echo "$1 cikis ${PIPESTATUS[0]}"
