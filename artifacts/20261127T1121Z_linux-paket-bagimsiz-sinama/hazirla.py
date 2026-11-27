"""Bagimsiz girdi hazirligi: BENCH_F dev vakalarindan paket girdi duzeni (config.txt dahil) uretir.

Girdiler Codex'in `inputs/` klasorunden degil, depodaki data/bench_f/inputs/<ID> dosyalarindan alinir.
config.txt, box.json degerlerinden tam duyarlikla (repr) yazilir. Kristal ligand kullanilmaz.
Kullanim: python hazirla.py <depo koku> <cikis klasoru> ID [ID ...]
"""
import json
import shutil
import sys
from pathlib import Path

repo, out = Path(sys.argv[1]), Path(sys.argv[2])
ids = sys.argv[3:]
dev = set((repo / "splits/dev_ids.txt").read_text(encoding="utf-8").split())
for cid in ids:
    assert cid in dev, f"{cid} gelistirme vakasi degil"
    src = repo / "data/bench_f/inputs" / cid
    d = out / "inputs" / cid
    d.mkdir(parents=True, exist_ok=True)
    gi = src / "docking_girdileri"
    shutil.copy2(src / "reseptor_hazirlanmis.pdb", d / "receptor.pdb")
    for name in ("receptor.pdbqt", "query.sdf", "query.pdbqt"):
        shutil.copy2(gi / name, d / name)
    box = json.loads((gi / "box.json").read_text(encoding="utf-8"))
    c, s = box["center_A"], box["size_A"]
    lines = ["# Pocket centers and full side lengths in Angstroms"]
    for ax, v in zip("xyz", c):
        lines.append(f"center_{ax} = {v!r}")
    for ax, v in zip("xyz", s):
        lines.append(f"size_{ax} = {v!r}")
    (d / "config.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    # depo motoru icin ayni girdiler: box.json receptor.pdbqt ile ayni klasorde
    (d / "box.json").write_text(json.dumps(box), encoding="utf-8")
    print(cid, "hazir", c, s)

# tarama ligandlari: ilk iki vakanin sorgu ligandi, ilk vakanin reseptorune karsi
if len(ids) >= 2:
    sl = out / "inputs/screen-ligands"
    sl.mkdir(parents=True, exist_ok=True)
    for cid in ids[:2]:
        shutil.copy2(out / "inputs" / cid / "query.sdf", sl / f"{cid}.sdf")
    print("tarama ligandlari:", sorted(p.name for p in sl.iterdir()))
