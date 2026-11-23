#!/usr/bin/env bash
# DEV100 değerlendirme zinciri (ONKAYIT.md sırası): CNN puanlama -> seçimleri dondur -> iyileştirme -> RMSD/PB ve kıyas. GPU yok.
# Kıyas girdisi (isteğe bağlı): $1 = karşılaştırma modellerinin JSON dosyası.
set -uo pipefail
P=/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2
E=~/kite2_wsl
TAG=20261123T1900Z
H=$P/artifacts/${TAG}_dev100_kite2
H0=$P/artifacts/20261123T1235Z_n30_cnn_hakem
RUN=$H/${TAG}_dev100_run
CASES=$E/work/${TAG}_dev100_cases
W=$E/work/${TAG}_dev100_cnn
COMP=${1:-}
cd "$P" || exit 1
mkdir -p "$W"
PY="$E/eval_venv/bin/python -I"
sha256sum "$H/dev100_cnn_puanla.py" "$H0/cnn_sec.py" "$H/dev100_rafine.py" "$H/dev100_degerlendir.py" "$0" > "$H/sha256_degerlendir.txt"

echo "== A1 puanla $(date -u +%H:%M:%S)"
$PY "$H/dev100_cnn_puanla.py" --run "$RUN" --cases "$CASES" --work "$W/is" --out "$H/puanlar.json" --workers 8 --repeat 6 > "$H/puanla_log.txt" 2>&1
echo "PUANLA_EXIT=$?"; tail -n 2 "$H/puanla_log.txt"
$PY - <<EOF || { echo "HATA: V1 belirlenimcilik denetimi basarisiz"; exit 9; }
import json, sys
d = json.load(open("$H/puanlar.json"))
print("V1 tekrar farki", d["repeat_max_abs_diff"], "alicisi bulunmayan", len(d["not_in_panel"]), "poses.sdf yok", len(d["no_poses"]), "vaka", len(d["cases"]))
sys.exit(0 if (d["repeat_max_abs_diff"] is not None and d["repeat_max_abs_diff"] <= 1e-6 and not d["no_poses"]) else 1)
EOF
echo "== A2 sec (dondurma) $(date -u +%H:%M:%S)"
$PY "$H0/cnn_sec.py" --puanlar "$H/puanlar.json" --out "$H/secimler.json" | tee "$H/sec_cikti.txt"
echo "== B2 rafine $(date -u +%H:%M:%S)"
CUDA_VISIBLE_DEVICES= $E/boltz_venv/bin/python "$H/dev100_rafine.py" --secimler "$H/secimler.json" --run "$RUN" --cases "$CASES" --out "$W/final" > "$H/rafine_log.txt" 2>&1
echo "RAFINE_EXIT=$?"; tail -n 1 "$H/rafine_log.txt"
echo "== B3 degerlendir $(date -u +%H:%M:%S)"
ARGS=(--cases "$CASES" --run "$RUN" --ids "$H/dev100_ids.txt" --secimler "$H/secimler.json" --refined "$W/final" --puanlar "$H/puanlar.json" --out "$H/degerlendirme.json")
[ -n "$COMP" ] && ARGS+=(--comparators "$COMP")
$PY "$H/dev100_degerlendir.py" "${ARGS[@]}" | tee "$H/degerlendirme_cikti.txt"
echo "DEGERLENDIR_EXIT=$?"
echo BITTI
