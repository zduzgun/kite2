"""Kristal ligand atomlarıyla aynı konumdaki reseptör atomlarını PDB ve SDF'den doğrudan okur (RDKit yok)."""
import sys
from pathlib import Path
import numpy as np

def sdf_atoms(p):
    L = Path(p).read_text().splitlines()
    n = int(L[3][:3])
    out = []
    for l in L[4:4 + n]:
        x, y, z, el = float(l[0:10]), float(l[10:20]), float(l[20:30]), l[31:34].strip()
        if el != "H":
            out.append((el, np.array([x, y, z])))
    return out

def pdb_atoms(p):
    out = []
    for l in Path(p).read_text().splitlines():
        if l.startswith(("ATOM", "HETATM")):
            out.append((l[12:16].strip(), l[17:20].strip(), l[22:27].strip(),
                        np.array([float(l[30:38]), float(l[38:46]), float(l[46:54])])))
    return out

cases = Path(sys.argv[1])
for pid in sys.argv[2:]:
    lig = sdf_atoms(cases / pid / "kristal_ligand.sdf")
    rec = pdb_atoms(cases / pid / "reseptor_hazirlanmis.pdb")
    R = np.array([r[3] for r in rec])
    hits = []
    for el, x in lig:
        d = np.linalg.norm(R - x, axis=1)
        j = int(d.argmin())
        if d[j] < 1.0:
            hits.append(f"lig {el} ~ {rec[j][1]}{rec[j][2]}:{rec[j][0]} {d[j]:.2f}")
    print(pid, f"lig_agir={len(lig)}", "; ".join(hits))
