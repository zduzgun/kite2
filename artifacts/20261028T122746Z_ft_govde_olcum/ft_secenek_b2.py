"""Plan 5 Görev 1, seçenek B ince ölçüm (GPU, salt okuma).
İki soru:
 1. `relative_position_encoding` yalnız `feats`ten geliyor (boltz2.py:424). Saklanmasa, yeniden hesabı ne sürer?
 2. `z_trunk` fp32 saklanıyor ama gövde bf16 autocast altında koşuyor. bf16'ya yuvarlamak ne kadar bilgi kaybeder?
Sonuç: seçenek B'nin gerçek disk boyutu ve adım başına eklediği süre."""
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


_sampler.kite_sample = lambda module, **kw: (_ for _ in ()).throw(Stop())

cap = {}
real_dc = model.diffusion_conditioning


class Wrap(torch.nn.Module):
    def __init__(self, inner):
        super().__init__()
        self.inner = inner

    def forward(self, s_trunk=None, z_trunk=None, relative_position_encoding=None, feats=None, *a, **k):
        if s_trunk is None and a:
            s_trunk, z_trunk, relative_position_encoding, feats = (list(a) + [None] * 4)[:4]
        cap.update(z=z_trunk, s=s_trunk, rel=relative_position_encoding, feats=feats)
        return self.inner(s_trunk=s_trunk, z_trunk=z_trunk,
                          relative_position_encoding=relative_position_encoding, feats=feats)


model.diffusion_conditioning = Wrap(real_dc)

rows = []
for pid in ids:
    case = CASES / pid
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

    z, s, rel, fe = cap["z"], cap["s"], cap["rel"], cap["feats"]
    # 1. rel_pos yeniden hesap suresi
    with torch.inference_mode(), torch.autocast("cuda", dtype=torch.bfloat16):
        for _ in range(3):
            model.rel_pos(fe)
        torch.cuda.synchronize()
        t = time.perf_counter()
        for _ in range(10):
            rel2 = model.rel_pos(fe)
        torch.cuda.synchronize()
        rel_s = (time.perf_counter() - t) / 10
    same_rel = torch.equal(rel2.float(), rel.float())
    # 2. z_trunk bf16 yuvarlama kaybi
    zf = z.float()
    zb = zf.to(torch.bfloat16).float()
    err = (zf - zb).abs()
    scale = zf.abs()
    rel_err = (err / scale.clamp(min=1e-6))[scale > 1e-3]
    lossless = torch.equal(zf, zb)
    n_tok = int(batch["token_index"].shape[1])
    b_fp32 = z.numel() * 4 + s.numel() * 4 + s.numel() * 4   # z + s_trunk + s_inputs (s ile ayni boyut)
    b_bf16 = z.numel() * 2 + s.numel() * 4 + s.numel() * 4
    rows.append(dict(id=pid, n_token=n_tok, rel_s=rel_s, lossless=bool(lossless),
                     max_abs=float(err.max()), p999_rel=float(torch.quantile(rel_err.float(), 0.999)) if rel_err.numel() else 0.0,
                     b_fp32=b_fp32, b_bf16=b_bf16))
    print(f"\n== {pid} (belirtec {n_tok})")
    print(f"   rel_pos yeniden hesap: {rel_s * 1000:.1f} ms, cikti birebir ayni mi: {same_rel}")
    print(f"   z_trunk bf16 yuvarlama: kayipsiz mi {bool(lossless)}, azami mutlak fark {float(err.max()):.2e}, "
          f"bagil hata p99.9 {rows[-1]['p999_rel']:.2e}")
    print(f"   B onbellek: fp32 z ile {b_fp32 / 1e6:.2f} MB, bf16 z ile {b_bf16 / 1e6:.2f} MB")

N = 9908
f = np.array([r["b_fp32"] for r in rows], dtype=float).mean()
h = np.array([r["b_bf16"] for r in rows], dtype=float).mean()
rs = np.array([r["rel_s"] for r in rows]).mean()
print(f"\nOZET ({N} vaka):")
print(f"  A (her sey):            52,07 MB/vaka -> {52.07e6 * N / 1e9:.0f} GB")
print(f"  B, rel_pos saklanmaz, z fp32: {f / 1e6:.2f} MB/vaka -> {f * N / 1e9:.0f} GB")
print(f"  B, rel_pos saklanmaz, z bf16: {h / 1e6:.2f} MB/vaka -> {h * N / 1e9:.0f} GB")
print(f"  adima eklenen: rel_pos {rs * 1000:.1f} ms + kosullama ~30 ms")
print(f"  hepsi kayipsiz mi: {all(r['lossless'] for r in rows)}")
