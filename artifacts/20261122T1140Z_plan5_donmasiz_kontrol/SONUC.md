# Plan 5 B4 tanı 2: donmasız eşleşik kontrol (22.11.2026)

Amaç: donuk koşunun (T2, lr 3e-4, 3.600 adım, `--freeze-massive`) doğrulama kalitesi tabandan +%11,7 kötü çıkmıştı (`artifacts/20261120T1830Z_plan5_donuk_olcum/SONUC.md`).
Donmanın kalite bedelini lr 3e-4 ve kısa koşu etkisinden ayırmak için aynı eğitim donmasız koşuldu.

Kontrol: T2, lr 3e-4, ısınma 1.000, çarpanlık 32, EMA 0,999, tohum 20261201, 3.600 adım, `--skip-spike 0`, `--freeze-massive` KAPALI.
Donuk koşuyla ve pilot görev 6'yla aynı kod, veri, sıra ve gürültü. Dev'e bakılmadı, bakış sayacı 1/12'de kaldı. Kural, eşik ve aday değişmedi.

Eğitim: iş 49310370 (acc_ehpc, 40 dakikalık sınırlı üç parça; `--resume` ile adım 1.657 ve 3.280'den sürdü), COMPLETED, çıkış 0, OOM 0, çerçeve hatası 0.
Ölçüm: iş 49314449 (acc_ehpc, 34 dk 23 sn, çıkış 0), `ft_eval.py` SHA256 `1438c7dc4f7dbcda601f07ef8b7b723eb3b06033dab8f9a06bab90bf74a4a77f` (donuk koşunun ölçümündeki makbuzla aynı), kod git_head `4d337ddc`.
Ölçüm düzeneği donuk koşununkiyle aynı: `val_ids_ok2.txt` 530 kompleks, atlanan 0, sigma 0,5/2/8/32, n_noise 4, formülasyon T2, üç ölçüm tohumu.

## Sonuç: donmasız kontrol tabandan çok kötü, donuk koşudan 2,4 kat kötü

Ortalama çıktı/girdi oranı (düşük iyi), tohum 20261201:

| sigma | taban | donuk 3.600 | kontrol 3.600 (donmasız) | donuk/taban | kontrol/taban |
|---|---|---|---|---|---|
| 0,5 | 0,3467 | 0,3887 | 0,7663 | +%12,1 | +%121,0 |
| 2 | 0,2229 | 0,2658 | 0,7358 | +%19,2 | +%230,1 |
| 8 | 0,1190 | 0,1227 | 0,3235 | +%3,2 | +%171,9 |
| 32 | 0,0643 | 0,0633 | 0,1695 | -%1,4 | +%163,7 |
| ortalama | 0,1882 | 0,2102 | 0,4988 | **+%11,7** | **+%165,0** |

Üç ölçüm tohumunda (20261201 / 202 / 203): donuk +%11,7 / +%11,0 / +%11,4; kontrol +%165,0 / +%163,9 / +%164,9; kontrol/donuk 2,37 / 2,38 / 2,38 kat.
Kontrol her tohumda ve dört sigmanın hepsinde tabandan kötü; donuk her tohumda kontrolden iyi.

Aynı tohumda diğer koşular: atlamalı koşu (T2, lr 3e-5, 37.348 adım) 0,1785 (-%5,2), pilot görev 6 (aynı ayar, 37.348 adım) 0,1931 (+%2,6). Süre farkı var, doğrudan karşılaştırma değildir.

## Eğitim: kontrol, pilot görev 6'nın ilk 3.600 adımıyla bit düzeyinde aynı (`kontrol_kayip.py`)

- Her adımda kompleks, sigma ve kayıp aynı: 3.600 adımın hepsinde göreli kayıp farkı 0 (üç parçalı, yeniden kuyruğa alınan koşuda bile).
  Yani `--resume` bu koşuda sonucu bozmadı ve pilot görev 6'nın 3.600. adımdaki durumu (o koşuda hiç kaydedilmemişti) ölçülmüş oldu.
- Patlama (tam gradyan norm > 100): kontrol 81 (ilk adım 1.471), pilot görev 6 81 (aynı adımlar), donuk 0.
- Ortanca kayıp: adım 1-200 için 0,123 (üç kolda aynı). Adım 3.001-3.600 aralığında kontrol 0,570, donuk 0,178. Son 720 adım: kontrol 0,616, donuk 0,180.
  Tam gradyanın en büyük değeri kontrolde 22.563.
- Donmasız koşuda kayıp adım 2.001-2.500'de 0,191, adım 2.501-3.000'de 0,275 (63 patlama), adım 3.001-3.600'de 0,570 (5 patlama).

## Yorum ve sınırlar

- **Donma bu ayarda kalite kaybettirmiyor; çöküşü önlüyor.** Donmasız eşleşik koşu 3.600. adımda tabandan +%165 kötü, donuk koşu +%11,7. Aynı veri, aynı gürültü, tek fark donma.
  Önceki soru ("donmanın kalite bedeli") bu ayarda şöyle kapanıyor: donmasız referans çökmüş durumda, yani donmanın bedeli ölçülebilir bir kayıp değil, kazanç.
- **Donuk koşudaki kalan +%11,7'nin nedeni hâlâ ayrılmadı.** Kararlı donmasız bir referans bu ayarda yok (lr 3e-4'te donmasız koşu çöküyor). lr 3e-4, kısa koşu (~0,39 epoch) ve olası donma etkisi ayrılamaz.
- **Kontrol, kayıp yükselirken alınmış bir kesittir.** Bu koşu 37.348 adıma sürdüğünde (pilot görev 6) +%2,6'da bitti; patlamalar ilk 6.000 adımdan sonra neredeyse hiç görülmedi (`TANI2.md` bölüm 2). +%165, koşunun 3.600. adımındaki durum, sonu değil.
- Tek koşu, tek eğitim tohumu, tek formülasyon (T2), lr 3e-4, 3.600 adım. Aday ayarda (T2, lr 3e-5, 37.348 adım) donmanın etkisi ölçülmedi.
- Doğrulama bölmesi sonucu dev kapısı değildir; kapı ölçülmedi.
- Ham ölçüm ve eğitim günlükleri ile makbuzlar `ham/` altında (yol ve ana makine bilgisi içerdiği için git'e eklenmez, ADR-K2-16).

Dosyalar: `kontrol_karsilastir.py` + `_cikti.txt` (ölçüm karşılaştırması), `kontrol_kayip.py` + `_cikti.txt` (eğitim günlüğü karşılaştırması).
