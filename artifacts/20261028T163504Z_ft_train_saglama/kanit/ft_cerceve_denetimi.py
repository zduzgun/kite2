"""Plan 5 Görev 2 doğrulaması (CPU, salt okuma): eğitimde reseptör koordinatları nereden alınmalı?
`batch["coords"]` (özniteliklerden) ile `feats.fixed_coords` (reseptör çerçevesi, çıkarımda örnekleyicinin
kullandığı) aynı mı? Hedef ligand (kristal, reseptör çerçevesinde) hangisiyle tutarlı?
Ölçüt: hedef ligand atomlarının sabit reseptör atomlarına en küçük uzaklığı. Doğru çerçevede çoğunlukla 3-4 A,
hiçbir zaman < 1.5 A olmamalı; yanlış çerçevede çarpışma ya da kopukluk görülür."""
import sys
from pathlib import Path

import numpy as np

ROOT = Path("/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE2")
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))
CASES = Path.home() / "kite2_wsl/work/20261022T134919Z_train_prep/cases"
MOL_DIR = Path.home() / "kite2_wsl/cache/boltz/mols"

import ft_cache as fc  # noqa: E402
import ft_data as fd  # noqa: E402
from boltz.data.mol import load_canonicals  # noqa: E402
from kite2.engine.config import load_config  # noqa: E402

cfg = load_config(ROOT / "configs/kite2_v1.json")
canon = load_canonicals(MOL_DIR)
targets = fd.load_targets(ROOT / "artifacts/20261028T122236Z_ft_data/targets.npz")
ids = sys.argv[1:] or ["10gs", "13gs", "16pk", "1a0q", "1af6"]


def kabsch_rmsd(a, b):
    ac, bc = a - a.mean(0), b - b.mean(0)
    u, _, vt = np.linalg.svd(ac.T @ bc)
    d = np.sign(np.linalg.det(u @ vt))
    r = u @ np.diag([1, 1, d]) @ vt
    return float(np.sqrt(((ac @ r - bc) ** 2).sum(1).mean()))


for pid in ids:
    kt, feats = fc.build_feats(CASES / pid, cfg, canon, MOL_DIR)
    fixed = feats.fixed_mask[0].numpy()
    fx = feats.fixed_coords[0].numpy()                       # reseptör çerçevesi
    bc = feats.batch["coords"].float()
    bc = (bc[0, 0] if bc.dim() == 4 else bc[0]).numpy()      # özniteliklerdeki koordinatlar
    lig = np.asarray(feats.query_atoms)
    tgt = targets[pid][0]                                    # (n_lig, 3) kristal, reseptör çerçevesinde

    diff = np.abs(fx[fixed] - bc[fixed])
    print(f"\n== {pid}: sabit atom {int(fixed.sum())}, ligand {len(lig)}")
    print(f"   sabit atomlarda |fixed_coords - batch['coords']|: azami {diff.max():.4f}, ortalama {diff.mean():.4f} A")
    print(f"   aralarindaki en iyi katı hizalama RMSD'si: {kabsch_rmsd(fx[fixed], bc[fixed]):.4f} A")
    print(f"   batch['coords'] ligand atomlari (cikarimda): ilk 2 {np.round(bc[lig][:2], 2).tolist()}")
    for tag, rec in (("fixed_coords", fx[fixed]), ("batch['coords']", bc[fixed])):
        d = np.linalg.norm(tgt[:, None, :] - rec[None, :, :], axis=-1).min(axis=1)
        print(f"   hedef ligand -> reseptor (cerceve: {tag:16s}) en yakin uzaklik: min {d.min():6.2f}  "
              f"ortanca {np.median(d):6.2f}  maks {d.max():6.2f} A")
