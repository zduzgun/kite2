# KITE2 supporting data and code

Supporting record for the manuscript on KITE2, a docking engine that uses Boltz-2 with a known receptor (known-receptor inpainting) and is evaluated once on a locked time-split benchmark. The record contains the frozen protocol, the frozen engine code, the split, the per-task results of the locked-set run, the stored comparator rows, the figure scripts and data, the Supporting Information, and the laptop timing records. Section numbers (S1 to S11) refer to the Supporting Information of the manuscript, which is included in this record as a PDF.

DOI of this record: **[to be assigned at deposit]**. Manuscript: not yet published.

## Contents

| Folder | Content | Supporting Information |
|---|---|---|
| `protocol/` | `protocol_freeze_final.json`: engine, configuration, gates, success definition, SHA256 of 61 frozen files, software environment (frozen 2026-11-23, git head 5897a51, tag `kite2-v1-final-freeze`) | S3, S6 |
| `code/` | The frozen engine, evaluation, scoring, and run code (`src/`, `tools/`, `configs/`), the split code (`src/kite2/split.py`, `tools/make_split.py`), the package file `src/kite2/__init__.py`, the Boltz 2.2.1 license and source record | S3, S5 |
| `splits/` | `dev_ids.txt` (228), `holdout_ids.txt` (1284, locked set), `split_receipt.json` (split rule, seed salt, cluster counts) | S1 |
| `benchmark/` | `bench_f_complexes.tsv`: the 1512 benchmark complexes with cluster, stratum, split, release date, resolution, ligand component, and similarity values (derived from the selection records) | S1 |
| `comparators/` | `tum_gorevler.tsv`: stored task rows of all comparator arms (36,288 rows), unchanged | S4, S5 |
| `locked_set_analysis/` | Analysis scripts, per-task rows of the KITE2 locked-set run (`birincil/rows_kite2_v1.tsv`, 3852 tasks), per-case values, pool analysis, re-selection records, bootstrap results, integrity check, and the pre-registration notes | S5 to S7 |
| `figures/` | `figurler_v3.R` (draws all eight figures: Figures 1 to 4 and S1 to S4), `figur_veri.py` and `ornek_suzgec.py` (build the data tables), the data tables, the figure files (PDF, SVG, PNG, TIFF), the legends, and `SOURCE_MAP.md` (data source and recorded check of each figure) | Figures 1 to 4, S1 to S4 |
| `supporting_information/` | `KITE2_Supporting_Information.pdf`: the Supporting Information of the manuscript (S1 to S11, with its tables and figures), in the version prepared before this deposit. Its S11 refers to this record and carries a placeholder for the DOI | S1 to S11 |
| `speed_laptop/` | Pre-registration, scripts, per-task timing rows, load logs, and results of the laptop speed measurement (run 1 and the valid repeat) | S8 |
| `reproduce/` | `recompute_primary.py` and `README.md`: what can be reproduced from this record (the primary result, the figures) and what cannot | S5 |
| `docs/` | Design document (`DESIGN.md`) and decision log (`DECISIONS.md`) that contain the prespecified gates (both in Turkish) | S6, S9 |

`MANIFEST_SHA256.tsv` lists the SHA256 and size of every file. `SHA256SUMS` has the same hashes in the format of `sha256sum -c`.

**Companion file.** `kite2_locked_set_raw_outputs_v1.0.0.zip` holds the raw outputs of the locked-set run: the task record (`result.json`) and the poses (`poses.sdf`) of each of the 3852 tasks, the shard row files, job completion records and receipts, and the Slurm logs. Its own `README_RAW.md` describes the content and the one change made to the files (replacement of cluster path prefixes by placeholders, with the SHA256 before and after in `SANITIZE_MAP.tsv`).

## Reproducing the results

The primary result and the figures can be regenerated from this record: run `python reproduce/recompute_primary.py` from the archive root for the primary result, and `Rscript figures/figurler_v3.R .` for the figures. `reproduce/README.md` lists what is reproduced (levels 1 and 2) and what is not (level 3: re-scoring poses and re-running the engine need the prepared inputs, which are not included).

