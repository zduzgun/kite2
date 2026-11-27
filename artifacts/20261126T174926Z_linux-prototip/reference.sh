#!/bin/bash
set -euo pipefail
work=$1
python="$HOME/kite2_wsl/boltz_venv/bin/python"
source="$work/reference-source"
export PYTHONPATH="$source/src"
export PYTHONDONTWRITEBYTECODE=1
export TRITON_CACHE_DIR="$work/reference-triton"
export TORCH_HOME="$work/reference-torch"
export XDG_CACHE_HOME="$work/reference-xdg"
export TMPDIR="$work/reference-tmp"
export BOLTZ_CACHE="$HOME/kite2_wsl/cache/boltz"
mkdir -p "$TRITON_CACHE_DIR" "$TORCH_HOME" "$XDG_CACHE_HOME" "$TMPDIR" "$work/reference"
unset CC KITE2_RESCORE_WORKERS CUBLAS_WORKSPACE_CONFIG
ip -brief link > "$work/reference/network.txt"
test "$(awk '{print $1, $2}' "$work/reference/network.txt")" = "lo DOWN"
for id in 10QH 9PSQ; do
    case="$work/inputs/$id"
    "$python" -m kite2.engine.cli dock --receptor "$case/receptor.pdb" --box "$case/box.json" \
        --ligand "$case/query.sdf" --config "$source/configs/kite2_v1.json" --seed 20261201 \
        --out "$work/reference/dock-$id"
    printf 'reference dock %s completed\n' "$id"
done
case="$work/inputs/10QH"
"$python" -m kite2.engine.cli screen --receptor "$case/receptor.pdb" --box "$case/box.json" \
    --ligands "$work/inputs/screen-ligands" --config "$source/configs/kite2_v1.json" --seed 20261201 \
    --out "$work/reference/screen"
printf 'reference screen completed\n'
