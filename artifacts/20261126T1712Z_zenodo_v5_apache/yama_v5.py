from pathlib import Path

D = Path(r"D:\BULUT_DEPO\PROJE\2026\DOCKING_ALGORITHM_PROJECT\KITE_project\KITE2\artifacts\20261126T1712Z_zenodo_v5_apache")


def patch(path, pairs):
    s = path.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (path.name, old[:80], s.count(old))
        s = s.replace(old, new)
    path.write_text(s, encoding="utf-8", newline="\n")


# 1. kayit README
patch(D / "kayit_belgeleri/README.md", [
    ("the package file `src/kite2/__init__.py`, the Boltz 2.2.1 license and source record",
     "the package file `src/kite2/__init__.py`, the two parameter tables of the scoring module (`src/kite2/score/data/*.json`), the Boltz 2.2.1 license and source record"),
    ("`SHA256SUMS` has the same hashes in the format of `sha256sum -c`.",
     "`SHA256SUMS` has the same hashes in the format of `sha256sum -c`. `LICENSE.md` states which license applies to which part of this record, `LICENSE-Apache-2.0.txt` is the text of the Apache License 2.0, and `NOTICE` lists the third-party attributions."),
    ("This record is released under the Creative Commons Attribution 4.0 International license (CC BY 4.0), see `LICENSE.md`. Source code that derives from Boltz keeps the MIT license and copyright notice in `code/third_party/boltz-2.2.1/LICENSE`.",
     "This record has two licenses. The software (all `.py`, `.sh`, and `.R` files and the engine configuration files in `code/configs/`) is licensed under the Apache License 2.0, see `LICENSE-Apache-2.0.txt` and `NOTICE`. All other content, including the data tables, results, figures, documents, and the Supporting Information, is licensed under the Creative Commons Attribution 4.0 International license (CC BY 4.0), see `LICENSE.md`. The companion archive of raw outputs contains data and logs and is licensed under CC BY 4.0. Source code that derives from Boltz keeps the MIT license and copyright notice in `code/third_party/boltz-2.2.1/LICENSE`."),
])

# 2. paket kurma betigi (v4 -> v5)
p = D / "paket_kur_v4.py"
s = p.read_text(encoding="utf-8")
for old, new in [
    ("(v4: KITE2 ChemPLP ve 3-CNN, Vina, GNINA, Boltz-2; dört ana şekil, S1-S4 ve Ek Bilgi v3 ile)",
     "(v5: v4 içeriği; Apache-2.0 ve CC BY 4.0 lisans belgeleri, NOTICE, puanlama parametre tabloları ve Ek Bilgi S11 lisans cümlesiyle)"),
    ('for k in ("src/kite2/__init__.py", "src/kite2/split.py", "tools/make_split.py"):',
     'for k in ("src/kite2/__init__.py", "src/kite2/split.py", "tools/make_split.py",\n          "src/kite2/score/data/ad4_desolv_huey2007.json", "src/kite2/score/data/tripos52_torsions.json"):'),
    ('for name in ("README.md", "LICENSE.md"):',
     'for name in ("README.md", "LICENSE.md", "LICENSE-Apache-2.0.txt", "NOTICE"):'),
    ("# 2b. dondurma listesinde olmayan ama gerekli üç kod dosyası:", "# 2b. dondurma listesinde olmayan ama gerekli beş dosya (üç kod dosyası ve puanlamanın iki parametre tablosu):"),
]:
    assert s.count(old) == 1, old[:60]
    s = s.replace(old, new)
(D / "paket_kur_v5.py").write_text(s, encoding="utf-8", newline="\n")
print("yamalar tamam")
