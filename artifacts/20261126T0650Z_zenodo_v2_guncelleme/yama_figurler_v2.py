"""Neon'un figurler_v2.R betigine arsiv duzeni destegi ekler (yalniz yol bloku); orijinal dosya degismez.

Girdi: figurler_v2.R.orijinal. Cikti: figurler_v2.R. Yalniz 21-38. satirlar (ROOT ve yol tanimlari) degisir.
"""
import hashlib
from pathlib import Path

H = Path(__file__).resolve().parent
src = (H / "figurler_v2.R.orijinal").read_text(encoding="utf-8")
assert hashlib.sha256(src.encode("utf-8")).hexdigest().startswith("c752d43d"), "beklenen orijinal degil"
old = '''VERI     <- file.path(ROOT, "artifacts/20261125T1500Z_kite2_figurler/veri")
HOLDOUT  <- file.path(ROOT, "artifacts/20261124T2150Z_holdout_analiz")
SPEED    <- file.path(ROOT, "artifacts/20261125T0510Z_g_hiz_dizustu")
CFG_PATH <- file.path(ROOT, "configs/kite2_v1.json")

OUT_BASE <- file.path(
  ROOT,
  "artifacts/20261125T2030Z_makale_v2_ortak_yazim/agy_neon_figures/cikti"
)
'''
new = '''# Layout: Zenodo archive (figures/, locked_set_analysis/, speed_laptop/, code/) or the original repository (artifacts/...).
# For the archive, pass the archive root:  Rscript figures/figurler_v2.R .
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
  OUT_BASE <- file.path(
    ROOT,
    "artifacts/20261125T2030Z_makale_v2_ortak_yazim/agy_neon_figures/cikti"
  )
}
'''
assert src.count(old) == 1
out = src.replace(old, new)
(H / "figurler_v2.R").write_text(out, encoding="utf-8", newline="")
print("yazildi figurler_v2.R", len(src.splitlines()), "->", len(out.splitlines()), "satir")
