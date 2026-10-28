"""Plan 5 Görev 2: sabit reseptör koşulunda difüzyon modülünün ince ayarı (boltz_venv; GPU gerekir).

Kaynak Boltz-2'nin eğitim yolu (`docs/BOLTZ_NOTES.md` bölüm 8) temel alınır; kaynak dosyalar değiştirilmez.
Hiperparametreler checkpoint'ten okunur (`hparams.pt` -> `training_args`, `diffusion_loss_args`,
`diffusion_process_args`); yalnız aşağıdaki sapmalar KITE2'ye özgüdür.

`# SOURCE_GAP` (DESIGN bölüm 9'a yazılır):
 1. Parametre seçimi: yalnız `structure_module` eğitilir; gövde, güven ve afinite donuk. Kaynakta iki kip vardır
    (`structure_prediction_training` true: her şey; false: yalnız güven başlığı), ikisi de bu değildir.
 2. Çerçeve ve artırım (yalnız T1): `center_random_augmentation` yerine sabit atomların ortalamasına merkezleme,
    rastgele döndürme ve öteleme yok. Çıkarımda `fixed_mask` verildiğinde örnekleyici de böyle davranır
    (`src/kite2/engine/sampler.py`); eğitimi çıkarımın gördüğü koşula taşır.
 3. Kayıp maskesi: ağırlıklı MSE yalnız ligand atomlarında (kaynakta çözülmüş bütün atomlarda). Hizalama yalnız
    sabit atomlarda (kaynakta çözülmüş bütün atomlarda), çıkarımdaki `align_x0` ile aynı.
 4. Simetri: hedefin bütün simetri eşleşmeleri arasından kaybı en küçük olan alınır (`ft_data.py` saklar).
    Sabit bir eşleşme seçmek simetrik gruplarda fiziksel olarak aynı pozu cezalandırır.
 5. EMA: `boltz/model/optim/ema.py` Lightning geri çağrısıdır; aynı matematik (decay 0,999, ısınma
    `min(decay, (1+adım)/(10+adım))`) burada Trainer'sız uygulanır.

İki formülasyon (Plan 5, önceden yazıldı; pilotta karşılaştırılır, eşitlikte T1):
  T1  çıkarımla eşleşen: bütün atomlar `x + sigma * z` ile gürültülenir (çıkarımda sabit atomlar her adımda
      aynı biçimde yazılır), çerçeve sabit, artırım yok.
  T2  temiz reseptör: yalnız ligand gürültülenir, sabit atomlar gürültüsüz.

  ft_train.py --ids IDS --cases CASES --cache CACHE --targets targets.npz --out ARTIFACT --work WORK
"""
import argparse
import hashlib
import json
import math
import platform
import sys
import time
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))

FORMULATIONS = ("T1", "T2")
CONFIG = ROOT / "configs/kite2_v1.json"
DEFAULT_SEED = 20261201


