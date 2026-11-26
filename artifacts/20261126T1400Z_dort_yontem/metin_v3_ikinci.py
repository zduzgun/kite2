# metin_v3.py tarafından yürütülür (aynı ad alanı). Makale metni blokları ve makalenin kurulumu.

# ================================================================================================ metin blokları
dKV, cKV = D(K, V)
dKG, cKG = D(K, G)
dKB, cKB = D(K, B)
dCK, cCK = D(C1, K)
dCV, cCV = D(C1, V)
dCG, cCG = D(C1, G)
dCB, cCB = D(C1, B)
kS = lambda k, ref, a: ktf[(k, ref, a)]
KN = "known_target_new_ligand"
EGD = {(r["anahtar"], r["olcut"], round(float(r["esik_A"]), 2)): float(r["oran"]) for r in eg}
best_other_pb1 = max(EGD[(a, "RMSD+PB", 1.0)] for a in (K, C1, V, G))
best_other_r15 = max(EGD[(a, "RMSD", 1.5)] for a in (K, C1, V, G))
assert EGD[(B, "RMSD+PB", 1.0)] > best_other_pb1 and EGD[(B, "RMSD", 1.5)] > best_other_r15, "Boltz-2 siki esiklerde en yuksek degil"
assert EGD[(B, "RMSD", 2.0)] <= max(EGD[(a, "RMSD", 2.0)] for a in (K, C1, G)) + 1e-9

# --- özet
ABSTRACT = (
    "When a receptor structure and binding site are given, docking seeks the ligand pose in the supplied receptor frame. "
    "KITE2 adapts Boltz-2 to this task by fixing receptor coordinates during diffusion and selecting a pose after local ChemPLP optimization. "
    "The Boltz-2 weights remain unchanged. We evaluated the frozen engine on 1,284 locked BENCH_F complexes using three seeds per complex. "
    "A task succeeded when the top-ranked pose had a heavy-atom root-mean-square deviation (RMSD) of at most 2.0 Å and passed PoseBusters. "
    "All scheduled tasks contributed to the denominator. "
    f"KITE2 with its default ChemPLP selection succeeded on {rate(K)}% of tasks and AutoDock Vina on {rate(V)}%. "
    f"The prespecified paired difference was {dKV} percentage points (95% confidence interval, {cKV}). "
    f"In descriptive comparisons, GNINA docking achieved {rate(G)}% and Boltz-2 cofolding {rate(B)}%. "
    f"Without the PoseBusters requirement, the rate of Boltz-2 ({pct(b2_rmsd_only)}%) was close to that of KITE2 ({pct(k2_rmsd_only)}%). "
    f"A prespecified secondary selection by the mean score of three GNINA convolutional neural network models raised KITE2 to {rate(C1)}% "
    f"(paired gain over ChemPLP selection, {dCK} percentage points; 95% confidence interval, {cCK}). "
    f"In the known-target, new-ligand stratum, the post hoc Vina difference was {sgn(kS(KN, K, V)['fark'])} points "
    f"(95% confidence interval, {cir(kS(KN, K, V)['ga_alt'], kS(KN, K, V)['ga_ust'])}). "
    "A separate timing experiment used 150 complexes with prepared inputs and a single RTX 4070 Laptop GPU. "
    "The valid run had a median of 28.23 s per task (95% confidence interval, 27.64 to 29.16 s). "
    "The frozen engine met the prespecified Vina accuracy and laptop timing criteria for this pocket-aware redocking task."
)

# --- giriş
INTRO_KITE2 = (
    "KITE2 conditions Boltz-2 on a cropped binding site around a supplied box. It uses the prepared receptor as the fixed part of the diffusion system "
    "and generates ligand candidates in that coordinate frame. Local ChemPLP optimization and clash refinement produce a single output pose (Figure 1). "
    "This design allows the Boltz-2 weights to be used as released. We assessed the complete configuration on a locked time-split benchmark. "
    "The prespecified accuracy comparison was against Vina using a geometric and physical success criterion. Descriptive comparisons included GNINA, "
    "Boltz-2 cofolding without a supplied receptor or pocket, and a secondary selection of stored KITE2 poses by three GNINA CNN scores. "
    "A separate experiment measured process-level latency on a laptop GPU."
)

