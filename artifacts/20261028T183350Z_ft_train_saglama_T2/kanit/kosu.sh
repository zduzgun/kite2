#!/usr/bin/env bash
# A4: T2 formülasyonu için kısa sağlama (ezberleme). Ayarlar T1 sağlamasıyla aynı (20261028T163504Z_ft_train_saglama).
set -u
cd /mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE2
O=$1; W=$2
PY=~/kite2_wsl/boltz_venv/bin/python
D=artifacts/20261028T122236Z_ft_data
C=$HOME/kite2_wsl/work/20261022T134919Z_train_prep/cases
K=$HOME/kite2_wsl/work/20261028T130000Z_ft_cache_deneme
T1W=$HOME/kite2_wsl/work/20261028T163504Z_ft_train_saglama/weights
export PYTHONPATH=src:tools
sha256sum tools/ft_train.py tools/ft_eval.py > $O/kanit/script_sha256.txt
git rev-parse HEAD > $O/kanit/git_head.txt
$PY tools/ft_train.py --ids $O/ids4.txt --cases $C --cache $K --targets $D/targets.npz --out $O/train \
  --work $W --steps 120 --multiplicity 4 --lr 3e-4 --warmup 20 --no-ema --formulation T2 --log-every 10 \
  > $O/kanit/train.log 2>&1
echo "train cikis $?" | tee $O/kanit/cikis_kodlari.txt
$PY tools/ft_eval.py --ids $O/ids4.txt --cases $C --cache $K --targets $D/targets.npz --formulation T2 \
  --n-noise 8 --weights base $T1W $W/weights --out $O/eval_T2_base_T1_T2.json > $O/kanit/eval.log 2>&1
echo "eval cikis $?" | tee -a $O/kanit/cikis_kodlari.txt