def sha256_file(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


class EMA:
    """`boltz/model/optim/ema.py` ile aynı matematik, Lightning'siz."""

    def __init__(self, params, decay: float = 0.999):
        self.decay = decay
        self.step = 0
        self.shadow = [p.detach().clone().float() for p in params]

    def update(self, params):
        self.step += 1
        d = min(self.decay, (1 + self.step) / (10 + self.step))
        with torch.no_grad():
            for s, p in zip(self.shadow, params):
                s.mul_(d).add_(p.detach().float(), alpha=1 - d)

    def copy_to(self, params):
        with torch.no_grad():
            for s, p in zip(self.shadow, params):
                p.copy_(s.to(p.dtype))


def trainable_parameters(model):
    """SOURCE_GAP 1: yalnız difüzyon modülü. Gövde, güven ve afinite donuk."""
    for p in model.parameters():
        p.requires_grad_(False)
    named = []
    for n, p in model.structure_module.named_parameters():
        p.requires_grad_(True)
        named.append((f"structure_module.{n}", p))
    if not named:
        raise RuntimeError("eğitilecek parametre yok")
    return named


def center_on_fixed(coords: torch.Tensor, fixed: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
    """SOURCE_GAP 2: çerçeve sabit atomların ortalamasına merkezlenir (çıkarımla aynı).
    Dönüş: (merkezlenmiş koordinatlar, çıkarılan ortalama)."""
    w = fixed.float().unsqueeze(-1)
    mean = (coords * w).sum(dim=1, keepdim=True) / w.sum(dim=1, keepdim=True).clamp(min=1.0)
    return coords - mean, mean


def ligand_loss(denoised: torch.Tensor, coords: torch.Tensor, targets: torch.Tensor,
                lig_idx: torch.Tensor, fixed: torch.Tensor, sigma: torch.Tensor, sigma_data: float):
    """SOURCE_GAP 3 ve 4: hizalama yalnız sabit atomlarda, MSE yalnız ligandda, simetrilerin en küçüğü.

    Her simetri eşleşmesi için gerçek koordinatlar ayrı kurulur ve tahmine hizalanır; hizalamayı yalnız sabit
    atomlar belirlediği için dönüşüm eşleşmeden bağımsızdır, ligand hedefi onunla taşınır.
    `targets`: (n_sym, n_lig, 3), `denoised` ve `coords`: (B, M, 3) aynı çerçevede."""
    from boltz.model.loss.diffusionv2 import weighted_rigid_align

    w = fixed.float()
    pred = denoised[:, lig_idx, :]
    best = None
    for s in range(targets.shape[0]):
        true_s = coords.detach().clone()
        true_s[:, lig_idx, :] = targets[s].unsqueeze(0).to(true_s)
        aligned = weighted_rigid_align(true_s.float(), denoised.float().detach(), w, mask=w).to(denoised)
        mse = ((pred - aligned[:, lig_idx, :]) ** 2).sum(dim=-1).mean(dim=-1)  # (B,)
        best = mse if best is None else torch.minimum(best, mse)
    weight = (sigma ** 2 + sigma_data ** 2) / ((sigma * sigma_data) ** 2)
    return (best * weight).mean()


class Batcher:
    """Bir kompleksin eğitim adımı: önbellekten koşullama, hedefle gerçek koordinatlar, gürültü ve kayıp."""

    def __init__(self, model, cfg, canon, mol_dir: Path, cache: Path, targets: dict, formulation: str):
        import ft_cache as fc
        self.model, self.cfg, self.canon, self.mol_dir = model, cfg, canon, mol_dir
        self.cache, self.targets, self.formulation = cache, targets, formulation
        self.fc = fc
        self.module = model.structure_module
        self.sigma_data = float(self.module.sigma_data)

    def prepare(self, pid: str, cases: Path):
        from kite2.engine import driver
        _, feats = self.fc.build_feats(Path(cases) / pid, self.cfg, self.canon, self.mol_dir)
        batch = driver.to_device(feats.batch)
        stored = torch.load(self.fc.cache_path(self.cache, pid), map_location="cuda", weights_only=True)
        return feats, batch, stored

    def step(self, pid: str, cases: Path, gen: torch.Generator, multiplicity: int):
        feats, batch, stored = self.prepare(pid, cases)
        fixed = feats.fixed_mask.cuda()  # (1, M)
        lig_idx = torch.as_tensor(np.asarray(feats.query_atoms), device="cuda", dtype=torch.long)
        tgt = torch.as_tensor(self.targets[pid], device="cuda", dtype=torch.float32)  # (n_sym, n_lig, 3)

        with torch.autocast("cuda", dtype=torch.bfloat16):
            rel = self.model.rel_pos(batch)
            q, c, to_keys, aeb, adb, ttb = self.model.diffusion_conditioning(
                s_trunk=stored["s_trunk"], z_trunk=stored["z_trunk"],
                relative_position_encoding=rel, feats=batch)
        cond = {"q": q, "c": c, "to_keys": to_keys, "atom_enc_bias": aeb,
                "atom_dec_bias": adb, "token_trans_bias": ttb}

        # gerçek koordinatlar: reseptör bilinen (önbellekteki yapıdan), ligand kristal hedefi.
        coords = batch["coords"].float().clone()
        if coords.dim() == 4:  # (B, K, M, 3) konformer boyutu
            coords = coords[:, 0]
        coords[:, lig_idx, :] = tgt[0].unsqueeze(0)
        coords, mean = center_on_fixed(coords, fixed)
        tgt_c = tgt - mean[0]  # hedefler aynı çerçeveye taşınır

        m = multiplicity
        coords_m = coords.repeat_interleave(m, 0)
        fixed_m = fixed.repeat_interleave(m, 0)
        sigma = (self.sigma_data * (self.module.P_mean + self.module.P_std
                                    * torch.randn((m,), device="cuda", generator=gen)).exp())
        noise = torch.randn(coords_m.shape, device="cuda", generator=gen)
        ps = sigma.view(-1, 1, 1)
        if self.formulation == "T1":
            noised = coords_m + ps * noise
        else:  # T2: reseptör gürültüsüz
            noised = coords_m.clone()
            noised[:, lig_idx, :] = coords_m[:, lig_idx, :] + ps * noise[:, lig_idx, :]

        with torch.autocast("cuda", dtype=torch.bfloat16):
            denoised = self.module.preconditioned_network_forward(
                noised, sigma,
                network_condition_kwargs=dict(s_inputs=stored["s_inputs"], s_trunk=stored["s_trunk"],
                                              feats=batch, multiplicity=m, diffusion_conditioning=cond))
        loss = ligand_loss(denoised.float(), coords_m, tgt_c, lig_idx, fixed_m, sigma, self.sigma_data)
        return loss, dict(n_atom=int(coords.shape[1]), n_lig=int(lig_idx.numel()), n_sym=int(tgt.shape[0]),
                          sigma_median=float(sigma.median()))


def save_weights(model, out: Path, src_cache: Path) -> dict:
    """`fastload` biçiminde ağırlık önbelleği: state_dict.pt, hparams.pt, receipt.json (SHA256 ve boyut)."""
    out.mkdir(parents=True, exist_ok=True)
    state = {k: v.detach().to("cpu") for k, v in model.state_dict().items()}
    torch.save(state, out / "state_dict.pt")
    import shutil
    shutil.copy2(src_cache / "hparams.pt", out / "hparams.pt")
    files = {}
    for name in ("state_dict.pt", "hparams.pt"):
        p = out / name
        st = p.stat()
        files[name] = dict(sha256=sha256_file(p), bytes=st.st_size, mtime_ns=st.st_mtime_ns)
    receipt = dict(source_checkpoint=str(src_cache), tensors=len(state),
                   dtypes=sorted({str(v.dtype) for v in state.values()}), files=files,
                   kite2_finetune=True)
    (out / "receipt.json").write_text(json.dumps(receipt, indent=1), encoding="utf-8")
    return receipt


def main(argv=None) -> int:
    import ft_cache as fc
    import ft_data as fd
    from boltz.data.mol import load_canonicals
    from kite2.engine.config import load_config

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--ids", required=True)
    ap.add_argument("--cases", required=True)
    ap.add_argument("--cache", required=True)
    ap.add_argument("--targets", required=True)
    ap.add_argument("--out", required=True, help="ağırlık ve rapor (artifacts/<damga>_ft_train)")
    ap.add_argument("--formulation", choices=FORMULATIONS, default="T1")
    ap.add_argument("--steps", type=int, default=100)
    ap.add_argument("--multiplicity", type=int, default=4, help="gürültü örneği (kaynak eğitimi 32)")
    ap.add_argument("--lr", type=float, default=None, help="boşsa checkpoint max_lr")
    ap.add_argument("--warmup", type=int, default=None, help="boşsa checkpoint lr_warmup_no_steps")
    ap.add_argument("--seed", type=int, default=DEFAULT_SEED)
    ap.add_argument("--log-every", type=int, default=10)
    ap.add_argument("--mol-dir", default=str(Path.home() / "kite2_wsl/cache/boltz/mols"))
    a = ap.parse_args(argv)

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=False)
    cfg = load_config(CONFIG)
    mol_dir = Path(a.mol_dir)
    ids = [i for i in Path(a.ids).read_text(encoding="utf-8").split()
           if fc.cache_path(Path(a.cache), i).exists()]
    if not ids:
        raise SystemExit("E_NO_CACHE: önbelleği olan kimlik yok")
    targets = fd.load_targets(a.targets)
    ids = [i for i in ids if i in targets]
    if not ids:
        raise SystemExit("E_NO_TARGET: hedefi olan kimlik yok")

    torch.manual_seed(a.seed)
    gen = torch.Generator(device="cuda")
    gen.manual_seed(a.seed)
    canon = load_canonicals(mol_dir)
    from kite2.engine import fastload
    src_cache = fastload.CACHE_DIR  # taban Boltz-2 ağırlığı; ince ayar buradan başlar
    model = fc.load_model(cfg)
    named = trainable_parameters(model)
    params = [p for _, p in named]
    n_param = sum(p.numel() for p in params)

    hp = torch.load(src_cache / "hparams.pt", map_location="cpu", weights_only=False)
    ta = dict(hp["training_args"])
    lr = a.lr if a.lr is not None else float(ta["max_lr"])
    warmup = a.warmup if a.warmup is not None else int(ta["lr_warmup_no_steps"])
    opt = torch.optim.AdamW(params, lr=lr, betas=(float(ta["adam_beta_1"]), float(ta["adam_beta_2"])),
                            eps=float(ta["adam_eps"]), weight_decay=float(ta["weight_decay"]))
    from boltz.model.optim.scheduler import AlphaFoldLRScheduler
    sched = AlphaFoldLRScheduler(opt, base_lr=0.0, max_lr=lr, warmup_no_steps=warmup,
                                 start_decay_after_n_steps=int(ta["lr_start_decay_after_n_steps"]),
                                 decay_every_n_steps=int(ta["lr_decay_every_n_steps"]),
                                 decay_factor=float(ta["lr_decay_factor"]))
    ema = EMA(params, decay=float(hp.get("ema_decay", 0.999)))
    batcher = Batcher(model, cfg, canon, mol_dir, Path(a.cache), targets, a.formulation)

    model.train()
    log, t0, order = [], time.perf_counter(), []
    rng = np.random.default_rng(a.seed)
    print(f"eğitilen parametre {n_param / 1e6:.1f} M, vaka {len(ids)}, formülasyon {a.formulation}, "
          f"lr {lr}, çokluk {a.multiplicity}", flush=True)
    for step in range(1, a.steps + 1):
        if not order:
            order = list(rng.permutation(len(ids)))
        pid = ids[int(order.pop())]
        try:
            loss, info = batcher.step(pid, Path(a.cases), gen, a.multiplicity)
        except torch.cuda.OutOfMemoryError:
            torch.cuda.empty_cache()
            log.append(dict(step=step, id=pid, oom=True))
            continue
        opt.zero_grad(set_to_none=True)
        loss.backward()
        gnorm = torch.nn.utils.clip_grad_norm_(params, 10.0)
        opt.step()
        sched.step()
        ema.update(params)
        rec = dict(step=step, id=pid, loss=float(loss.detach()), grad_norm=float(gnorm),
                   lr=float(opt.param_groups[0]["lr"]), **info)
        log.append(rec)
        if step % a.log_every == 0 or step == 1:
            print(f"adim {step:5d}  kayip {rec['loss']:10.4f}  grad {rec['grad_norm']:8.2f}  "
                  f"lr {rec['lr']:.2e}  ({time.perf_counter() - t0:.0f} s)", flush=True)
        if not math.isfinite(rec["loss"]):
            print(f"DUR: kayip sonlu degil (adim {step})", flush=True)
            break

    ema.copy_to(params)
    model.eval()
    receipt = save_weights(model, out / "weights", src_cache)
    losses = [r["loss"] for r in log if "loss" in r]
    k = max(1, len(losses) // 5)
    report = dict(formulation=a.formulation, steps_requested=a.steps, steps_done=len(losses),
                  n_cases=len(ids), multiplicity=a.multiplicity, seed=a.seed,
                  trainable_params=n_param, lr=lr, warmup=warmup,
                  loss=dict(first_k_mean=float(np.mean(losses[:k])) if losses else None,
                            last_k_mean=float(np.mean(losses[-k:])) if losses else None, k=k),
                  n_oom=sum(1 for r in log if r.get("oom")),
                  weights=dict(dir=str(out / "weights"),
                               state_dict_sha256=receipt["files"]["state_dict.pt"]["sha256"]),
                  training_args_source=str(src_cache / "hparams.pt"),
                  inputs=dict(ids=str(a.ids), cache=str(a.cache), targets=str(a.targets),
                              targets_sha256=sha256_file(a.targets)),
                  env=dict(script_sha256=sha256_file(__file__), python=platform.python_version(),
                           torch=torch.__version__, gpu=torch.cuda.get_device_name(0),
                           seconds=round(time.perf_counter() - t0, 1)))
    (out / "train_report.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    with (out / "train_log.jsonl").open("w", encoding="utf-8", newline="\n") as f:
        for r in log:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(json.dumps({k2: report[k2] for k2 in ("formulation", "steps_done", "loss", "n_oom", "weights")},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
