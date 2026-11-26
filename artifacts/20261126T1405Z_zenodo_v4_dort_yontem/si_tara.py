"""Ek Bilgi PDF'sinde gizlilik ve yer tutucu taraması (salt okunur)."""
import re
import sys

sys.path.insert(0, sys.argv[2])
import pymupdf  # noqa: E402

d = pymupdf.open(sys.argv[1])
print("sayfa", d.page_count, "meta", {k: v for k, v in d.metadata.items() if v})
txt = "\n".join(p.get_text() for p in d)
pats = {
    "zotero kullanici": r"zotero\.org/users",
    "windows yolu": r"[A-Z]:\\",
    "home yolu": r"/home/|/mnt/|AppData",
    "ad": r"Zekeriya|zduzgun",
    "apex/kite3": r"apex|kite3",
    "e-posta": r"[\w.]+@[\w.]+",
    "isaret": r"TODO|VERIFY|SI-NEEDED|DEPOSIT|\{\{|\[\[",
    "em-dash": "—",
    "doi yer tutucu": r"DOI[^.\n]{0,40}(assigned|to be|placeholder)",
}
for ad, p in pats.items():
    m = list(re.finditer(p, txt, re.I))
    print(f"{ad:18} {len(m)}", [txt[max(0, x.start() - 40):x.end() + 40].replace("\n", " ") for x in m[:3]])
