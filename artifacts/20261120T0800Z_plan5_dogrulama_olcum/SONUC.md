# Plan 5 B4 doğrulama koşusu: ölçüm sonucu (20.11.2026)

Koşu: T2, lr 3e-5, EMA açık, `--skip-spike 50`, 37.348 adım (iş 49183887 yerine acc_debug zinciri 49228434 ve 49258454).
Ölçüm: dondurulmuş `select` ölçümü, `val_ids_ok2.txt` 530 kompleks, sigma 0,5/2/8/32, n_noise 4, tohum 20261201 (iş 49260175).
Dev'e bakılmadı, bakış sayacı 0/12. Bu koşu pilot adayı değildir; seçim kuralı ve eşikler değişmedi.

| sigma | taban | görev 4 (pilot) | atlamalı koşu | atlamalı/taban |
|---|---|---|---|---|
| 0,5 | 0,3467 | 0,3715 | 0,3435 | -%0,9 |
| 2 | 0,2229 | 0,2584 | 0,2050 | -%8,1 |
| 8 | 0,1190 | 0,2427 | 0,1067 | -%10,3 |
| 32 | 0,0643 | 0,1493 | 0,0588 | -%8,5 |
| ortalama | 0,1882 | 0,2555 | 0,1785 | **-%5,2** |

Görev 4 tabana göre +%35,7; atlamalı koşu görev 4'e göre -%30,1. Seçim kuralının "tabandan iyi" koşulu sağlanıyor
(pilotta hiçbir aday sağlayamamıştı; en yakını +%0,97). Eğitim tamamlandı, çerçeve hatası 0, bellek hatası 0.

## Eğitim günlüğü

- Atlanan adım 16.532 (%44); uygulanan 20.816. Uygulanan adımlar: 1-9.336 arası 9.336 (hepsi), 9.337-18.672 arası 7.992,
  18.673-24.000 arası 3.309, 24.001-28.000 arası 167, 28.001'den sonra 12. Son uygulanan adım 35.860.
- Adım 24.000'den sonra neredeyse hiçbir adım uygulanmadı; eğitim kaybı (ham ağırlıkla) 0,12'den 0,29'a çıktı.
  Doğrulama ağırlığı EMA (decay 0,999) olduğu ve EMA yalnız uygulanan adımlarda güncellendiği için yaklaşık adım 24.000
  civarındaki sağlıklı duruma yakın kaldı. Bu açıklama bir hipotezdir, ham ağırlık ayrıca ölçülmedi.

## Sınırlar

- Yalnız doğrulama bölmesi; dev kapısı (>= 117) ölçülmedi. Ortalama ratio iyileşmesinin dev başarı sayısına karşılığı bilinmiyor.
- Sigma 0,5 iyileşmesi (-%0,9) küçük; ölçümün gürültü düzeyi (tekrar, başka tohum) bu koşu için ölçülmedi.
- Koşu pilot sonucu görüldükten sonra tasarlandı (post hoc). Aday olarak kullanılması yeni ADR ve dondurma ister.
- Ham `eval_T2_dogrulama.json` ve `train_report.json` aynı klasörde, yol bilgisi içerdiği için git'e eklenmez (ADR-K2-16).
