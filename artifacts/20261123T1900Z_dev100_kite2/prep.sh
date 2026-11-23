#!/usr/bin/env bash
# DEV100 (KITE3 eğitim paneli, 100 PDBbind kompleksi) için KITE2 girdileri: train_prep'te hazır olanlar yeniden kullanılır,
# eksik olanlar aynı hazırlık hattıyla (tools/prep_cases.py run, prep_venv, çevrimdışı CCD önbelleği) hazırlanır. Ağ erişimi yok.
set -uo pipefail
P=/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2
E=~/kite2_wsl
H=$P/artifacts/20261123T1900Z_dev100_kite2
TP=$E/work/20261022T134919Z_train_prep
EX=$E/work/20261022T134514Z_pdbbind_extract/P-L
OUT=$E/work/20261123T1900Z_dev100_prep
cd "$P" || exit 1
mkdir -p "$OUT"
: > "$H/hazir_ids.txt"; : > "$H/eksik_ids.txt"
printf 'id\tprotein\tligand\n' > "$H/manifest_eksik.tsv"
while read -r id; do
  [ -z "$id" ] && continue
  if [ -d "$TP/cases/$id" ]; then echo "$id" >> "$H/hazir_ids.txt"; else
    echo "$id" >> "$H/eksik_ids.txt"
    d=$(ls -d $EX/*/$id 2>/dev/null | head -1)
    if [ -n "$d" ]; then printf '%s\t%s\t%s\n' "$id" "$d/${id}_protein.pdb" "$d/${id}_ligand.sdf" >> "$H/manifest_eksik.tsv"; else echo "KAYNAK YOK: $id"; fi
  fi
done < "$H/dev100_ids.txt"
echo "hazir $(wc -l < $H/hazir_ids.txt) eksik $(wc -l < $H/eksik_ids.txt) manifest $(($(wc -l < $H/manifest_eksik.tsv)-1))"
sha256sum tools/prep_cases.py "$H/manifest_eksik.tsv" > "$H/sha256_prep.txt"
$E/prep_venv/bin/python tools/prep_cases.py run --manifest "$H/manifest_eksik.tsv" --out "$OUT" --cache $E/cache/ccd --workers 8 > "$H/prep_log.txt" 2>&1
echo "PREP_EXIT=$?"
tail -n 5 "$H/prep_log.txt" | cut -c1-200
ls "$OUT/cases" | wc -l
