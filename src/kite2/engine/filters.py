"""Örnek süzgeci: bağlantısı ya da stereosu sorgu ligandıyla uyuşmayan poz atılır (DESIGN bölüm 5).

Poz, sorgu ligandının ağır atom topolojisi ve yükleriyle, örneğin koordinatlarıyla kurulur (BENCH_F Boltz kolu da
PoseBusters'a ağır atomlu poz verir). Bağlantı 3D'den RDKit `DetermineConnectivity` ile çıkarılıp sorgu grafiğiyle
karşılaştırılır; stereo, 3D'den atanan kiral merkez ve çift bağ stereosu sorgununkiyle (yalnız sorguda tanımlı
olanlar) karşılaştırılır.
"""
import numpy as np


def pose_mol(query_mol, ligand_xyz: np.ndarray, atom_order: np.ndarray):
    """Boltz ligand atomu k, sorgu atomu `atom_order[k]`'dır; sorgu sırasıyla koordinatlı kopya."""
    from rdkit import Chem
    from rdkit.Geometry import Point3D

    mol = Chem.Mol(query_mol)
    mol.RemoveAllConformers()
    conf = Chem.Conformer(mol.GetNumAtoms())
    xyz = np.asarray(ligand_xyz, dtype=np.float64)
    for k, q in enumerate(np.asarray(atom_order)):
        conf.SetAtomPosition(int(q), Point3D(*xyz[k]))
    conf.Set3D(True)
    mol.AddConformer(conf, assignId=True)
    return mol


def _adjacency(mol) -> set:
    return {tuple(sorted((b.GetBeginAtomIdx(), b.GetEndAtomIdx()))) for b in mol.GetBonds()}


def connectivity_matches(query_mol, pose) -> bool:
    from rdkit import Chem
    from rdkit.Chem import rdDetermineBonds

    bare = Chem.RWMol()
    for atom in pose.GetAtoms():
        bare.AddAtom(Chem.Atom(atom.GetAtomicNum()))
    conf = Chem.Conformer(pose.GetNumAtoms())
    for i in range(pose.GetNumAtoms()):
        conf.SetAtomPosition(i, pose.GetConformer().GetAtomPosition(i))
    bare.AddConformer(conf, assignId=True)
    rdDetermineBonds.DetermineConnectivity(bare, useHueckel=False)
    return _adjacency(bare) == _adjacency(query_mol)


def _stereo(mol) -> tuple[dict, dict]:
    """(atom -> R/S, bağ -> E/Z) yalnız tanımlı olanlar; RDKit yeni CIP etiketleyicisi. RDKit çift bağı
    CIS/TRANS olarak (referans atoma göre) işaretleyebildiği için doğrudan bağ stereo değeri karşılaştırılmaz;
    iki molekülün grafı aynı olduğundan CIP etiketleri karşılaştırılabilir."""
    from rdkit import Chem
    from rdkit.Chem import rdCIPLabeler

    m = Chem.Mol(mol)
    rdCIPLabeler.AssignCIPLabels(m)
    centers = {a.GetIdx(): a.GetProp("_CIPCode") for a in m.GetAtoms() if a.HasProp("_CIPCode")}
    bonds = {b.GetIdx(): b.GetProp("_CIPCode") for b in m.GetBonds() if b.HasProp("_CIPCode")}
    return centers, bonds


PSEUDO_TERMINAL = (8, 16)  # O, S


def pseudo_stereo_atoms(mol) -> set:
    """Aynı elementten en az iki uç (tek ağır komşulu) O ya da S komşusu olan merkezler: fosfat, tiyofosfat,
    sülfonat gibi. Bu oksijenler rezonans ve protonlanma nedeniyle eşdeğerdir; 3D'den atanan "kiralite" kimyasal
    değildir (sorgu SDF'inde O ile O- / OH ayrımından doğar). SOURCE_GAP: kaynakta tanım yok; pilot bulgusu
    (21.10.2026): fosfatlı ligandlarda örneklerin çoğu yalnız fosfor "kiralitesi" yüzünden atılıyordu."""
    out = set()
    for atom in mol.GetAtoms():
        counts = {}
        for nb in atom.GetNeighbors():
            if nb.GetAtomicNum() in PSEUDO_TERMINAL and nb.GetDegree() == 1:
                counts[nb.GetAtomicNum()] = counts.get(nb.GetAtomicNum(), 0) + 1
        if any(c >= 2 for c in counts.values()):
            out.add(atom.GetIdx())
    return out


def check(query_mol, pose) -> tuple[bool, str]:
    """(geçti mi, neden). Nedenler: "ok", "connectivity", "chirality", "double_bond_stereo".
    Eşdeğer uç O/S taşıyan sözde merkezler (`pseudo_stereo_atoms`) denetlenmez."""
    from rdkit import Chem

    if not connectivity_matches(query_mol, pose):
        return False, "connectivity"
    q_centers, q_bonds = _stereo(query_mol)
    for i in pseudo_stereo_atoms(query_mol):
        q_centers.pop(i, None)
    p = Chem.Mol(pose)
    for a in p.GetAtoms():
        a.SetChiralTag(Chem.ChiralType.CHI_UNSPECIFIED)
    for b in p.GetBonds():
        b.SetStereo(Chem.BondStereo.STEREONONE)
    Chem.AssignStereochemistryFrom3D(p, replaceExistingTags=True)
    p_centers, p_bonds = _stereo(p)
    if any(p_centers.get(i) != lab for i, lab in q_centers.items()):
        return False, "chirality"
    if any(p_bonds.get(i) != lab for i, lab in q_bonds.items()):
        return False, "double_bond_stereo"
    return True, "ok"
