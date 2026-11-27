"""Linux prototype argument and path adapter. The frozen engine runs unmodified."""

import argparse
import json
import math
from pathlib import Path
import re
from shutil import copyfile
import sys

WORKER = Path(__file__).resolve().parent
PRESET = WORKER / "configs/kite2_v1.json"
POCKET_FIELDS = tuple(f"{key}_{axis}" for key in ("center", "size") for axis in "xyz")
NUMBER = re.compile(r"[+-]?(?:[0-9]+(?:[.,][0-9]*)?|[.,][0-9]+)(?:[eE][+-]?[0-9]+)?")
sys.path.insert(0, str(WORKER / "src"))


def read_pocket(source: Path) -> dict:
    values = {}
    for position, raw in enumerate(source.read_text(encoding="utf-8-sig").splitlines(), 1):
        line = raw.partition("#")[0].strip()
        if not line:
            continue
        name, sep, value = (part.strip() for part in line.partition("="))
        name = name.lower()
        if not sep or name not in POCKET_FIELDS or name in values or not NUMBER.fullmatch(value):
            raise ValueError(f"{source}:{position}: invalid or duplicate pocket field")
        value = float(value.replace(",", "."))
        if not math.isfinite(value) or (name.startswith("size_") and value <= 0):
            raise ValueError(f"{source}:{position}: use finite centers and positive sizes in Angstroms")
        values[name] = value
    missing = [key for key in POCKET_FIELDS if key not in values]
    if missing:
        raise ValueError(f"{source}: missing {', '.join(missing)}")
    return {"center_A": [values[key] for key in POCKET_FIELDS[:3]],
            "size_A": [values[key] for key in POCKET_FIELDS[3:]]}


def doctor(verify: bool) -> int:
    import torch
    from kite2.engine import base, driver, fastload
    from kite2.engine.dock import MOL_DIR

    base.verify_boltz_base()
    driver.require_cuda()
    receipt = fastload.verify_weight_cache() if verify else fastload.check_weight_cache()
    fastload.kernel_env()
    if not MOL_DIR.is_dir():
        raise ValueError(f"Chemical component data missing: {MOL_DIR}")
    print(json.dumps({
        "status": "ok", "python": sys.executable, "torch": torch.__version__,
        "cuda": torch.version.cuda, "device": torch.cuda.get_device_name(0),
        "bf16": torch.cuda.is_bf16_supported(),
        "weight_sha256": receipt["files"]["state_dict.pt"]["sha256"],
        "full_weight_check": verify,
    }, indent=2))
    return 0


def job(args) -> int:
    from kite2.engine.cli import main as engine_main

    box = read_pocket(args.box)
    receptor_pdbqt = args.receptor_pdbqt or args.box.parent / "receptor.pdbqt"
    for source in (args.receptor, receptor_pdbqt):
        if not source.is_file():
            raise ValueError(f"Required input not found: {source}")
    ligand = args.ligand
    if not ligand.is_file() and not (args.command == "screen" and ligand.is_dir()):
        raise ValueError(f"Ligand input not found: {ligand}")

    args.out.mkdir(parents=True, exist_ok=False)
    staged = args.out / ".kite2-inputs"
    staged.mkdir()
    copyfile(args.box, staged / "config.txt")
    box_path = staged / "box.json"
    box_path.write_text(json.dumps(box) + "\n", encoding="utf-8")
    copyfile(receptor_pdbqt, staged / "receptor.pdbqt")
    ligand_key = "--ligand" if args.command == "dock" else "--ligands"
    flags = [
        args.command, "--receptor", str(args.receptor), "--box", str(box_path),
        ligand_key, str(ligand), "--config", str(PRESET),
        "--seed", str(args.seed), "--out", str(args.out),
    ]
    return engine_main(flags)


def main() -> int:
    parser = argparse.ArgumentParser(prog="kite2", description="KITE2 v1 offline Linux GPU prototype")
    parser.add_argument("--version", action="version", version="KITE2 v1 Linux prototype (1c0f02f)")
    commands = parser.add_subparsers(dest="command", required=True)
    health = commands.add_parser("doctor", help="check bundled model and CUDA runtime")
    health.add_argument("--verify-weights", action="store_true")
    for name, help_text in (("dock", "dock a single ligand"), ("screen", "screen an SDF file or folder")):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("--receptor", type=Path, required=True, help="prepared receptor PDB")
        command.add_argument("--box", type=Path, required=True, help="pocket config.txt")
        command.add_argument("--receptor-pdbqt", type=Path,
                             help="prepared receptor PDBQT (default: receptor.pdbqt next to config.txt)")
        command.add_argument("--ligand" if name == "dock" else "--ligands", dest="ligand",
                             type=Path, required=True)
        command.add_argument("--out", type=Path, required=True, help="new results directory")
        command.add_argument("--seed", type=int, default=20261201)
    args = parser.parse_args()
    try:
        if args.command == "doctor":
            return doctor(args.verify_weights)
        return job(args)
    except (OSError, ValueError) as error:
        print(f"KITE2: {error}", file=sys.stderr)
        return 2
    except RuntimeError as error:
        print(f"KITE2: {error}", file=sys.stderr)
        return 5


if __name__ == "__main__":
    sys.exit(main())
