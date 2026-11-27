#!/usr/bin/env bash
# parite.sh sonrasi ek denetimler: tarama karsilastirmasi (yol alanlari disarida), baslatici karmasi, yeniden derleme.
set -u
REPO=/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2
ART="$REPO/artifacts/20261127T1121Z_linux-paket-bagimsiz-sinama"
CX="$REPO/artifacts/20261126T174926Z_linux-prototip"
W=/home/zekeriya/kite2_wsl/work
PK="$W/20261126T174926Z_linux-prototip/KITE2 Linux"
AX="$W/20261126T184000Z_apex-support/KITE2 Linux"
RUN="$W/20261127T1121Z_linux_sinama"
EV="$HOME/kite2_wsl/eval_venv/bin/python -I"
exec > "$ART/ek_sinama_log.txt" 2>&1
echo "== 1. tarama karsilastirmasi (baslangic olayi yol alanlari disarida)"
$EV "$ART/karsilastir.py" "$RUN/ref-screen" "$RUN/pk-screen" screen-10QH-9PSQ; echo "-> $?"
echo "-- screen_summary.jsonl (aday), yol alanlari kisaltilmis"
cut -c1-260 "$RUN/pk-screen/screen_summary.jsonl"
echo; echo "== 2. baslatici ve betik karmalari"
sha256sum "$PK/kite2" "$AX/kite2" | cut -c1-90
echo "launcher.rs (depo) : $(sha256sum "$CX/launcher.rs" | cut -c1-64)"
grep "launcher.rs" "$CX/FINAL-SCRIPTS.sha256" | cut -c1-64 | sed 's/^/launcher.rs (kayit)  : /'
echo "portable_cli.py (depo, temel paket kaydi): $(sha256sum "$CX/portable_cli.py" | cut -c1-64)"
echo "portable_cli.py (temel paket worker)     : $(sha256sum "$PK/runtime/worker/portable_cli.py" | cut -c1-64)"
echo "portable_cli.py (apex paketi worker)     : $(sha256sum "$AX/runtime/worker/portable_cli.py" | cut -c1-64)"
echo "-- ELF ayrintilari"; file "$PK/kite2" | cut -c1-260
echo "-- dinamik bagimliliklar (temel paket)"; ldd "$PK/kite2" 2>&1 | head -6

echo; echo "== 3. launcher.rs'den yeniden derleme (ayni rustc bayraklari ve paketin zigcc'si)"
RC=$HOME/.cargo/bin/rustc
"$RC" --version 2>&1
mkdir -p "$RUN/rebuild" "$RUN/zigcache"
B="$W/20261126T174926Z_linux-prototip"
# rustc, ikiliye cikti dizinini (rustcXXXXXX gecici klasoru) gomer. Paketteki ikilinin cikti dizini $B idi; ayni dizin
# uzunluguyla derlemek icin gecici dosya $B altina yazilir ve hemen tasinir.
ZIG_GLOBAL_CACHE_DIR="$RUN/zigcache" ZIG_LOCAL_CACHE_DIR="$RUN/zigcache" \
  "$RC" --edition=2024 -C opt-level=s -C lto -C codegen-units=1 -C strip=symbols -C panic=abort \
  -C "linker=$PK/runtime/zigcc" "$CX/launcher.rs" -o "$B/kite2-yeniden-derleme-kontrol" 2>&1 | tail -5
echo "derleme cikis=${PIPESTATUS[0]}"
mv "$B/kite2-yeniden-derleme-kontrol" "$RUN/rebuild/kite2" && ls "$B" | grep -c "^rustc" | sed 's/^/kalan rustc gecici klasoru: /'
stat -c '%s bayt (yeniden derlenen)' "$RUN/rebuild/kite2"
stat -c '%s bayt (paketteki)' "$PK/kite2"
echo "yeniden derlenen : $(sha256sum "$RUN/rebuild/kite2" | cut -c1-64)"
echo "paketteki        : $(sha256sum "$PK/kite2" | cut -c1-64)"
if cmp -s "$RUN/rebuild/kite2" "$PK/kite2"; then echo "SONUC: bayt bayt ayni"; else
  echo "SONUC: bayt bayt ayni DEGIL; farkli bayt sayisi: $(cmp -l "$RUN/rebuild/kite2" "$PK/kite2" 2>/dev/null | wc -l)"
  echo "ilk farklar (ofset, yeniden derlenen, paketteki; sekizlik):"; cmp -l "$RUN/rebuild/kite2" "$PK/kite2" 2>/dev/null | head -12
fi
echo "== bitti"
