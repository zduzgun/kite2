# KITE2 locked-set raw outputs

Raw outputs of the single locked-set run of the frozen engine `kite2_v1` (1284 complexes, seeds 20261201, 20261202, 20261203, 3852 tasks, MareNostrum 5, NVIDIA H100). This archive is a companion file of the record "KITE2 supporting data and code". The per-task result table derived from these files is `locked_set_analysis/birincil/rows_kite2_v1.tsv` in the main archive.

## Contents

| Path | Content |
|---|---|
| `shard_<k>/runs/<PDB>_<seed>/result.json` | task record: status, configuration, inputs used, timings, sample counts, scores (3852 tasks) |
| `shard_<k>/runs/<PDB>_<seed>/poses.sdf` | poses of the task, first record is the selected first pose (3460 tasks with status `ok`) |
| `shard_<k>/rows_*.jsonl` | one row per task written by the shard runner (status, wall time, stage timings, host, Slurm job) |
| `shard_<k>/done_*.json` | job completion records |
| `shard_<k>/receipt_*.json` | job receipts: node, GPU, driver, torch version, frozen-file check, package-list and configuration hashes |
| `slurm_logs/*.out` | Slurm output of the 60 jobs |
| `SANITIZE_MAP.tsv` | SHA256 of each changed file before and after the path replacement described below |
| `MANIFEST_SHA256.tsv`, `SHA256SUMS` | SHA256 of every file in this archive |

The 3852 tasks are split over 10 shards by complex. Tasks without docking input (`E_INPUT_MISSING`) and tasks that failed before sampling have no `poses.sdf`.

## What was changed or left out

- Absolute paths of the computing environment (scratch directory, home directory, account and project names of the compute cluster) were replaced in `result.json` and `receipt_*.json` by the placeholders `<MN5_SCRATCH>`, `<MN5_HOME>`, `<MN5_USER>`, and `<MN5_PROJECT>`. No other change was made. `SANITIZE_MAP.tsv` gives the SHA256 of the original and of the published file.
- Not included: `stdout.log` of each task (library warnings that contain the cluster paths and no results), the preflight jobs on development complexes, and the two receipts of the preflight jobs.
- The prepared receptor, ligand, and box inputs are not part of this record. The complexes are identified by their PDB entries in `benchmark/bench_f_complexes.tsv` of the main archive.

## License

Creative Commons Attribution 4.0 International (CC BY 4.0), as for the main archive.
