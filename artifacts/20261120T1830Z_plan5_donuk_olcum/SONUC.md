# Plan 5 B4 tanı 2: donuk koşunun doğrulama kalitesi (20.11.2026)

Ölçülen ağırlık: donuk koşunun EMA ağırlığı (T2, lr 3e-4, 3.600 adım, `--freeze-massive`, iş 49274594; kayıt
`artifacts/20261120T150000Z_plan5_tani2/TANI2.md` bölüm 10).
Ölçüm: dondurulmuş `select` ölçümü, `val_ids_ok2.txt` 530 kompleks, atlanan 0, sigma 0,5/2/8/32, n_noise 4, formülasyon T2.
İş 49279459 (acc_debug, 21 dk 54 sn, çıkış 0), `ft_eval.py` SHA256 `1438c7dc4f7dbcda601f07ef8b7b723eb3b06033dab8f9a06bab90bf74a4a77f`
(atlamalı koşunun ölçümündeki makbuzla aynı).
Dev'e bakılmadı, bakış sayacı 1/12'de kaldı. Bu koşu pilot adayı değildir; kural, eşik ve aday değişmedi.

## Sonuç: donuk koşu tabandan KÖTÜ (+%11,7), kararlı olmasına rağmen

Ortalama çıktı/girdi oranı (düşük iyi), tohum 20261201 (dondurulmuş ölçüm):

| sigma | taban | donuk 3.600 | fark |
|---|---|---|---|
| 0,5 | 0,3467 | 0,3887 | +%12,1 |
| 2 | 0,2229 | 0,2658 | +%19,2 |
| 8 | 0,1190 | 0,1227 | +%3,2 |
| 32 | 0,0643 | 0,0633 | -%1,4 |
| ortalama | 0,1882 | 0,2102 | **+%11,7** |

Ölçüm gürültüsü kontrolü (aynı 530 kompleks, iki ek ölçüm tohumu): fark +%11,7 / +%11,0 / +%11,4 (tohum 20261201 / 202 / 203).
Her tohumda: sigma 0,5 tabandan +%11,6 ile +%12,1 kötü; sigma 2 +%19,1 ile +%19,2 kötü; sigma 8 +%2,3 ile +%3,2 kötü; yalnız sigma 32 tabandan iyi (-%1,4 ile -%3,6).
Seçim kuralının "tabandan iyi" koşulu sağlanmıyor.

Aynı ölçümle diğer koşular (tohum 20261201, tabana göre ortalama oran):

| koşu | ayar | fark |
|---|---|---|
| atlamalı koşu (ADR-K2-19 adayı) | T2, lr 3e-5, EMA, skip-spike 50, 37.348 adım | -%5,2 |
| görev 5 | T2, lr 3e-4 (pilot) | +%2,5 |
| görev 6 | T2, lr 3e-4, EMA (pilot; donuk koşunun donmamış karşılığı) | +%2,6 |
| görev 7 | T2, lr 3e-4 (pilot) | +%5,9 |
| görev 4 | T2, lr 3e-5, EMA (pilot) | +%35,7 |
| **donuk 3.600 adım** | T2, lr 3e-4, EMA, `--freeze-massive` | **+%11,7** |

Süre farkına dikkat: pilot koşular 37.348 adım, donuk koşu 3.600 adım (yaklaşık 0,39 epoch). Doğrudan karşılaştırma değildir.

## Eğitim kaybı eşleşik karşılaştırması (`froz_kayip.py`)

Donuk koşu ile pilot görev 6'nın ilk 3.600 adımı aynı kompleks ve aynı sigmayı görüyor (adım adım eşleşik).

- Adım 1-1.000: ortanca kayıp kontrolde 0,1484, donukta 0,1460; eşleşik oran 1,000 ile 0,970. Kontrol bu aralıkta patlamadı (ilk patlama adım 1.471).
  Yani donma erken öğrenmeyi belirgin değiştirmedi.
- Her iki kolda da ortanca kayıp 0,123 (ilk 200 adım) değerinden adım 501-1.000'de 0,16'ya çıkıyor, patlama olmadan. Donuk koşuda son 720 adımın
  ortancası 0,180, son 200 adımın 0,192; başlangıca göre yaklaşık +%46 ile +%56.
- Bu artış doğrulama bulgusuyla uyumlu (taban benzeri kayıptan uzaklaşma). Patlamalara bağlı değil, çünkü donuk kolda patlama yok ve kontrolde de ilk
  1.000 adımda aynı yükseliş var.

## Yorum ve sınırlar

- Kararlılık gerekli ama yeterli değil. Donma patlamayı kaldırdı (81 -> 0), fakat bu ayarda model doğrulamada tabandan iyi olmadı.
- Bu ölçüm donmanın kalite bedelini AYIRAMAZ: 3.600. adımdaki donmasız ağırlık kaydedilmedi (yalnız son kontrol noktası var), yani aynı adımda
  donmasız bir karşılaştırma yok. Yalnız erken eğitim kaybı eşleşikti ve donmayla belirgin farklılaşmadı.
- Olası ama SINANMAMIŞ açıklama: lr 3e-4, aday ayarın (3e-5) on katı; kayıp yükselişi ısınma sırasında (lr 3e-4'e çıkarken) başlıyor. Bu varsayım
  bu ölçümle doğrulanmadı ve çürütülmedi.
- Tek koşu, tek eğitim tohumu, yalnız T2 lr 3e-4, 3.600 adım, tek kompleks kümesi. Aday ayarda (T2, lr 3e-5, 37.348 adım) donmanın etkisi ölçülmedi.
- Doğrulama bölmesi sonucu dev kapısı değildir; kapı ölçülmedi.
- Ham ölçüm dosyaları ve makbuzlar `ham/` altında (yol ve ana makine bilgisi içerdiği için git'e eklenmez, ADR-K2-16).

Dosyalar: `froz_karsilastir.py` + `_cikti.txt` (ölçüm karşılaştırması), `froz_kayip.py` + `_cikti.txt` (eğitim kaybı).
