# Plan 5 B4 tanı 2: kısa donuk koşu (22.11.2026)

Ön kayıt: `ONKAYIT.md` (koşudan ve ölçümden önce yazıldı, itildi: dc5e368). Kullanıcı kararı: "Kısa donuk koşu".
Bu koşu pilot adayı değildir. Dondurulmuş pilot kuralı, eşikler ve aday değişmedi; dev'e bakılmadı, bakış sayacı 1/12'de kaldı.

Ayar: T2, lr 3e-5, ısınma 1.000, çarpanlık 32, EMA 0,999, tohum 20261201, **8.000 adım**, `--freeze-massive` AÇIK, `--skip-spike 0`, `train_ids_ok2.txt` (9.337 vaka), kod git_head `4d337ddc`.
Bu, ADR-K2-19 adayıyla aynı ayarın (37.348 adım) ilk 8.000 adımıdır, yalnız atlama kapalı ve donma açık. lr ısınmadan sonra 50.000. adıma kadar sabittir.

Eğitim: iş 49314986 (acc_ehpc, 40 dakikalık sınırlı dört parça; `--resume` adım 1.844, 3.600 ve 5.939'dan sürdü), COMPLETED, çıkış 0, 8.000 adım, OOM 0, çerçeve hatası 0, ortanca 0,819 sn/adım, donmuş öğelerde en büyük değişim 9,4e-6.
Ölçüm: iş 49317582 (acc_ehpc, 21 dk 54 sn, çıkış 0), `ft_eval.py` SHA256 `1438c7dc4f7dbcda601f07ef8b7b723eb3b06033dab8f9a06bab90bf74a4a77f` (önceki ölçümlerle aynı), `val_ids_ok2.txt` 530 kompleks, atlanan 0, sigma 0,5/2/8/32, n_noise 4, formülasyon T2, üç ölçüm tohumu, EMA ağırlığı (8.000. adım).

## Sonuç: tabandan iyi, her tohumda ve her sigmada

Ortalama çıktı/girdi oranı (düşük iyi), tohum 20261201:

| sigma | taban | kısa donuk 8.000 | fark |
|---|---|---|---|
| 0,5 | 0,3467 | 0,3392 | -%2,2 |
| 2 | 0,2229 | 0,2048 | -%8,1 |
| 8 | 0,1190 | 0,1080 | -%9,2 |
| 32 | 0,0643 | 0,0580 | -%9,7 |
| ortalama | 0,1882 | 0,1775 | **-%5,7** |

Üç ölçüm tohumunda (20261201 / 202 / 203): **-%5,7 / -%6,0 / -%5,4**. Dört sigmanın hepsinde ve her tohumda taban aşıldı.

Aynı tohumda diğer koşular (`donuk_kisa_karsilastir_cikti.txt`):

| koşu | ortalama oran | tabana göre |
|---|---|---|
| taban | 0,1882 | 0 |
| **kısa donuk, lr 3e-5, 8.000 adım** | **0,1775** | **-%5,7** |
| atlamalı aday, lr 3e-5, 37.348 adım, donmasız | 0,1785 | -%5,2 |
| donuk, lr 3e-4, 3.600 adım | 0,2102 | +%11,7 |
| donmasız kontrol, lr 3e-4, 3.600 adım | 0,4988 | +%165,0 |
| pilot görev 4, lr 3e-5, 37.348 adım, donmasız | 0,2555 | +%35,7 |

## Ön kaydın yorum kuralı (yeni eşik yok)

Ortalama oran tabandan düşük: aday ayarda donmuş eğitim erken aşamada (8.000. adım) tabandan iyi. Tam ölçekli donuk adayın (37.348 adım, yeni ADR ve pilotun kalan tek dev bakışı) bir önkoşulu görünür; karar kullanıcıdadır.
Bu bir önkoşuldur, gerekçe değildir. Aşağıdaki sınırlar ve patlama dalgası bu önkoşulun neyi göstermediğini belirler.

## Beklenmeyen bulgu: donmaya rağmen bir patlama dalgası (`donuk_kisa_kayip.py`)

- `train_report.json` içindeki `n_spike 0` yanıltıcıdır: bu sayı yalnız `--skip-spike` ile atlanan adımları sayar (`ft_train.py`: `atlandi = a.skip_spike > 0 and ...`), atlama kapalıyken hep 0 çıkar. Gerçek sayı günlükten okunur.
- Günlükte tam gradyan normu 100'ü aşan **29 adım** var, hepsi adım **6.367 ile 6.479** arasında (en büyük tam norm 785,9). Donmadan sonraki (güncellemeye giren, kırpmadan önceki) norm 21 adımda 100'ü aştı (en büyük 485,0; patlama adımlarında ortanca 126,3). Patlama adımlarında donmuş sonrası/tam norm oranı ortancası 0,69 (patlamadan önce 0,78): patlayan gradyanın büyük kısmı donmuş kanallardan gelmiyor.
- Dalga kendiliğinden söndü: adım 6.480'den 8.000'e patlama yok. Adım 6.367-6.900 ortanca kayıp 0,1116, aynı veri sırasındaki donmasız görev 4'te 0,1105. Adım 5.501-6.500, 6.501-7.500 ve 7.501-8.000 pencerelerinde ortanca kayıp bu koşuda 0,1101 / 0,1144 / 0,1114, görev 4'te 0,1098 / 0,1138 / 0,1103 (fark %1 içinde).
- Aynı veri sırası ve sigma (8.000 adımın hepsinde eşleşti) ile donmasız görev 4'te ilk 8.000 adımda patlama yok (en büyük tam norm 17,2; aynı 6.367-6.479 penceresinde 10,2). Görev 4'ün ilk patlaması adım 11.525'te, 37.348 adımda toplam 3.440 patlama.
- Yani önceki "donma patlamayı 81'den 0'a indirdi" sonucu lr 3e-4 ve 3.600 adım için doğru kalır, ama **lr 3e-5'te donma patlamayı tümüyle önlemiyor**. Bu dalganın donmadan kaynaklanıp kaynaklanmadığı ayrılamaz: iki koşunun ağırlık yörüngeleri farklı, tek koşu, tek tohum.

## Sınırlar ve bu koşunun göstermedikleri

- **Dev kapısı ölçülmedi.** Doğrulama bölmesi bir vekildir. Aynı vekilde -%5,2 veren atlamalı aday dev'de 115/228 aldı (kapı 117, F2c 111, McNemar p = 0,644, fark gürültüden ayrılmıyor; `artifacts/20261120T103407Z_plan5_dev_bakis1/SONUC.md`). Plan 4'te de eğitim CV'sindeki kazanç dev'e taşınmamıştı. Yani -%5,7 vekil kazancının kapıya (117) karşılık gelmesi gerekmez; bu koşu dev'de 117'yi öngörmez.
- **Atlamalı 37k adayıyla fark yok.** 8.000 adımda ulaşılan -%5,7, 37.348 adımlık atlamalı adayın -%5,2'sine denk. Bu ölçümden uzun eğitimin ek kazanç getireceği çıkmaz (yorum, doğrulanmadı).
- **Tam ölçekli rejim sınanmadı.** Donmasız görev 4 adım 11.525'ten sonra patlama rejimine girdi ve +%35,7'de bitti. Donuk koşunun adım 8.000 sonrasında (özellikle 11.000 ve sonrası) ne yapacağı bu koşudan bilinmiyor; adım 6.367'deki dalganın yinelenip yinelenmeyeceği de.
- Donmanın aday ayarda kalite etkisi ayrılamadı: 8.000. adımda donmasız ölçüm yok (görev 4'ün kontrol noktası kaydedilmemişti), 8.000 adımda donmasız eşi patlamasızdı.
- Tek koşu, tek eğitim tohumu, tek formülasyon (T2). Ölçüm tohumları yalnız ölçüm gürültüsünü kapsar, eğitim gürültüsünü değil.
- Ham ölçüm, günlükler ve makbuzlar `ham/` altında (yol ve ana makine bilgisi içerdiği için git'e eklenmez, ADR-K2-16).

Dosyalar: `ONKAYIT.md`, `donuk_kisa_karsilastir.py` + `_cikti.txt` (ölçüm), `donuk_kisa_kayip.py` + `_cikti.txt` (eğitim günlüğü ve patlama dalgası).
