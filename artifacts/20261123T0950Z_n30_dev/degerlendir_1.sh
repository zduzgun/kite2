#!/usr/bin/env bash
# n=30 sinamasi, degerlendirme adim 1: P1 ve P0 birincil satirlari (tools/pilot_report.py, eval_venv, GPU yok).
# Yalniz her gorevin motor top-1 pozuna bakar. Poz basina RMSD (n30_poz_degerlendir.py) CNN ikinci hakem secimleri dondurulduktan sonra.
set -uo pipefail
P=/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2
E=~/kite2_wsl
BASE=artifacts/20261123T0950Z_n30_dev
cd "$P" || exit 1
sha256sum tools/pilot_report.py > "$BASE/degerlendir_1_sha256.txt"
echo "== P1 rapor basladi $(date -u +%H:%M:%S)"
$E/eval_venv/bin/python -I tools/pilot_report.py --runs "$BASE/20261123T0950Z_n30dev_p1_run" --arms kite2_v1_n30 --out "$BASE/report_p1" > "$BASE/report_p1.log" 2>&1
echo "P1_REPORT_EXIT=$? $(date -u +%H:%M:%S)"
$E/eval_venv/bin/python -I tools/pilot_report.py --runs "$BASE/20261123T0950Z_n30dev_p0_run" --arms kite2_v1 --out "$BASE/report_p0" > "$BASE/report_p0.log" 2>&1
echo "P0_REPORT_EXIT=$? $(date -u +%H:%M:%S)"
echo BITTI
