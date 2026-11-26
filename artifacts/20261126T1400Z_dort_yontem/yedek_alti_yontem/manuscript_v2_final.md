# KITE2 for pocket-aware redocking with a fixed-receptor Boltz-2 sampler

## Abstract

When a receptor structure and binding site are given, docking seeks the ligand pose in the supplied receptor frame. KITE2 adapts Boltz-2 to this task by fixing receptor coordinates during diffusion and selecting a pose after local ChemPLP optimization. The Boltz-2 weights remain unchanged. We evaluated the frozen engine on 1,284 locked BENCH_F complexes using three seeds per complex. A task succeeded when the top-ranked pose had a heavy-atom root-mean-square deviation (RMSD) of at most 2.0 Å and passed PoseBusters. All scheduled tasks contributed to the denominator. KITE2 succeeded on 46.31% of tasks and AutoDock Vina on 41.82%. The prespecified paired difference was 4.49 percentage points (95% confidence interval, 1.79 to 7.17). GNINA docking achieved 53.01% in a descriptive comparison. In the known-target, new-ligand stratum, the post hoc Vina difference was −0.53 points (95% confidence interval, −4.93 to 3.67). A separate timing experiment used 150 complexes with prepared inputs and a single RTX 4070 Laptop GPU. The valid run had a median of 28.23 s per task (95% confidence interval, 27.64 to 29.16 s). The frozen engine met the prespecified Vina accuracy and laptop timing criteria for this pocket-aware redocking task.

## Introduction

Docking into an experimentally determined receptor uses the binding-site geometry to place and rank ligand conformations. AutoDock Vina couples conformational search with empirical scoring [@Trott2010; @Eberhardt2021]. GNINA applies convolutional neural network scores to candidate poses [@McNutt2021; @McNutt2025]. In a cofolding model such as Boltz-2, protein and ligand coordinates can be inferred jointly [@Passaro2025]. A given receptor makes it possible to ask whether the same generative model can sample ligand poses with the protein fixed.

The information supplied to a docker defines the prediction task. Accuracy measured in redocking is specific to receptors observed in ligand-bound conformations and to the site information supplied at inference [@Leemann2023; @Morehead2026]. The distance to a crystal pose also leaves some geometric defects undetected. PoseBusters supplies a complementary check on ligand geometry and contacts with the receptor [@Buttenschoen2024].

KITE2 conditions Boltz-2 on a cropped binding site around a supplied box. It uses the prepared receptor as the fixed part of the diffusion system and generates ligand candidates in that coordinate frame. Local ChemPLP optimization and clash refinement produce a single output pose (Figure 1). This design allows the Boltz-2 weights to be used as released. We assessed the complete configuration on a locked time-split benchmark. The prespecified accuracy comparison was against Vina using a geometric and physical success criterion. A separate experiment measured process-level latency on a laptop GPU.

## Methods

### Benchmark and locked evaluation

BENCH_F comprised protein-ligand complexes released by the Protein Data Bank from 1 June 2023 through 30 September 2026. The window begins at the reported Boltz-2 structural training cutoff [@Passaro2025]. Eligible structures used X-ray diffraction with resolution at most 2.5 Å and an R-free of at most 0.30. The ligand required a real-space correlation coefficient of at least 0.90. The selection applied PLINDER ligand rules and retained noncovalent ligands of 200 to 800 Da with at most 85 heavy atoms [@Durairaj2024]. MMseqs2 clustered binding-site chains at 30% sequence identity and 50% bidirectional coverage [@Steinegger2017]. Each cluster contributed at most three complexes, with pairwise ligand ECFP4 Tanimoto similarity below 0.70. Exclusion of three crystal ligands whose heavy-atom graphs disagreed with their reference templates left 1,512 complexes in 976 clusters.

The strata used PDBbind v2020 and PoseBusters V1 as reference sets [@Wang2004; @Liu2017; @Buttenschoen2024]. A complex was assigned to the new-target stratum if target sequence identity was below 30% to all references under the coverage rule. Among other complexes, maximum ligand ECFP4 Tanimoto similarity below 0.70 defined the known-target, new-ligand stratum. Values at or above 0.70 defined the similar stratum. The maximum ligand similarity was computed across the reference ligands.

