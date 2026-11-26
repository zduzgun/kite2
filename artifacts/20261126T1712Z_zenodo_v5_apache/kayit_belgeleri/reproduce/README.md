# What can be reproduced from this record

Three levels, from what the archive supports completely to what it does not support. Levels 1 and 2 were tested on a clean extraction of this archive (see "Test record" below).

## Level 1: the primary result and the statistics (archive only)

```
python reproduce/recompute_primary.py
```

Recomputes the success rates of KITE2 and AutoDock Vina on the 1284 locked-set complexes and the paired difference with its bootstrap interval, using the frozen evaluation code in `code/`, the per-task rows of the run, the stored comparator rows, and the split. Expected output:

```
locked-set complexes 1284, KITE2 task rows 3852, comparator rows 13608
KITE2 success rate 0.4631, AutoDock Vina 0.4182, difference +0.0449, 95% CI [+0.0179, +0.0717]
recorded     : difference +0.044912, 95% CI [+0.017913, +0.071651]
MATCH
```

Python with NumPy, SciPy, pandas, and RDKit is enough (tested with Python 3.13.15, NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3, RDKit 2025.9.4). The other analyses (strata, seeds, pool, re-selection rules) use the scripts in `locked_set_analysis/`; they were run in the original working environment and contain its paths, so they document the analysis and are not portable commands.

## Level 2: the figures (archive only, plus the raw-output archive for Figure S1)

1. Data tables (needs the evaluation environment of level 1): `python figures/figur_veri_v4.py`. It rebuilds `figures/veri/*.csv` from the recorded results (including the Boltz-2 rows of `boltz2_locked_set/` and the pose records of the re-selection rules in `figures/girdi/`) and stops with an error if any value differs from the recorded one (tolerance 2e-5).
2. Figure S1 data: extract `kite2_locked_set_raw_outputs_v1.0.0.zip`, then `python figures/ornek_suzgec.py <extracted folder>`.
3. Figures: `Rscript figures/figurler_v4.R .` from the archive root (R 4.6.2 with ggplot2, patchwork, dplyr, readr, tidyr, scales, jsonlite, ragg, svglite). The script reads the data tables and the recorded reports, checks the plotted counts and rates against them, and draws Figures 1 to 4 and S1 to S4. Output goes to `figures/cikti/` (a folder `figures/cikti/preview/` with low-resolution previews is also written). SVG, PNG, and TIFF files are identical to the deposited files. PDF files are not byte-identical, because they record the creation date. `figures/SOURCE_MAP.md` lists the data and the recorded check of each figure.

## Level 3: what this record does not reproduce

- Re-scoring the poses (RMSD to the crystal ligand and PoseBusters) needs the prepared receptors and crystal ligands of the 1284 complexes. They are not included, and neither is the code that prepared them. The complexes are identified by PDB entry in `benchmark/bench_f_complexes.tsv`, and the preparation is described in the Supporting Information (S2).
- Re-running the engine needs those prepared inputs, the Boltz-2 weights (official release; the weight receipt hash is in `protocol/protocol_freeze_final.json`), and a GPU. The numerical output of the diffusion model is not bit-identical across GPU models, so a re-run gives statistically comparable, not identical, poses.
- Re-evaluating the stored Boltz-2 poses (`boltz2_locked_set/boltz2_kilitli.py`) needs the stored predictions of the comparator campaign (`model_0.cif` files) and the crystal structures, which are not included. The record contains the per-task result of that evaluation, its pre-registration note, and the script, so that the procedure can be inspected.
- The stored comparator rows (AutoDock Vina, GNINA, Boltz-2) are results of an earlier campaign. Re-running them needs the campaign's inputs.
- The CNN scores of the re-selection rules need the frozen CPU scorer, which is not included (see `README.md`). The pose records of the rules are included (`figures/girdi/havuz_done.jsonl`), so the rates and the figures of the re-selection analysis can be rebuilt without it.
- The manuscript text and its build files are not part of this record. The Supporting Information is included as a PDF in `supporting_information/`.

## Test record

On 2026-11-26 this archive was extracted into an empty folder and the commands of levels 1 and 2 were run with the code of the archive only (evaluation environment of level 1, R 4.6.2). Results:

- `sha256sum -c SHA256SUMS`: all 214 files matched.
- `recompute_primary.py` reproduced the recorded primary result exactly (output as shown above).
- `figur_veri_v4.py` rebuilt the data tables with every recorded-value check passed, including the case values of the re-selection rule C1 (equal to the recorded per-case values); the 14 files of `figures/veri/` are identical to the deposited files (`ornek_suzgec.json` was not rebuilt).
- `figurler_v4.R` rebuilt all eight figures (1 to 4 and S1 to S4) and passed its recorded-value checks. The SVG, PNG, and TIFF files (24 files) are identical to the deposited files. The 8 PDF files have the same text and the same rendering as the deposited files and differ in bytes only by the creation date.

`ornek_suzgec.py` (Figure S1 data, from the raw-output archive) and the import of `code/src` were not run again in this test; the script and its output file are unchanged since the previous record of this deposit. This section was added after the tests, and no other file of the archive differs from the tested one.
