#!/usr/bin/env bash
# KITE2: MareNostrum 5 kota sayacı. Resmi sayaç (bsc_acct, günde bir güncellenir) ile SLURM günlüğünden
# hesaplanan anlık kullanımı yan yana yazar, kalanı çekirdek-saat, GPU-saat ve yüzde olarak söyler ve
# dönemin ne kadarının geçtiğiyle karşılaştırır. Kullanıcı adı ve proje kodu betikte yazmaz; uzakta çözülür.
#
#   bash tools/mn5/kota.sh            dizüstü WSL'den (ssh mn5) ya da doğrudan MN5'te
#   bash tools/mn5/kota.sh --detay    iş iş döküm
#   HOST=mn5g bash tools/mn5/kota.sh  GPP giriş düğümü üzerinden
#   SINCE=2026-11-01 ...              anlık dökümün başlangıç tarihi (varsayılan: tahsisin başı)
#
# Anlık kullanım = sacct'ın CPUTimeRAW toplamı (ayrılan çekirdek x süre; koşan işler dahil). Fatura birimi
# çekirdek-saattir; GPU karşılığı CORES_PER_GPU ile verilir (ACC'de düğüm başına 80 çekirdek / 4 GPU = 20).
set -uo pipefail
HOST="${HOST:-mn5}"
SINCE="${SINCE:-2026-11-16}"
BASLANGIC="${BASLANGIC:-2026-11-16}"
CORES_PER_GPU="${CORES_PER_GPU:-20}"
DETAY=0
[ "${1:-}" = "--detay" ] && DETAY=1

run() {  # MN5'te doğrudan, başka yerde ssh ile
  if command -v bsc_acct >/dev/null 2>&1; then bash -lc "$1"
  else ssh -n -o BatchMode=yes -o ConnectTimeout=30 "$HOST" "$1"; fi
}

STRIP=$'s/\033\[[0-9;]*m//g'
ACCT=$(run 'bsc_acct' 2>/dev/null | sed "$STRIP")
[ -n "$ACCT" ] || { echo "HATA: bsc_acct okunamadi (baglanti? HOST=$HOST)"; exit 2; }
JOBS=$(run "sacct -u \$USER -S $SINCE -X -P -n --format=JobIDRaw,JobName,State,Elapsed,CPUTimeRAW,Partition" 2>/dev/null)
KUYRUK=$(run 'squeue -h -u $USER -o "%i|%T|%M|%C|%P"' 2>/dev/null)

BITIS=$(printf '%s\n' "$ACCT" | grep -i "Expiration Date" | sed 's/.*: *//' | tr -d ' \r')
ILERLEME=""
if [ -n "$BITIS" ]; then
  B=$(date -u -d "$BASLANGIC" +%s 2>/dev/null)
  S=$(date -u -d "$BITIS" +%s 2>/dev/null)
  N=$(date -u +%s)
  if [ -n "$B" ] && [ -n "$S" ] && [ "$S" -gt "$B" ]; then
    ILERLEME=$(awk -v b="$B" -v s="$S" -v n="$N" 'BEGIN { g = (n - b) / 86400; d = (s - b) / 86400; printf "%.1f|%.0f|%.0f", 100 * g / d, g, d }')
  fi
fi

awk -v since="$SINCE" -v cpg="$CORES_PER_GPU" -v detay="$DETAY" -v ilerleme="$ILERLEME" -v acct="$ACCT" -v jobs="$JOBS" -v kuyruk="$KUYRUK" '
function tr(x,  s) { s = sprintf("%.1f", x); sub(/\./, ",", s); return s }
function bin(x,  s, n, ip, dp, g) {  # binlik ayırıcı nokta, ondalık virgül
  s = sprintf("%.1f", x); n = index(s, "."); ip = substr(s, 1, n - 1); dp = substr(s, n + 1); g = ""
  while (length(ip) > 3) { g = "." substr(ip, length(ip) - 2) g; ip = substr(ip, 1, length(ip) - 3) }
  return ip g "," dp
}
BEGIN {
  n = split(acct, A, "\n")
  for (i = 1; i <= n; i++) {
    if (A[i] ~ /^Project:/) { p = A[i]; sub(/^Project: */, "", p); proje = p }
    if (A[i] ~ /Expiration Date/) { split(A[i], E, ":"); gsub(/ /, "", E[2]); bitis = E[2] }
    if (A[i] ~ /^Marenostrum5 (GPP|ACC)/) {
      split(A[i], F, /[ \t]+/); m = F[2]; t = F[3] + 0; gsub(/[()%]/, "", F[5]); kul = F[5] + 0
      toplam[m] = t * 1000; resmi[m] = kul * 1000
    }
    if (A[i] ~ /^Accounting updated/) { guncel = A[i]; sub(/^Accounting updated on */, "", guncel) }
  }
  n = split(jobs, J, "\n")
  for (i = 1; i <= n; i++) {
    if (J[i] == "") continue
    split(J[i], C, "|"); par = C[6]; ch = C[5] / 3600
    m = (par ~ /^acc/) ? "ACC" : ((par ~ /^gp/) ? "GPP" : "DIGER")
    anlik[m] += ch; sayi[m]++
    if (detay) satir[++ns] = sprintf("  %-12s %-16s %-10s %8s  %s ch", C[1], C[2], C[3], C[4], tr(ch))
  }
  n = split(kuyruk, Q, "\n")
  for (i = 1; i <= n; i++) if (Q[i] != "") { split(Q[i], C, "|"); if (C[2] == "RUNNING") kosan++; else bekleyen++ }

  printf "MareNostrum 5 kota\n"
  printf "Proje: %s\n", proje
  printf "Donem bitisi: %s | Resmi sayac guncellemesi: %s\n", bitis, guncel
  printf "Anlik dokum baslangici: %s | GPU karsiligi: %s cekirdek = 1 GPU\n\n", since, cpg
  printf "%-5s %13s %13s %13s %13s %12s %9s\n", "", "Toplam ch", "Resmi kull.", "Anlik kull.", "Kalan ch", "Kalan GPU-s", "Kalan"
  for (m = 1; m <= 2; m++) {
    mm = (m == 1) ? "ACC" : "GPP"
    if (!(mm in toplam)) continue
    kalan = toplam[mm] - anlik[mm]
    yuzde[mm] = 100 * kalan / toplam[mm]
    printf "%-5s %13s %13s %13s %13s %12s %8s%%\n", mm, bin(toplam[mm]), bin(resmi[mm]), bin(anlik[mm]), bin(kalan), bin(kalan / cpg), tr(yuzde[mm])
  }
  if (ilerleme != "") {
    split(ilerleme, P, "|")
    printf "\nDonem: %s gunun %s gunu gecti, sure kalani %%%s. Kota kalani ACC %%%s, GPP %%%s.\n", P[3], P[2], tr(100 - P[1]), tr(yuzde["ACC"]), tr(yuzde["GPP"])
    printf "Kota yuzdesi sure yuzdesinin uzerindeyse harcama plana gore geride, altindaysa hizli gidiyor.\n"
  }
  printf "\nIs sayisi (anlik dokumde): ACC %d, GPP %d. Kuyrukta: %d kosan, %d bekleyen.\n", sayi["ACC"], sayi["GPP"], kosan, bekleyen
  printf "Not: resmi sayac gunde bir guncellenir; kalan sutunu anlik dokume gore hesaplanir (ust sinir).\n"
  if (detay) { printf "\nIsler:\n"; for (i = 1; i <= ns; i++) print satir[i] }
}'
