"""Plan 5 Görev 1 ölçümü: gövde önbelleğinin boyutu ve süresi (GPU, salt okuma).
`structure_module.sample` yakalanır; örnekleme yapılmaz. Ölçülen: s_inputs, s_trunk ve diffusion_conditioning
tensörlerinin şekli ve baytı, gövde ileri geçiş süresi. 10 bin kompleks için önbellek boyutu buradan çıkar."""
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
from kite2.engine.config import load_config  # noqa: E402

cfg = load_config(ROOT / "configs/kite2_v1.json")
ids = sys.argv[1:] or ["10gs", "13gs", "16pk"]

driver.require_cuda()
t0 = time.perf_counter()
model = fastload.load_fast(settings=cfg.inference_settings(), use_kernels=cfg.use_kernels)
from boltz.data.mol import load_canonicals  # noqa: E402
canon = load_canonicals(MOL_DIR)
print(f"model yuklendi {time.perf_counter() - t0:.1f} s")


class Stop(Exception):
    pass


captured = {}


def fake_sample(module, **kw):
    captured.clear()
    captured.update(kw)
    raise Stop()


# sampler.install, partial(kite_sample, ...) kurar; modül genelindeki adı değiştirmek yeterli
from kite2.engine import sampler as _sampler  # noqa: E402

_sampler.kite_sample = fake_sample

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
        torch.cuda.synchronize()
        t1 = time.perf_counter()
        try:
            driver.predict(model, batch, cfg.inference_settings(), 20261101,
                           feats.fixed_coords.cuda(), feats.fixed_mask.cuda())
        except Stop:
            pass
        torch.cuda.synchronize()
        dt = time.perf_counter() - t1

        def size_of(x):
            return x.numel() * x.element_size() if torch.is_tensor(x) else 0

        parts = {}
        for k in ("s_trunk", "s_inputs"):
            v = captured.get(k)
            if torch.is_tensor(v):
                parts[k] = (tuple(v.shape), str(v.dtype), size_of(v))
        dc = captured.get("diffusion_conditioning", {})
        for k, v in dc.items():
            if torch.is_tensor(v):
                parts[k] = (tuple(v.shape), str(v.dtype), size_of(v))
            else:
                parts[k] = (type(v).__name__, "-", 0)
        total = sum(p[2] for p in parts.values())
        n_tok = int(batch["token_index"].shape[1])
        n_atom = int(batch["atom_pad_mask"].shape[1])
        rows.append(dict(id=pid, s=round(dt, 2), n_token=n_tok, n_atom=n_atom, bytes=total))
        print(f"\n== {pid}: govde {dt:.2f} s, belirtec {n_tok}, atom {n_atom}, onbellek {total / 1e6:.2f} MB")
        for k, (shape, dt_, b) in sorted(parts.items(), key=lambda kv: -kv[1][2]):
            print(f"   {k:20s} {str(shape):28s} {dt_:14s} {b / 1e6:7.2f} MB")
    except Exception as e:  # noqa: BLE001
        print(f"{pid}: HATA {type(e).__name__}: {e}")

if rows:
    b = np.array([r["bytes"] for r in rows], dtype=float)
    s = np.array([r["s"] for r in rows])
    print(f"\nOZET: vaka basina onbellek ortalama {b.mean() / 1e6:.2f} MB, azami {b.max() / 1e6:.2f} MB")
    print(f"10161 vaka icin: {b.mean() * 10161 / 1e9:.1f} GB (fp32), yarisi bf16 ile ~{b.mean() * 10161 / 2e9:.1f} GB")
    print(f"govde suresi ortalama {s.mean():.2f} s -> 10161 vaka {s.mean() * 10161 / 3600:.1f} GPU-saat")
    print(json.dumps(rows, ensure_ascii=False))
