"""PB'ye duyarli secim, adim 1: her vakada CNN sirasinin ilk 10 pozu icin PoseBusters (ONKAYIT.md).

Girdi (salt okunur): Apex havuz arsivi (poses.sdf, run.json), KITE2 hazirlanmis reseptor. RMSD'ler zaten
seсim farki tanisinda hesaplandi (havuz.json.gz); burada yalniz PB eklenir. Kural sinanmaz, secim yapilmaz.
Cikti: pb10.json (vaka -> [{i, pb, nedenler}]).

  pb_ilk10.py --out pb10.json [--workers N] [--limit N]
"""
import argparse
import gzip
import json
import sys
import tarfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

KITE2 = Path("/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2")
sys.path.insert(0, str(KITE2 / "src"))
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
DELIV = ROOT / "KITE3_PRODUCT/deliveries"
DUAL = DELIV / "apex-truba-dual-fbench-20261120"
PANEL = {r["id"]: r for r in json.loads((DELIV / "fbench-full-combos-20261121/panel.json").read_text(encoding="utf-8"))}
INPUTS = KITE2 / "data/bench_f/inputs"
HAVUZ = HERE.parent / "20261122T1803Z_apex_secim_farki/havuz.json.gz"
TOPK = 10
_PB = None


def pb():
    global _PB
    if _PB is None:
        import posebusters
        from rdkit import RDLogger
        import logging
        from kite2.eval.pb import PBChecker
        _PB = PBChecker()
    return _PB


def pb_full(mol, receptor):
    """PBChecker ile ayni yapilandirma; ek olarak hangi denetimlerin dustugunu dondurur."""
    from pathlib import Path as P
    checker = pb()
    table = checker._pb.bust(mol_pred=mol, mol_cond=P(receptor), mol_true=None, full_report=False)
    row = table.fillna(False).astype(bool).iloc[0]
    bad = [c for c in table.columns if not bool(row[c])]
    return (len(bad) == 0), bad


def run_case(args):
    cid, order = args
    from rdkit import Chem, RDLogger
    RDLogger.DisableLog("rdApp.*")
    with tarfile.open(DUAL / f"results/linux/shard-{PANEL[cid]['shard']:04}.tar.gz") as t:
        sdf = [b.decode().lstrip("\r\n") for b in t.extractfile(f"cases/{cid}/poses.sdf").read().split(b"$$$$") if b.strip()]
    rec = INPUTS / cid.upper() / "reseptor_hazirlanmis.pdb"
    out = []
    for i in order[:TOPK]:
        mol = Chem.MolFromMolBlock(sdf[i], removeHs=False)
        if mol is None:
            out.append({"i": i, "pb": None, "bad": ["parse"]})
            continue
        try:
            ok, bad = pb_full(mol, rec)
            out.append({"i": i, "pb": bool(ok), "bad": bad})
        except Exception as e:  # noqa: BLE001
            out.append({"i": i, "pb": None, "bad": [str(e)[:60]]})
    return cid, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    data = json.load(gzip.open(HAVUZ, "rt", encoding="utf-8"))
    ids = sorted(data)
    if a.limit:
        ids = ids[:a.limit]
    tasks = []
    for cid in ids:
        ps = data[cid]["poses"]
        order = [p["i"] for p in sorted(ps, key=lambda p: (-p["cnn"], p["pi"]))]
        tasks.append((cid, order))
    print("vaka", len(tasks), "PB cagrisi", sum(min(TOPK, len(t[1])) for t in tasks), flush=True)
    out = {}
    with ProcessPoolExecutor(a.workers) as ex:
        for n, (cid, r) in enumerate(ex.map(run_case, tasks), 1):
            out[cid] = r
            if n % 20 == 0:
                print(f"  {n}/{len(tasks)}", flush=True)
    Path(a.out).write_text(json.dumps(out), encoding="utf-8")
    print("yazildi", a.out)


if __name__ == "__main__":
    main()
