#!/usr/bin/env bash
# Codex'in Linux paketinin bagimsiz esliik sinamasi (WSL). Referans: depo motoru (kite2-v1-final-freeze ile ayni src).
# Girdiler depodaki BENCH_F gelistirme vakalarindan (10QH, 9PSQ); Codex'in inputs/ klasoru kullanilmaz.
set -u
REPO=/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2
ART="$REPO/artifacts/20261127T1121Z_linux-paket-bagimsiz-sinama"
W=/home/zekeriya/kite2_wsl/work
PK="$W/20261126T174926Z_linux-prototip/KITE2 Linux"
AX="$W/20261126T184000Z_apex-support/KITE2 Linux"
RUN="$W/20261127T1121Z_linux_sinama"
ENVROOT=$HOME/kite2_wsl
EV="$ENVROOT/eval_venv/bin/python -I"
BV="$ENVROOT/boltz_venv/bin/python"
export BOLTZ_CACHE=$ENVROOT/cache/boltz TORCH_HOME=$ENVROOT/cache/torch TRITON_CACHE_DIR=$ENVROOT/cache/triton XDG_CACHE_HOME=$ENVROOT/cache/xdg CUDA_CACHE_PATH=$ENVROOT/cache/nv NUMBA_CACHE_DIR=$ENVROOT/cache/numba
LOG="$ART/parite_log.txt"
exec > "$LOG" 2>&1
echo "== basladi $(date -Is) | depo HEAD $(git -C $REPO rev-parse --short HEAD) | etiket $(git -C $REPO rev-parse --short kite2-v1-final-freeze)"
rm -rf "$RUN" && mkdir -p "$RUN"

echo; echo "== 0. paketteki motor kaynagi ile etiket"
for NAME in 20261126T174926Z_linux-prototip 20261126T184000Z_apex-support; do
  echo "-- $NAME"; $EV "$ART/kaynak.py" "$REPO" "$W/$NAME/KITE2 Linux/runtime/worker" kite2-v1-final-freeze
done

echo; echo "== 1. agirlik tensorleri (paket onbellegi ile resmi ckpt)"
$BV "$ART/agirlik.py" "$ENVROOT/cache/boltz/boltz2_conf.ckpt" "$PK/models/boltz2_conf"; echo "cikis=$?"

echo; echo "== 2. girdiler (depo BENCH_F dev vakalari)"
$EV "$ART/hazirla.py" "$REPO" "$RUN" 10QH 9PSQ
echo "-- config.txt 10QH"; cat "$RUN/inputs/10QH/config.txt"

ref_dock() {  # vaka
  local c=$1 in="$RUN/inputs/$1"
  ( cd "$REPO" && PYTHONPATH=src:tools "$BV" -m kite2.engine.cli dock --receptor "$in/receptor.pdb" --box "$in/box.json" --ligand "$in/query.sdf" \
      --config configs/kite2_v1.json --seed 20261201 --out "$RUN/ref-dock-$c" > "$RUN/ref-dock-$c.log" 2>&1 ); echo "referans dock $c cikis=$?"
}
echo; echo "== 3. referans kosular (depo motoru)"
ref_dock 10QH
ref_dock 9PSQ
( cd "$REPO" && PYTHONPATH=src:tools "$BV" -m kite2.engine.cli screen --receptor "$RUN/inputs/10QH/receptor.pdb" --box "$RUN/inputs/10QH/box.json" \
    --ligands "$RUN/inputs/screen-ligands" --config configs/kite2_v1.json --seed 20261201 --out "$RUN/ref-screen" > "$RUN/ref-screen.log" 2>&1 ); echo "referans screen cikis=$?"

echo; echo "== 4. paket kosulari (10QH agsiz: unshare -rn, yeni ag ad alani)"
echo "-- ag ad alani arayuzleri:"; unshare -rn cat /proc/net/dev | tail -n +3 | awk '{print $1}' | tr '\n' ' '; echo
S=$(date +%s)
( cd /tmp && unshare -rn "$PK/kite2" dock --receptor "$RUN/inputs/10QH/receptor.pdb" --ligand "$RUN/inputs/10QH/query.sdf" --box "$RUN/inputs/10QH/config.txt" \
    --out "$RUN/pk-dock-10QH" > "$RUN/pk-dock-10QH.log" 2>&1 ); echo "paket dock 10QH (agsiz) cikis=$? sure=$(( $(date +%s) - S )) s"
( cd /tmp && "$PK/kite2" dock --receptor "$RUN/inputs/9PSQ/receptor.pdb" --ligand "$RUN/inputs/9PSQ/query.sdf" --box "$RUN/inputs/9PSQ/config.txt" \
    --out "$RUN/pk-dock-9PSQ" > "$RUN/pk-dock-9PSQ.log" 2>&1 ); echo "paket dock 9PSQ cikis=$?"
( cd /tmp && "$PK/kite2" screen --receptor "$RUN/inputs/10QH/receptor.pdb" --ligands "$RUN/inputs/screen-ligands" --box "$RUN/inputs/10QH/config.txt" \
    --out "$RUN/pk-screen" > "$RUN/pk-screen.log" 2>&1 ); echo "paket screen cikis=$?"

echo; echo "== 5. karsilastirma (poses.sdf bayt + result.json bilimsel alanlar)"
$EV "$ART/karsilastir.py" "$RUN/ref-dock-10QH" "$RUN/pk-dock-10QH" dock-10QH-agsiz; echo "-> $?"
$EV "$ART/karsilastir.py" "$RUN/ref-dock-9PSQ" "$RUN/pk-dock-9PSQ" dock-9PSQ; echo "-> $?"
$EV "$ART/karsilastir.py" "$RUN/ref-screen" "$RUN/pk-screen" screen-10QH-2ligand; echo "-> $?"
echo "-- onceki oturumda depo motoruyla alinan 10QH referansi (artifacts/20261126T1700Z_readme_duman) ile paket:"
$EV "$ART/karsilastir.py" "$REPO/artifacts/20261126T1700Z_readme_duman/10QH" "$RUN/pk-dock-10QH" dock-10QH-onceki-referans; echo "-> $?"

