#!/usr/bin/env bash
# Codex'in Linux paketlerinin bagimsiz butunluk denetimi (salt okunur): SHA256SUMS ve tam model karmasi.
set -u
OUT=/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2/artifacts/20261127T1121Z_linux-paket-bagimsiz-sinama
W=/home/zekeriya/kite2_wsl/work
for NAME in 20261126T174926Z_linux-prototip 20261126T184000Z_apex-support; do
  P="$W/$NAME/KITE2 Linux"
  L="$OUT/butunluk_$NAME.log"
  {
    echo "== $NAME $(date -Is)"
    cd "$P" || exit 1
    echo "SHA256SUMS satir: $(wc -l < SHA256SUMS)"
    sha256sum --quiet -c SHA256SUMS > "$OUT/sha_hatalar_$NAME.txt" 2>&1
    echo "sha256sum -c cikis=$? hata_satiri=$(grep -c . "$OUT/sha_hatalar_$NAME.txt")"
    head -5 "$OUT/sha_hatalar_$NAME.txt"
    echo "== doctor --verify-weights"
    cd /tmp && "$P/kite2" doctor --verify-weights 2>&1 | head -20
    echo "doctor cikis=${PIPESTATUS[0]}"
    echo "== bitti $(date -Is)"
  } > "$L" 2>&1
done
echo BUTUNLUK_BITTI > "$OUT/butunluk_bitti.txt"
