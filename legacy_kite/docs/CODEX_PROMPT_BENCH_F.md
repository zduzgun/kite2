# Codex task: build the DESIGN_F benchmark set (stage F0, data freeze)

Read `docs/DESIGN_F_BENCHMARK.md` first (including section 9, change log of 10.10.2026); it is APPROVED and FROZEN. Sections 2 and 3 there are the specification. This file turns them into exact steps. If anything here conflicts with DESIGN_F, DESIGN_F wins: stop and report, do not improvise.

## Hard rules (project rules; violating any of them invalidates the benchmark)

- Work in the KITE repo, WSL, branch `motor-b`. Python = `~/kite_wsl` environment (`$PY`, Python 3.13; rdkit 2025.09.4 and numpy available). MMseqs2 = `~/kite_wsl/bin/mmseqs`. Use only stdlib (`urllib`, `json`, `gzip`, `hashlib`) plus rdkit, numpy and gemmi if it imports. Do NOT install any package.
- Write only to: `tools/bench_f/`, `tests/test_bench_f_select.py`, `data/bench_f/` (new folder; treated read-only after this task), `artifacts/<UTC stamp>_bench_f_select/`, and a new entry at the top of `docs/STATE.md`. Do not modify anything else. `data/`, `baselines/`, `literature/`, `third_party/`, `legacy_reference/` are otherwise read-only.
- Network: only HTTP GET/POST requests to `search.rcsb.org`, `data.rcsb.org`, `files.rcsb.org`. Nothing from the repo is uploaded anywhere.
- GitHub exception (user approval 10.10.2026, narrow): GitHub may be accessed ONLY to verify and download the published PLINDER source at commit `a59a88668bdede857fc51ef5d3606eb0b0f25504`, and ONLY these two files: `src/plinder/data/annotations/static_files/artifacts_badlist.csv` (already downloaded; re-verify SHA256 `37827e3adc8ac2fd5378ba5282a2898f660a7fc314e117448edfa45306e19b12`) and `src/plinder/data/annotations/ligand_utils.py` (the code that defines how that list is used). Record URL, commit, SHA256, size and UTC time of each in the freeze file. No other GitHub access. PoseBusters needs no download: it has no published exclusion list (see DESIGN_F section 9).
- No docking, no scoring, no RMSD, no looking at any method's performance. This task only selects and freezes data.
- Never change a threshold below to reach a target count. If the F0 gate (end of this file) fails, stop and report the counts.
- No em-dash characters in any file you write.
- Deterministic: same inputs give the same selection; record every sort key.

## Code layout

- `tools/bench_f/select.py` with subcommands `search`, `meta`, `filter`, `download`, `geom`, `cluster`, `strata`, `finalize`, each reading the previous stage's output from the study folder `artifacts/<UTC>_bench_f_select/` (passed as `--study`). Each stage is resumable and writes a JSON summary of counts (in, out, and out per rejection reason).
- `tests/test_bench_f_select.py`: unit tests with small synthetic JSON/mmCIF snippets for every filter rule, the ligand choice rule, the cluster cap and the stratum rule. Run `PYTHONPATH=src:tools:package $PY -m pytest -q -p no:cacheprovider tests/test_bench_f_select.py` and then the full suite `tests/`; both must pass before the real run.
- At the start of the real run write `artifacts/<UTC>_bench_f_select/protocol_freeze.json`: SHA256 of `select.py` and of `docs/DESIGN_F_BENCHMARK.md`, git HEAD, tool versions, all thresholds below, UTC time. API queries and their UTC timestamps are recorded too.

## Stage `search` (RCSB Search API, POST https://search.rcsb.org/rcsbsearch/v2/query)

Group AND of these terminal (service "text") nodes, return_type "entry", page with `rows` 10000 until all hits are read:
- `exptl.method` exact_match "X-RAY DIFFRACTION"
- `rcsb_accession_info.initial_release_date` range from "2023-06-01" to "2026-09-30", both inclusive
- `rcsb_entry_info.resolution_combined` less_or_equal 2.5
- `rcsb_entry_info.nonpolymer_entity_count` greater_or_equal 1
- `rcsb_entry_info.polymer_entity_count_protein` greater_or_equal 1
- `refine.ls_R_factor_R_free` less_or_equal 0.30

