"""Eq. 3 sinamasi, adim 2: V1 kontrolu, filtre sayilari ve DONDURULMUS secimler (ONKAYIT.md). Kristal, RMSD ve tam PB OKUNMAZ.

Girdi: TRUBA cikti agaci (cikti/<vaka>/{apex_min.sdf,k2_min.sdf}) ve girdi agaci (alici icin). Cikti: secimler.json ve SHA256'si.
Eq. 3: s = E + d - v - 0.5 a - 5 c (E minimizedAffinity, d minimizedRMSD, v CNN_VS, a CNNaffinity, c CNNscore), dusuk iyi.
Dort hizli PB denetimi: DEV20 `eq3_rerank_dev20.py` `fast_filter_counts` tanimi.

  eq3_sec.py --work DIR --out DIR
"""
import argparse
import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
DEV20 = ROOT / "KITE3_PRODUCT/deliveries/truba-dev20-cpu-challengers-20261120"
NAMES = ["minimizedAffinity", "minimizedRMSD", "CNN_VS", "CNNaffinity", "CNNscore"]
FOUR = ("protein-ligand_maximum_distance", "minimum_distance_to_protein", "volume_overlap_with_protein", "internal_steric_clash")
KEEP = {"Loading", "Geometry", "Distance to protein", "Volume overlap with protein"}


def read_sdf(path):
    from rdkit import Chem, RDLogger
    RDLogger.DisableLog("rdApp.*")
    mols = list(Chem.SDMolSupplier(str(path), removeHs=True))
    if not mols or None in mols:
        raise ValueError(f"cozumlenemeyen kayit: {path}")
    return mols


def props(mols):
    return np.array([[float(m.GetProp(n)) for n in NAMES] for m in mols])


def eq3(p):
    return p[:, 0] + p[:, 1] - p[:, 2] - 0.5 * p[:, 3] - 5.0 * p[:, 4]


def fast_counts(mols, receptor):
    import pandas as pd
    import posebusters
    b = posebusters.PoseBusters(config="dock", top_n=None, max_workers=0)
    b.config["modules"] = [m for m in b.config["modules"] if m["name"] in KEEP]
    df = b.bust(mol_pred=list(mols), mol_cond=str(receptor), full_report=False)
    df.columns = [str(c).lower().replace(" ", "_") for c in df.columns]
    flags = np.array([[bool(df.iloc[i][k]) if pd.notna(df.iloc[i][k]) else False for k in FOUR] for i in range(len(df))])
    assert len(df) == len(mols)
    return flags.sum(axis=1)


def pick(cols):
    """sozlukbilimsel en kucuk; esitlikte ilk (kararli siralama)."""
    order = np.lexsort(tuple(c for c in reversed(cols)))
    return int(order[0])


def case_job(args):
    cid, work = args
    d = Path(work) / "cikti" / cid
    rec = Path(work) / "girdi" / cid / "receptor.pdb"
    a_mols = read_sdf(d / "apex_min.sdf")
    pa = props(a_mols)
    ca = fast_counts(a_mols, rec)
    sa = eq3(pa)
    row = {"n_apex": len(a_mols)}
    sel = {"R0": ("a", 0),
           "E3PB": ("a", pick([-ca, sa])),
           "E3": ("a", pick([sa])),
           "MC": ("a", pick([-pa[:, 4]])),
           "MA": ("a", pick([pa[:, 0]]))}
    row["apex_pb4_all"] = int((ca == 4).sum())
    row["apex_pb4_mean"] = float(ca.mean())
    k2p = d / "k2_min.sdf"
    if k2p.is_file():
        k_mols = read_sdf(k2p)
        pk = props(k_mols)
        ck = fast_counts(k_mols, rec)
        sk = eq3(pk)
        ua, uc = np.concatenate([sa, sk]), np.concatenate([ca, ck])
        i = pick([-uc, ua])
        sel["UNION_E3PB"] = ("a", i) if i < len(sa) else ("k", i - len(sa))
        row["n_k2"] = len(k_mols)
    for k, (src, i) in sel.items():
        row[k] = {"src": src, "index": int(i)}
    row["scores_apex_min"] = [round(float(x), 6) for x in sa]
    row["counts_apex_min"] = [int(x) for x in ca]
    return cid, row


def v1_check(work):
    """DEV20: TRUBA cikti ozellikleri ile KITE3'un kayitli minimized.sdf ozellikleri."""
    out = {}
    for cid in ("3kku", "5a3q"):
        mine = props(read_sdf(Path(work) / "cikti" / f"dev20_{cid}" / "apex_min.sdf"))
        ref = props(read_sdf(DEV20 / "matcha-apex-rescore" / cid / "minimized.sdf"))
        assert mine.shape == ref.shape, (cid, mine.shape, ref.shape)
        diff = np.abs(mine - ref)
        out[cid] = {"n_poses": int(mine.shape[0]), "max_abs_diff_per_prop": [float(x) for x in diff.max(0)],
                    "max_abs_diff": float(diff.max()), "eq3_max_abs_diff": float(np.abs(eq3(mine) - eq3(ref)).max()),
                    "same_eq3_pick": bool(int(np.argmin(eq3(mine))) == int(np.argmin(eq3(ref))))}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True, help="girdi/ ve cikti/ agaclarini iceren yerel dizin")
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    v1 = v1_check(a.work)
    print("V1 (DEV20 yeniden uretim):")
    for cid, r in v1.items():
        print(f"  {cid}: poz {r['n_poses']}, ozellik basina en buyuk mutlak fark {['%.2e' % x for x in r['max_abs_diff_per_prop']]}, "
              f"Eq. 3 en buyuk fark {r['eq3_max_abs_diff']:.2e}, ayni Eq. 3 secimi {r['same_eq3_pick']}")
    ok = all(r["max_abs_diff"] <= 1e-3 for r in v1.values())
    print("V1 esik (<= 1e-3):", "GECTI" if ok else "GECMEDI")
    (HERE / "v1.json").write_text(json.dumps(v1, indent=1), encoding="utf-8")
    if not ok:
        sys.exit("V1 gecmedi: secim yapilmadi")
    manifest = json.loads((Path(a.work) / "girdi" / "manifest.json").read_text(encoding="utf-8"))
    ids = sorted(c for c in manifest["cases"] if not c.startswith("dev20_"))
    with ProcessPoolExecutor(a.workers) as ex:
        res = dict(ex.map(case_job, [(c, a.work) for c in ids]))
    out ={"rule": "E3PB: max filtre sayisi, sonra min Eq. 3; E3; MC; MA; R0 = arsiv birinci poz; UNION_E3PB", "cases": res}
    text = json.dumps(out, sort_keys=True)
    (HERE / "secimler.json").write_text(text, encoding="utf-8")
    sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
    (HERE / "secimler_sha256.txt").write_text(sha + "  secimler.json\n", encoding="utf-8")
    print("vaka", len(res), "secimler.json SHA256", sha)
    for k in ("E3PB", "E3", "MC", "MA"):
        print(f"{k}: Apex birinci pozdan farkli secim {sum(1 for r in res.values() if r[k]['index'] != 0)} vaka")
    print("UNION_E3PB: KITE2 pozu secilen vaka", sum(1 for r in res.values() if r.get('UNION_E3PB', {}).get('src') == 'k'))


if __name__ == "__main__":
    main()
