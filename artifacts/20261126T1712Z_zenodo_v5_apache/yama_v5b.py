import csv
from pathlib import Path

D = Path(r"D:\BULUT_DEPO\PROJE\2026\DOCKING_ALGORITHM_PROJECT\KITE_project\KITE2\artifacts\20261126T1712Z_zenodo_v5_apache")
V4 = Path(r"D:\BULUT_DEPO\PROJE\2026\DOCKING_ALGORITHM_PROJECT\KITE_project\KITE2\artifacts\20261126T1405Z_zenodo_v4_dort_yontem\paket\kite2_supporting_data\MANIFEST_SHA256.tsv")
sha_v4 = {r["path"]: r["sha256"] for r in csv.DictReader(open(V4, encoding="utf-8"), delimiter="\t")}["docs/DECISIONS.md"]

p = D / "paket_kur_v5.py"
s = p.read_text(encoding="utf-8")
old = 'put("docs/decisions/DECISIONS.md", "docs/DECISIONS.md")\n'
new = (
    '# Karar günlüğü: v4 paketindeki hâliyle (ADR-K2-29 sonu, commit 37fa968; bayt bayt aynı). Sonraki kayıtlar (ADR-K2-30 ve sonrası)\n'
    '# kuruma ilişkin açık maddeler içerir ve kayda girmez.\n'
    'import subprocess  # noqa: E402\n'
    '_dec = subprocess.run(["git", "-C", str(ROOT), "show", "37fa968:docs/decisions/DECISIONS.md"], check=True, capture_output=True).stdout\n'
    f'assert hashlib.sha256(_dec).hexdigest() == "{sha_v4}", "docs/DECISIONS.md v4 ile aynı değil"\n'
    '(OUT / "docs").mkdir(parents=True, exist_ok=True)\n'
    '(OUT / "docs/DECISIONS.md").write_bytes(_dec)\n'
    'log.append("docs/DECISIONS.md")\n'
)
assert s.count(old) == 1
s = s.replace(old, new)
p.write_text(s, encoding="utf-8", newline="\n")
print("tamam", sha_v4[:12])