echo; echo "== 6. olumsuz denemeler"
mkdir -p "$RUN/neg" && cd /tmp
sed '/size_z/d' "$RUN/inputs/10QH/config.txt" > "$RUN/neg/eksik_alan.txt"
"$PK/kite2" dock --receptor "$RUN/inputs/10QH/receptor.pdb" --ligand "$RUN/inputs/10QH/query.sdf" --box "$RUN/neg/eksik_alan.txt" --out "$RUN/neg/o1" 2>&1 | tail -3; echo "eksik size_z cikis=${PIPESTATUS[0]}"
sed 's/size_x = .*/size_x = -5/' "$RUN/inputs/10QH/config.txt" > "$RUN/neg/negatif.txt"
"$PK/kite2" dock --receptor "$RUN/inputs/10QH/receptor.pdb" --ligand "$RUN/inputs/10QH/query.sdf" --box "$RUN/neg/negatif.txt" --out "$RUN/neg/o2" 2>&1 | tail -3; echo "negatif size cikis=${PIPESTATUS[0]}"
mkdir -p "$RUN/neg/o_var" && echo bos_degil > "$RUN/neg/o_var/x.txt"
"$PK/kite2" dock --receptor "$RUN/inputs/10QH/receptor.pdb" --ligand "$RUN/inputs/10QH/query.sdf" --box "$RUN/inputs/10QH/config.txt" --out "$RUN/neg/o_var" 2>&1 | tail -3; echo "var olan --out cikis=${PIPESTATUS[0]}"
mkdir -p "$RUN/neg/pdbqtsiz" && cp "$RUN/inputs/10QH/config.txt" "$RUN/neg/pdbqtsiz/config.txt"
"$PK/kite2" dock --receptor "$RUN/inputs/10QH/receptor.pdb" --ligand "$RUN/inputs/10QH/query.sdf" --box "$RUN/neg/pdbqtsiz/config.txt" --out "$RUN/neg/o4" 2>&1 | tail -3; echo "receptor.pdbqt yok cikis=${PIPESTATUS[0]}"
"$PK/kite2" dock --receptor "$RUN/inputs/10QH/receptor.pdb" --ligand "$RUN/inputs/10QH/query.sdf" --box "$RUN/inputs/10QH/config.txt" --seed abc --out "$RUN/neg/o5" 2>&1 | tail -2; echo "gecersiz tohum cikis=${PIPESTATUS[0]}"

echo; echo "== 7. apex-support (ayri kopya)"
( cd /tmp && "$AX/kite2" apex-support --receptor "$RUN/inputs/10QH/receptor.pdb" --ligand "$RUN/inputs/10QH/query.sdf" --box "$RUN/inputs/10QH/config.txt" \
    --out "$RUN/ax-support-10QH" > "$RUN/ax-support-10QH.log" 2>&1 ); echo "apex-support 10QH cikis=$?"
ls -la "$RUN/ax-support-10QH" | tail -n +2
$EV - <<'PY'
import json
r = json.load(open("/home/zekeriya/kite2_wsl/work/20261127T1121Z_linux_sinama/ax-support-10QH/result.json", encoding="utf-8"))
print({k: r.get(k) for k in ("status", "seed", "n_valid", "exit_code", "mode", "config_sha")})
print("anahtarlar:", sorted(r))
print("config:", {k: r["config"].get(k) for k in ("rescore", "refine", "diffusion_samples", "sampling_steps", "guidance", "mode")} if isinstance(r.get("config"), dict) else r.get("config"))
PY
# depo motoru, yalniz rescore=none ile (ayni tohum): ornek ornek koordinat karsilastirmasi
$EV - <<'PY'
import json
c = json.load(open("/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2/configs/kite2_v1.json", encoding="utf-8"))
c["rescore"] = "none"
json.dump(c, open("/home/zekeriya/kite2_wsl/work/20261127T1121Z_linux_sinama/cfg_rescore_none.json", "w"))
PY
( cd "$REPO" && PYTHONPATH=src:tools "$BV" -m kite2.engine.cli dock --receptor "$RUN/inputs/10QH/receptor.pdb" --box "$RUN/inputs/10QH/box.json" --ligand "$RUN/inputs/10QH/query.sdf" \
    --config "$RUN/cfg_rescore_none.json" --seed 20261201 --out "$RUN/ref-raw-10QH" > "$RUN/ref-raw-10QH.log" 2>&1 ); echo "referans rescore=none cikis=$?"
$EV "$ART/apex_karsilastir.py" "$RUN/ax-support-10QH/poses.sdf" "$RUN/ref-raw-10QH/poses.sdf"; echo "apex karsilastirma cikis=$?"
echo "-- apex paketinde normal dock (10QH) referansla:"
( cd /tmp && "$AX/kite2" dock --receptor "$RUN/inputs/10QH/receptor.pdb" --ligand "$RUN/inputs/10QH/query.sdf" --box "$RUN/inputs/10QH/config.txt" \
    --out "$RUN/ax-dock-10QH" > "$RUN/ax-dock-10QH.log" 2>&1 ); echo "apex paketi dock cikis=$?"
$EV "$ART/karsilastir.py" "$RUN/ref-dock-10QH" "$RUN/ax-dock-10QH" ax-dock-10QH; echo "-> $?"

echo; echo "== bitti $(date -Is)"
echo PARITE_BITTI > "$ART/parite_bitti.txt"
