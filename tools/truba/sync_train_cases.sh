#!/usr/bin/env bash
# KITE2 Plan 4 Görev 3: hazırlanmış PDBbind eğitim vakalarını TRUBA'ya aktarır (WSL'den; yalnız `cases/`, ham
# hazırlık klasörleri aktarılmaz). Hedef $TROOT/data/<ad>/cases; SHA256 listesiyle denetlenir.
#   bash tools/truba/sync_train_cases.sh ~/kite2_wsl/work/20261022T134919Z_train_prep
set -euo pipefail
HOST="${HOST:-truba}"
TROOT="${TROOT:-/arf/scratch/zduzgun/Studies/kite2}"
SRC="${1:?PREP_DIR}"
NAME=$(basename "$SRC")
[ -d "$SRC/cases" ] || { echo "HATA: $SRC/cases yok"; exit 2; }
LIST="$SRC/cases.sha256"
[ -f "$LIST" ] || ( cd "$SRC" && find cases -type f -print0 | sort -z | xargs -0 sha256sum ) > "$LIST"
echo "dosya $(wc -l < "$LIST")"
ssh -n -o BatchMode=yes "$HOST" "mkdir -p $TROOT/data/$NAME"  # -n: betik stdin'den okunuyorsa yutmasın
tar -C "$SRC" -czf - cases cases.sha256 | ssh -o BatchMode=yes -o ServerAliveInterval=60 "$HOST" \
  "tar -xzf - -C $TROOT/data/$NAME && cd $TROOT/data/$NAME && sha256sum -c --quiet cases.sha256 && echo AKTARIM_TAMAM"
