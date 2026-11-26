"""Zenodo paketini dort ana sekle (1-4) ve S1-S4'e gore hazirlar (YUKLEME YAPMAZ, ag kullanmaz).

1. figurler_v3.R.orijinal -> figurler_v3.R (yalniz yol bloku: arsiv duzeni destegi)
2. paket_kur_v3.py: sekil kaynagi ve R betigi adi
3. kayit_belgeleri: README.md, reproduce/README.md, SOURCE_MAP.md (yeni numaralar)
"""
import hashlib
import re
import sys
from pathlib import Path

H = Path(__file__).resolve().parent


def once(text, old, new, n=1):
    c = text.count(old)
    if c != n:
        sys.exit(f"E_ESLESME ({c} != {n}): {old[:90]!r}")
    return text.replace(old, new)


# ---------------------------------------------------------------- 1. R betigi
src = (H / "figurler_v3.R.orijinal").read_text(encoding="utf-8")
assert hashlib.sha256(src.encode("utf-8")).hexdigest().startswith("96a0e3b9"), "beklenen orijinal degil"
old = '''VERI     <- file.path(ROOT, "artifacts/20261125T1500Z_kite2_figurler/veri")
HOLDOUT  <- file.path(ROOT, "artifacts/20261124T2150Z_holdout_analiz")
SPEED    <- file.path(ROOT, "artifacts/20261125T0510Z_g_hiz_dizustu")
CFG_PATH <- file.path(ROOT, "configs/kite2_v1.json")

OUT_BASE <- file.path(
  ROOT,
  "artifacts/20261126T0958Z_sekiller_dort/cikti"
)
'''
new = '''# Layout: Zenodo archive (figures/, locked_set_analysis/, speed_laptop/, code/) or the original repository (artifacts/...).
# For the archive, pass the archive root:  Rscript figures/figurler_v3.R .
if (dir.exists(file.path(ROOT, "locked_set_analysis")) && dir.exists(file.path(ROOT, "speed_laptop"))) {
  VERI     <- file.path(ROOT, "figures/veri")
  HOLDOUT  <- file.path(ROOT, "locked_set_analysis")
  SPEED    <- file.path(ROOT, "speed_laptop")
  CFG_PATH <- file.path(ROOT, "code/configs/kite2_v1.json")
  OUT_BASE <- file.path(ROOT, "figures/cikti")
} else {
  VERI     <- file.path(ROOT, "artifacts/20261125T1500Z_kite2_figurler/veri")
  HOLDOUT  <- file.path(ROOT, "artifacts/20261124T2150Z_holdout_analiz")
  SPEED    <- file.path(ROOT, "artifacts/20261125T0510Z_g_hiz_dizustu")
  CFG_PATH <- file.path(ROOT, "configs/kite2_v1.json")
  OUT_BASE <- file.path(ROOT, "artifacts/20261126T0958Z_sekiller_dort/cikti")
}
'''
out = once(src, old, new)
(H / "figurler_v3.R").write_text(out, encoding="utf-8", newline="")
print("figurler_v3.R", len(src.splitlines()), "->", len(out.splitlines()), "satir")

# ---------------------------------------------------------------- 2. paket kurucusu
p = H / "paket_kur_v3.py"
k = p.read_text(encoding="utf-8")
k = once(k, 'FIG_NEON = "artifacts/20261125T2030Z_makale_v2_ortak_yazim/agy_neon_figures"',
         'FIG_NEON = "artifacts/20261126T0958Z_sekiller_dort"')
k = once(k, '(HERE / "figurler_v2.R", "figures/figurler_v2.R")', '(HERE / "figurler_v3.R", "figures/figurler_v3.R")')
k = once(k, "# 7. şekiller (v2): veri üreticileri ve tabloları (v1 ile aynı), Neon'un R betiği (arşiv düzeni yaması), çıktılar, alt yazılar",
         "# 7. şekiller (v3, dört ana şekil ve S1-S4): veri üreticileri ve tabloları (v1 ile aynı), R betiği (arşiv düzeni yaması), çıktılar, alt yazılar")
k = k.replace("(v2 şekilleri ve Ek Bilgi ile)", "(v3: dört ana şekil, S1-S4 ve Ek Bilgi ile)")
p.write_text(k, encoding="utf-8", newline="\n")

