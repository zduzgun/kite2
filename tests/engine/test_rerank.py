"""Plan 3B Görev 4: motorda ChemPLP yeniden sıralaması (CPU). Kristal ligand yalnız teknik poz kaynağı olarak okunur."""
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

import boltz_profile as bp
from kite2.engine import filters, inputs, refine, rerank, writer
from kite2.engine.config import EngineConfig
from kite2.engine.driver import EngineError

CASE = "8BHG"  # dev vakası (ayar alt kümesi)


def _poses(case=CASE):
    """Teknik pozlar: kristal pozu, iki ters çevrilmiş hali ve küçük gürültülü bir kopyası (sorgu atom sırasında)."""
    from rdkit import Chem
    from kite2.score.rescore import flip_candidates
    inp = inputs.from_case_dir(bp.INPUTS / case)
    q = inputs.read_query(inp.query_sdf)
    x = Chem.RemoveHs(next(Chem.SDMolSupplier(str(bp.INPUTS / case / "kristal_ligand.sdf"), removeHs=False)))
    m = x.GetSubstructMatch(q, useChirality=True)
    heavy = x.GetConformer().GetPositions()[list(m)]
    rng = np.random.default_rng(11)
    sets = [heavy] + flip_candidates(heavy)[:2] + [heavy + rng.normal(0, 0.3, heavy.shape)]
    order = np.arange(q.GetNumAtoms())
    return inp, q, [(s, filters.pose_mol(q, xyz, order)) for s, xyz in enumerate(sets)]


def test_config_rescore_values():
    assert EngineConfig().rescore == "none"
    assert EngineConfig(rescore="chemplp_flip").rescore == "chemplp_flip"
    with pytest.raises(EngineError):
        EngineConfig(rescore="vina")


def test_with_prep_finds_bench_f_files(tmp_path):
    inp = inputs.from_case_dir(bp.INPUTS / CASE)
    assert inp.receptor_pdbqt.name == "receptor.pdbqt" and inp.query_pdbqt.name == "query.pdbqt"
    lonely = inputs.CaseInputs(inp.receptor_pdb, inp.box_json, tmp_path / "query.sdf")
    got = inputs.with_prep(lonely)
    assert got.receptor_pdbqt == inp.receptor_pdbqt and got.query_pdbqt is None


def test_engine_rerank_equals_offline_f2c(tmp_path):
    """Motorun seçimi `tools/rescore_offline.py` F2c seçimiyle aynı (aynı SDF pozlarından)."""
    from rdkit import Chem
    import rescore_offline
    inp, q, poses = _poses()
    writer.write_poses(tmp_path, [(m, {"KITE2_SAMPLE": s}) for s, m in poses], {})
    read = [m for m in Chem.SDMolSupplier(str(tmp_path / writer.POSES), removeHs=False)]
    ranked, info = rerank.chemplp_flip(q, inp, [(int(m.GetProp("KITE2_SAMPLE")), m) for m in read],
                                       refine.receptor_atoms(inp.receptor_pdb))
    _, picks, _ = rescore_offline.rescore_case(tmp_path, bp.INPUTS / CASE)
    off = picks["F2c"]
    assert (info["chosen"]["sample"], info["chosen"]["kind"]) == (off["sample"], off["kind"].replace("+clash", ""))
    assert np.array_equal(ranked[0][1].GetConformer().GetPositions(), off["mol"].GetConformer().GetPositions())
    assert info["pool_size"] > 0 and len({s for s, _, _ in ranked}) == len(ranked)


def test_rerank_without_receptor_pdbqt_is_input_error():
    inp, q, poses = _poses()
    with pytest.raises(EngineError) as e:
        rerank.chemplp_flip(q, replace(inp, receptor_pdbqt=None), poses, refine.receptor_atoms(inp.receptor_pdb))
    assert e.value.code == rerank.E_RESCORE_INPUT


def test_rerank_without_query_pdbqt_uses_sdf_tree():
    inp, q, poses = _poses()
    ranked, info = rerank.chemplp_flip(q, replace(inp, query_pdbqt=None), poses,
                                       refine.receptor_atoms(inp.receptor_pdb))
    assert np.isfinite(info["chosen"]["chemplp"]) and ranked
    ok, reason = filters.check(q, ranked[0][1])
    assert ok, reason
