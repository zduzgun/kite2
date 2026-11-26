# metin_v3.py tarafından yürütülür (aynı ad alanı). Şekil açıklamaları (ana metin ve Ek Bilgi).


def bloklar(text):
    out = {}
    for blk in re.split(r"\n\n+", text.strip()):
        mm = re.match(r"\*\*Figure (S?\d+)\.", blk.strip())
        assert mm, blk[:60]
        out[mm.group(1)] = blk.strip()
    return out


L = bloklar(LEG)
SL = bloklar(SLEG)
assert list(L) == ["1", "2", "3", "4"] and list(SL) == ["S1", "S2", "S3", "S4"], (list(L), list(SL))

# ---- Şekil 1
fig1 = once(L["1"], "The top-ranked pose receives clash refinement and is returned in the receptor frame.",
            "The pose ranked first by ChemPLP receives clash refinement and is returned in the receptor frame (KITE2 with ChemPLP selection). "
            "The secondary variant, KITE2 (3-CNN), instead takes the stored record with the highest mean score of three GNINA CNN models and applies the same refinement.")

# ---- Şekil 2
pool_rate = float(sc["Pool"]["oran"])
c0_rate = float(sc["C0"]["oran"])
fig2 = (
    "**Figure 2. Locked-set accuracy.** "
    "(a) Left, success rate (RMSD ≤ 2.0 Å and PoseBusters-valid) with 95% bootstrap intervals over complexes for KITE2 with ChemPLP selection (default), "
    "KITE2 with selection by the mean score of three GNINA CNN models (3-CNN; prespecified secondary rule C1), AutoDock Vina, GNINA 1.3.3 and Boltz-2 cofolding. "
    "The dotted line marks KITE2 (ChemPLP), and open circles show the three seeds. "
    "Right, paired differences in success rate (KITE2 variant minus the method of the row) with 95% intervals: filled circles for KITE2 (ChemPLP), diamonds for KITE2 (3-CNN), "
    "and open symbols for the reference of a row. The amber row is the prespecified comparison of KITE2 (ChemPLP) with AutoDock Vina; all other comparisons are descriptive. "
    "Boltz-2 poses were superposed on the crystal receptor and checked by PoseBusters against the prepared receptor. "
    "(b) Seed-averaged fraction of complexes with a PoseBusters-valid pose at or below the RMSD threshold, for thresholds from 0.25 to 5.0 Å (descriptive). "
    "The open circles at the dashed 2.0 Å line are the success rates of panel a. The loss in success attributable to the PoseBusters requirement "
    "is shown in Figure S2, and the RMSD-only values at selected thresholds are given in Table S7 of the Supporting Information. "
    "(c) Outcomes of the 3,852 KITE2 (ChemPLP) tasks (1,284 complexes × 3 seeds). Dark blue, success; light blue, pose generated but failing the gate; "
    "grey, tasks without docking input (303); orange, KITE2 engine errors (89). "
    "The shared input gap counts as a failure for every method, and the two engine error classes are specific to KITE2."
)

# ---- Şekil 3
fig3 = L["3"]
old3 = ("(a) Left, success rates of KITE2 and AutoDock Vina in the three benchmark strata (new target, n = 543; known target with new ligand, n = 500; similar, n = 241). "
        "Right, paired difference (KITE2 minus Vina) with 95% bootstrap intervals; filled circles exclude zero.")
new3 = ("(a) Left, success rates of the five methods in the three benchmark strata (new target, n = 543; known target with new ligand, n = 500; similar, n = 241). "
        "Right, paired difference (KITE2 (ChemPLP) minus Vina) with 95% bootstrap intervals; filled circles exclude zero. "
        "Paired differences to the other methods are given in Table S10b of the Supporting Information.")
fig3 = once(fig3, old3, new3)
fig3 = once(fig3, "(b) Number of seeds solved per complex (of three) by KITE2 (x axis)", "(b) Number of seeds solved per complex (of three) by KITE2 (ChemPLP) (x axis)")
fig4 = L["4"]

# ---- Ek Bilgi şekilleri
s2 = (
    "**Figure S2. Loss in success attributable to the PoseBusters requirement (descriptive).** "
    "Seed-averaged fraction of complexes with a pose at or below the RMSD threshold that is not PoseBusters-valid "
    "(RMSD-only rate minus the combined rate), for thresholds from 0.25 to 5.0 Å. "
    "The dashed line marks the 2.0 Å primary threshold, and open circles mark the values at 2.0 Å. "
    "The labels give the loss at 2.0 and 5.0 Å. Boltz-2 poses were checked against the prepared receptor. "
    "The RMSD-only and combined rates at selected thresholds are given in Tables S7 and S8."
)
s3 = (
    "**Figure S3. Re-selection from the stored KITE2 pool (secondary analysis).** "
    "Success rate with 95% bootstrap intervals for the default selection (C0, ChemPLP top-1; KITE2 (ChemPLP) in Figure 2), four prespecified re-selection rules "
    "(S2, first PoseBusters-valid record; C3, sum of record order and CNN rank; C2, highest mean CNN score among the first five stored records; "
    "C1, highest mean CNN score in the pool, KITE2 (3-CNN) in Figure 2) and the retrospective coverage of the stored pool (at least one record meeting both criteria). "
    "The columns on the right give the success rate and the paired gain over C0 with 95% intervals. "
    f"The shaded band spans the selection headroom from C0 to coverage ({pool_rate - c0_rate:+.3f}). "
    "The dashed orange, green and purple lines mark the success rates of AutoDock Vina, GNINA 1.3.3 and Boltz-2 (Figure 2a). "
    "A ceiling of 1.00 is not drawn because 303 tasks had no docking input. "
    "The selection rules were frozen before reference RMSD or PoseBusters results were read."
)
T = {"leg": "\n\n".join([fig1, fig2, fig3, fig4]) + "\n", "sileg": "\n\n".join([SL["S1"], s2, s3, SL["S4"]]) + "\n"}
for ad, txt in T.items():
    for bad in ("KITE-GA", "KITE-Judge", "GNINA pool", "pool rescoring", "(H0)", "(H2)"):
        if bad in txt:
            sys.exit(f"E_YASAK_IFADE {ad}: {bad}")
(V3 / "FIGURE_LEGENDS_v3.md").write_text(T["leg"], encoding="utf-8", newline="\n")
(V3 / "SI_FIGURE_LEGENDS_v3.md").write_text(T["sileg"], encoding="utf-8", newline="\n")
print("yazildi FIGURE_LEGENDS_v3.md ve SI_FIGURE_LEGENDS_v3.md")
