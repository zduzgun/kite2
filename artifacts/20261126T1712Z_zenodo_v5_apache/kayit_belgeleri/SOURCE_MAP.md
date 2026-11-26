# Figure sources and checks

Every number in a figure is read from a recorded result. Figure 1 shows the frozen configuration and the evaluation design and contains no measured values apart from the counts it reads from the files listed below. The figures compare KITE2 (ChemPLP selection, the default), KITE2 (3-CNN selection, the prespecified secondary rule C1), AutoDock Vina, GNINA 1.3.3, and Boltz-2. The Boltz-2 values come from the re-evaluation of the stored poses in `boltz2_locked_set/` (PoseBusters against the prepared receptor).

## Flow

1. `figures/figur_veri_v4.py` rebuilds the data tables `figures/veri/*.csv` with the frozen evaluation code and compares every value with the recorded result (tolerance 2e-5). It stops with an error on any difference and prints `TUM DENETIMLER GECTI` when all checks pass. The case values of the re-selection rule C1 are rebuilt from the pose records `figures/girdi/havuz_done.jsonl` and the frozen selection files, and they must equal the recorded per-case values of the pool analysis.
2. `figures/ornek_suzgec.py` rebuilds `figures/veri/ornek_suzgec.json` (sampling and filter counts, Figure S1) from the raw-output archive.
3. `figures/figurler_v4.R` reads the tables and the recorded reports. Before drawing, it checks the counts and rates it will plot against the recorded reports (1284 locked-set complexes, 3852 tasks, the KITE2 and Vina success rates and their difference, the C1 rate and its gain, the pool rates, 35,370 samples, 150 laptop tasks, the median wall times to 1e-3 s) and stops if any check fails. It writes PDF (embedded fonts), SVG, and 600 dpi PNG and TIFF files to `figures/cikti/`.

## Sources by figure

| Figure | Data read by `figurler_v4.R` | Recorded result it is checked against |
|---|---|---|
| 1 | `code/configs/kite2_v1.json`, `figures/veri/katman_oranlari.csv`, `figures/veri/ornek_suzgec.json`, `locked_set_analysis/birincil/report.json`, `speed_laptop/sonuc_tekrar.json` | Frozen configuration; 1284 locked-set complexes; 35,370 samples; laptop gate |
| 2 | `figures/veri/yontem_oranlari.csv`, `eslesik_fark.csv`, `tohum_oranlari.csv` (panel a); `rmsd_egri.csv` (panel b); `gorev_sonuc.csv` (panel c) | `locked_set_analysis/birincil/report.json`: rates, `G_DOGRULUK`, per-seed rates, task outcome counts (1784, 52, 1624, 303, 77, 12; 3852 in total); `locked_set_analysis/havuz/havuz_report.json`: C1 rate and gain over C0. The 2.0 Å points of the threshold curves (panel b) equal the method rates of panel a (checked in the script). The Boltz-2 values come from `boltz2_locked_set/rows_boltz2_kilitli.tsv` |
| 3 | `figures/veri/katman_oranlari.csv`, `katman_fark.csv`, `uyum_matrisi.csv` | `locked_set_analysis/katman_ga.json` (counts, KITE2 minus Vina differences, intervals); 1284 complexes in the agreement matrix |
| 4 | `speed_laptop/kosu_tekrar/rows.jsonl` (valid repeat, 150 tasks), `locked_set_analysis/birincil/rows_kite2_v1.tsv` (`wall_s` of the locked-set run), `speed_laptop/sonuc_tekrar.json` | Median wall times: laptop repeat 28.23 s (`sonuc_tekrar.json`), locked-set run (`report.json`). Stage medians: laptop from the `timings_s` fields of the repeat rows, locked-set run from `stage_median_s` in `report.json` |
| S1 | `figures/veri/ornek_suzgec.json`, `locked_set_analysis/birincil/report.json` | 35,370 samples, 32,439 passed; filter reasons sum to 35,370 |
| S2 | `figures/veri/rmsd_egri.csv` (RMSD-only and combined rate per method and threshold) | The loss (RMSD-only rate minus combined rate) is not negative at any threshold (checked in the script); the combined rates at 2 Å equal the method rates of Figure 2 |
| S3 | `figures/veri/secici.csv`, `yontem_oranlari.csv` | `locked_set_analysis/havuz/havuz_report.json`: selector rates, differences to C0 with intervals, pool coverage. The reference lines of AutoDock Vina, GNINA, and Boltz-2 are the rates of Figure 2a |
| S4 | `speed_laptop/kosu/rows.jsonl` (initial run), `speed_laptop/kosu_tekrar/rows.jsonl` (repeat), `speed_laptop/sonuc_gercek.json`, `speed_laptop/sonuc_tekrar.json` | Both runs cover the same 150 complexes; medians and foreign-load fractions equal the recorded values |

## Data tables

| Table | Built from |
|---|---|
| `yontem_oranlari.csv` | `locked_set_analysis/birincil/vaka_degerleri.tsv`, `comparators/tum_gorevler_vina_gnina_boltz2.tsv`, `boltz2_locked_set/rows_boltz2_kilitli.tsv`, and `figures/girdi/havuz_done.jsonl` (case-level bootstrap, as in the primary analysis) |
| `eslesik_fark.csv`, `tohum_oranlari.csv` | The same case values; paired differences (each KITE2 variant minus each other method) and per-seed rates |
| `gorev_sonuc.csv` | `locked_set_analysis/birincil/rows_kite2_v1.tsv` |
| `katman_oranlari.csv`, `katman_fark.csv`, `uyum_matrisi.csv` | `locked_set_analysis/katman_ga.json` and the case values (rates and paired differences by stratum; agreement of KITE2 (ChemPLP) and Vina) |
| `rmsd_egri.csv` | The case values at thresholds of the RMSD curve (960 rows) |
| `secici.csv` | `locked_set_analysis/havuz/havuz_vaka_degerleri.tsv` |
| `boltz2_gorev_sonuc.csv`, `boltz2_duyarlilik.csv`, `boltz2_k24_uyum.json`, `duyarlilik_kisitli.csv` | `boltz2_locked_set/rows_boltz2_kilitli.tsv` with `comparators/rows_boltz2_kayit24.jsonl` (outcomes of the 3852 Boltz-2 tasks, variants of the evaluation, agreement with the archived record, analysis restricted to complexes with docking input in which Boltz-2 was run) |
| `ornek_suzgec.json` | Raw-output archive (`result.json` of the 3852 tasks) |

## Limits

- The strata, the RMSD threshold curves, the Boltz-2 variants, and the comparisons with comparators other than AutoDock Vina are post hoc and descriptive. The two gates are the paired comparison of KITE2 (ChemPLP) with AutoDock Vina and the laptop median time. KITE2 (3-CNN) is a prespecified secondary analysis and decides no gate.
- The confidence intervals of the comparator rates were computed for the figures with the same case-level bootstrap as the primary analysis. The paired differences equal the recorded values.
- Boltz-2 cofolding differs from docking into a supplied receptor (no pocket information, predicted receptor, superposition on the crystal pocket); its figures are descriptive (S4, S5).
- The stage medians do not add up to the end-to-end median, because medians are not additive and process start lies outside the stages.
