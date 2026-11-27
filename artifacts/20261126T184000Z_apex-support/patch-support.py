from pathlib import Path
import sys

root = Path(sys.argv[1])
worker = root / "runtime/worker"
engine = worker / "src/kite2/engine"

def patch(path, before, after, matches=1):
    text = path.read_text(encoding="utf-8")
    assert text.count(before) == matches, (path, before, text.count(before))
    path.write_text(text.replace(before, after), encoding="utf-8")

dock = engine / "dock.py"
patch(dock, "receptor=None, features: bool = False) -> int:", 
      "receptor=None, features: bool = False, pose_only: bool = False) -> int:")
patch(dock, "    inputs = inp.with_prep(inputs)  # Plan 3B:",
      "    if not pose_only:\n        inputs = inp.with_prep(inputs)  # Plan 3B:")
patch(dock, "confidence=not cfg.skip_confidence", "confidence=not (pose_only or cfg.skip_confidence)", matches=2)
patch(dock, '        scores = rank.sample_scores(out, feats.query_tokens)',
      '        scores = [{} for _ in coords] if pose_only else rank.sample_scores(out, feats.query_tokens)')
patch(dock, "        if cfg.skip_confidence:  #", "        if pose_only or cfg.skip_confidence:  #")
patch(dock, '        for r, s in enumerate(ranked, start=1):\n            samples[s]["rank"] = r',
      '        if not pose_only:\n            for r, s in enumerate(ranked, start=1):\n                samples[s]["rank"] = r')
patch(dock, '        if cfg.rescore in ("chemplp_flip", "learned"):\n            rec_atoms',
      '''        if pose_only:
            out_poses = [(poses[s], {"KITE2_SAMPLE": s}) for s in valid]
            result.update(operation="apex-support", scoring="disabled", exported_pose_count=len(out_poses))
        elif cfg.rescore in ("chemplp_flip", "learned"):
            rec_atoms''')
patch(dock, '        writer.write_poses(out_dir, out_poses, common)',
      '''        if pose_only:
            common.pop("KITE2_RANK_BY")
            common["KITE2_OPERATION"] = "apex-support"
        writer.write_poses(out_dir, out_poses, common, ranked_output=not pose_only)''')
patch(dock, '        result["top1_sample"] = top1',
      '        if not pose_only:\n            result["top1_sample"] = top1')

writer = engine / "writer.py"
patch(writer, "ranked: list[tuple], common: dict) -> Path:",
      "ranked: list[tuple], common: dict, *, ranked_output: bool = True) -> Path:")
patch(writer, '''        m.SetProp("_Name", f"kite2_rank{rank}")
        m.SetProp("KITE2_RANK", str(rank))''',
      '''        if ranked_output:
            m.SetProp("_Name", f"kite2_rank{rank}")
            m.SetProp("KITE2_RANK", str(rank))
        else:
            m.SetProp("_Name", f"kite2_sample{props['KITE2_SAMPLE']}")''')

cli = worker / "portable_cli.py"
patch(cli, "    for source in (args.receptor, receptor_pdbqt):",
      "    pose_only = args.command == 'apex-support'\n    sources = (args.receptor,) if pose_only else (args.receptor, receptor_pdbqt)\n    for source in sources:")
patch(cli, '''    copyfile(receptor_pdbqt, staged / "receptor.pdbqt")
    ligand_key = "--ligand" if args.command == "dock" else "--ligands"''',
      '''    if pose_only:
        from dataclasses import replace
        from kite2.engine.config import load_config
        from kite2.engine.dock import run_dock
        from kite2.engine.inputs import CaseInputs

        config = replace(load_config(PRESET), rescore="none", refine="none")
        return run_dock(CaseInputs(args.receptor, box_path, ligand), config, args.seed,
                        args.out, pose_only=True)
    copyfile(receptor_pdbqt, staged / "receptor.pdbqt")
    ligand_key = "--ligand" if args.command == "dock" else "--ligands"''')
patch(cli, 'version="KITE2 v1 Linux prototype (1c0f02f)"', 'version="KITE2 v1 Linux prototype (1c0f02f) + apex-support"')
patch(cli, '''for name, help_text in (("dock", "dock a single ligand"), ("screen", "screen an SDF file or folder")):''',
      '''for name, help_text in (("dock", "dock a single ligand"), ("screen", "screen an SDF file or folder"),
                            ("apex-support", "generate valid poses for Apex without internal scoring")):''')
patch(cli, '''        command.add_argument("--receptor-pdbqt", type=Path,
                             help="prepared receptor PDBQT (default: receptor.pdbqt next to config.txt)")
        command.add_argument("--ligand" if name == "dock" else "--ligands", dest="ligand",''',
      '''        if name != "apex-support":
            command.add_argument("--receptor-pdbqt", type=Path,
                                 help="prepared receptor PDBQT (default: receptor.pdbqt next to config.txt)")
        else:
            command.set_defaults(receptor_pdbqt=None)
        command.add_argument("--ligands" if name == "screen" else "--ligand", dest="ligand",''')

