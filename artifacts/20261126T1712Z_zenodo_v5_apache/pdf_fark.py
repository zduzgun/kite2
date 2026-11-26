import glob
import os
import sys

sys.path.insert(0, sys.argv[2])
import pymupdf  # noqa: E402

root = sys.argv[1]
ok = 0
for a in sorted(glob.glob(os.path.join(root, "figures", "cikti_yatirilan", "*.pdf"))):
    b = a.replace("cikti_yatirilan", "cikti")
    da, db = pymupdf.open(a), pymupdf.open(b)
    same_text = all(x.get_text() == y.get_text() for x, y in zip(da, db)) and da.page_count == db.page_count
    same_pix = all(x.get_pixmap(dpi=100).samples == y.get_pixmap(dpi=100).samples for x, y in zip(da, db))
    print(os.path.basename(a), "metin", same_text, "goruntu", same_pix)
    ok += int(same_text and same_pix)
print("ayni PDF:", ok)
