"""Hiz Kademe 0 karsilastirmasi: A (paralel cila), B (paralel cila + guven atlama) ve referans P0 (eski kod). eval_venv, GPU yok.

Her vaka icin poses.sdf kayit 0 (motorun birinci pozu) koordinatlari ve secilen ornek/tur karsilastirilir;
asama ve toplam sure ortancalari yazilir.  karsilastir.py --ref REF_RUN --a A_RUN --b B_RUN [--out FILE]
"""
import argparse
import json
import statistics as st
from pathlib import Path

import numpy as np
from rdkit import Chem, RDLogger

RDLogger.DisableLog("rdApp.*")


def rows(run):
    return {r["pdb_id"]: r for r in (json.loads(l) for l in (Path(run) / "rows.jsonl").read_text(encoding="utf-8").splitlines() if l.strip())}


def top1(r):
    if r.get("status") != "ok":
        return None
    sdf = Path(r["run_dir"]) / "poses.sdf"
    m = next(iter(Chem.SDMolSupplier(str(sdf), removeHs=False)))
    props = {k: m.GetProp(k) for k in ("KITE2_SAMPLE", "KITE2_KIND", "KITE2_CHEMPLP") if m.HasProp(k)}
    return m.GetConformer().GetPositions(), props


def compare(ref, other, label):
    out = {"vaka": 0, "ayni_durum": 0, "bayt_ayni_koordinat": 0, "en_buyuk_fark_A": 0.0, "ayni_ornek": 0, "ayni_tur": 0, "ayni_puan": 0, "farkli": []}
    for cid, r in ref.items():
        if cid not in other and len(other) < len(ref):  # alt kume karsilastirmasi: yalniz other'daki vakalar
            continue
        o = other.get(cid)
        out["vaka"] += 1
        if o is None or o.get("status") != r.get("status"):
            out["farkli"].append((cid, "durum", r.get("status"), o.get("status") if o else None))
            continue
        out["ayni_durum"] += 1
        a, b = top1(r), top1(o)
        if a is None:
            continue
        d = float(np.abs(a[0] - b[0]).max()) if a[0].shape == b[0].shape else 99.0
        out["en_buyuk_fark_A"] = max(out["en_buyuk_fark_A"], d)
        out["bayt_ayni_koordinat"] += int(d == 0.0)
        out["ayni_ornek"] += int(a[1].get("KITE2_SAMPLE") == b[1].get("KITE2_SAMPLE"))
        out["ayni_tur"] += int(a[1].get("KITE2_KIND") == b[1].get("KITE2_KIND"))
        out["ayni_puan"] += int(a[1].get("KITE2_CHEMPLP") == b[1].get("KITE2_CHEMPLP"))
        if d > 0.0:
            out["farkli"].append((cid, f"koordinat {d:.5f}", a[1], b[1]))
    print(f"{label}: vaka {out['vaka']}, ayni durum {out['ayni_durum']}, koordinat bayt ayni {out['bayt_ayni_koordinat']}, "
          f"en buyuk fark {out['en_buyuk_fark_A']:.6f} A, ayni ornek {out['ayni_ornek']}, ayni tur {out['ayni_tur']}, ayni puan {out['ayni_puan']}")
    for f in out["farkli"]:
        print("   fark:", f)
    return out


def stages(rws, label):
    ok = [r for r in rws.values() if r.get("status") == "ok"]
    keys = ["load_model", "build", "featurize", "predict", "filter_rank", "rescore"]
    res = {k: round(st.median(r["timings_s"][k] for r in ok), 2) for k in keys if all(k in r["timings_s"] for r in ok)}
    res["wall"] = round(st.median(r["wall_s"] for r in ok), 2)
    res["n"] = len(ok)
    print(f"{label}: ortanca (s) {res}")
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", required=True)
    ap.add_argument("--a", required=True)
    ap.add_argument("--b", required=True)
    ap.add_argument("--out")
    a = ap.parse_args()
    ref, ra, rb = rows(a.ref), rows(a.a), rows(a.b)
    res = {"stages": {"ref": stages(ref, "REF (eski kod)"), "a": stages(ra, "A (paralel cila)"), "b": stages(rb, "B (paralel cila + guven atlama)")},
           "a_vs_ref": compare(ref, ra, "A karsi REF"), "b_vs_ref": compare(ref, rb, "B karsi REF")}
    if a.out:
        Path(a.out).write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")


if __name__ == "__main__":
    main()
