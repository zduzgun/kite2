"""Contact guidance iz çıkarma: pocket koşullaması açık/kapalıyken Boltz contact potansiyelleri devreye giriyor mu? (boltz_venv; dev vakaları)

Motor ve dondurulmuş kod DEĞİŞMEZ; yalnız çalışma zamanında Boltz sınıfları sarılır (sayaç) ya da `get_potentials` çıktısından süzülür.

Bölüm 1 (öznitelik, GPU gerekmez): pocket açık/kapalı için `contact_conditioning` sınıf sayıları, `contact_pair_index` / `contact_thresholds`
boyutları, şablon kuvveti özniteliği ve Boltz `ContactPotentital` ile `TemplateReferencePotential` `compute_args` çıktısı.
Bölüm 2 (uçtan uca, GPU): aynı vaka ve tohumla A = kite2_v1 (pocket açık), B = A ama contact ve şablon potansiyelleri `get_potentials`
çıktısından atılmış, C = pocket kapalı. A ile B çıktısı bayt/koordinat düzeyinde aynıysa contact guidance etkisizdir; C, koşullamanın
kendi etkisini (öznitelik girdisi) gösterir. Sayaçlar: potansiyel `compute_args` çağrıları ve boş olmayan çıktılar.

  PYTHONPATH=src:tools boltz_venv/bin/python contact_iz.py --cases 10QH 10QV --out DIR
"""
import argparse
import dataclasses
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools")]

import numpy as np  # noqa: E402
import torch  # noqa: E402

import boltz_profile as bp  # noqa: E402

SEED = 20261201
CALLS = {"n": {}, "nonempty": {}}