The split assigned whole sequence clusters to development or evaluation. For split allocation, mixed clusters took the most similar stratum among their members, in the order similar, known target with new ligand, and new target. Within each stratum, clusters were ordered by a salted SHA-256 digest of the cluster identifier. Clusters entered development in that order until the stratum reached or first exceeded its 15% case allocation. The split produced 228 development and 1,284 locked complexes. Grouped by the cluster assignment, the stratum totals were 398, 481 and 633 complexes, of which 60, 73 and 95 entered development. Grouped by the individual complex labels, the totals were 282, 590 and 640, with 41, 90 and 97 in development. These counts differ because all members follow their assigned cluster during allocation and retain their own labels for analysis. KITE2 settings were selected on development complexes. BENCH_F comparator results, including case-level results, and Boltz-2 failure patterns were known before KITE2 development.

The intermediate development comparison required more successes than Vina. The engines tied at 331 of 684 tasks each. The investigator recorded the decision to proceed before running the locked set. The final freeze tagged `kite2-v1-final-freeze` records the engine, split, comparator rows and evaluation rules. The locked accuracy experiment used one evaluation of the frozen engine with seeds 20261201, 20261202 and 20261203. These runs used an NVIDIA H100 at MareNostrum 5. Supporting Information Sections S1 and S6 describe the split and run records.

### Prepared inputs and KITE2 inference

The docking arms used the same prepared receptor, pocket box and ligand chemistry. The box enclosed the crystal ligand's heavy atoms with 5.0 Å of padding on each side along each axis. Receptor preparation retained metals, designated cofactors, covalently linked components and other eligible non-water components within 6.0 Å of the crystal ligand. The crystal structure supplied ligand stereochemistry and defined the pose used for RMSD evaluation. Input preparation embedded the query conformer from the molecular graph with seeded RDKit ETKDGv3 and minimized it with MMFF94 [@Wang2020; @RDKit]. The search consumed the prepared receptor, box, ligand chemistry and generated conformer. Supporting Information Section S2 describes preparation.

KITE2 used the released Boltz-2 weights with the Boltz 2.2.1 software [@Passaro2025]. A separately developed pose ranker and diffusion fine-tuning did not meet their development criteria and were excluded from the frozen configuration. Cropping retained the query tokens and prioritized receptor tokens by the distance from each token center to the box. The resolved token selection used a neighborhood parameter of 10 and caps of 256 total tokens, 200 polymer tokens and 2,048 atoms. Protein tokens inside the box were marked for pocket conditioning using a non-forced constraint with the Boltz pocket distance parameter of 6.0 Å. The engine used single-sequence input. Boltz-2's own reference conformer of the ligand used run-seeded ETKDGv3 embedding with UFF optimization. Non-water components retained by the crop entered as fixed entities when the Chemical Component Dictionary supplied their definitions.

During reverse diffusion, the coordinates of fixed atoms were restored at the current noise level. The denoised prediction was aligned on the fixed atoms, and the known positions were restored in the denoised coordinates. At the final step, Kabsch-aligned RMSD measured how closely the network's proposal matched the fixed coordinates before they were restored. The returned poses were expressed in the prepared receptor frame. The engine generated ten diffusion samples with 30 denoising steps, one recycling step and a step scale of 1.5. The cuEquivariance kernels were enabled. Physical guidance used 20 gradient updates per step with Boltz-2 potentials and with feature-steering resampling disabled. The pocket feature conditioned the network, while the contact and template potentials had empty constraints in this configuration.

At a pseudo-stereocenter with a mismatched label, the engine exchanged the coordinates of two equivalent terminal oxygen or sulfur atoms, preserving the geometry. A chemical filter rejected samples that disagreed with the query's connectivity or stereochemistry. Each retained sample supplied four starts for ChemPLP optimization [@Korb2009]. These comprised the original orientation and three 180° rotations about the heavy-atom principal axes. For each start, the fit set torsions from the diffusion pose and used a heavy-atom Kabsch alignment while retaining query-conformer bond lengths, angles and ring geometry. Nelder-Mead optimization of rigid-body placement and rotatable torsions used at most 2,000 score evaluations per start [@NelderMead1965]. The ten samples could yield up to 40 optimized candidates. Chemically consistent candidates were ranked by ChemPLP. If all optimized candidates failed the chemical filter, the engine used the highest-confidence surviving diffusion sample. A local clash refinement was applied to the selected pose. The engine retained the pre-refinement pose if the refinement violated the chemical filter. A task failed if the original diffusion samples all failed the filter. Output records placed the final pose first and retained the best surviving alternative for each other sample, when available (Figure 1 and Supporting Information Section S3).

