"""Plan 5 Görev 1, seçenek B ölçümü (GPU, salt okuma).
Soru: koşullama çıktısı yerine girdisini (s_inputs, s_trunk, z_trunk, relative_position_encoding) saklarsak
disk ne kadar düşer ve eğitim adımına ne kadar yeniden hesap eklenir?
Yöntem: `model.diffusion_conditioning` sarılır; girdileri ve çağrı süresi ölçülür. Örnekleme yapılmaz."""
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

ROOT = Path("/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE2")
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))
CASES = Path.home() / "kite2_wsl/work/20261022T134919Z_train_prep/cases"
MOL_DIR = Path.home() / "kite2_wsl/cache/boltz/mols"

from kite2.engine import crop, driver, fastload, featurize, inputs as inp, structure  # noqa: E402
from kite2.engine import sampler as _sampler  # noqa: E402
from kite2.engine.config import load_config  # noqa: E402

cfg = load_config(ROOT / "configs/kite2_v1.json")
ids = sys.argv[1:] or ["10gs", "13gs", "16pk"]
driver.require_cuda()
model = fastload.load_fast(settings=cfg.inference_settings(), use_kernels=cfg.use_kernels)
from boltz.data.mol import load_canonicals  # noqa: E402

canon = load_canonicals(MOL_DIR)


class Stop(Exception):
    pass


def fake_sample(module, **kw):
    raise Stop()


_sampler.kite_sample = fake_sample

real_dc = model.diffusion_conditioning
cap = {}


class Wrap(torch.nn.Module):
    def __init__(self, inner):
        super().__init__()
        self.inner = inner

    def forward(self, s_trunk=None, z_trunk=None, relative_position_encoding=None, feats=None, *a, **k):
        # hem konumsal (checkpoint) hem anahtarlı çağrıyı karşıla
        if s_trunk is None and a:
            s_trunk, z_trunk, relative_position_encoding, feats = (list(a) + [None] * 4)[:4]
        cap["s_trunk"] = s_trunk
        cap["z_trunk"] = z_trunk
        cap["rel_pos"] = relative_position_encoding
        torch.cuda.synchronize()
        t = time.perf_counter()
        out = self.inner(s_trunk=s_trunk, z_trunk=z_trunk,
                         relative_position_encoding=relative_position_encoding, feats=feats)
        torch.cuda.synchronize()
        cap["dc_s"] = time.perf_counter() - t
        return out


model.diffusion_conditioning = Wrap(real_dc)

rows = []
for pid in ids:
    case = CASES / pid
    try:
        ci = inp.with_prep(inp.CaseInputs(receptor_pdb=case / "reseptor_hazirlanmis.pdb",
                                          box_json=case / "docking_girdileri/box.json",
                                          query_sdf=case / "docking_girdileri/query.sdf"))
        box = inp.load_box(ci.box_json)
        kt = structure.build_target(ci, 20261101, MOL_DIR, canonicals=canon)
        cropped, _ = crop.pocket_crop(kt, box, cfg)
        feats = featurize.featurize(cropped, 20261101, featurize.molecules_for(cropped, canon, MOL_DIR))
        batch = driver.to_device(feats.batch)
        cap.clear()
        try:
            driver.predict(model, batch, cfg.inference_settings(), 20261101,
                           feats.fixed_coords.cuda(), feats.fixed_mask.cuda())
        except Stop:
            pass

        def info(x):
            if not torch.is_tensor(x):
                return (type(x).__name__, "-", 0)
            return (tuple(x.shape), str(x.dtype), x.numel() * x.element_size())

        parts = {k: info(cap.get(k)) for k in ("s_trunk", "z_trunk", "rel_pos")}
        # s_inputs ayrica saklanmali (kosullamanin girdisi degil, structure_module'e gidiyor)
        b_in = sum(p[2] for p in parts.values())
        n_tok = int(batch["token_index"].shape[1])
        rows.append(dict(id=pid, n_token=n_tok, bytes_in=b_in, dc_s=round(cap.get("dc_s", float("nan")), 4)))
        print(f"\n== {pid}: belirtec {n_tok}, kosullama yeniden hesap {cap.get('dc_s', 0):.3f} s")
        for k, (sh, dt, b) in sorted(parts.items(), key=lambda kv: -kv[1][2]):
            print(f"   {k:10s} {str(sh):26s} {dt:16s} {b / 1e6:7.2f} MB")
        print(f"   {'TOPLAM':10s} {'':26s} {'':16s} {b_in / 1e6:7.2f} MB")
    except Exception as e:  # noqa: BLE001
        print(f"{pid}: HATA {type(e).__name__}: {e}")

if rows:
    b = np.array([r["bytes_in"] for r in rows], dtype=float)
    d = np.array([r["dc_s"] for r in rows])
    N = 9908
    print(f"\nOZET (secenek B): vaka basina {b.mean() / 1e6:.2f} MB")
    print(f"  {N} vaka: {b.mean() * N / 1e9:.1f} GB  (secenek A: 52,07 MB -> {52.07e6 * N / 1e9:.1f} GB)")
    print(f"  kazanc: {100 * (1 - b.mean() / 52.07e6):.0f}% daha az disk")
    print(f"  egitim adimina eklenen: {d.mean():.3f} s (kosullama yeniden hesabi)")
    print(json.dumps(rows, ensure_ascii=False))
