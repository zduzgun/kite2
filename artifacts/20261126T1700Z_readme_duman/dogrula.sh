set -u
cd /mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2
echo "--- envs"; ls ~/kite2_wsl 2>&1 | head -20
B=~/kite2_wsl/boltz_venv/bin/python; E=~/kite2_wsl/eval_venv/bin/python
$B -c "import sys,importlib.metadata as m,torch;print('boltz_venv py',sys.version.split()[0],'boltz',m.version('boltz'),'torch',torch.__version__)" 2>&1 | tail -2
$E -c "import sys,importlib.metadata as m;print('eval_venv py',sys.version.split()[0],'rdkit',m.version('rdkit'),'numpy',m.version('numpy'),'posebusters',m.version('posebusters'))" 2>&1 | tail -2
echo "--- CLI help"; PYTHONPATH=src:tools $B -m kite2.engine.cli --help 2>&1 | head -25
echo "--- gpu"; nvidia-smi --query-gpu=name,memory.used,memory.total --format=csv,noheader 2>&1 | head -2
echo "--- live procs"; ps aux | grep -E "kite2|boltz|pytest" | grep -v grep | head -5