{{FIG:1}}

### Outcome, comparators and statistics

A task was successful when it completed, its top-ranked pose had a heavy-atom RMSD of at most 2.0 Å, and the pose passed PoseBusters. RMSD was computed in the prepared receptor frame without a fit, using bond graph, stereochemistry and symmetry to map ligand atoms. PoseBusters 0.6.5 used the docking configuration with the prepared receptor [@Buttenschoen2024]. The denominator included failed preparation, failed docking, unmappable poses and timeouts. Each complex contributed the mean of its three binary task outcomes.

The comparison used archived BENCH_F rows from the same inputs and seeds. AutoDock Vina 1.2.7 was the primary comparator [@Trott2010; @Eberhardt2021]. Its campaign used exhaustiveness 8, up to 20 modes, an energy range of 5 kcal/mol, one CPU thread and a 900 s timeout. The first-ranked pose entered evaluation. GNINA 1.3.3 used exhaustiveness 8, up to nine modes, one CPU thread and default CNN rescoring [@McNutt2021; @McNutt2025]. Its first output pose entered evaluation. The accuracy comparisons used each method's specified compute configuration. Vina ran with one CPU thread and KITE2 ran on the H100 GPU.

The descriptive comparisons included two unpublished methods. KITE-GA (H0) used a genetic algorithm with ChemPLP scoring [@Jones1997; @Korb2009]. KITE-Judge (H2) used a LightGBM ranker trained on PDBbind v2020 candidate pools to select a pose from the combined KITE-GA and Vina pool [@Ke2017]. That pool contained up to nine KITE-GA poses and the top five Vina poses. A separate comparator selected the highest CNN-scored pose from the same combined pool using GNINA in score-only mode without minimization. The archived Boltz-2 cofolding rows lacked usable PoseBusters decisions, so the comparison covered the docking arms. Supporting Information Sections S4 and S5 describe comparator and evaluation details.

The primary estimate was the mean within-complex difference in success between KITE2 and Vina. We resampled the paired complexes 10,000 times with seed 20261004 and used percentile limits for the 95% confidence interval. The prespecified criterion required a lower bound above zero. A post hoc sensitivity analysis resampled the locked sequence clusters. Comparisons with other engines, stratum estimates and RMSD-threshold curves were descriptive and used no adjustment for multiple comparisons.

### Selection from stored KITE2 poses

The default top-ranked pose was denoted C0. The prespecified secondary analysis used the mean of the scores of three GNINA CNN models to select a stored pose [@McNutt2021; @McNutt2025]. The scores came from a frozen CPU implementation of the three networks, not from the GNINA program, and the agreement of this implementation with GNINA on KITE2 poses was not measured (Section S7 of the Supporting Information). C1 chose the highest mean CNN score. C2 chose the highest mean CNN score among the first five records in the stored output order. C3 minimized the sum of the output-order rank and the CNN rank. These choices were frozen before reference RMSD or PoseBusters outcomes were read. A CNN selection other than the default pose underwent the engine's final clash refinement.

A separate prespecified analysis, S2, took the first PoseBusters-valid record among the stored poses and used C0 when none passed. Stored-pool coverage was the seed-averaged fraction of tasks with at least one record meeting both success criteria. Coverage describes retrospective availability in the stored pool. The CNN analysis measures the outcome of selection followed by refinement where applicable.

### Laptop timing

Timing used 150 randomly selected complexes from the 1,183 with prepared input in the locked set. Sampling used seed 20261125 and docking used seed 20261201. Each task started a fresh process and tasks ran serially on an NVIDIA GeForce RTX 4070 Laptop GPU under WSL2. The Linux guest reported 31 GB of memory. The laptop used mains power and a high-performance power plan. Wall time ran from process start to exit and included model loading and pose writing. Input preparation preceded timing, and pose evaluation was excluded. Timed tasks contributed regardless of docking status.

