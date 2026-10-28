"""Plan 5 Görev 2: `tools/ft_train.py` kayıp, çerçeve, EMA ve parametre seçimi (GPU yok, yapay veri)."""
import sys
from pathlib import Path

import pytest
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import ft_train as ft  # noqa: E402


def _fixed(n_atom, n_lig):
    """Son `n_lig` atom ligand, kalanı sabit (reseptör)."""
    f = torch.ones(1, n_atom, dtype=torch.bool)
    lig = torch.arange(n_atom - n_lig, n_atom)
    f[0, lig] = False
    return f, lig


def test_center_uses_only_fixed_atoms():
    coords = torch.zeros(1, 5, 3)
    coords[0, :3] = torch.tensor([[1.0, 1, 1], [3.0, 1, 1], [2.0, 4, 1]])  # sabit
    coords[0, 3:] = torch.tensor([[100.0, 100, 100], [-100.0, -100, -100]])  # ligand, uç değerler
    fixed, _ = _fixed(5, 2)
    out, mean = ft.center_on_fixed(coords, fixed)
    assert torch.allclose(mean[0, 0], torch.tensor([2.0, 2.0, 1.0]))
    assert torch.allclose(out[0, :3].mean(0), torch.zeros(3), atol=1e-6), "sabit atomlar merkezde"
    assert torch.allclose(out[0, 3], coords[0, 3] - mean[0, 0]), "ligand aynı kaydırmayla taşınır"


def test_ligand_loss_zero_when_prediction_matches_target():
    torch.manual_seed(0)
    n_atom, n_lig = 12, 4
    fixed, lig = _fixed(n_atom, n_lig)
    coords = torch.randn(1, n_atom, 3) * 5
    targets = coords[0, lig].unsqueeze(0).clone()  # tek simetri, tam hedef
    sigma = torch.tensor([1.0])
    loss = ft.ligand_loss(coords.clone(), coords, targets, lig, fixed, sigma, 16.0)
    assert float(loss) < 1e-6


def test_ligand_loss_takes_min_over_symmetry():
    torch.manual_seed(1)
    n_atom, n_lig = 10, 3
    fixed, lig = _fixed(n_atom, n_lig)
    coords = torch.randn(1, n_atom, 3) * 5
    good = coords[0, lig].unsqueeze(0).clone()
    bad = good + 10.0
    sigma = torch.tensor([1.0])
    only_bad = ft.ligand_loss(coords.clone(), coords, bad, lig, fixed, sigma, 16.0)
    with_good = ft.ligand_loss(coords.clone(), coords, torch.cat([bad, good]), lig, fixed, sigma, 16.0)
    assert float(with_good) < float(only_bad), "doğru eşleşme varsa kayıp ona göre"
    assert float(with_good) < 1e-6


def test_ligand_loss_ignores_receptor_error():
    """Kayıp yalnız ligandda: reseptör tahmini bozulunca değişmemeli (hizalama katı olduğu için kaydırma yeter)."""
    torch.manual_seed(2)
    n_atom, n_lig = 14, 4
    fixed, lig = _fixed(n_atom, n_lig)
    coords = torch.randn(1, n_atom, 3) * 5
    targets = coords[0, lig].unsqueeze(0).clone()
    sigma = torch.tensor([1.0])
    base = ft.ligand_loss(coords.clone(), coords, targets, lig, fixed, sigma, 16.0)
    shifted = coords.clone()
    shifted[0] += torch.tensor([3.0, -2.0, 1.0])  # bütün yapı katı olarak kayar
    moved = ft.ligand_loss(shifted, coords, targets, lig, fixed, sigma, 16.0)
    assert abs(float(base) - float(moved)) < 1e-4, "katı kaydırma hizalamayla giderilir"


def test_loss_weight_follows_edm():
    """EDM ağırlığı: (sigma^2 + sigma_data^2) / (sigma * sigma_data)^2."""
    torch.manual_seed(3)
    n_atom, n_lig = 8, 2
    fixed, lig = _fixed(n_atom, n_lig)
    coords = torch.randn(1, n_atom, 3)
    pred = coords.clone()
    pred[0, lig] += 1.0
    targets = coords[0, lig].unsqueeze(0).clone()
    sd = 16.0
    for s in (0.5, 4.0):
        sig = torch.tensor([s])
        got = float(ft.ligand_loss(pred, coords, targets, lig, fixed, sig, sd))
        expect = 3.0 * (s ** 2 + sd ** 2) / ((s * sd) ** 2)  # her atomda kare hata 3 (birim kaydırma)
        assert got == pytest.approx(expect, rel=1e-4)