def sha256(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def case_inputs(ident: str):
    from kite2.engine.inputs import CaseInputs

    d = bp.INPUTS / ident
    return CaseInputs(d / "reseptor_hazirlanmis.pdb", d / "docking_girdileri/box.json", d / "docking_girdileri/query.sdf")


def features_trace(ident: str, cfg, canonicals, mol_dir) -> dict:
    from boltz.model.potentials.potentials import get_potentials
    from kite2.engine import crop, featurize, inputs as inp, sampler, structure

    inputs = inp.with_prep(case_inputs(ident))
    kt = structure.build_target(inputs, SEED, mol_dir, canonicals=canonicals)
    cropped, report = crop.pocket_crop(kt, inp.load_box(inputs.box_json), cfg)
    feats = featurize.featurize(cropped, SEED, featurize.molecules_for(cropped, canonicals, mol_dir))
    b = feats.batch
    cc = b["contact_conditioning"]
    cls = cc.argmax(-1)
    from boltz.data import const

    names = {v: k for k, v in const.contact_conditioning_info.items()}
    counts = {names[int(k)]: int((cls == k).sum()) for k in torch.unique(cls)}
    out = {"pocket_condition": bool(cfg.pocket_condition), "pocket_contacts_kalinti": report.get("pocket_contacts"),
           "contact_conditioning_sinif_sayilari": counts,
           "contact_pair_index_boyut": list(b["contact_pair_index"].shape), "contact_union_index_boyut": list(b["contact_union_index"].shape),
           "contact_thresholds_boyut": list(b["contact_thresholds"].shape),
           "template_force_var": "template_force" in b, "template_mask_cb_var": "template_mask_cb" in b}
    pots = get_potentials(sampler.physical_steering(), boltz2=True)
    out["potansiyeller"] = [type(p).__name__ for p in pots]
    for p in pots:
        n = type(p).__name__
        if n in ("ContactPotentital", "TemplateReferencePotential"):
            params = p.compute_parameters(0.5)
            args = p.compute_args(b, params)
            first = args[0]
            out[f"{n}_compute_args_indeks_boyut"] = list(first.shape) if hasattr(first, "shape") else str(type(first))
            out[f"{n}_guidance_weight_t0.5"] = float(params["guidance_weight"]) if "guidance_weight" in params else None
    return out


def install_counters(drop_contact: bool):
    """Boltz potansiyel sınıflarının `compute_args`'ını sayar; drop_contact ise `get_potentials` çıktısından contact ve şablon süzülür."""
    import boltz.model.potentials.potentials as P

    saved = {}
    for cls in (P.ContactPotentital, P.TemplateReferencePotential):
        if cls.__name__ in saved:
            continue
        saved[cls.__name__] = cls.compute_args
        orig = cls.compute_args

        def wrap(self, feats, parameters, _o=orig, _n=cls.__name__):
            r = _o(self, feats, parameters)
            CALLS["n"][_n] = CALLS["n"].get(_n, 0) + 1
            first = r[0]
            if hasattr(first, "numel") and first.numel() > 0:
                CALLS["nonempty"][_n] = CALLS["nonempty"].get(_n, 0) + 1
            return r

        cls.compute_args = wrap
    orig_get = P.get_potentials
    if drop_contact:
        def filtered(steering_args, boltz2=False):
            return [p for p in orig_get(steering_args, boltz2=boltz2)
                    if type(p).__name__ not in ("ContactPotentital", "TemplateReferencePotential")]
        P.get_potentials = filtered

    def restore():
        P.get_potentials = orig_get
        for cls in (P.ContactPotentital, P.TemplateReferencePotential):
            cls.compute_args = saved[cls.__name__]

    return restore


def read_poses(path: Path):
    from rdkit import Chem

    sup = Chem.SDMolSupplier(str(path), removeHs=False)
    return [np.array(m.GetConformer().GetPositions()) for m in sup if m is not None]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--cases", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-gpu", action="store_true", help="yalnız bölüm 1")
    a = ap.parse_args()
    from boltz.data.mol import load_canonicals
    from kite2.engine import dock, driver, fastload
    from kite2.engine.config import load_config

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    cfg_path = ROOT / "configs/kite2_v1.json"
    cfg = load_config(cfg_path)
    cfg_off = dataclasses.replace(cfg, pocket_condition=False)
    mol_dir = dock.MOL_DIR
    canonicals = load_canonicals(mol_dir)
    report = {"config": str(cfg_path), "config_sha256": sha256(cfg_path), "seed": SEED, "olgular": {}}
    model = None
    if not a.no_gpu:
        driver.require_cuda()
        model = fastload.load_fast(cache_dir=fastload.resolve_cache(cfg.weights_cache, cfg.weights_sha256),
                                   settings=cfg.inference_settings(), use_kernels=cfg.use_kernels)
    for ident in a.cases:
        case = {"oznitelik": {"pocket_acik": features_trace(ident, cfg, canonicals, mol_dir),
                              "pocket_kapali": features_trace(ident, cfg_off, canonicals, mol_dir)}}
        if not a.no_gpu:
            runs = {}
            for tag, c, drop in (("A_pocket_acik", cfg, False), ("B_pocket_acik_contactsiz", cfg, True), ("C_pocket_kapali", cfg_off, False)):
                CALLS["n"].clear()
                CALLS["nonempty"].clear()
                restore = install_counters(drop)
                d = out / "ham" / f"{ident}_{tag}"
                t = time.time()
                rc = dock.run_dock(case_inputs(ident), c, SEED, d, model=model, canonicals=canonicals)
                restore()
                runs[tag] = {"cikis": rc, "sure_s": round(time.time() - t, 1), "compute_args_cagri": dict(CALLS["n"]),
                             "bos_olmayan_cikti": dict(CALLS["nonempty"]),
                             "poses_sha256": sha256(d / "poses.sdf") if (d / "poses.sdf").is_file() else None,
                             "durum": json.loads((d / "result.json").read_text(encoding="utf-8")).get("status")}
            pa = read_poses(out / "ham" / f"{ident}_A_pocket_acik/poses.sdf")
            pb = read_poses(out / "ham" / f"{ident}_B_pocket_acik_contactsiz/poses.sdf")
            pc = read_poses(out / "ham" / f"{ident}_C_pocket_kapali/poses.sdf")
            runs["A_B_ayni_bayt"] = runs["A_pocket_acik"]["poses_sha256"] == runs["B_pocket_acik_contactsiz"]["poses_sha256"]
            runs["A_B_en_buyuk_koordinat_farki_A"] = (max(float(np.abs(x - y).max()) for x, y in zip(pa, pb))
                                                      if len(pa) == len(pb) and pa else None)
            runs["A_poz_sayisi"], runs["B_poz_sayisi"], runs["C_poz_sayisi"] = len(pa), len(pb), len(pc)
            runs["A_C_top1_koordinat_farki_A"] = float(np.abs(pa[0] - pc[0]).max()) if pa and pc and pa[0].shape == pc[0].shape else None
            case["uctan_uca"] = runs
        report["olgular"][ident] = case
        (out / "contact_iz.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
        print(json.dumps({ident: case}, indent=1, ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