The median had to be below 30 s in a valid run. The prespecified validity rule allowed at most 5% of the 30 s monitor samples to show a foreign process using at least 25% CPU. The initial definition excluded Python and the monitoring command. The timing plan allowed one repeat after removing interfering load. The repeat used the same complexes and added a process-tree check that included external Python processes. Descriptive 95% intervals for the median used 10,000 bootstrap resamples with seed 20261125. Supporting Information Section S8 gives the timing details.

## Results

### Locked-set accuracy

KITE2 met the prespecified accuracy criterion against Vina. Across 3,852 case-seed tasks, the success rates were 46.31% for KITE2 and 41.82% for Vina. The paired difference was +4.49 percentage points (95% confidence interval, 1.79 to 7.17). The point estimate favored KITE2 for every seed (Figure 2a). Resampling the 830 locked sequence clusters gave a post hoc interval of 1.63 to 7.45 percentage points.

GNINA docking achieved 53.01%, with a paired KITE2-minus-GNINA difference of −6.70 percentage points. GNINA rescoring of the combined KITE-GA and Vina pool also had a higher rate than KITE2. The interval for the difference from KITE-Judge included zero (Table 1). Figure 2b shows the combined success rate of the six methods at RMSD thresholds from 0.25 to 5.0 Å (descriptive).

**Table 1. Success rates and paired differences on the locked set**

| Method | Success (%) | KITE2 minus method (percentage points) | 95% CI for difference (percentage points) |
|---|---:|---:|---:|
| KITE2 | 46.31 | | |
| AutoDock Vina, prespecified | 41.82 | +4.49 | 1.79 to 7.17 |
| GNINA docking | 53.01 | −6.70 | −9.16 to −4.26 |
| GNINA rescoring of the KITE-GA and Vina pool | 54.96 | −8.64 | −11.03 to −6.23 |
| KITE-Judge (H2) | 47.85 | −1.53 | −4.05 to 0.96 |
| KITE-GA (H0) | 32.63 | +13.68 | 11.11 to 16.23 |

All rates use the full locked set and average success over seeds within each complex. Non-Vina comparisons are descriptive.

{{FIG:2}}

### Task outcomes and similarity strata

KITE2 returned 1,784 poses that met both criteria. Another 52 poses were within 2.0 Å and failed PoseBusters, and 1,624 completed tasks yielded poses above the RMSD cutoff. The remaining tasks produced no pose. Preparation failed for 101 complexes, accounting for 303 tasks across seeds. KITE2 found no chemically consistent diffusion sample in 77 tasks and encountered residue numbering errors in 12 tasks (Figure 2c). Among tasks that returned a pose, 98.0% passed PoseBusters. Of 35,370 diffusion samples drawn, 32,439 (91.7%) passed the chemical filter (Figure S1). Among the 2,931 rejected samples, 2,327 failed connectivity, 603 failed chirality and one failed double-bond stereochemistry. Across all 35,370 samples, the final-step fixed-atom Kabsch RMSD had a reported median and maximum of 0.003 Å. Cropped inputs contained a median of 226 tokens and ranged from 77 to 256. Figure S2 shows the loss in success attributable to requiring PoseBusters validity at each RMSD threshold.

The paired point estimate for KITE2 minus Vina was +5.77 percentage points in new targets (543 complexes, 95% interval 1.90 to 9.70). In the similar stratum it was +12.03 points (241 complexes, 5.67 to 18.53). The estimate in known targets with new ligands was −0.53 points (500 complexes, −4.93 to 3.67). Figure 3 shows the stratum contrasts and the agreement between engines in the number of successful seeds per complex.

{{FIG:3}}

### Coverage and pose selection

The stored KITE2 pool contained a pose meeting both criteria in 55.84% of scheduled tasks. The default selection succeeded in 46.31%. The three CNN rules yielded 49.56% (C1), 49.33% (C2) and 48.78% (C3). The paired gain for C1 over C0 was +3.25 percentage points (95% confidence interval, 1.97 to 4.52). S2 produced one additional successful task and its paired interval included zero. These analyses used the frozen docking outputs and left the prespecified C0 result as the primary estimate (Figure S3).