# --- yöntemler
METH_COMP = (
    "The docking arms used archived BENCH_F rows from the same inputs and seeds. AutoDock Vina 1.2.7 was the primary comparator [@Trott2010; @Eberhardt2021]. "
    "Its campaign used exhaustiveness 8, up to 20 modes, an energy range of 5 kcal/mol, one CPU thread and a 900 s timeout. The first-ranked pose entered evaluation. "
    "GNINA 1.3.3 used exhaustiveness 8, up to nine modes, one CPU thread and default CNN rescoring [@McNutt2021; @McNutt2025]. Its first output pose entered evaluation. "
    "The accuracy comparisons used each method's specified compute configuration. Vina ran with one CPU thread and KITE2 ran on the H100 GPU."
)
METH_BOLTZ = (
    "Boltz-2 cofolding was a third comparator, taken from the same BENCH_F campaign. It received the sequences of the protein chains near the ligand and the ligand SMILES, "
    "with no pocket information and no coordinates, and it predicted the receptor itself. Its top-ranked model for each seed was superposed on the crystal receptor "
    "by the Cα atoms of the pocket residues, using the permutation of identical protein copies with the lowest RMSD [@Passaro2025]. It used multiple sequence alignments, whereas KITE2 used single-sequence input. "
    "This task differs from docking into a supplied receptor, so the comparison is descriptive. "
    f"Inputs above 1,200 tokens were not run in the campaign ({n_not_run_cases} complexes of the locked set), and these tasks count as failures. "
    "The archived Boltz-2 rows had no PoseBusters decision and predated a symmetry correction. The stored predictions were therefore evaluated again for this work "
    "with the RMSD code of the other methods and with PoseBusters run against the prepared receptor, using a procedure that was written down before the evaluation was run. "
    "Supporting Information Sections S4 and S5 describe comparator and evaluation details."
)
METH_SEL = (
    "The default top-ranked pose was denoted C0 and defines KITE2 (ChemPLP). The prespecified secondary analysis used the mean of the scores of three GNINA CNN models "
    "to select a stored pose [@McNutt2021; @McNutt2025]. The scores came from a frozen CPU implementation of the three networks, not from the GNINA program, "
    "and the agreement of this implementation with GNINA on KITE2 poses was not measured (Section S7 of the Supporting Information). "
    "C1 chose the highest mean CNN score. Because it selects by the CNN score alone, it corresponds to scoring with the three CNN models and defines KITE2 (3-CNN). "
    "C2 chose the highest mean CNN score among the first five records in the stored output order. "
    "C3 minimized the sum of the output-order rank and the CNN rank. These choices were frozen before reference RMSD or PoseBusters outcomes were read. "
    "A CNN selection other than the default pose underwent the engine's final clash refinement. KITE2 (3-CNN) is reported beside the default configuration and does not replace it: "
    "the prespecified accuracy criterion concerns the default selection, and the CNN rules were secondary analyses declared not to decide any criterion."
)


# --- sonuçlar
def tbl_row(name, a):
    cells = [name, rate(a)]
    for ref in (K, C1):
        if ref == a:
            cells += ["", ""]
        else:
            d, c = D(ref, a)
            cells += [d, c]
    return "| " + " | ".join(cells) + " |"


TABLE1 = "\n".join([
    "**Table 1. Success rates and paired differences on the locked set**",
    "",
    "| Method | Success (%) | KITE2 (ChemPLP) minus method (percentage points) | 95% CI | KITE2 (3-CNN) minus method (percentage points) | 95% CI |",
    "|---|---:|---:|---:|---:|---:|",
    tbl_row("KITE2 (ChemPLP)", K),
    tbl_row("KITE2 (3-CNN)", C1),
    tbl_row("AutoDock Vina, prespecified comparison", V),
    tbl_row("GNINA docking", G),
    tbl_row("Boltz-2 cofolding", B),
    "",
    "All rates use the full locked set and average success over seeds within each complex. KITE2 (3-CNN) is the prespecified secondary selection rule C1. "
    "The comparison of KITE2 (ChemPLP) with Vina is the only prespecified comparison; all other comparisons are descriptive. "
    "Boltz-2 poses were superposed on the crystal receptor and checked by PoseBusters against the prepared receptor.",
])