# ---------------------------------------------------------------- 3. kayit belgeleri
KB = H / "kayit_belgeleri"
r = (KB / "README.md").read_text(encoding="utf-8")
r = once(r, "`figurler_v2.R` (draws all eight figures)", "`figurler_v3.R` (draws all eight figures: Figures 1 to 4 and S1 to S4)")
r = once(r, "| Figures 1 to 6, S1, S2 |", "| Figures 1 to 4, S1 to S4 |")
r = once(r, "`Rscript figures/figurler_v2.R .`", "`Rscript figures/figurler_v3.R .`")
(KB / "README.md").write_text(r, encoding="utf-8", newline="\n")

q = (KB / "reproduce/README.md").read_text(encoding="utf-8")
q = once(q, "`Rscript figures/figurler_v2.R .`", "`Rscript figures/figurler_v3.R .`")
q = once(q, "draws Figures 1 to 6, S1, and S2.", "draws Figures 1 to 4 and S1 to S4.")
q = once(q, "`figurler_v2.R` rebuilt all eight figures (1 to 6, S1, and S2)", "`figurler_v3.R` rebuilt all eight figures (1 to 4 and S1 to S4)")
(KB / "reproduce/README.md").write_text(q, encoding="utf-8", newline="\n")

s = (KB / "SOURCE_MAP.md").read_text(encoding="utf-8")
s = s.replace("figurler_v2.R", "figurler_v3.R")
a = s.index("## Sources by figure")
b = s.index("## Data tables")
tablo = """## Sources by figure

| Figure | Data read by `figurler_v3.R` | Recorded result it is checked against |
|---|---|---|
| 1 | `code/configs/kite2_v1.json`, `figures/veri/katman.csv`, `figures/veri/ornek_suzgec.json`, `locked_set_analysis/birincil/report.json`, `speed_laptop/sonuc_tekrar.json` | Frozen configuration; 1284 locked-set complexes; 35,370 samples; laptop gate |
| 2 | `figures/veri/yontem_oranlari.csv`, `eslesik_fark.csv`, `tohum_oranlari.csv` (panel a); `rmsd_egri.csv` (panel b); `gorev_sonuc.csv` (panel c) | `locked_set_analysis/birincil/report.json`: rates, `G_DOGRULUK`, per-seed rates, task outcome counts (1784, 52, 1624, 303, 77, 12; 3852 in total). The 2.0 Å points of the threshold curves (panel b) equal the method rates of panel a (checked in the script) |
| 3 | `figures/veri/katman.csv`, `uyum_matrisi.csv` | `locked_set_analysis/katman_ga.json` (counts, differences, intervals); 1284 complexes in the agreement matrix |
| 4 | `speed_laptop/kosu_tekrar/rows.jsonl` (valid repeat, 150 tasks), `locked_set_analysis/birincil/rows_kite2_v1.tsv` (`wall_s` of the locked-set run), `speed_laptop/sonuc_tekrar.json` | Median wall times: laptop repeat 28.23 s (`sonuc_tekrar.json`), locked-set run (`report.json`). Stage medians: laptop from the `timings_s` fields of the repeat rows, locked-set run from `stage_median_s` in `report.json` |
| S1 | `figures/veri/ornek_suzgec.json`, `locked_set_analysis/birincil/report.json` | 35,370 samples, 32,439 passed; filter reasons sum to 35,370 |
| S2 | `figures/veri/rmsd_egri.csv` (RMSD-only and combined rate per method and threshold) | The loss (RMSD-only rate minus combined rate) is not negative at any threshold (checked in the script); the combined rates at 2 Å equal the method rates of Figure 2 |
| S3 | `figures/veri/secici.csv`, `yontem_oranlari.csv` | `locked_set_analysis/havuz/havuz_report.json`: selector rates, differences to C0 with intervals, pool coverage. The reference lines of AutoDock Vina and GNINA are the rates of Figure 2a |
| S4 | `speed_laptop/kosu/rows.jsonl` (initial run), `speed_laptop/kosu_tekrar/rows.jsonl` (repeat), `speed_laptop/sonuc_gercek.json`, `speed_laptop/sonuc_tekrar.json` | Both runs cover the same 150 complexes; medians and foreign-load fractions equal the recorded values |

"""
s = s[:a] + tablo + s[b:]
(KB / "SOURCE_MAP.md").write_text(s, encoding="utf-8", newline="\n")
print("tamam")
