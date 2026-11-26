# License

This record has two licenses: the Apache License 2.0 for the software and CC BY 4.0 for everything else.

## Software: Apache License 2.0

The source code and scripts of this record are licensed under the Apache License, Version 2.0, Copyright 2026 Zekeriya Düzgün. The license text is in `LICENSE-Apache-2.0.txt`, and the attributions are in `NOTICE`.

The following files are software:

- all files with the extensions `.py`, `.sh`, and `.R`. These are the frozen engine, evaluation, scoring, split, and run code in `code/`, the analysis scripts in `locked_set_analysis/`, the re-evaluation script in `boltz2_locked_set/`, the figure scripts in `figures/`, the timing scripts in `speed_laptop/`, and `reproduce/recompute_primary.py`;
- the engine configuration files in `code/configs/`.

Code that derives from Boltz keeps the MIT license of Boltz (see below). The Apache License 2.0 applies to the code that this project added.

## Data and documents: CC BY 4.0

All other content of this record is licensed under the Creative Commons Attribution 4.0 International license (CC BY 4.0): https://creativecommons.org/licenses/by/4.0/legalcode. This covers the protocol file, the result tables and per-task rows, the stored comparator rows, the split lists and the benchmark table, the parameter tables in `code/src/kite2/score/data/`, the figure files and data tables, the Supporting Information, the logs, and the text documents.

You may share and adapt this material for any purpose, including commercially, if you give appropriate credit, link to the license, and indicate whether changes were made.

The companion archive `kite2_locked_set_raw_outputs_v1.0.0.zip` contains data and logs only and is licensed under CC BY 4.0.

## Third-party material

- Boltz (version 2.2.1) is licensed under the MIT license (Copyright (c) 2024 Jeremy Wohlwend, Gabriele Corso, Saro Passaro). The license text is in `code/third_party/boltz-2.2.1/LICENSE`. Code in this record that derives from Boltz keeps that notice. The Boltz source itself and the Boltz-2 model weights are not part of this record.
- Structure-derived fields in `benchmark/bench_f_complexes.tsv` (PDB identifiers, release dates, resolution, ligand component codes, and SMILES) come from the Protein Data Bank, whose archive data are available under the CC0 1.0 waiver.

## No warranty

The material is provided as is, without warranty of any kind. For the software, sections 7 and 8 of the Apache License 2.0 apply.
