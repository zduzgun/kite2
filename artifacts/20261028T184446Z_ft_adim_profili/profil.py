"""A7: bir eğitim adımında CPU öznitelik üretiminin payı (dizüstü, başka GPU işi yokken).

Her kompleks için: (a) `ft_cache.build_feats` (CPU: yapı, kırpma, öznitelik) ayrı ölçülür; (b) eğitim adımının tamamı
(`Batcher.step`: öznitelikler, önbellek okuma, koşullama, gürültü giderme, kayıp) ve geri yayılım, GPU eşzamanlı.
Pay = (a) / (b). İyileştirici adımı ölçülmez (parametre sayısına bağlı sabit). İki tur: ilki ısınma, ikincisi ölçülür."""
import json
import statistics as st
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, "tools")
import ft_cache as fc  # noqa: E402
import ft_data as fd  # noqa: E402
import ft_train as ft  # noqa: E402
from boltz.data.mol import load_canonicals  # noqa: E402
from kite2.engine.config import load_config  # noqa: E402

out, ids_path, cases, cache, targets_path = (Path(x) for x in sys.argv[1:6])
mults = [int(x) for x in sys.argv[6].split(",")]
mol_dir = Path.home() / "kite2_wsl/cache/boltz/mols"
cfg = load_config(fc.CONFIG)
canon = load_canonicals(mol_dir)
targets = fd.load_targets(targets_path)
ids = [i for i in ids_path.read_text().split() if fc.cache_path(cache, i).exists() and i in targets]
model = fc.load_model(cfg)
params = [p for _, p in ft.trainable_parameters(model)]
model.train()
b = ft.Batcher(model, cfg, canon, mol_dir, cache, targets, "T1")
gen = torch.Generator(device="cuda").manual_seed(20261201)
res = {}
for m in mults:
    rows = []
    for rnd in range(2):
        for pid in ids:
            t0 = time.perf_counter()
            fc.build_feats(cases / pid, cfg, canon, mol_dir)
            t1 = time.perf_counter()
            torch.cuda.synchronize()
            t2 = time.perf_counter()
            loss, info = b.step(pid, cases, gen, m)
            loss.backward()
            for p in params:
                p.grad = None
            torch.cuda.synchronize()
            t3 = time.perf_counter()
            if rnd == 1:
                rows.append(dict(id=pid, feats_s=t1 - t0, step_s=t3 - t2, n_atom=info["n_atom"]))
    f = [r["feats_s"] for r in rows]
    s = [r["step_s"] for r in rows]
    res[m] = dict(n=len(rows), feats_median_s=st.median(f), step_median_s=st.median(s),
                  share_median=st.median([a / c for a, c in zip(f, s)]), share_of_sums=sum(f) / sum(s),
                  peak_mib=round(torch.cuda.max_memory_allocated() / 2 ** 20))
    torch.cuda.reset_peak_memory_stats()
    print(m, json.dumps(res[m]), flush=True)
(out / "profil.json").write_text(json.dumps(dict(gpu=torch.cuda.get_device_name(0), ids=len(ids), results=res),
                                            indent=1), encoding="utf-8")
