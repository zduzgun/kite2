"""Plan 5 Görev 1 ölçümü (salt okuma): örneklemde hedef eşlemesinin süresi, simetri sayısı dağılımı,
ligand_atom_order'in birim olup olmadığı ve hata oranı. Çıktı: özet + başarısız kimlikler."""
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path("/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE2")
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))
CASES = Path.home() / "kite2_wsl/work/20261022T134919Z_train_prep/cases"
MOL_DIR = Path.home() / "kite2_wsl/cache/boltz/mols"

from kite2.engine import inputs as inp, structure  # noqa: E402
from legacy_eval.f3_mapping import mapping_targets_noh  # noqa: E402

n = int(sys.argv[1]) if len(sys.argv) > 1 else 60
ids = sorted(p.name for p in CASES.iterdir() if p.is_dir())
rng = np.random.default_rng(20261128)  # örneklem tohumu; seçim sonuca bakmadan
sample = [ids[i] for i in rng.choice(len(ids), size=min(n, len(ids)), replace=False)]

rows, fails = [], []
t0 = time.perf_counter()
for pid in sample:
    case = CASES / pid
    t1 = time.perf_counter()
    try:
        ci = inp.with_prep(inp.CaseInputs(receptor_pdb=case / "reseptor_hazirlanmis.pdb",
                                          box_json=case / "docking_girdileri/box.json",
                                          query_sdf=case / "docking_girdileri/query.sdf"))
        kt = structure.build_target(ci, seed=20261101, mol_dir=MOL_DIR)
        order = np.asarray(kt.ligand_atom_order)
        tg = mapping_targets_noh(kt.query_mol, case / "kristal_ligand.sdf")
        rows.append(dict(id=pid, s=round(time.perf_counter() - t1, 2), n_atom=int(len(order)),
                         n_sym=int(tg.shape[0]), identity=bool(np.array_equal(order, np.arange(len(order)))),
                         n_prot=int(kt.report.get("protein_residues", -1))))
    except Exception as e:  # noqa: BLE001
        fails.append(dict(id=pid, err=f"{type(e).__name__}: {e}"[:160], s=round(time.perf_counter() - t1, 2)))

tot = time.perf_counter() - t0
ok = len(rows)
print(f"ornek {len(sample)}, basarili {ok}, hata {len(fails)}, toplam {tot:.1f} s")
if ok:
    s = np.array([r["s"] for r in rows]); sym = np.array([r["n_sym"] for r in rows])
    at = np.array([r["n_atom"] for r in rows])
    print(f"sure/vaka: ortanca {np.median(s):.2f} s, p90 {np.percentile(s, 90):.2f} s, toplam tahmin "
          f"10161 vaka icin {np.median(s) * 10161 / 3600:.1f} sa (tek surec)")
    print(f"simetri: ortanca {int(np.median(sym))}, p90 {int(np.percentile(sym, 90))}, azami {int(sym.max())}, "
          f"n_sym=1 orani {float((sym == 1).mean()):.2f}")
    print(f"ligand agir atom: ortanca {int(np.median(at))}, azami {int(at.max())}")
    print(f"ligand_atom_order birim olan oran: {float(np.mean([r['identity'] for r in rows])):.3f}")
    big = [r for r in rows if r["n_sym"] > 16]
    print(f"n_sym > 16 olan vaka: {len(big)} {[(r['id'], r['n_sym']) for r in big][:5]}")
    # depolama tahmini: butun simetri eslesmeleri float32
    byt = float(np.mean(sym * at * 3 * 4))
    print(f"vaka basina hedef depolama (butun simetriler, float32): ortalama {byt:.0f} bayt, "
          f"10161 vaka icin {byt * 10161 / 1e6:.1f} MB")
for f in fails[:10]:
    print("HATA", f["id"], f["err"])
print(json.dumps(dict(n_sample=len(sample), ok=ok, fail=len(fails)), ensure_ascii=False))
