"""paket_kur.py -> paket_kur_v2.py: yalniz bolum 7 (sekiller) ve Ek Bilgi bolumu degisir."""
from pathlib import Path

H = Path(__file__).resolve().parent
s = (H / "paket_kur_v2.py").read_text(encoding="utf-8")

s = s.replace('"""KITE2 Zenodo yükleme paketini yerelde hazırlar (YÜKLEME YAPMAZ, ağ kullanmaz).',
              '"""KITE2 Zenodo yükleme paketini (v2 şekilleri ve Ek Bilgi ile) yerelde hazırlar (YÜKLEME YAPMAZ, ağ kullanmaz).', 1)

old7 = '''# 7. şekiller: betik, veri, çıktılar (önizleme klasörü hariç)
put_tree("artifacts/20261125T1500Z_kite2_figurler", "figures", skip=("onizleme", "__pycache__"))
'''
new7 = '''# 7. şekiller (v2): veri üreticileri ve tabloları (v1 ile aynı), Neon'un R betiği (arşiv düzeni yaması), çıktılar, alt yazılar
FIG_OLD = "artifacts/20261125T1500Z_kite2_figurler"
FIG_NEON = "artifacts/20261125T2030Z_makale_v2_ortak_yazim/agy_neon_figures"
for name in ("figur_veri.py", "ornek_suzgec.py"):
    put(f"{FIG_OLD}/{name}", f"figures/{name}")
put_tree(f"{FIG_OLD}/veri", "figures/veri", skip=("__pycache__",))
put_tree(f"{FIG_NEON}/cikti", "figures/cikti", skip=("preview", "__pycache__"))
assert sum(1 for p in (OUT / "figures/cikti").iterdir()) == 32, "8 şekil x 4 biçim bekleniyordu"
for src, dst in (("yayin/2-KITE2/v2/FIGURE_LEGENDS_v2.md", "figures/LEGENDS.md"),
                 ("yayin/2-KITE2/v2/SI_FIGURE_LEGENDS_v2.md", "figures/SI_LEGENDS.md")):
    put(src, dst)
for src, dst in ((HERE / "figurler_v2.R", "figures/figurler_v2.R"), (HERE / "kayit_belgeleri" / "SOURCE_MAP.md", "figures/SOURCE_MAP.md")):
    (OUT / dst).parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, OUT / dst)
    log.append(dst)

# 7b. Ek Bilgi (yalniz PDF: Word dosyasi Zotero alan kodlari tasir)
put("yayin/2-KITE2/v2/KITE2_SI_v2_Zotero.pdf", "supporting_information/KITE2_Supporting_Information.pdf")
'''
assert s.count(old7) == 1
s = s.replace(old7, new7)
(H / "paket_kur_v2.py").write_text(s, encoding="utf-8", newline="")
print("paket_kur_v2.py hazir")