### Laptop latency

The initial run had a median of 28.65 s. A background compilation process triggered the foreign-load criterion in 6.94% of monitor samples. This invalidated the initial run (Figure S4). The single repeat gave a median of 28.23 s (95% confidence interval, 27.64 to 29.16) and met the validity rule and timing criterion. The repeat's 90th percentile was 33.61 s, and 32% of tasks took at least 30 s. Prediction had the largest recorded stage median, 17.64 s. In the separate H100 accuracy campaign, the median wall time was 17.19 s across 3,549 timed tasks with input (Figure 4).

**Table 2. Process wall time on the laptop**

| Run | Tasks | Median (s) | 95% CI (s) | 90th percentile (s) | Measurement validity |
|---|---:|---:|---|---:|---|
| Initial | 150 | 28.65 | 27.43 to 29.04 | 34.44 | Invalid |
| Repeat | 150 | 28.23 | 27.64 to 29.16 | 33.61 | Valid |

Both runs timed the same cases with prepared input. The timing decision used the median of the valid repeat.

{{FIG:4}}

## Discussion

On locked BENCH_F complexes, the fixed-receptor Boltz-2 sampler with ChemPLP selection improved top-ranked success over Vina by 4.49 percentage points. GNINA had the higher success rate on the same complexes. These comparisons estimate performance of the complete KITE2 configuration. The individual contributions of cropping, inpainting, physical guidance and local optimization remain unresolved. Local optimization retains bond lengths, angles and ring geometry from the prepared query conformer. The reported PoseBusters rate therefore describes the final geometry after all stages. Its determinants were not estimated separately on the locked set.

The stored-pose analysis identifies opportunities for both candidate generation and selection. The difference between available successful records and default selections indicates that some useful poses were ranked below the default. CNN selection followed by refinement recovered some of those successes. The resulting rate remained below the observed GNINA docking rate. Pool coverage is conditional on the stored records and their evaluated geometries. It does not include poses absent from those records or poses that would become successful only after further refinement. The limited change with S2 indicates that selecting the first PoseBusters-valid record seldom changed success in this pool.

The pattern of Vina differences varied across the reference-based strata. The known-target, new-ligand interval includes both positive and negative differences. Effects of target and ligand similarity on relative performance remain uncertain. The reference collections used to define the strata cover only part of the structural space relevant to pretraining. Structures released after the cutoff can still resemble previously available proteins and ligands [@Passaro2025; @Morehead2026]. The earlier availability of BENCH_F comparator results also limits how independently this benchmark tests the overall design strategy.

The task supplies the receptor in its ligand-bound conformation and a box derived from the crystallographic site. Accuracy therefore pertains to pocket-aware redocking. Performance with apo or predicted receptors, cross-docking and site discovery remains outside this evaluation [@Leemann2023; @Morehead2026]. Shared preparation failures lower the absolute rates. The residue numbering and sample filtering failures identify losses specific to KITE2 after preparation.

The laptop experiment measured process latency on one device with prepared inputs and one engine seed. It includes per-task startup and model loading. The median criterion can be met while individual tasks exceed the threshold, as the upper tail of the observed distribution shows. The H100 times describe another platform and task collection. The Vina accuracy comparison used a single CPU thread for Vina and a GPU for KITE2, so its accuracy difference applies to those compute settings. Archived GNINA timing on the same laptop GPU had a median of 25.7 s across 60 complexes with one seed. GNINA had the lower recorded median across the two unmatched samples. Matched relative speed and batched screening throughput remain unmeasured.

## Conclusions

KITE2 used unchanged Boltz-2 weights to dock ligands in a supplied receptor and pocket. On the locked redocking benchmark, it met the prespecified accuracy criterion against AutoDock Vina. GNINA achieved a higher success rate in the descriptive comparison. The post hoc difference from Vina in known targets with new ligands was −0.53 percentage points (95% confidence interval, −4.93 to 3.67). The valid laptop run met the prespecified median latency criterion on the timed sample with prepared inputs. Selection from stored candidates improved with CNN scoring and refinement, while the measured candidate coverage remained a separate constraint on top-ranked success.
