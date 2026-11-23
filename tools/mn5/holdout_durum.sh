#!/usr/bin/env bash
# Nihai küme MN5 koşusunun durumu (salt okuma; WSL'den: bash tools/mn5/holdout_durum.sh [damga]). İş göndermez, dosya silmez.
# Gösterir: kuyruk, iş durumları (sacct), parça başına biten görev sayısı, durum sayıları, ön denetim sonucu.
set -uo pipefail
STAMP="${1:-20261123T2336Z}"
ssh -o BatchMode=yes -o ConnectTimeout=25 mn5 "STAMP=$STAMP bash -s" <<'EOF' 2>&1 | grep -v '^load bsc'
G=$(id -Gn | tr " " "\n" | grep -E "^[a-z]{4}[0-9]+$" | head -1)
R=/gpfs/scratch/$G/$USER/kite2
OUT=$R/kite2_wsl/work/${STAMP}_holdout_mn5
echo "== kuyruk"; squeue -u "$USER" -o "%i %j %T %M %l %R" | head -25
echo "== sacct (son 2 gun)"; sacct -u "$USER" -S now-2days -X -n -o JobID%16,JobName%16,State%12,Elapsed,ExitCode,NodeList | grep -E "kite2_ho" | head -25
echo "== on denetim ciktilari"; for f in $R/KITE2/logs/kite2_holdout_*.out; do [ -f "$f" ] && { echo "-- $f"; grep -E "on denetim|E_ON_DENETIM|E_DONDURMA|E_WEIGHT|OZET|E_ORTAM|== bitti" "$f" | tail -4; }; done 2>/dev/null | head -60
echo "== parca ilerlemesi (biten gorev / 3549 girdili+girdisiz)"
tot=0
for k in 0 1 2 3 4 5 6 7 8 9; do
  d=$OUT/shard_$k
  n=$(ls $d/runs/*/result.json 2>/dev/null | wc -l)
  tot=$((tot+n))
  st=$(cat $d/runs/*/result.json 2>/dev/null | grep -o '"status": *"[A-Z_a-z]*"' | sort | uniq -c | tr '\n' ' ')
  echo "parca $k: $n gorev bitti | $st"
done
echo "toplam biten gorev: $tot / 3852"
EOF
