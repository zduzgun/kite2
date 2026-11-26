"""Neon'un figurler_v2.R betiginden dort ana sekilli (1-4) ve S1-S4 duzenli figurler_v3.R uretir.

Ozgun dosya degismez (SHA256 dogrulanir). Degisiklikler:
  - Sekil 2: forest (a) + RMSD esik egrisi (b, eski 3a) + gorev sonuclari (c, eski 2b)
  - Eski Sekil 3 (3a Sekil 2'ye, 3b Sekil S2'ye) ve eski Sekil 5 (Sekil S3, tek panel) cikarilir
  - Eski Sekil 4 -> Sekil 3, eski Sekil 6 -> Sekil 4, eski S2 (dizustu) -> S4
  - Sekil 4'te H100 notunun cizgisi noktaya degsin, not metni aciklamayla uyumlu olsun
"""
import hashlib
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
ORIG = ROOT / "artifacts/20261125T2030Z_makale_v2_ortak_yazim/agy_neon_figures/figurler_v2.R"
OUT = HERE / "figurler_v3.R"

raw = ORIG.read_bytes()
assert hashlib.sha256(raw).hexdigest().startswith("c752d43d"), "ozgun betik degismis"
src = raw.decode("utf-8")


def once(text, old, new):
    assert text.count(old) == 1, f"beklenen tek eslesme yok: {old[:60]!r} ({text.count(old)})"
    return text.replace(old, new)


# ---- bolumleri ayir -------------------------------------------------------------------------
pat = re.compile(r"(?m)^# =+\n# FIGURE (S?\d+)\b")
marks = [(m.start(), m.group(1)) for m in pat.finditer(src)]
render_at = src.index("# ============================ Render All 8 Figures")
names = [n for _, n in marks]
assert names == ["1", "2", "3", "4", "5", "6", "S1", "S2"], names
starts = [s for s, _ in marks] + [render_at]
sec = {n: src[starts[i]:starts[i + 1]] for i, n in enumerate(names)}
head = src[:starts[0]]

# ---- baslik ----------------------------------------------------------------------------------
head = once(head, "# Strictly aligned to KOORDINATOR_KARAR.md Section A (Figures 1-6, S1, S2).",
            "# v3 layout: main Figures 1-4 and Supporting Figures S1-S4 (six main figures reduced to four on 26.11.2026).")
head = once(head,
            '  "artifacts/20261125T2030Z_makale_v2_ortak_yazim/agy_neon_figures/cikti"',
            '  "artifacts/20261126T0958Z_sekiller_dort/cikti"')

# ---- Sekil 2: parca dondurme ------------------------------------------------------------------
s2 = sec["2"]
s2 = once(s2, "build_fig2 <- function() {", "build_fig2 <- function(parts = FALSE) {")
s2 = once(s2, "  top_a <- (p2a_left | p2a_right) + plot_layout(widths = c(1.02, 1.32))\n",
          "  top_a <- (p2a_left | p2a_right) + plot_layout(widths = c(1.02, 1.32))\n"
          "  if (parts) return(list(top_a = top_a, p2b = p2b))\n")

# ---- Sekil 4 (eski 6): cizgi ve not ------------------------------------------------------------
s6 = sec["6"]
s6 = once(s6, "annotate(\"segment\", x = med_h100 - 0.3, xend = 13.8, y = 0.56, yend = 0.66,",
          "annotate(\"segment\", x = med_h100 - 0.35, xend = 13.8, y = 0.52, yend = 0.66,")
s6 = once(s6, 'label = "Diamonds: end-to-end task median\\n(stage medians are non-additive; excludes process startup)",',
          'label = "Diamonds: end-to-end task median, including process startup\\n(stage medians are not additive)",')

# ---- eski S2 -> S4 ----------------------------------------------------------------------------
sS2 = sec["S2"]
sS2 = once(sS2, "# FIGURE S2 (NEW): Laptop run 1", "# FIGURE S4: Laptop run 1")
sS2 = once(sS2, "build_figS2 <- function() {", "build_figS4 <- function() {")

new_fig2 = (HERE / "bolum_fig2_yeni.R.part").read_text(encoding="utf-8")
new_s23 = (HERE / "bolum_figS2S3_yeni.R.part").read_text(encoding="utf-8")

render = """# ============================ Render All 8 Figures ============================
save_fig(build_fig1(),     "Figure1_engine_protocol",       w_mm = 180, h_mm = 114)
save_fig(build_fig2_acc(), "Figure2_accuracy",              w_mm = 180, h_mm = 140)
save_fig(build_fig4(),     "Figure3_strata_agreement",      w_mm = 180, h_mm = 86)
save_fig(build_fig6(),     "Figure4_speed",                 w_mm = 180, h_mm = 86)
save_fig(build_figS1(),    "FigureS1_valid_samples",        w_mm = 180, h_mm = 78)
save_fig(build_figS2_pb(), "FigureS2_pb_loss",              w_mm = 180, h_mm = 66)
save_fig(build_figS3_pool(), "FigureS3_pool_selectors",     w_mm = 180, h_mm = 78)
save_fig(build_figS4(),    "FigureS4_laptop_repeatability", w_mm = 180, h_mm = 84)
cat("ALL 8 FIGURES RENDERED SUCCESSFULLY.\\n")
"""

out = head + sec["1"] + s2 + "\n" + new_fig2 + "\n" + sec["4"] + new_s23 + s6 + sec["S1"] + sS2 + render
OUT.write_text(out, encoding="utf-8", newline="\n")
print("yazildi", OUT, len(out.splitlines()), "satir", hashlib.sha256(out.encode()).hexdigest()[:16])
