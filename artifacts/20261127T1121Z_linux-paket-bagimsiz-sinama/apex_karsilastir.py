"""apex-support cikisini, depo motorunun `rescore: none` kosusuyla ornek ornek karsilastirir (RDKit gerekir).

Kullanim: python apex_karsilastir.py <apex poses.sdf> <referans poses.sdf>
Referans, ayni tohum ve ayni yapilandirmayla (yalniz rescore=none) depo motorundan gelir.
"""
import json
import sys

import numpy as np
from rdkit import Chem


def load(p):
    out = []
    for i, m in enumerate(Chem.SDMolSupplier(p, removeHs=False, sanitize=False)):
        if m is None:
            continue
        props = {k: m.GetProp(k) for k in m.GetPropNames()}
        out.append((props, m.GetConformer().GetPositions()))
    return out


a, r = load(sys.argv[1]), load(sys.argv[2])
print("apex poz:", len(a), "| referans poz:", len(r))
tags_a = sorted({k for p, _ in a for k in p})
tags_r = sorted({k for p, _ in r for k in p})
print("apex SD alanlari:", tags_a)
print("referans SD alanlari:", tags_r)
print("apex'te ChemPLP/guven alani var mi:", [k for k in tags_a if "CHEMPLP" in k.upper() or "confidence" in k.lower() or "plddt" in k.lower() or "iptm" in k.lower()])
ra = {p.get("KITE2_SAMPLE", str(i)): x for i, (p, x) in enumerate(r)}
res = []
for i, (p, x) in enumerate(a):
    key = p.get("KITE2_SAMPLE", str(i))
    if key in ra and ra[key].shape == x.shape:
        res.append((key, float(np.abs(ra[key] - x).max())))
    else:
        res.append((key, None))
print("ornek basina en buyuk koordinat farki (A):", res)
ok = len(a) == len(r) and all(d is not None and d == 0.0 for _, d in res)
print(json.dumps({"apex_poz": len(a), "referans_poz": len(r), "tum_koordinatlar_bayt_ayni": ok,
                  "en_buyuk_fark": max([d for _, d in res if d is not None], default=None)}))
sys.exit(0 if ok else 1)
