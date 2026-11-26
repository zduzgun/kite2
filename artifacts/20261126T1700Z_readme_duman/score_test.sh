set -u
cd /mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2
export ENVROOT=$HOME/kite2_wsl NUMBA_CACHE_DIR=$HOME/kite2_wsl/cache/numba
for V in eval_venv boltz_venv; do
  echo "=== tests/score ($V)"
  PYTHONPATH=src:tools $ENVROOT/$V/bin/python -m pytest tests/score -q -p no:cacheprovider 2>&1 | tail -4
done
git status --short | head
