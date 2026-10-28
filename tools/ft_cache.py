"""Plan 5 Görev 1: gövde önbelleği (boltz_venv; GPU gerekir).

Strateji B1 (ölçüm `artifacts/20261028T122746Z_ft_govde_olcum/OLCUM.md`, kullanıcı kararı 28.10.2026):
komplekste bir kez gövde koşulur ve difüzyon modülünün ihtiyaç duyduğu üç tensör saklanır:

  s_inputs  (1, N, 384) fp32    difüzyona doğrudan gider
  s_trunk   (1, N, 384) fp32    difüzyona ve koşullamaya gider
  z_trunk   (1, N, N, 128) fp32 yalnız koşullamanın girdisi

`relative_position_encoding` saklanmaz: `boltz2.py:424` uyarınca yalnız özniteliklerden gelir, yeniden hesabı
1,3 ms ve çıktısı birebir aynıdır. `diffusion_conditioning` çıktısı (52 MB/vaka) da saklanmaz, eğitimde yeniden
hesaplanır (kompleks başına yaklaşık 30 ms; `diffusion_multiplicity` 32 ile örnek başına yaklaşık 1 ms).
Böylece vaka başına 27,5 MB (çıktıyı saklamak 52 MB olurdu) ve sayısal fark yoktur.

Öznitelikler (`feats`) saklanmaz: CPU'da aynı tohumla yeniden üretilir (`structure.build_target`, `crop`,
`featurize`), çıktısı belirlenimcidir. Önbellek yalnız GPU'da üretilebilen parçayı taşır.

  ft_cache.py build  --ids IDS --cases CASES --out WORK/<damga>_ft_cache [--limit N]
  ft_cache.py verify --ids IDS --cases CASES --cache WORK/<damga>_ft_cache [--limit N]

`verify`: önbellekten okunan tensörlerle yeniden kurulan koşullama, motorun `dock` yolundaki koşullamayla
karşılaştırılır (Plan 5 Görev 1 eşdeğerlik denetimi). Fark varsa çıkış kodu 3.
"""
import argparse
import hashlib
import json
import platform
import sys
import time
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))

BUILD_SEED = 20261101  # ft_data.py ile aynı; öznitelikler bu tohumla yeniden üretilir
CONFIG = ROOT / "configs/kite2_v1.json"
KEYS = ("s_inputs", "s_trunk", "z_trunk")


class _Stop(Exception):
    """Gövde bittiğinde örneklemeyi durdurur (örnekleme yapılmaz)."""


