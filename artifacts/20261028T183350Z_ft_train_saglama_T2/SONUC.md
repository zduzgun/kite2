# Plan 5 A4: T2 formülasyonu sağlama koşusu (28.10.2026)

Amaç: T2 (temiz reseptör: yalnız ligand gürültülenir) eğitim yolunun da öğrendiğini göstermek. Bu bir EZBERLEME testidir
(4 eğitim kompleksi); genelleme kanıtı DEĞİLDİR ve hiçbir Plan 5 kapısında sayılmaz. Dev'e bakılmadı (sayaç 0).

## Koşu (`kanit/kosu.sh`)

T1 sağlamasıyla (`artifacts/20261028T163504Z_ft_train_saglama`) aynı ayar, yalnız formülasyon T2: 10gs, 13gs, 16pk, 1a0q;
120 adım, çokluk 4, `--lr 3e-4 --warmup 20 --no-ema`, tohum 20261201. Git c652acd, betik SHA256 `kanit/script_sha256.txt`.
Eğitim çıkış 0, bellek hatası 0, çerçeve hatası 0; 107 s, adım ortancası 0,86 s, PyTorch tepe belleği 6.452 MiB.
Ağırlıklar `~/kite2_wsl/work/20261028T183350Z_ft_train_saglama_T2/weights`, `state_dict.pt` SHA256 765010ae...f0f7.
Eğitim kaybı (yalnız bilgi): ilk 24 adım ortancası 0,197, son 24 adım 0,099.

## Asıl ölçü: sabit gürültülü gürültü giderme hatası, T2 ile (`eval_T2_base_T1_T2.json`)

Aynı 4 kompleks, 8 gürültü örneği, atom başına RMS hata (Å); parantez içinde çıktı/girdi oranı. T1 sütunu Görev 2'deki T1
sağlama ağırlığıdır (983d996f...), burada T2 koşulunda ölçüldü.

| sigma | girdi | taban | T1 sağlaması | T2 sağlaması |
|---|---|---|---|---|
| 0,5 | 0,864 | 0,351 (0,41) | 0,351 (0,41) | 0,374 (0,43) |
| 2 | 3,425 | 1,024 (0,30) | 0,600 (0,18) | 0,618 (0,18) |
| 8 | 14,013 | 1,981 (0,14) | 0,805 (0,06) | 0,907 (0,06) |
| 32 | 55,096 | 3,621 (0,07) | 0,963 (0,02) | 1,082 (0,02) |

- T2 döngüsü öğreniyor: büyük sigmada hata tabana göre %70'e kadar düşüyor. Mekanik denetim geçti.
- σ 0,5'te T2 sağlaması tabandan biraz kötü (0,374 ve 0,351); T1 sağlaması değiştirmiyor. Tek koşu, 4 kompleks: yorum yapılmaz.
- T1 ağırlığı T2 koşulunda T2 ağırlığından iyi çıktı. Ezberleme koşusunda bu bir formülasyon seçimi kanıtı değildir; T1 ve T2
  pilotta, dondurulmuş seçim kuralıyla karşılaştırılır.

## Not: adım süresi

Bu koşuda adım ortancası 0,86 s. Görev 2'deki aynı ayarlı T1 sağlaması 120 adımda 1.530 s sürmüştü (o sırada CPU'da başka
denetim koşuyordu); fark açıklanmadı. Devir belgesindeki "yaklaşık 3,4 s/adım" bu ölçümle güncellenir (dizüstü, çokluk 4,
EMA yok ya da CPU'da, bellek taşması yokken 0,9 ile 1,1 s).