## Key facts

- Locked set: 1284 complexes, three engine seeds (20261201, 20261202, 20261203), 3852 tasks, run once on one environment (MareNostrum 5, NVIDIA H100).
- Success: status `ok`, heavy-atom RMSD of at most 2.0 Å in the receptor frame, and PoseBusters 0.6.5 valid.
- The frozen files in `code/`, `splits/`, and `comparators/` match the SHA256 values stored in `protocol/protocol_freeze_final.json`. The package build checked this before the record was assembled.

## Column names in the tables

The tables keep the original Turkish column names.

| Column | Meaning |
|---|---|
| `pdb_id` | PDB entry |
| `katman` | stratum (`new_target`, `known_target_new_ligand`, `similar`) |
| `birincil_1478` | membership flag for the 1478-complex primary set of the original comparator campaign |
| `kol` | method arm (`kite2_v1`, `vina`, `gnina`, `gnina_pool`, `h0` = KITE-GA, `h2` = KITE-Judge, `h1`, `ceiling`, `boltz2`) |
| `poz_ureten_motor` | pose-generating engine |
| `tohum` | seed |
| `durum` | task status (`ok` or an error code such as `E_INPUT_MISSING`, `E_NO_VALID_SAMPLE`, `E_RES_NUMBERING`) |
| `rmsd_A` | heavy-atom RMSD to the crystal ligand in Å |
| `basari_2A` | 1 if the RMSD is at most 2.0 Å |
| `pb_gecerli` | 1 if the pose is PoseBusters-valid |
| `skor` | method score (not comparable across methods) |
| `wall_s` | wall-clock seconds of the task |

## What this record does not contain

- Boltz-2 model weights. The engine imports the Boltz 2.2.1 package unchanged; weights come from the official release, and the weight receipt hash is in the protocol file.
- The prepared receptor, ligand, and box inputs, and the code that prepared the inputs. The benchmark complexes are identified by their PDB entries in `benchmark/bench_f_complexes.tsv`.
- The code of KITE-GA and KITE-Judge, which are in-house comparator methods. Only their stored result rows are included.
- The frozen CPU executable that computed the CNN scores of the secondary re-selection analysis (S7 of the Supporting Information). It implements three GNINA CNN models and is not the GNINA program. Its SHA256 is recorded in `protocol/protocol_freeze_final.json`, and the scripts in `locked_set_analysis/secondary_scripts/` call it. The frozen records refer to it by its internal name. The agreement of this executable with GNINA on KITE2 poses was not measured.
- PDBbind-derived data.

## Notes on specific files

- `comparators/tum_gorevler.tsv`: the columns `ligand_sdf` and `kompleks_pdb_gz` point to pose and complex files of the original campaign folder; those files are not part of this record. The rows of the arm `boltz2` carry `pb_gecerli = 0` as a placeholder and not as a PoseBusters decision; Boltz-2 cofolding is not evaluated in the manuscript.
- `code/src/kite2/score/` and `code/src/legacy_eval/` are copies of modules from an earlier in-house project (ChemPLP scoring, local polish, and the RMSD and mapping toolkit); KITE2 changes in them are marked with `# KITE2:` in `code/src/kite2/score/__init__.py`. The genetic-algorithm search of that project is not included.
- Scripts and logs keep the paths of the original working environment (Windows Subsystem for Linux). They are records, not portable commands.
- `docs/DESIGN.md`, `docs/DECISIONS.md`, and several notes are written in Turkish.

## License

This record is released under the Creative Commons Attribution 4.0 International license (CC BY 4.0), see `LICENSE.md`. Source code that derives from Boltz keeps the MIT license and copyright notice in `code/third_party/boltz-2.2.1/LICENSE`.

## How to cite

Düzgün, Z. KITE2 supporting data and code. Zenodo, 2026. DOI: [to be assigned at deposit].
