#!/usr/bin/env bash
# CNN ikinci hakem sinamasinin gercek kosusu (ONKAYIT.md sirasi). GPU yok; yalniz CPU.
# A) puanla (kristal okunmaz) -> V1 belirlenimcilik denetimi -> sec (DONDURMA, SHA256)
# B) ancak dondurmadan SONRA: poz basina RMSD/PB (n30_poz_degerlendir) -> rafine -> cnn_degerlendir -> n30_degerlendir
set -uo pipefail
P=/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2
E=~/kite2_wsl
H=$P/artifacts/20261123T1235Z_n30_cnn_hakem
N=$P/artifacts/20261123T0950Z_n30_dev
RUN=$N/20261123T0950Z_n30dev_p1_run
W=$E/work/20261123T1235Z_n30_cnn_hakem
cd "$P" || exit 1
(cd "$H" && sha256sum -c sha256.txt) || { echo "HATA: betikler ONKAYIT ile itilenlerden farkli"; exit 8; }
mkdir -p "$W"
PY="$E/eval_venv/bin/python -I"

echo "== A1 puanla basladi $(date -u +%H:%M:%S)"
$PY "$H/cnn_puanla.py" --run "$RUN" --work "$W/is" --out "$H/puanlar.json" --workers 8 --repeat 8 > "$H/puanla_log.txt" 2>&1
echo "PUANLA_EXIT=$? $(date -u +%H:%M:%S)"; tail -n 2 "$H/puanla_log.txt"
$PY - <<EOF || { echo "HATA: V1 belirlenimcilik ya da panel denetimi basarisiz"; exit 9; }
import json, sys
d = json.load(open("$H/puanlar.json"))
print("V1 tekrar farki", d["repeat_max_abs_diff"], "panelde olmayan", len(d["not_in_panel"]), "poses.sdf yok", len(d["no_poses"]), "vaka", len(d["cases"]))
sys.exit(0 if (d["repeat_max_abs_diff"] is not None and d["repeat_max_abs_diff"] <= 1e-6 and not d["no_poses"]) else 1)
EOF

echo "== A2 sec (dondurma) $(date -u +%H:%M:%S)"
$PY "$H/cnn_sec.py" --puanlar "$H/puanlar.json" --out "$H/secimler.json" | tee "$H/sec_cikti.txt"
echo "SEC_EXIT=$?"

echo "== B1 poz basina RMSD/PB $(date -u +%H:%M:%S)"
$PY "$N/n30_poz_degerlendir.py" --run "$RUN" --out "$N/poses_eval.jsonl" --workers 8 > "$N/poz_degerlendir_log.txt" 2>&1
echo "POZ_EXIT=$? $(date -u +%H:%M:%S)"; tail -n 1 "$N/poz_degerlendir_log.txt"

echo "== B2 rafine $(date -u +%H:%M:%S)"
CUDA_VISIBLE_DEVICES= $E/boltz_venv/bin/python "$H/cnn_rafine.py" --secimler "$H/secimler.json" --run "$RUN" --out "$W/final" > "$H/rafine_log.txt" 2>&1
echo "RAFINE_EXIT=$? $(date -u +%H:%M:%S)"; tail -n 1 "$H/rafine_log.txt"

echo "== B3 cnn_degerlendir $(date -u +%H:%M:%S)"
$PY "$H/cnn_degerlendir.py" --secimler "$H/secimler.json" --run "$RUN" --refined "$W/final" \
  --rows-b "$N/report_p1/rows_kite2_v1_n30.tsv" --puanlar "$H/puanlar.json" --poses-eval "$N/poses_eval.jsonl" \
  --out "$H/degerlendirme.json" --workers 8 > "$H/degerlendirme_cikti.txt" 2>&1
echo "CNNDEG_EXIT=$? $(date -u +%H:%M:%S)"

echo "== B4 n30_degerlendir $(date -u +%H:%M:%S)"
$PY "$N/n30_degerlendir.py" --a "$P/artifacts/20261022T065252Z_dev_gate_kite2_v1/report_s20261201/rows_kite2_v1.tsv" \
  --b "$N/report_p1/rows_kite2_v1_n30.tsv" --p0 "$N/report_p0/rows_kite2_v1.tsv" --b-run "$RUN" \
  --b-poses "$N/poses_eval.jsonl" --out "$N/n30_sonuc.json" > "$N/n30_degerlendir_cikti.txt" 2>&1
echo "N30DEG_EXIT=$? $(date -u +%H:%M:%S)"
echo BITTI
