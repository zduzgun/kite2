set -u
cd /mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2
export ENVROOT=$HOME/kite2_wsl
export BOLTZ_CACHE=$ENVROOT/cache/boltz TORCH_HOME=$ENVROOT/cache/torch TRITON_CACHE_DIR=$ENVROOT/cache/triton XDG_CACHE_HOME=$ENVROOT/cache/xdg CUDA_CACHE_PATH=$ENVROOT/cache/nv NUMBA_CACHE_DIR=$ENVROOT/cache/numba
OUT=artifacts/20261126T1700Z_readme_duman
echo "=== tests/eval (eval_venv)" > $OUT/testler_log.txt
PYTHONPATH=src:tools $ENVROOT/eval_venv/bin/python -m pytest tests/eval -q -p no:cacheprovider >> $OUT/testler_log.txt 2>&1
echo "exit eval=$?" >> $OUT/testler_log.txt
echo "=== tests/engine -m not gpu (boltz_venv)" >> $OUT/testler_log.txt
PYTHONPATH=src:tools $ENVROOT/boltz_venv/bin/python -m pytest tests/engine -q -m "not gpu" -p no:cacheprovider >> $OUT/testler_log.txt 2>&1
echo "exit engine=$?" >> $OUT/testler_log.txt
echo "=== tests/boltz (boltz_venv)" >> $OUT/testler_log.txt
PYTHONPATH=src:tools $ENVROOT/boltz_venv/bin/python -m pytest tests/boltz -q -m "not gpu" -p no:cacheprovider >> $OUT/testler_log.txt 2>&1
echo "exit boltz=$?" >> $OUT/testler_log.txt
echo bitti >> $OUT/testler_log.txt
