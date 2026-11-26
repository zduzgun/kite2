"""Makale, Ek Bilgi ve aciklama dosyalarini dort ana sekle (1-4) ve S1-S4'e gore yeniden numaralar.

Eski sekil -> yeni sekil:  2a,2b -> 2a,2c;  3a -> 2b;  3b -> S2;  4 -> 3;  5 -> S3;  6 -> 4;  S2 (dizustu) -> S4.
Yedekler yedek_alti_sekil/ altina alinir. Her degisiklik tek eslesme ile dogrulanir.
"""
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KOK = HERE.parent.parent
V2 = KOK / "yayin/2-KITE2/v2"
ZB = KOK / "yayin/2-KITE2/zotero_belge"
YEDEK = HERE / "yedek_alti_sekil"
YEDEK.mkdir(exist_ok=True)

DOSYALAR = {
    "manuscript": V2 / "manuscript_v2_final.md",
    "leg": V2 / "FIGURE_LEGENDS_v2.md",
    "sileg": V2 / "SI_FIGURE_LEGENDS_v2.md",
    "si_uretec": ZB / "si_olustur_v2.py",
    "kur": ZB / "kur_docx_v2.py",
}
for ad, p in DOSYALAR.items():
    if not (YEDEK / p.name).exists():  # ilk calistirmada yedekle; tekrar calistirmada ozgun korunur
        shutil.copy2(p, YEDEK / p.name)
# her zaman yedekten basla (betik tekrar calistirilabilir)
T = {ad: (YEDEK / p.name).read_text(encoding="utf-8") for ad, p in DOSYALAR.items()}


def once(text, old, new):
    n = text.count(old)
    if n != 1:
        sys.exit(f"E_ESLESME ({n}): {old[:90]!r}")
    return text.replace(old, new)


# ------------------------------------------------------------------ ana metin
m = T["manuscript"]
m = once(m, "The point estimate favored KITE2 for every seed (Figure 2).",
         "The point estimate favored KITE2 for every seed (Figure 2a).")
m = once(m, "The interval for the difference from KITE-Judge included zero (Table 1).",
         "The interval for the difference from KITE-Judge included zero (Table 1). "
         "Figure 2b shows the combined success rate of the six methods at RMSD thresholds from 0.25 to 5.0 Å (descriptive).")
m = once(m, "encountered residue numbering errors in 12 tasks (Figure 2).",
         "encountered residue numbering errors in 12 tasks (Figure 2c).")
m = once(m, "Figure 3 shows the cumulative combined success rate and the loss in success attributable to requiring PoseBusters validity at each RMSD threshold.",
         "Figure S2 shows the loss in success attributable to requiring PoseBusters validity at each RMSD threshold.")
m = once(m, "\n\n{{FIG:3}}\n", "\n")
m = once(m, "Figure 4 shows the stratum contrasts", "Figure 3 shows the stratum contrasts")
m = once(m, "{{FIG:4}}", "{{FIG:3}}")
m = once(m, "(Figure 5).", "(Figure S3).")
m = once(m, "\n\n{{FIG:5}}\n", "\n")
m = once(m, "invalidated the initial run (Figure S2).", "invalidated the initial run (Figure S4).")
m = once(m, "across 3,549 timed tasks with input (Figure 6).", "across 3,549 timed tasks with input (Figure 4).")
m = once(m, "{{FIG:6}}", "{{FIG:4}}")
T["manuscript"] = m

# ------------------------------------------------------------------ aciklamalar
def bloklar(text):
    out = {}
    for b in re.split(r"\n\n+", text.strip()):
        mm = re.match(r"\*\*Figure (S?\d+)\.", b.strip())
        assert mm, b[:60]
        out[mm.group(1)] = b.strip()
    return out


L = bloklar(T["leg"])
SL = bloklar(T["sileg"])
assert list(L) == ["1", "2", "3", "4", "5", "6"] and list(SL) == ["S1", "S2"], (list(L), list(SL))