def sha256_file(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def case_inputs(case: Path):
    from kite2.engine import inputs as inp
    return inp.with_prep(inp.CaseInputs(receptor_pdb=case / "reseptor_hazirlanmis.pdb",
                                        box_json=case / "docking_girdileri/box.json",
                                        query_sdf=case / "docking_girdileri/query.sdf"))


def build_feats(case: Path, cfg, canon, mol_dir: Path, seed: int = BUILD_SEED):
    """CPU: öznitelikler ve kutu. Eğitimde de aynı yoldan üretilir (önbellekte saklanmaz)."""
    from kite2.engine import crop, featurize, inputs as inp, structure
    ci = case_inputs(case)
    box = inp.load_box(ci.box_json)
    kt = structure.build_target(ci, seed, mol_dir, canonicals=canon)
    cropped, _ = crop.pocket_crop(kt, box, cfg)
    feats = featurize.featurize(cropped, seed, featurize.molecules_for(cropped, canon, mol_dir))
    return kt, feats


class _Capture:
    """Gövde çıktısını yakalar: `diffusion_conditioning` girdisinden z_trunk, örnekleyiciden s_inputs/s_trunk."""

    def __init__(self, model):
        from kite2.engine import sampler
        self.model = model
        self.data = {}
        self._real_dc = model.diffusion_conditioning
        outer = self

        class Wrap(torch.nn.Module):
            def __init__(self, inner):
                super().__init__()
                self.inner = inner

            def forward(self, s_trunk=None, z_trunk=None, relative_position_encoding=None, feats=None, *a, **k):
                if s_trunk is None and a:  # checkpoint konumsal çağırır
                    s_trunk, z_trunk, relative_position_encoding, feats = (list(a) + [None] * 4)[:4]
                outer.data["z_trunk"] = z_trunk
                outer.data["rel_pos"] = relative_position_encoding
                out = self.inner(s_trunk=s_trunk, z_trunk=z_trunk,
                                 relative_position_encoding=relative_position_encoding, feats=feats)
                outer.data["conditioning"] = out
                return out

        model.diffusion_conditioning = Wrap(self._real_dc)
        self._real_sample = sampler.kite_sample

        def stop(module, **kw):
            outer.data["s_inputs"] = kw.get("s_inputs")
            outer.data["s_trunk"] = kw.get("s_trunk")
            raise _Stop()

        sampler.kite_sample = stop

    def close(self):
        from kite2.engine import sampler
        self.model.diffusion_conditioning = self._real_dc
        sampler.kite_sample = self._real_sample

    def run(self, feats, cfg, seed: int = BUILD_SEED) -> dict:
        from kite2.engine import driver
        self.data.clear()
        batch = driver.to_device(feats.batch)
        self.data["batch"] = batch  # rel_pos ve koşullama aygıttaki öznitelikleri ister
        try:
            driver.predict(self.model, batch, cfg.inference_settings(), seed,
                           feats.fixed_coords.cuda(), feats.fixed_mask.cuda())
        except _Stop:
            pass
        missing = [k for k in KEYS if not torch.is_tensor(self.data.get(k))]
        if missing:
            raise RuntimeError(f"gövde çıktısı yakalanamadı: {missing}")
        return self.data


def cache_path(root: Path, pid: str) -> Path:
    return root / pid[:2] / f"{pid}.pt"


def load_model(cfg):
    from kite2.engine import driver, fastload
    driver.require_cuda()
    return fastload.load_fast(settings=cfg.inference_settings(), use_kernels=cfg.use_kernels)


def cmd_build(a) -> int:
    from boltz.data.mol import load_canonicals
    from kite2.engine.config import load_config

    cfg = load_config(CONFIG)
    out, cases, mol_dir = Path(a.out), Path(a.cases), Path(a.mol_dir)
    out.mkdir(parents=True, exist_ok=True)
    ids = Path(a.ids).read_text(encoding="utf-8").split()
    if a.limit:
        ids = ids[:a.limit]
    canon = load_canonicals(mol_dir)
    model = load_model(cfg)
    cap = _Capture(model)
    t0 = time.perf_counter()
    done, skipped, fails, sizes, secs = 0, 0, [], [], []
    try:
        for k, pid in enumerate(ids):
            p = cache_path(out, pid)
            if p.exists() and not a.force:
                skipped += 1
                continue
            t1 = time.perf_counter()
            try:
                _, feats = build_feats(cases / pid, cfg, canon, mol_dir)
                d = cap.run(feats, cfg)
                p.parent.mkdir(parents=True, exist_ok=True)
                tmp = p.with_suffix(".tmp")
                torch.save({k2: d[k2].detach().to("cpu") for k2 in KEYS}, tmp)
                tmp.replace(p)
                sizes.append(p.stat().st_size)
                secs.append(time.perf_counter() - t1)
                done += 1
            except Exception as e:  # noqa: BLE001
                fails.append(dict(id=pid, err=f"{type(e).__name__}: {e}"[:200]))
            if a.progress and (k + 1) % a.progress == 0:
                el = time.perf_counter() - t0
                print(f"{k + 1}/{len(ids)} yazilan {done} atlanan {skipped} hata {len(fails)} ({el:.0f} s)",
                      flush=True)
    finally:
        cap.close()
    rep = dict(n_requested=len(ids), n_written=done, n_skipped=skipped, n_fail=len(fails),
               bytes_per_case=dict(mean=int(np.mean(sizes)) if sizes else 0,
                                   max=int(np.max(sizes)) if sizes else 0,
                                   total=int(np.sum(sizes)) if sizes else 0),
               seconds_per_case=dict(mean=round(float(np.mean(secs)), 3) if secs else 0,
                                     median=round(float(np.median(secs)), 3) if secs else 0),
               keys=list(KEYS), build_seed=BUILD_SEED, config=str(CONFIG), config_sha256=sha256_file(CONFIG),
               failures=fails[:50],
               env=dict(script_sha256=sha256_file(__file__), python=platform.python_version(),
                        torch=torch.__version__, gpu=torch.cuda.get_device_name(0),
                        seconds=round(time.perf_counter() - t0, 1)))
    (out / "cache_report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: rep[k] for k in ("n_requested", "n_written", "n_skipped", "n_fail", "bytes_per_case",
                                          "seconds_per_case")}, ensure_ascii=False))
    return 0


