"""figurler_v3.R (dort ana sekil, altı yöntemli) -> figurler_v4.R (KITE2 ChemPLP, KITE2 3-CNN, Vina, GNINA, Boltz-2).

Ozgun v3 dosyasi degismez (SHA256 dogrulanir). v3'ten aynen alinanlar: yardimci islevler (tema, kayit, etiket itme), Sekil 1
(yalniz asama 3 metni), hiz sekli (Sekil 4), S1 ve S4. Yeni: baslik/palet, veri yukleme ve denetimler, Sekil 2, Sekil 3,
S2 ve S3 (bolum_*_v4.R.part dosyalari).
"""
import hashlib
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
V3 = HERE.parent / "20261126T0958Z_sekiller_dort/figurler_v3.R"
OUT = HERE / "figurler_v4.R"

raw = V3.read_bytes()
assert hashlib.sha256(raw).hexdigest().startswith("96a0e3b9"), "v3 betigi degismis"
src = raw.decode("utf-8")


def once(text, old, new):
    assert text.count(old) == 1, f"beklenen tek eslesme yok: {old[:70]!r} ({text.count(old)})"
    return text.replace(old, new)


pat = re.compile(r"(?m)^# =+\n# FIGURE (S?\d+)\b")
marks = [(m.start(), m.group(1)) for m in pat.finditer(src)]
names = [n for _, n in marks]
assert names == ["1", "2", "2", "4", "S2", "S3", "6", "S1", "S4"], names
render_at = src.index("# ============================ Render All 8 Figures")
starts = [s for s, _ in marks] + [render_at]
sec = [src[starts[i]:starts[i + 1]] for i in range(len(names))]

helpers = src[src.index("theme_kite <- function"):src.index("# ============================ Load & Verify")]

fig1 = once(sec[0], '               "ChemPLP top-1; clash refinement"\n',
            '               "Top-1: ChemPLP (default) or\\n",\n               "3-CNN score; clash refinement"\n')
fig6 = sec[6]
figS1 = sec[7]
figS4 = sec[8]
for nm, s in (("fig1", fig1), ("fig6", fig6), ("S1", figS1), ("S4", figS4)):
    # v3'te kaldirilan yontem adlari bu bolumlerde kullanilmamali
    for bad in ("KITE-GA", "KITE-Judge", "GNINA pool", "H2", "(H0)"):
        assert bad not in s, f"{nm}: {bad}"

part = lambda n: (HERE / n).read_text(encoding="utf-8")
render = """# ============================ Render All 8 Figures ============================
save_fig(build_fig1(),       "Figure1_engine_protocol",       w_mm = 180, h_mm = 114)
save_fig(build_fig2_acc(),   "Figure2_accuracy",              w_mm = 180, h_mm = 140)
save_fig(build_fig3_strata(), "Figure3_strata_agreement",     w_mm = 180, h_mm = 90)
save_fig(build_fig6(),       "Figure4_speed",                 w_mm = 180, h_mm = 86)
save_fig(build_figS1(),      "FigureS1_valid_samples",        w_mm = 180, h_mm = 78)
save_fig(build_figS2_pb(),   "FigureS2_pb_loss",              w_mm = 180, h_mm = 66)
save_fig(build_figS3_pool(), "FigureS3_pool_selectors",       w_mm = 180, h_mm = 84)
save_fig(build_figS4(),      "FigureS4_laptop_repeatability", w_mm = 180, h_mm = 84)
cat("ALL 8 FIGURES RENDERED SUCCESSFULLY.\\n")
"""

out = (part("bolum_bas_v4.R.part") + helpers + part("bolum_veri_v4.R.part") + fig1 + "\n" + part("bolum_fig2_v4.R.part")
       + part("bolum_fig3_v4.R.part") + part("bolum_figS2S3_v4.R.part") + fig6 + figS1 + figS4 + render)
OUT.write_text(out, encoding="utf-8", newline="\n")
print("yazildi", OUT, len(out.splitlines()), "satir", hashlib.sha256(out.encode()).hexdigest()[:16])
