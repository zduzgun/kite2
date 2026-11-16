# Plan 5 B4: pilot adım süresi ölçümü ve adım sayısı (16.11.2026)

Dondurulmuş protokol: `artifacts/20261116T121826Z_plan5_pilot_freeze_v2/protocol_freeze.json`
(SHA256 `e5513ce7da14516471aac0d99a8a6a607bd15d775140d1df68dbed49776f4b85`; MN5 kopyası aynı özet).
Kod: git HEAD `da9f487`, MN5'e `sync_to_mn5.sh code` ile eşitlendi (300 dosya, 6,0 MB).

## Ölçüm (MN5 ACC, `acc_debug`, 1 H100, iş 49108422_0)

Aynı düzen: `ft_pilot_array.slurm`, görev 0 (T1, lr 3e-5, EMA açık), çokluk 32, ısınma 1000, tohum 20261201,
`--steps 200`. Süre 4 dk 48 s, çıkış 0. `tools/ft_train.py` SHA256 `2e5f370d...`.

| Büyüklük | Değer |
|---|---|
| Ortanca adım süresi | **0,914 s** |
| p90 adım süresi | 1,157 s |
| Tamamlanan adım | 200/200 |
| OOM | 0 |
| Çerçeve hatası | 0 |
| Kayıp (ilk 40 ortanca / son 40 ortanca) | 0,12273 / 0,12342 |

Kayıp 200 adımda düşmedi; ısınma 1.000 adım olduğu için beklenen davranış. Bu ölçüm yalnız adım süresi içindir.

## Adım sayısı (dondurulmuş `train.steps_rule`)

`adım = min(floor(40 x 3600 / 0,914), 4 x 9337) = min(157549, 37348) = **37348**` (epoch sınırı bağladı).

Koşu başına tahmini süre 37348 x 0,914 s = **9,5 saat** (SLURM sınırı 24 saat, yeniden kuyruğa alma beklenmiyor).
Sekiz koşu toplam yaklaşık **76 GPU-saat**; protokol sınırı koşu başına 40 GPU-saat, pilot bütçesi 500 GPU-saat.

## Gönderim

`sbatch -A <hesap> -p acc -q acc_ehpc --array=0-7 --export=ALL,MN5ROOT=...,FREEZE=...,STEPS=37348,RUN=...,CACHE=...,CASES=...`
→ dizi işi **49109238_[0-7]**. Izgara (`grid-args` çıktısı) ADR-K2-18 ile birebir: görev 0-3 T1, 4-7 T2;
lr 3e-5 / 1e-4 / 3e-4 EMA açık, 1e-4 EMA kapalı.

MN5 yolları (kullanıcı adı ve proje kodu yazılmaz): kod `$MN5ROOT/KITE2`, önbellek
`$MN5ROOT/kite2_wsl/work/20261116T112949Z_ft_cache_mn5/cache`, vakalar
`$MN5ROOT/data/20261022T134919Z_train_prep/acik/cases`, çıktı `$MN5ROOT/runs/20261116T133500Z_plan5_pilot`.
