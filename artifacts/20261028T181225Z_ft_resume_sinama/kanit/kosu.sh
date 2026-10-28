#!/usr/bin/env bash
# A3 sınaması: düz koşu (A, A2) ile kes ve sür (B1: süre sınırında çıkış 75, B2: --resume) aynı sonucu veriyor mu?
set -u
cd /mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE2
O=$1; W=$2
PY=~/kite2_wsl/boltz_venv/bin/python
D=artifacts/20261028T122236Z_ft_data
COMMON="--ids $O/ids4.txt --cases $HOME/kite2_wsl/work/20261022T134919Z_train_prep/cases \
  --cache $HOME/kite2_wsl/work/20261028T130000Z_ft_cache_deneme --targets $D/targets.npz \
  --steps 16 --lr 3e-4 --warmup 4 --multiplicity 4 --log-every 1 --ckpt-every 8 --ema-device cpu"
export PYTHONPATH=src:tools
sha256sum tools/ft_train.py > $O/kanit/script_sha256.txt
git rev-parse HEAD > $O/kanit/git_head.txt
run() { local name=$1; shift; echo "== $name: $*"; $PY tools/ft_train.py $COMMON --out $O/$name --work $W/$name "$@" \
  > $O/kanit/$name.log 2>&1; local rc=$?; echo "$name cikis $rc" | tee -a $O/kanit/cikis_kodlari.txt; }
run A
run A2
run B --max-minutes 0.35
run B --resume
