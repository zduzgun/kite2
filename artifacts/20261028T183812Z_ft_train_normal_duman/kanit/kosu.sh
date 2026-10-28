#!/usr/bin/env bash
# A5: normal yolun duman testi. EMA açık (dizüstünde gölge kopya CPU'da), öğrenme hızı ve ısınma checkpoint'ten
# (max_lr 1e-3, ısınma 1000), çokluk 4 (dizüstü belleği), 40 adım, kontrol noktası her 20 adımda.
set -u
cd /mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE2
O=$1; W=$2
PY=~/kite2_wsl/boltz_venv/bin/python
D=artifacts/20261028T122236Z_ft_data
C=$HOME/kite2_wsl/work/20261022T134919Z_train_prep/cases
K=$HOME/kite2_wsl/work/20261028T130000Z_ft_cache_deneme
export PYTHONPATH=src:tools
sha256sum tools/ft_train.py tools/ft_eval.py tools/ft_pilot_gate.py > $O/kanit/script_sha256.txt
git rev-parse HEAD > $O/kanit/git_head.txt
ls $K/*/ | grep '\.pt$' | sed 's/\.pt$//' | sort > $W/cache_ids.txt
comm -12 $W/cache_ids.txt <(sort artifacts/20261028T175549Z_ft_frame_scan/train_ids_ok2.txt) > $O/ids.txt
$PY tools/ft_train.py --ids $O/ids.txt --cases $C --cache $K --targets $D/targets.npz --out $O/train --work $W \
  --steps 40 --multiplicity 4 --ema-device cpu --ckpt-every 20 --log-every 5 > $O/kanit/train.log 2>&1
echo "train cikis $?" | tee $O/kanit/cikis_kodlari.txt
$PY tools/ft_pilot_gate.py make-config --weights $W/weights --out $O/config_v2_aday.json > /dev/null
echo "make-config cikis $?" | tee -a $O/kanit/cikis_kodlari.txt
$PY $O/kanit/agirlik_denetim.py $W $O/config_v2_aday.json > $O/agirlik_denetim.json 2> $O/kanit/agirlik_denetim.err
echo "denetim cikis $?" | tee -a $O/kanit/cikis_kodlari.txt
head -4 $O/ids.txt > $W/ids4.txt
$PY tools/ft_eval.py --ids $W/ids4.txt --cases $C --cache $K --targets $D/targets.npz --formulation T1 \
  --n-noise 8 --weights base $W/weights --out $O/eval_T1_base_normal.json > $O/kanit/eval.log 2>&1
echo "eval cikis $?" | tee -a $O/kanit/cikis_kodlari.txt