fig2 = (
    "**Figure 2. Locked-set accuracy.** "
    "(a) Left, success rate (RMSD ≤ 2.0 Å and PoseBusters-valid) with 95% bootstrap intervals over complexes. "
    "The dotted line marks KITE2, and open circles show the three seeds for KITE2 and AutoDock Vina. "
    "Right, paired difference in success rate (KITE2 minus comparator) with 95% intervals. "
    "The shaded row is the prespecified comparison with AutoDock Vina; all other comparisons are descriptive. "
    "Boltz-2 cofolding is omitted because its stored rows have no usable PoseBusters decisions. "
    "(b) Seed-averaged fraction of complexes with a PoseBusters-valid pose at or below the RMSD threshold, "
    "for thresholds from 0.25 to 5.0 Å (descriptive). The open circles at the dashed 2.0 Å line are the success rates of panel a. "
    "GNINA pool is GNINA rescoring of the KITE-GA and Vina pool. The loss in success attributable to the PoseBusters requirement "
    "is shown in Figure S2, and the RMSD-only values at selected thresholds are given in Table S7 of the Supporting Information. "
    "(c) Outcomes of the 3,852 KITE2 tasks (1,284 complexes × 3 seeds). Dark blue, success; light blue, pose generated but failing the gate; "
    "grey, tasks without docking input (303); orange, KITE2 engine errors (89). "
    "The shared input gap counts as a failure for every method, and the two engine error classes are specific to KITE2."
)
fig3 = L["4"].replace("**Figure 4.", "**Figure 3.", 1)
fig4 = L["6"].replace("**Figure 6.", "**Figure 4.", 1)
assert fig3 != L["4"] and fig4 != L["6"]
T["leg"] = "\n\n".join([L["1"], fig2, fig3, fig4]) + "\n"

s2 = (
    "**Figure S2. Loss in success attributable to the PoseBusters requirement (descriptive).** "
    "Seed-averaged fraction of complexes with a pose at or below the RMSD threshold that is not PoseBusters-valid "
    "(RMSD-only rate minus the combined rate), for thresholds from 0.25 to 5.0 Å. "
    "The dashed line marks the 2.0 Å primary threshold, and open circles mark the values at 2.0 Å. "
    "The labels give the loss at 2.0 and 5.0 Å. The RMSD-only and combined rates at selected thresholds are given in Tables S7 and S8."
)
s3 = (
    "**Figure S3. Re-selection from the stored KITE2 pool (secondary analysis).** "
    "Success rate with 95% bootstrap intervals for the default selection (C0, ChemPLP top-1), four prespecified re-selection rules "
    "(S2, first PoseBusters-valid record; C3, sum of record order and CNN rank; C2, highest mean CNN score among the first five stored records; "
    "C1, highest mean CNN score in the pool) and the retrospective coverage of the stored pool (at least one record meeting both criteria). "
    "The columns on the right give the success rate and the paired gain over C0 with 95% intervals. "
    "The shaded band spans the selection headroom from C0 to coverage (+0.095). "
    "The dashed orange and green lines mark the success rates of the AutoDock Vina and GNINA 1.3.3 docking arms (Figure 2a). "
    "A ceiling of 1.00 is not drawn because 303 tasks had no docking input. "
    "The selection rules were frozen before reference RMSD or PoseBusters results were read."
)
s4 = SL["S2"].replace("**Figure S2.", "**Figure S4.", 1)
assert s4 != SL["S2"]
T["sileg"] = "\n\n".join([SL["S1"], s2, s3, s4]) + "\n"

# ------------------------------------------------------------------ Ek Bilgi uretecI
g = T["si_uretec"]
g = once(g, "{{{{FIG:S2}}}}", "{{{{FIG:S4}}}}")
g = once(g, "Both runs are reported; the criterion rests on the valid repeat.",
         "Both runs are reported; the criterion rests on the valid repeat. Figure S4 compares the two runs.")
g = once(g, "{t_thr2}\n\n",
         "{t_thr2}\n\nFigure S2 shows the difference between the rates of Tables S7 and S8, that is, the loss in success attributable to the "
         "PoseBusters requirement, at thresholds from 0.25 to 5.0 Å.\n\n{{{{FIG:S2}}}}\n\n")
g = once(g, "{t_sel}\n\n## S8. Speed measurement",
         "{t_sel}\n\nFigure S3 shows the success rates of the rules and the coverage of the stored pool.\n\n{{{{FIG:S3}}}}\n\n## S8. Speed measurement")
T["si_uretec"] = g

# ------------------------------------------------------------------ Word kurucusu
k = T["kur"]
yeni_map = ('FIG_FILES = {"1": "Figure1_engine_protocol", "2": "Figure2_accuracy", "3": "Figure3_strata_agreement", "4": "Figure4_speed",\n'
            '             "S1": "FigureS1_valid_samples", "S2": "FigureS2_pb_loss", "S3": "FigureS3_pool_selectors", "S4": "FigureS4_laptop_repeatability"}')
k, n = re.subn(r'FIG_FILES = \{.*?\}', lambda _: yeni_map, k, count=1, flags=re.S)
assert n == 1
T["kur"] = k

for ad, p in DOSYALAR.items():
    p.write_text(T[ad], encoding="utf-8", newline="\n")
    print("yazildi", p.name)
