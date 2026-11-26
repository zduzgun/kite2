set -u
SP="/c/Users/Zekeriya/AppData/Local/Temp/claude/575caff291d87586/9406b927-e4f5-4c4f-8e13-0a590cd448e0/scratchpad"
Z="/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2/artifacts/20261126T1712Z_zenodo_v5_apache/kite2_supporting_data_v1.0.0.zip"
T="$SP/v5_R_test"
rm -rf "$T" && mkdir -p "$T"
python -I -c "import zipfile,sys; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])" "$(cygpath -w "$Z")" "$(cygpath -w "$T")"
cd "$T/kite2_supporting_data" || exit 1
cp -r figures/cikti figures/cikti_yatirilan
RS="C:/Users/Zekeriya/AppData/Local/Programs/R/R-4.6.2/bin/Rscript.exe"
"$RS" figures/figurler_v4.R . 2>&1 | tail -12
echo "R EXIT=$?"
same=0; diff=0; pdf=0
for f in figures/cikti_yatirilan/*; do
  b=$(basename "$f")
  if cmp -s "$f" "figures/cikti/$b"; then same=$((same+1)); else
    case "$b" in *.pdf) pdf=$((pdf+1));; *) diff=$((diff+1)); echo "FARKLI $b";; esac
  fi
done
echo "ayni=$same pdf_farkli=$pdf diger_farkli=$diff"
