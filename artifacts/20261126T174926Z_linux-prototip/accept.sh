#!/bin/bash
set -euo pipefail
work=$1
project=$2
fixture="$work/inputs"
bundle="$work/KITE2 Linux"
dest="$work/candidate"
mkdir "$dest"
mount --make-rprivate /
sandbox=$(mktemp -d /tmp/kite2-portable-XXXXXXXX)
trap 'umount "$sandbox/KITE2 sirket ici" "$sandbox/inputs" "$sandbox/results" 2>/dev/null || true; rmdir "$sandbox/KITE2 sirket ici" "$sandbox/inputs" "$sandbox/results" "$sandbox"' EXIT
kit="$sandbox/KITE2 sirket ici"
inputs="$sandbox/inputs"
out="$sandbox/results"
mkdir "$kit" "$inputs" "$out"
mount --bind "$bundle" "$kit"
mount --bind "$fixture" "$inputs"
mount --bind "$dest" "$out"
mount -t tmpfs -o size=1m tmpfs "$HOME/kite2_wsl"
mount -t tmpfs -o size=1m tmpfs "$project"
host_python=$(readlink -f /usr/bin/python3)
if [[ -x "$host_python" ]]; then
    mount --bind /dev/null "$host_python"
fi
test ! -x /usr/bin/python3
test ! -e "$HOME/kite2_wsl/boltz_venv"
test ! -e "$project/src"
ip -brief link > "$out/network.txt"
test "$(awk '{print $1, $2}' "$out/network.txt")" = "lo DOWN"
test -z "$(ip route show)"
{
    printf 'Bundled root: %s\n' "$kit"
    printf 'Host Python: hidden\nReference environment: hidden\nProject directory: hidden\nNetwork: loopback down; no route\n'
} > "$out/isolation.txt"
"$kit/kite2" --version
"$kit/kite2" doctor --verify-weights > "$out/doctor.json"
if "$kit/kite2" dock --receptor "$inputs/10QH/receptor.pdb" --ligand "$inputs/10QH/query.sdf" \
      --box /dev/null --out "$out/invalid" 2>"$out/invalid.log"; then
    printf 'Invalid config unexpectedly accepted\n' >&2
    exit 1
else
    rc=$?
    test "$rc" -eq 2
    test ! -e "$out/invalid"
fi
for id in 10QH 9PSQ; do
    case="$inputs/$id"
    "$kit/kite2" dock --receptor "$case/receptor.pdb" --box "$case/config.txt" \
        --ligand "$case/query.sdf" --out "$out/dock-$id"
    printf 'candidate dock %s completed\n' "$id"
done
case="$inputs/10QH"
"$kit/kite2" screen --receptor "$case/receptor.pdb" --box "$case/config.txt" \
    --ligands "$inputs/screen-ligands" --out "$out/screen"
printf 'candidate screen completed\n'
