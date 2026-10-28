"""ChemPLP ile yeniden sıralama (Plan 3B, `EngineConfig.rescore="chemplp_flip"`; çevrimdışı seçenek F2c).

Süzgeçten geçen her örnek için: örneğin kendisi ve ağır atom merkezinden geçen üç ana eksen etrafında 180 derece
çevrilmiş hali kesin ChemPLP puanında cilalanır (`kite2.score`); süzgeçten geçen adaylar havuzu oluşturur. Seçim
havuzdaki en iyi (en küçük) ChemPLP puanıdır; seçilen poza motorun çakışma gidericisi uygulanır (süzgeci bozarsa
seçilen poz olduğu gibi kalır). Havuz boşsa güven sırasının ilk örneği seçilir (aynı son adımla). Bu akış
`tools/rescore_offline.py` F2c seçimiyle aynıdır (test: `tests/engine/test_rerank.py`).

Çıktı sırası: her örnek için kendi en iyi adayı, ChemPLP puanına göre; seçilen ilk sırada.
Plan 4 (`rescore="learned"`): `choose` verilirse boş olmayan havuzda seçimi o yapar (`kite2.engine.ranker`); havuz,
son adım, geri dönüş ve çıktı sırası aynıdır.
"""
import time

import numpy as np

E_RESCORE_INPUT = "E_RESCORE_INPUT"


def _with_xyz(mol, heavy_xyz):
    from rdkit import Chem
    from rdkit.Geometry import Point3D
    m = Chem.Mol(mol)
    conf = m.GetConformer()
    for i, p in enumerate(np.asarray(heavy_xyz, dtype=np.float64)):
        conf.SetAtomPosition(i, Point3D(*p))
    return m


def chemplp_flip(query_mol, inputs, poses: list, rec_atoms, keep_pool: list | None = None,
                 choose=None) -> tuple[list, dict]:
    """`poses`: [(örnek, mol)] güven sırasıyla (ilk en iyi). Dönüş: ([(örnek, mol, props)] seçilen ilk, bilgi).
    `keep_pool` liste verilirse süzgeçten geçen bütün adaylar oluşma sırasıyla eklenir (Plan 4 Görev 3 öznitelik
    kaydı; seçim değişmez). `choose(havuz) -> (sıra, bilgi)` verilirse boş olmayan havuzda seçimi o yapar."""
    from kite2.engine import filters, refine
    from kite2.engine.driver import EngineError
    from kite2.score.rescore import CasePaths, CaseScorer, flip_candidates

    t0 = time.perf_counter()
    if inputs.receptor_pdbqt is None:
        raise EngineError(f"{E_RESCORE_INPUT}: receptor.pdbqt yok (kutu dosyasının klasöründe aranır)")
    try:
        scorer = CaseScorer(CasePaths(inputs.receptor_pdbqt, inputs.query_sdf, inputs.query_pdbqt, inputs.box_json))
    except (ValueError, OSError) as e:
        raise EngineError(f"{E_RESCORE_INPUT}: {e}") from e
    elem = [scorer.lig.mol.GetAtomWithIdx(int(i)).GetSymbol() for i in scorer.lig.heavy]
    if [a.GetSymbol() for a in query_mol.GetAtoms()] != elem:
        raise EngineError(f"{E_RESCORE_INPUT}: hazırlık dosyasının ağır atom sırası sorguyla uyuşmuyor")
    t_setup = time.perf_counter() - t0

    pool, per_sample = [], []
    for conf_rank, (s, mol) in enumerate(poses, start=1):
        xyz = mol.GetConformer().GetPositions()
        entry = {"sample": int(s), "conf_rank": conf_rank, "candidates": []}
        for kind, start in [("polish", xyz)] + [(f"flip{i}", f) for i, f in enumerate(flip_candidates(xyz))]:
            p = scorer.polish(start)
            pm = filters.repair_pseudo_stereo(query_mol, _with_xyz(mol, p["heavy_xyz"]))
            ok, reason = filters.check(query_mol, pm)
            entry["candidates"].append({"kind": kind, "chemplp": round(p["score"], 6), "filter": reason,
                                        "fit_rmsd": round(p["fit_rmsd"], 4), "hit_budget": p["hit_budget"]})
            if ok:
                pool.append(dict(sample=int(s), conf_rank=conf_rank, kind=kind, score=p["score"], mol=pm,
                                 terms=p["terms"], fit_rmsd=p["fit_rmsd"], n_evals=p["n_evals"],
                                 hit_budget=p["hit_budget"]))
        per_sample.append(entry)
    if keep_pool is not None:
        keep_pool.extend(pool)

    chooser = None
    if pool and choose is not None:
        i, chooser = choose(pool)
        best = pool[i]
    elif pool:
        best = min(pool, key=lambda c: c["score"])
    else:  # havuz boş: güven sırasının ilk örneği
        s, mol = poses[0]
        best = dict(sample=int(s), conf_rank=1, kind="orig", score=float("nan"), mol=mol)
    rmol, rinfo = refine.refine_clash(best["mol"], rec_atoms)
    rmol = filters.repair_pseudo_stereo(query_mol, rmol)
    r_ok, r_reason = filters.check(query_mol, rmol)
    if not r_ok:
        rinfo["reverted"] = r_reason
        rmol = best["mol"]

    by_sample = {}
    for c in sorted(pool, key=lambda c: c["score"]):
        by_sample.setdefault(c["sample"], c)
    ranked = [(best["sample"], rmol, {"KITE2_KIND": best["kind"] + "+clash", "KITE2_CHEMPLP": best["score"]})]
    ranked += [(c["sample"], c["mol"], {"KITE2_KIND": c["kind"], "KITE2_CHEMPLP": c["score"]})
               for s, c in sorted(by_sample.items(), key=lambda kv: kv[1]["score"]) if s != best["sample"]]
    info = {"method": "chemplp_flip" if choose is None else "learned",
            "chosen": {"sample": best["sample"], "kind": best["kind"], "conf_rank": best["conf_rank"],
                       "chemplp": best["score"]},
            "refine": rinfo, "pool_size": len(pool), "per_sample": per_sample,
            "setup_s": round(t_setup, 4), "total_s": round(time.perf_counter() - t0, 4)}
    if chooser is not None:
        info["ranker"] = chooser
    return ranked, info
