"""A5 bağımsız ağırlık denetimi: sonlu değerler, donuk modüller tabanla bit düzeyinde aynı, EMA gerçekten yazılmış,
motorun SHA256 yolu (`fastload.resolve_cache`) yapılandırmayı kabul ediyor."""
import json
import sys
from pathlib import Path

import torch

from kite2.engine import fastload

W, cfg_path = Path(sys.argv[1]), Path(sys.argv[2])
sd = torch.load(W / "weights/state_dict.pt", map_location="cpu", weights_only=True)
base = torch.load(fastload.CACHE_DIR / "state_dict.pt", map_location="cpu", weights_only=True)
ck = torch.load(W / "ckpt/last.pt", map_location="cpu", weights_only=False)  # son kontrol noktası: EMA yazılmadan önce
same_keys = set(sd) == set(base)
finite = all(bool(torch.isfinite(v).all()) for v in sd.values() if v.is_floating_point())
changed = [k for k in sd if not torch.equal(sd[k], base[k])]
outside = [k for k in changed if not k.startswith("structure_module.")]
names = list(ck["params"])
ema_written = all(torch.equal(sd[n], s.to(sd[n].dtype)) for n, s in zip(names, ck["ema"]["shadow"]))
raw_differs = any(not torch.equal(sd[n], ck["params"][n]) for n in names)
dmax = max(float((sd[k].float() - base[k].float()).abs().max()) for k in changed) if changed else 0.0
cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
resolved = fastload.resolve_cache(cfg["weights_cache"], cfg["weights_sha256"])
bad = dict(cfg, weights_sha256="0" * 64)
try:
    fastload.resolve_cache(bad["weights_cache"], bad["weights_sha256"])
    wrong_sha_rejected = False
except Exception as e:  # noqa: BLE001
    wrong_sha_rejected = "E_WEIGHT_CACHE" in str(e)
rep = dict(n_tensors=len(sd), same_keys=same_keys, finite=finite, n_changed=len(changed),
           n_trainable=len(names), n_changed_outside_structure_module=len(outside), outside_examples=outside[:5],
           max_abs_diff_vs_base=dmax, ema_step=ck["ema"]["step"], ckpt_step=ck["step"],
           ema_written_to_weights=ema_written, raw_params_differ_from_ema=raw_differs,
           resolve_cache=str(resolved), wrong_sha_rejected=wrong_sha_rejected)
rep["ok"] = bool(same_keys and finite and not outside and changed and ema_written and raw_differs
                 and wrong_sha_rejected)
print(json.dumps(rep, indent=1, ensure_ascii=False))
sys.exit(0 if rep["ok"] else 3)
