from pathlib import Path

p = Path(r"D:\BULUT_DEPO\PROJE\2026\DOCKING_ALGORITHM_PROJECT\KITE_project\KITE2\yayin\2-KITE2\zotero_belge\si_olustur_v3.py")
s = p.read_text(encoding="utf-8")

old = ("The material that supports this work is deposited in a Zenodo record under the Creative Commons Attribution 4.0 International license (CC BY 4.0): "
       "**[DOI to be inserted after the deposit]**.")
new = ("The material that supports this work is deposited in a Zenodo record: **[DOI to be inserted after the deposit]**. "
       "Software source code in the record is licensed under the Apache License 2.0. The other content (result tables, stored rows, split lists, figure files, and documents) "
       "is licensed under the Creative Commons Attribution 4.0 International license (CC BY 4.0).")
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)
p.write_text(s, encoding="utf-8", newline="\n")
print("S11 yamasi tamam")