A test query on 10.10.2026 returned 22,318 entries. Save the query JSON, the total count and `search_ids.txt`.

## Stage `meta` (RCSB GraphQL, POST https://data.rcsb.org/graphql, batches of 100 ids, retry with backoff, cache each raw batch as gzipped JSON)

This query was verified on 10.10.2026:

```
query($ids:[String!]!){ entries(entry_ids:$ids){ rcsb_id
 rcsb_accession_info{initial_release_date} rcsb_entry_info{resolution_combined} refine{ls_R_factor_R_free}
 rcsb_binding_affinity{comp_id type value unit provenance_code}
 polymer_entities{ rcsb_id entity_poly{pdbx_seq_one_letter_code_can rcsb_entity_polymer_type} }
 nonpolymer_entities{ rcsb_nonpolymer_entity_container_identifiers{nonpolymer_comp_id}
   nonpolymer_comp{ chem_comp{id type formula_weight formula} rcsb_chem_comp_descriptor{SMILES_stereo InChIKey} }
   nonpolymer_entity_instances{ rcsb_id
     rcsb_nonpolymer_instance_validation_score{RSCC RSR completeness alt_id intermolecular_clashes is_subject_of_investigation ranking_model_fit is_best_instance type}
     rcsb_nonpolymer_struct_conn{connect_type connect_partner{label_comp_id}} } } } }
```

## Stage `filter` (per ligand instance; an entry survives if at least one instance passes)

- Proper ligand (DESIGN_F section 3, PLINDER definition at commit `a59a886...`): not an ion and not an artifact. Port the rules from `ligand_utils.py` at that commit exactly and cite the function names in code comments: an ion is `is_single_atom_or_ion`; an artifact is (a) a CCD code in `artifacts_badlist.csv` (lines starting with `#` ignored; 255 codes), or (b) a ligand whose RDKit canonical SMILES equals the canonical SMILES of any listed code, or (c) a dummy code per `lig_has_dummies` (UNX, ASX, GLX, UNL, UNK, UPL, DN, N), or (d) `is_excluded_mol` true (unparseable SMILES, fewer than 2 carbons or fewer than 5 heavy atoms, absolute formal charge above 6, linear hydrocarbon linker longer than 12). Ions are never artifacts. For (b) take the SMILES of the 255 listed codes and of each candidate from RCSB (`rcsb_chem_comp_descriptor.SMILES`, non-stereo) and compare RDKit canonical forms; record this choice in the freeze file as an implementation note, since PLINDER derives SMILES from its own CCD copy. If the SHA256 of the badlist differs from the value above, or `ligand_utils.py` does not contain these functions at that commit, STOP and report; do not write your own list or rules.
- `formula_weight` between 200 and 800 Da inclusive.
- Elements (from `formula`) only C, H, N, O, S, P, F, Cl, Br, I; heavy atoms (non-H count from `formula`) at most 85.
- `SMILES_stereo` present and parseable by RDKit.
- Validation score present: RSCC >= 0.90; completeness == 1.0; alt_id is null.
- Not covalent: no `rcsb_nonpolymer_struct_conn` entry whose `connect_type` contains "covale" (case-insensitive) with a polymer partner.
- Record `is_subject_of_investigation`, `ranking_model_fit`, RSR and `rcsb_binding_affinity` rows (Kd, Ki, IC50 etc. with units and provenance) for the instance's component as annotations only; they are NOT filters.

## Stage `download` (only entries with a passing instance)

Download `https://files.rcsb.org/download/{ID}-assembly1.cif.gz` (first biological assembly) and `https://files.rcsb.org/download/{ID}.cif.gz` into `data/bench_f/raw/`. Record URL, size, SHA256 and UTC time per file in `data/bench_f/files.jsonl`. Polite rate (at most 4 parallel requests).

