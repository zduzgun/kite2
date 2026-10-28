#!/usr/bin/env bash
# EMA kopyası GPU'da ve CPU'da: 3 adımlık koşu, Windows GPU sayaçları ayrı okunur.
cd /mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE2
DEV=$1; W=$HOME/kite2_wsl/work/20261028T181500Z_ema_bellek_olcum/$DEV
PYTHONPATH=src:tools ~/kite2_wsl/boltz_venv/bin/python tools/ft_train.py \
  --ids artifacts/20261028T180217Z_ft_resume_sinama/ids4.txt \
  --cases $HOME/kite2_wsl/work/20261022T134919Z_train_prep/cases \
  --cache $HOME/kite2_wsl/work/20261028T130000Z_ft_cache_deneme \
  --targets artifacts/20261028T122236Z_ft_data/targets.npz \
  --out $W/out --work $W --steps 3 --lr 3e-4 --warmup 2 --log-every 1 --ema-device $DEV > $W.log 2>&1
echo "cikis $?" >> $W.log
