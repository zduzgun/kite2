#!/bin/bash
set -euo pipefail
project=$1
work=$2
mkdir -p "$work/reference-source" "$work/inputs"
git -C "$project" archive kite2-v1-final-freeze src configs/kite2_v1.json | tar -x -C "$work/reference-source"
mkdir -p "$work/reference-source/third_party/boltz-2.2.1"
cp "$project/third_party/boltz-2.2.1/SOURCE.json" "$work/reference-source/third_party/boltz-2.2.1/SOURCE.json"
python="$HOME/kite2_wsl/boltz_venv/bin/python"
"$python" - "$project" "$work/inputs" <<'PY'
import json
from pathlib import Path
from shutil import copyfile
import sys

root, dest = map(Path, sys.argv[1:])
dev = set((root / "splits/dev_ids.txt").read_text().split())
for case in ("10QH", "9PSQ", "10QV"):
    assert case in dev, case
    source = root / "data/bench_f/inputs" / case
    target = dest / case
    target.mkdir()
    copyfile(source / "reseptor_hazirlanmis.pdb", target / "receptor.pdb")
    for name in ("box.json", "query.sdf", "receptor.pdbqt", "query.pdbqt"):
        copyfile(source / "docking_girdileri" / name, target / name)
    box = json.loads((target / "box.json").read_text())
    lines = [
        f"{key}_{axis} = {value!r}\n"
        for key in ("center", "size")
        for axis, value in zip("xyz", box[f"{key}_A"], strict=True)
    ]
    (target / "config.txt").write_text("# Angstrom\n" + "".join(lines), encoding="utf-8")

ligands = dest / "screen-ligands"
ligands.mkdir()
for case in ("10QH", "10QV"):
    copyfile(dest / case / "query.sdf", ligands / f"{case}.sdf")
PY
find "$work/inputs" -type f -print0 | sort -z | xargs -0 sha256sum > "$work/INPUTS.sha256"