## Stage `geom` (assembly 1; heavy atoms only; waters ignored)

For each passing instance found in assembly 1 (match by component id and chain/asym id; if the instance is absent from assembly 1, reject with reason "not_in_assembly1"):
- Other-molecule clash (DESIGN_F section 3): reject if any heavy atom of another non-polymer instance that is not an ion (ion = PLINDER `is_single_atom_or_ion`) and not water lies within 4.0 A of any heavy atom of the ligand. This includes other proper ligands and artifacts. Ions are allowed; record their count and codes in an annotation field.
- Contacts: number of protein heavy atoms within 4.0 A of any ligand heavy atom; reject if 0.
- One ligand per entry: keep the instance with the most protein contacts; ties broken by higher RSCC, then lower RSR, then instance id ascending.
- Record the protein chain with the most contacts (the "pocket chain") and its sequence.

## Stage `cluster` (redundancy, DESIGN_F section 3)

- Sequences: pocket chain sequence per entry. Cluster with `mmseqs easy-cluster --min-seq-id 0.30 -c 0.5 --cov-mode 0` (reuse `tools/kite_judge_data.py::mmseqs_cluster` if its defaults match; otherwise call mmseqs with exactly these flags).
- Within each cluster, order entries by resolution ascending, then PDB id ascending; greedily accept an entry if its ligand ECFP4 Tanimoto (Morgan radius 2, 2048 bits, heavy-atom graph; reuse `kite_judge_data.fp_generator` and `fingerprint`) to every already accepted ligand in that cluster is < 0.70; stop at 3 accepted per cluster.

## Stage `strata` (leakage against the judge's training data and the development sets)

- Reference sets: PoseBusters v1 (all 428 complexes; reuse `kite_judge_data.pb_sources`) and PDBbind v2020 general set P-L (19,037 complexes; `~/kite_wsl/judge/pdbbind/`, reuse `pdbbind_ids`, `pdbbind_dir`, `chain_sequences`, `read_ligand`). Sequences and fingerprints must be computed with the same `kite_judge_data` functions so that the leakage definition matches the judge's own training filter.
- Remove any entry whose PDB id is in either reference set.
- For each remaining entry: max sequence identity of the pocket chain to any reference chain (`mmseqs easy-search`, `-c 0.5`, reuse `mmseqs_search`), and max ECFP4 Tanimoto of the ligand to any reference ligand.
- Stratum "new_target": max identity < 0.30. "known_target_new_ligand": identity >= 0.30 and Tanimoto < 0.70. "similar": identity >= 0.30 and Tanimoto >= 0.70.

## Stage `finalize`

- `data/bench_f/selected.jsonl`: one line per complex with PDB id, ligand instance id, component id, SMILES_stereo, InChIKey, resolution, R_free, RSCC, RSR, release date, pocket chain id and sequence, contacts, cluster id, stratum, max identity, max Tanimoto, binding affinity annotations, file SHA256s.
- `data/bench_f/selected_ids.txt` sorted; SHA256 of both files in the study summary.
- `artifacts/<UTC>_bench_f_select/summary.json`: counts after every stage and rejection reason, per stratum, per release year, and how many have any Kd/Ki/IC50 annotation.
- F0 gate (DESIGN_F section 6): PASS if total selected >= 1000 AND stratum "new_target" >= 200. Write the verdict into the summary. If it fails, stop and report; do not relax anything.

## No commits; report

- Do NOT run `git add`, `git commit` or `git push`. The user will order commits separately.
- Continue in the existing study folder `artifacts/20261010T093951Z_bench_f_select/`; keep `source_prerequisites.json` as history and write the new source check to `source_prerequisites_v2.json`.
- Add a dated entry at the top of `docs/STATE.md` (Turkish, no em-dash) with: commands run, exit codes, test counts, the counts table, the F0 verdict, the study folder and the two SHA256 values. Do not commit it.
- Final report to the user: the counts table per stage and stratum, the F0 verdict, anything you could not do and why.