b2_pb_inv = b2g["ok_rmsd_2A_icinde_PB_gecersiz"]
RES_ACC1 = (
    f"KITE2 with its default selection met the prespecified accuracy criterion against Vina. Across 3,852 case-seed tasks, the success rates were {rate(K)}% for KITE2 (ChemPLP) "
    f"and {rate(V)}% for Vina. The paired difference was {dKV} percentage points (95% confidence interval, {cKV}). "
    "The point estimate favored KITE2 for every seed (Figure 2a and Table S6). Resampling the 830 locked sequence clusters gave a post hoc interval of 1.63 to 7.45 percentage points."
)
RES_ACC2 = (
    f"GNINA docking achieved {rate(G)}%, with a paired KITE2 (ChemPLP) minus GNINA difference of {dKG} percentage points (95% confidence interval, {cKG}). "
    f"Boltz-2 cofolding achieved {rate(B)}%, with a paired KITE2 (ChemPLP) minus Boltz-2 difference of {dKB} points (95% confidence interval, {cKB}). "
    f"Without the PoseBusters requirement, the success rates were {pct(b2_rmsd_only)}% for Boltz-2 and {pct(k2_rmsd_only)}% for KITE2 (ChemPLP). "
    f"Boltz-2 returned {b2_pb_inv:,} tasks ({100 * b2_pb_inv / 3852:.1f}%) with a pose within 2.0 Å that failed PoseBusters against the prepared receptor, compared with 52 tasks (1.3%) for KITE2 (Tables S9 and S9b). "
    f"Another {n_b2_map} Boltz-2 tasks ({100 * n_b2_map / 3852:.1f}%) had a pose that could not be matched to the crystal ligand for the RMSD; they count as failures, as unmappable poses do for every method (Table S9b). "
    f"When PoseBusters was run against the protein predicted by Boltz-2 itself, the rate of Boltz-2 was {pct(b2_pb_pred)}% (Table S10c).\n\n"
    f"KITE2 (3-CNN), the prespecified secondary selection rule, achieved {rate(C1)}%. Its paired gain over the default selection was {dCK} points ({cCK}), "
    f"its difference to Vina was {dCV} points ({cCV}), and its difference to GNINA was {dCG} points ({cCG}) (Table 1).\n\n"
    "Figure 2b shows the combined success rate of the five methods at RMSD thresholds from 0.25 to 5.0 Å (descriptive). "
    f"At the strict threshold of 1.0 Å, Boltz-2 had the highest combined success rate of the five methods ({pct(EGD[(B, 'RMSD+PB', 1.0)])}% against {pct(best_other_pb1)}% for the best other method), "
    "and in RMSD-only terms it stayed the highest up to 1.5 Å, but its curve flattened beyond 2.0 Å (Figure 2b and Tables S7 and S8 of the Supporting Information)."
)
RES_STRATA = (
    f"The paired point estimate for KITE2 (ChemPLP) minus Vina was {sgn(kS('new_target', K, V)['fark'])} percentage points in new targets ({strat_n['new_target']} complexes, "
    f"95% interval {cir(kS('new_target', K, V)['ga_alt'], kS('new_target', K, V)['ga_ust'])}). "
    f"In the similar stratum it was {sgn(kS('similar', K, V)['fark'])} points ({strat_n['similar']} complexes, {cir(kS('similar', K, V)['ga_alt'], kS('similar', K, V)['ga_ust'])}). "
    f"The estimate in known targets with new ligands was {sgn(kS(KN, K, V)['fark'])} points ({strat_n[KN]} complexes, "
    f"{cir(kS(KN, K, V)['ga_alt'], kS(KN, K, V)['ga_ust'])}). "
    f"Boltz-2 reached {pct(kto[('new_target', B)]['oran'])}%, {pct(kto[(KN, B)]['oran'])}% and {pct(kto[('similar', B)]['oran'])}% "
    f"in the new-target, known-target and similar strata, against {pct(kto[('new_target', K)]['oran'])}%, {pct(kto[(KN, K)]['oran'])}% and "
    f"{pct(kto[('similar', K)]['oran'])}% for KITE2 (ChemPLP) (Table S10b gives the paired differences). "
    "Figure 3 shows the success rates of the five methods by stratum, the KITE2 contrast with Vina, and the agreement between the two engines in the number of successful seeds per complex."
)
RES_SEL = (
    "The stored KITE2 pool contained a pose meeting both criteria in 55.84% of scheduled tasks. "
    f"The default selection succeeded in {rate(K)}%. The three CNN rules yielded {rate(C1)}% (C1, KITE2 (3-CNN)), {pct(sc['C2']['oran'])}% (C2) and {pct(sc['C3']['oran'])}% (C3). "
    f"The paired gain for C1 over C0 was {dCK} percentage points (95% confidence interval, {cCK}). "
    "S2 produced one additional successful task, and the lower bound of its paired interval was zero. "
    "These analyses used the frozen docking outputs and left the prespecified C0 result as the primary estimate (Figure S3)."
)
assert pct(sc["Pool"]["oran"]) == "55.84", sc["Pool"]["oran"]

