set -u
cd /mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2
export ENVROOT=$HOME/kite2_wsl
export BOLTZ_CACHE=$ENVROOT/cache/boltz TORCH_HOME=$ENVROOT/cache/torch TRITON_CACHE_DIR=$ENVROOT/cache/triton XDG_CACHE_HOME=$ENVROOT/cache/xdg CUDA_CACHE_PATH=$ENVROOT/cache/nv
OUT=artifacts/20261126T1700Z_readme_duman
mkdir -p $OUT
CASE=data/bench_f/inputs/10QH
S=$(date +%s)
PYTHONPATH=src:tools $ENVROOT/boltz_venv/bin/python -m kite2.engine.cli dock \
  --receptor $CASE/reseptor_hazirlanmis.pdb \
  --box $CASE/docking_girdileri/box.json \
  --ligand $CASE/docking_girdileri/query.sdf \
  --config configs/kite2_v1.json --seed 20261201 --out $OUT/10QH > $OUT/dock_log.txt 2>&1
echo "exit=$? sure=$(( $(date +%s) - S )) s" | tee $OUT/exit.txt
ls -la $OUT/10QH
python3 - <<'PY'
import json
r = json.load(open("artifacts/20261126T1700Z_readme_duman/10QH/result.json"))
print({k: r.get(k) for k in ("status", "seed", "n_valid", "top1_sample", "exit_code", "wall_s_in_process", "kite2_version")})
print("keys:", sorted(r.keys()))
PY
grep -c "^\$\$\$\$" $OUT/10QH/poses.sdf
