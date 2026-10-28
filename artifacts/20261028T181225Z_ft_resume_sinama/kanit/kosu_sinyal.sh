#!/usr/bin/env bash
# A3 ek sınama: C1 adım 6'dan sonra SIGUSR1 alır (SLURM --signal yolu), çıkış 75; C2 --resume ile tamamlar.
set -u
cd /mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE2
O=$1; W=$2
PY=~/kite2_wsl/boltz_venv/bin/python
D=artifacts/20261028T122236Z_ft_data
COMMON="--ids $O/ids4.txt --cases $HOME/kite2_wsl/work/20261022T134919Z_train_prep/cases \
  --cache $HOME/kite2_wsl/work/20261028T130000Z_ft_cache_deneme --targets $D/targets.npz \
  --steps 16 --lr 3e-4 --warmup 4 --multiplicity 4 --log-every 1 --ckpt-every 8 --ema-device cpu"
export PYTHONPATH=src:tools
$PY tools/ft_train.py $COMMON --out $O/C --work $W/C > $O/kanit/C1.log 2>&1 &
PID=$!
until grep -q "adim     6" $O/kanit/C1.log || ! kill -0 $PID 2>/dev/null; do sleep 0.2; done
kill -USR1 $PID
wait $PID; echo "C1 cikis $?" | tee -a $O/kanit/cikis_kodlari.txt
$PY tools/ft_train.py $COMMON --out $O/C --work $W/C --resume > $O/kanit/C2.log 2>&1
echo "C2 cikis $?" | tee -a $O/kanit/cikis_kodlari.txt