# --- tartışma
DISC1 = (
    "On locked BENCH_F complexes, the fixed-receptor Boltz-2 sampler with ChemPLP selection improved top-ranked success over Vina by "
    f"{dKV.lstrip('+')} percentage points, and the prespecified selection by three GNINA CNN models raised the rate further. GNINA had the higher success rate on the same complexes. "
    "These comparisons estimate performance of the complete KITE2 configuration. The individual contributions of cropping, inpainting, physical guidance and local optimization "
    "remain unresolved. Local optimization retains bond lengths, angles and ring geometry from the prepared query conformer. The reported PoseBusters rate therefore describes "
    "the final geometry after all stages. Its determinants were not estimated separately on the locked set."
)
DISC_B2 = (
    "Boltz-2 cofolding uses the same network as KITE2 but worked on a different task. It received no pocket information and no coordinates, it predicted the receptor itself, "
    "and its pose was brought into the receptor frame by a superposition that uses the crystal pocket. In RMSD-only terms it placed a larger fraction of ligands within 1.5 Å than the other methods, "
    "and its curve flattened at larger thresholds. At 2.0 Å its RMSD-only success matched that of KITE2, whereas its success under the "
    "combined criterion was lower. The difference came mainly from PoseBusters decisions: "
    f"{PBS[(0, 0)] + PBS[(0, 1)]} of the {n_b2_le2:,} Boltz-2 poses within 2.0 Å were not valid against the prepared receptor, and {PBS[(0, 1)]} of these were valid against the protein that Boltz-2 itself predicted. "
    "A plausible cause is that the ligand of a cofolded complex sits next to a separately predicted protein, so that its transfer into the crystal receptor creates contacts that PoseBusters rejects, "
    "but the failed checks were not tabulated. The PoseBusters decision for Boltz-2 depends on the receptor "
    f"used for the check; against its own predicted protein the rate was {pct(b2_pb_pred)}%, which remained below that of KITE2 (ChemPLP). "
    f"Boltz-2 also had {n_b2_map} tasks in which the predicted ligand could not be matched to the crystal ligand for the RMSD; they count as failures, as unmappable poses do for every method, and they lower its rate (Table S9b). "
    "The comparison therefore combines the effect of the task definition, the superposition, and the receptor of the PoseBusters check, and it is not a ranking of the two models on equal tasks. "
    f"Tasks without docking input, tasks that were not run and tasks that ran out of memory counted as failures; in an analysis restricted to the {n_keep:,} complexes with docking input "
    "in which Boltz-2 was run, the order of the methods was unchanged (Table S10d)."
)
DISC2 = (
    "The stored-pose analysis identifies opportunities for both candidate generation and selection. The difference between available successful records and default selections "
    "indicates that some useful poses were ranked below the default. CNN selection followed by refinement, which defines KITE2 (3-CNN), recovered some of those successes. "
    "The resulting rate remained below the observed GNINA docking rate. Pool coverage is conditional on the stored records and their evaluated geometries. "
    "It does not include poses absent from those records or poses that would become successful only after further refinement. "
    "The limited change with S2 indicates that selecting the first PoseBusters-valid record seldom changed success in this pool. "
    "The three CNN rules were prespecified secondary analyses, so KITE2 (3-CNN) has not been tested on a second locked set, and the agreement of the CNN scorer with the GNINA program on KITE2 poses was not measured."
)
DISC3 = (
    "The pattern of Vina differences varied across the reference-based strata. The known-target, new-ligand interval includes both positive and negative differences. "
    f"Boltz-2 reached its highest rate in the similar stratum ({pct(kto[('similar', B)]['oran'])}%, against {pct(kto[('similar', K)]['oran'])}% for KITE2 (ChemPLP) and {pct(kto[('similar', V)]['oran'])}% for Vina), "
    "but the post hoc strata cannot separate the effect of similarity to the reference collections from other factors. "
    "Effects of target and ligand similarity on relative performance remain uncertain. The reference collections used to define the strata cover only part of the structural space relevant to pretraining. "
    "Structures released after the cutoff can still resemble previously available proteins and ligands [@Passaro2025; @Morehead2026]. "
    "The earlier availability of BENCH_F comparator results also limits how independently this benchmark tests the overall design strategy."
)
CONCL = (
    "KITE2 used unchanged Boltz-2 weights to dock ligands in a supplied receptor and pocket. On the locked redocking benchmark, the default configuration met the prespecified accuracy criterion "
    "against AutoDock Vina. GNINA achieved a higher success rate in the descriptive comparison. Boltz-2 cofolding had a lower rate under the combined criterion, although its RMSD-only rate was similar. "
    f"The post hoc difference from Vina in known targets with new ligands was {sgn(kS(KN, K, V)['fark'])} percentage points "
    f"(95% confidence interval, {cir(kS(KN, K, V)['ga_alt'], kS(KN, K, V)['ga_ust'])}). "
    "The valid laptop run met the prespecified median latency criterion on the timed sample with prepared inputs. "
    f"Selection from stored candidates with three GNINA CNN scores and refinement raised the success rate to {rate(C1)}%, while the measured candidate coverage remained a separate constraint on top-ranked success."
)