def test_ema_matches_boltz_warmup_formula():
    p = [torch.zeros(3)]
    ema = ft.EMA(p, decay=0.999)
    p[0].fill_(1.0)
    ema.update(p)
    d1 = min(0.999, (1 + 1) / (10 + 1))
    assert torch.allclose(ema.shadow[0], torch.full((3,), 1 - d1), atol=1e-6)
    ema.update(p)
    d2 = min(0.999, (1 + 2) / (10 + 2))
    assert torch.allclose(ema.shadow[0], torch.full((3,), (1 - d1) * d2 + (1 - d2)), atol=1e-6)


def test_ema_copy_to_writes_back():
    p = [torch.ones(2)]
    ema = ft.EMA(p, decay=0.5)
    p[0].fill_(3.0)
    ema.update(p)
    shadow = ema.shadow[0].clone()
    ema.copy_to(p)
    assert torch.allclose(p[0], shadow)


class _Tiny(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.structure_module = torch.nn.Linear(2, 2)
        self.trunk = torch.nn.Linear(2, 2)
        self.confidence_module = torch.nn.Linear(2, 2)


def test_only_structure_module_is_trainable():
    m = _Tiny()
    named = ft.trainable_parameters(m)
    assert named and all(n.startswith("structure_module.") for n, _ in named)
    assert all(p.requires_grad for _, p in named)
    assert not any(p.requires_grad for p in m.trunk.parameters())
    assert not any(p.requires_grad for p in m.confidence_module.parameters())


def test_formulations_are_the_two_written_in_plan():
    assert ft.FORMULATIONS == ("T1", "T2")


def test_training_coords_comes_from_fixed_coords_and_target():
    """Çerçeve hatası (duman koşusu): reseptör `fixed_coords`'tan, ligand hedeften, kalan atomlar sıfır."""
    n_atom, n_lig = 9, 3
    fixed, lig = _fixed(n_atom, n_lig)
    fixed[0, 5] = False  # bilinmeyen (ligand olmayan, sabit olmayan) bir atom
    fixed_coords = torch.arange(n_atom * 3, dtype=torch.float32).reshape(1, n_atom, 3) + 100.0
    target0 = torch.full((n_lig, 3), -7.0)
    out = ft.training_coords(fixed_coords, fixed, lig, target0)
    assert torch.equal(out[0, fixed[0]], fixed_coords[0, fixed[0]]), "sabit atomlar fixed_coords'tan"
    assert torch.equal(out[0, lig], target0), "ligand kristal hedeften"
    assert torch.equal(out[0, 5], torch.zeros(3)), "sabit olmayan ve ligand olmayan atom sıfır"
    assert not torch.equal(fixed_coords, out), "girdi değiştirilmez, kopya döner"
    assert float(fixed_coords[0, 5].abs().sum()) > 0


def test_check_frame_accepts_contact_rejects_shifted_and_overlapping():
    torch.manual_seed(0)
    n_rec = 40
    rec = torch.randn(n_rec, 3) * 8.0
    fixed = torch.ones(1, n_rec + 3, dtype=torch.bool)
    fixed[0, n_rec:] = False
    coords = torch.zeros(1, n_rec + 3, 3)
    coords[0, :n_rec] = rec
    near = rec[0] + torch.tensor([3.4, 0.0, 0.0])  # temas uzaklığı
    good = torch.stack([near, near + 1.0, near + 2.0]).unsqueeze(0)
    assert 1.0 <= ft.check_frame(coords, fixed, good) <= 6.0
    with pytest.raises(ft.FrameError, match="E_FRAME"):  # duman koşusundaki hata: ligand onlarca Å uzakta
        ft.check_frame(coords, fixed, good + 40.0)
    with pytest.raises(ft.FrameError, match="E_FRAME"):  # reseptörün içine girmiş
        ft.check_frame(coords, fixed, (rec[0] + 0.2).expand(1, 3, 3).clone())
    # bütün simetri eşleşmeleri denetlenir: biri kopuksa hata
    both = torch.cat([good, good + 40.0])
    with pytest.raises(ft.FrameError):
        ft.check_frame(coords, fixed, both)


def test_grad_clip_and_frame_thresholds_are_documented_constants():
    assert ft.GRAD_CLIP == 10.0 and ft.FRAME_MIN < ft.FRAME_MAX
