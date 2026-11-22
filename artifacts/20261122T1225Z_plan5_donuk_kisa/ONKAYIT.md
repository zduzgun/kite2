# Plan 5 B4 tanı 2: kısa donuk koşu, ön kayıt (22.11.2026)

Bu belge koşudan ve ölçümden ÖNCE yazıldı ve itildi. Kullanıcı kararı: "Kısa donuk koşu" (bölüm E'nin sıradaki adımı (b)).
Bu koşu pilot adayı değildir. Dondurulmuş pilot kuralı, eşikler ve aday değişmez; dev'e bakılmaz, bakış sayacı 1/12'de kalır.

## Amaç

Aday ayarda (T2, lr 3e-5) `--freeze-massive` açıkken, 8.000 adım sonunda EMA ağırlığının doğrulama bölmesinde tabandan iyi olup olmadığını erken görmek.
Önceki bulgular: donmasız kontrol 3.600 adımda +%165 (çöküş), donuk lr 3e-4 3.600 adımda +%11,7. Aday ayarda donmanın etkisi hiç ölçülmedi.

## Ayar

- Formülasyon T2, lr 3e-5, ısınma 1.000, çarpanlık 32, EMA 0,999, tohum 20261201, **8.000 adım**, `--freeze-massive` AÇIK, `--skip-spike 0`.
- Veri: `train_ids_ok2.txt` (9.337 vaka), aynı hedefler ve önbellek; kod git_head `4d337ddc` (`ft_train.py` değişmedi).
- Çizelge: lr ısınmadan sonra 50.000. adıma kadar sabit (`lr_start_decay_after_n_steps` 50.000, MN5'teki `hparams.pt` okundu). Kontrol koşusu pilot görev 6'nın ilk 3.600 adımıyla bit düzeyinde aynı çıktı; yani toplam adım sayısı ilk adımları etkilemiyor.
  Sonuç: bu koşu, aynı ayardaki 37.348 adımlık bir koşunun ilk 8.000 adımıdır ve `last.pt` kontrol noktasından sürdürülebilir (sürdürme ayrı karardır).
- Atlama (`--skip-spike`) kapalı: yalnız donmanın etkisi ölçülür. Donuk koşuda patlama beklenmiyor; olursa eğitim raporundaki sayı ve günlük gösterir.
- Yürütme: acc_ehpc, 40 dakikalık sınırlı parçalar (`LIMIT_MIN=34`, `--resume`, SIGUSR1 ve yeniden kuyruğa alma), 8.000 adım için yaklaşık 4 parça beklenir (~0,85 sn/adım).

## Ölçüm (koşudan sonra)

Donuk lr 3e-4 ve kontrolle aynı düzenek: `val_ids_ok2.txt` 530 kompleks, sigma 0,5/2/8/32, n_noise 4, formülasyon T2, üç ölçüm tohumu (20261201/202/203), `tools/mn5/ft_eval_batch.slurm`, EMA ağırlığı (8.000. adım).

## Başvuru noktaları (sonuçtan önce)

Tabana göre ortalama çıktı/girdi oranı farkı (T2 tabanı 0,1882, düşük iyi):

| koşu | ayar | fark |
|---|---|---|
| donuk | lr 3e-4, 3.600 adım, donmuş | +%11,7 |
| kontrol | lr 3e-4, 3.600 adım, donmasız | +%165 |
| atlamalı aday | lr 3e-5, 37.348 adım, donmasız, skip-spike 50 | -%5,2 |
| pilot görev 4 | lr 3e-5, 37.348 adım, donmasız | +%35,7 |

## Yorum kuralı (önceden; yeni eşik değildir)

- Ortalama oran tabandan **düşükse**: aday ayarda donmuş eğitim erken aşamada tabandan iyi. Tam ölçekli donuk adayın (37.348 adım, yeni ADR ve kalan tek dev bakışı) önkoşulu görünür; karar yine kullanıcıdadır.
- Ortalama oran tabandan **yüksekse**: tam ölçekli donuk aday bu kanıtla gerekçelendirilemez; karar kullanıcıya döner.
- Her iki durumda sonuç doğrulama bölmesinde bir erken kesittir, dev kapısı değildir; tek koşu ve tek eğitim tohumuna dayanır.

Maliyet: yaklaşık 1,9 GPU-saat eğitim (8.000 adım x ~0,85 sn) ve yaklaşık 0,6 GPU-saat ölçüm.
