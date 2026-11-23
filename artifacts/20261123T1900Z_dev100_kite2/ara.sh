#!/usr/bin/env bash
# DEV100 ARA bakış (kullanıcı isteği, koşu sürerken): o ana kadar biten vakalar için ONKAYIT sırası aynen: CNN puanla -> seçimleri dondur -> iyileştir -> RMSD/PB.
# Çıktılar ara/ altında; nihai değerlendirme (degerlendir.sh) tüm koşu bitince ayrıca yapılır. GPU yok; işçi sayısı düşük (koşuyu bozmamak için).
set -uo pipefail
P=/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2
E=~/kite2_wsl
TAG=20261123T1900Z
H=$P/artifacts/${TAG}_dev100_kite2
H0=$P/artifacts/20261123T1235Z_n30_cnn_hakem
CASES=$E/work/${TAG}_dev100_cases
W=$E/work/${TAG}_dev100_cnn_ara
A=$H/ara
cd "$P" || exit 1
rm -rf "$A" "$W"; mkdir -p "$A/run" "$W"
cp "$H/${TAG}_dev100_run/rows.jsonl" "$A/run/rows.jsonl"
python3 - <<EOF
import json
ids=[json.loads(l)["pdb_id"].lower() for l in open("$A/run/rows.jsonl") if l.strip()]
open("$A/ids_ara.txt","w").write("\n".join(ids)+"\n")
print("ara vaka", len(ids), "baslangic", "$(date -u +%H:%M:%S)")
EOF
PY="$E/eval_venv/bin/python -I"
$PY "$H/dev100_cnn_puanla.py" --run "$A/run" --cases "$CASES" --work "$W/is" --out "$A/puanlar.json" --workers 4 --repeat 2 > "$A/puanla_log.txt" 2>&1; echo "PUANLA_EXIT=$?"; tail -n 1 "$A/puanla_log.txt"
$PY "$H0/cnn_sec.py" --puanlar "$A/puanlar.json" --out "$A/secimler.json" | tail -n 5
CUDA_VISIBLE_DEVICES= $E/boltz_venv/bin/python "$H/dev100_rafine.py" --secimler "$A/secimler.json" --run "$A/run" --cases "$CASES" --out "$W/final" > "$A/rafine_log.txt" 2>&1; echo "RAFINE_EXIT=$?"
$PY "$H/dev100_degerlendir.py" --cases "$CASES" --run "$A/run" --ids "$A/ids_ara.txt" --secimler "$A/secimler.json" --refined "$W/final" --puanlar "$A/puanlar.json" \
  --comparators "$H/karsilastirma_modelleri.json" --out "$A/degerlendirme.json" --workers 4 | tee "$A/degerlendirme_cikti.txt"
echo "BITTI $(date -u +%H:%M:%S)"
