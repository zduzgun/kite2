#!/usr/bin/env bash
# Temiz klasorde paket testi: zip acilir, python -I ile birincil sonuc ve sekil veri tablolari yeniden uretilir.
set -u
A=/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2/artifacts/20261126T1405Z_zenodo_v4_dort_yontem
T=$HOME/kite2_wsl/work/20261126T1405Z_zenodo_v4_test
PY="$HOME/kite2_wsl/eval_venv/bin/python -I"
rm -rf "$T" && mkdir -p "$T" && cd "$T" || exit 1
$PY -c "import zipfile,sys; zipfile.ZipFile('$A/kite2_supporting_data_v1.0.0.zip').extractall('.')"
cd kite2_supporting_data || exit 1
echo "== sha256sum -c"; sha256sum -c SHA256SUMS 2>&1 | grep -v ": OK" | head -5; sha256sum -c SHA256SUMS 2>&1 | grep -c ": OK"
echo "== recompute_primary"; $PY reproduce/recompute_primary.py; echo "EXIT=$?"
echo "== figur_veri_v4 (veri yeniden uretilir)"
cp -r figures/veri figures/veri_yatirilan
$PY figures/figur_veri_v4.py 2>&1 | tail -16; echo "EXIT=$?"
echo "== veri karsilastirma"
for f in figures/veri_yatirilan/*; do b=$(basename $f); if cmp -s "$f" "figures/veri/$b"; then echo "AYNI $b"; else echo "FARKLI $b"; fi; done