def cmd_verify(a) -> int:
    """Eşdeğerlik: önbellekten kurulan koşullama, motorun dock yolundaki koşullamayla aynı olmalı."""
    from boltz.data.mol import load_canonicals
    from kite2.engine.config import load_config

    cfg = load_config(CONFIG)
    cache, cases, mol_dir = Path(a.cache), Path(a.cases), Path(a.mol_dir)
    ids = [i for i in Path(a.ids).read_text(encoding="utf-8").split() if cache_path(cache, i).exists()]
    if a.limit:
        ids = ids[:a.limit]
    if not ids:
        raise SystemExit("E_NO_CACHE: denetlenecek önbellek yok")
    canon = load_canonicals(mol_dir)
    model = load_model(cfg)
    cap = _Capture(model)
    rows, bad = [], []
    try:
        for pid in ids:
            _, feats = build_feats(cases / pid, cfg, canon, mol_dir)
            ref = cap.run(feats, cfg)  # motorun kendi yolu
            ref_cond = ref["conditioning"]  # (q, c, to_keys, atom_enc_bias, atom_dec_bias, token_trans_bias)
            batch = ref["batch"]
            stored = torch.load(cache_path(cache, pid), map_location="cuda", weights_only=True)
            # 1. saklanan tensörler motorun ürettiğiyle birebir aynı mı
            same_store = {k: bool(torch.equal(stored[k], ref[k].detach())) for k in KEYS}
            # 2. önbellekten koşullama yeniden kurulur: rel_pos özniteliklerden, sonra aynı modül
            with torch.inference_mode(), torch.autocast("cuda", dtype=torch.bfloat16):
                rel = model.rel_pos(batch)
                same_rel = bool(torch.equal(rel, ref["rel_pos"]))
                rebuilt = model.diffusion_conditioning.inner(
                    s_trunk=stored["s_trunk"], z_trunk=stored["z_trunk"],
                    relative_position_encoding=rel, feats=batch)
            names = ("q", "c", "to_keys", "atom_enc_bias", "atom_dec_bias", "token_trans_bias")
            diffs = {n: float((v.float() - w.float()).abs().max())
                     for n, v, w in zip(names, ref_cond, rebuilt) if torch.is_tensor(v) and torch.is_tensor(w)}
            worst = max(diffs.values()) if diffs else float("nan")
            ok = all(same_store.values()) and same_rel and diffs and worst == 0.0
            rows.append(dict(id=pid, same_store=same_store, same_rel=same_rel, max_diff=diffs))
            if not ok:
                bad.append(pid)
            print(f"{pid}: saklanan birebir {all(same_store.values())}, rel_pos birebir {same_rel}, "
                  f"koşullama azami fark {worst:.3e}, karşılaştırılan tensör {len(diffs)}")
    finally:
        cap.close()
    print(json.dumps(dict(n=len(rows), n_bad=len(bad), bad=bad[:10]), ensure_ascii=False))
    return 0 if not bad else 3


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("build", "verify"):
        p = sub.add_parser(name)
        p.add_argument("--ids", required=True)
        p.add_argument("--cases", required=True)
        p.add_argument("--mol-dir", default=str(Path.home() / "kite2_wsl/cache/boltz/mols"))
        p.add_argument("--limit", type=int, default=None)
        if name == "build":
            p.add_argument("--out", required=True)
            p.add_argument("--force", action="store_true")
            p.add_argument("--progress", type=int, default=0)
        else:
            p.add_argument("--cache", required=True)
    a = ap.parse_args(argv)
    return cmd_build(a) if a.cmd == "build" else cmd_verify(a)


if __name__ == "__main__":
    sys.exit(main())