# ================================================================================================ makaleyi kur
m = M
m = replace_para(m, "When a receptor structure and binding site are given", ABSTRACT)
m = replace_para(m, "KITE2 conditions Boltz-2 on a cropped binding site", INTRO_KITE2)
m = replace_para(m, "The comparison used archived BENCH_F rows", METH_COMP)
m = replace_para(m, "The descriptive comparisons included two unpublished methods.", METH_BOLTZ)
m = replace_para(m, "The default top-ranked pose was denoted C0.", METH_SEL)
m = replace_para(m, "KITE2 met the prespecified accuracy criterion against Vina.", RES_ACC1)
m = replace_para(m, "GNINA docking achieved 53.01%", RES_ACC2)
a = m.index("**Table 1. Success rates and paired differences on the locked set**")
b = m.index("Non-Vina comparisons are descriptive.") + len("Non-Vina comparisons are descriptive.")
m = m[:a] + TABLE1 + m[b:]
m = replace_para(m, "The paired point estimate for KITE2 minus Vina was", RES_STRATA)
m = replace_para(m, "The stored KITE2 pool contained a pose meeting both criteria", RES_SEL)
m = replace_para(m, "On locked BENCH_F complexes, the fixed-receptor Boltz-2 sampler", DISC1 + "\n\n" + DISC_B2)
m = replace_para(m, "The stored-pose analysis identifies opportunities", DISC2)
m = replace_para(m, "The pattern of Vina differences varied across the reference-based strata.", DISC3)
m = replace_para(m, "KITE2 used unchanged Boltz-2 weights to dock ligands", CONCL)
m = once(m, "The primary estimate was the mean within-complex difference in success between KITE2 and Vina.",
         "The primary estimate was the mean within-complex difference in success between KITE2 (ChemPLP) and Vina.")
m = once(m, "KITE2 returned 1,784 poses that met both criteria.", "KITE2 (ChemPLP) returned 1,784 poses that met both criteria.")
m = once(m, "### Selection from stored KITE2 poses", "### KITE2 with CNN selection of stored poses")
m = once(m, "### Coverage and pose selection", "### Pose selection and coverage")
m = once(m, "and met the validity rule and timing criterion.", "and met the validity rule and timing criterion (Table 2).")
for bad in ("KITE-GA", "KITE-Judge", "(H0)", "(H2)", "pool rescoring", "Jones1997", "Ke2017", "LightGBM", "genetic algorithm", "KITE3", "Apex", "apex"):
    if bad in m:
        sys.exit(f"E_YASAK_IFADE makale: {bad}")
(V3 / "manuscript_v3_final.md").write_text(m, encoding="utf-8", newline="\n")
print("yazildi manuscript_v3_final.md", len(m.split()), "sozcuk")
