#!/bin/bash
set -euo pipefail
scripts=$1
work=$2
bundle=$3
source_env="$HOME/kite2_wsl"
source_zig="$source_env/bin/zig-0.15.2/venv/lib/python3.11/site-packages/ziglang"
[[ ! -e "$bundle" ]]
mkdir -p "$bundle"/{runtime,models,data,work}
mkdir -p "$bundle/work"/{home/kite2_wsl/cache/{kite2,boltz},tmp,cache/{xdg,torch,triton,zig}}
mkdir -p "$bundle/runtime"/{python,zig,worker}
rsync -a --exclude='__pycache__' "$source_env/python/cpython-3.11.17-linux-x86_64-gnu/" "$bundle/runtime/python/"
rsync -a --exclude='__pycache__' --exclude='_virtualenv.py' --exclude='_virtualenv.pth' \
    "$source_env/boltz_venv/lib/python3.11/site-packages/" "$bundle/runtime/python/lib/python3.11/site-packages/"
rsync -a --exclude='__pycache__' "$source_zig/" "$bundle/runtime/zig/"
rsync -a "$work/reference-source/" "$bundle/runtime/worker/"
install -m 0644 "$scripts/portable_cli.py" "$bundle/runtime/worker/portable_cli.py"
install -m 0755 "$scripts/zigcc" "$bundle/runtime/zigcc"
cp -a "$source_env/cache/kite2/boltz2_conf" "$bundle/models/"
cp -a "$source_env/cache/boltz/mols" "$bundle/data/"
bundle=$(realpath "$bundle")
ln -sr "$bundle/models/boltz2_conf" "$bundle/work/home/kite2_wsl/cache/kite2/boltz2_conf"
ln -sr "$bundle/data/mols" "$bundle/work/home/kite2_wsl/cache/boltz/mols"
rustc="$HOME/.cargo/bin/rustc"
ZIG_GLOBAL_CACHE_DIR="$bundle/work/cache/zig" ZIG_LOCAL_CACHE_DIR="$bundle/work/cache/zig" \
    "$rustc" --edition=2024 -C opt-level=s -C lto -C codegen-units=1 -C strip=symbols -C panic=abort \
    -C "linker=$bundle/runtime/zigcc" "$scripts/launcher.rs" -o "$bundle/kite2"
cat > "$bundle/config.example.txt" <<'CONFIG'
# Pocket centers and full side lengths in Angstroms
center_x = 0
center_y = 0
center_z = 0
size_x = 20
size_y = 20
size_z = 20
CONFIG
install -m 0644 "$scripts/KULLANIM.md" "$bundle/README.md"
(cd "$bundle" && find kite2 runtime models data config.example.txt README.md -type f -print0 | sort -z | xargs -0 sha256sum) \
    > "$bundle/SHA256SUMS"
stat -c '%s %n' "$bundle/kite2"
du -sh "$bundle" "$bundle"/{runtime,models,data}
"$bundle/kite2" --version
