# Plan 5 B4: pilot seçimi (dev'e bakılmadan) — 18.11.2026

Dondurulmuş protokol: `artifacts/20261116T121826Z_plan5_pilot_freeze_v2/protocol_freeze.json`
(SHA256 `e5513ce7da14516471aac0d99a8a6a607bd15d775140d1df68dbed49776f4b85`).
Kod: MN5 SYNC.json `ed10f2b`. Değerlendirme aracı `tools/ft_eval.py`, kural `SELECT`.

**Sonuç: iki formülasyonda da aday kalmadı. Dondurulmuş kurala göre pilot GEÇMEDİ ve dev'e BAKILMADI.**
Dev bakış sayacı 0/12 olarak duruyor.

## Eğitim (8 koşu, 16-17.11.2026)

Dizi işi 49109238_[0-7], hepsi COMPLETED, çıkış 0. Koşu başına 37.348/37.348 adım,
OOM 0, çerçeve hatası 0. Süre 8 sa 53 dk (görev 4: 9 sa 09 dk), toplam ≈71 GPU-saat.

| Görev | Form | lr | EMA | s/adım | Kayıp ilk/son ortanca | GPU tepe |
|---|---|---|---|---|---|---|
| 0 | T1 | 3e-5 | açık | 0,796 | 0,1293 / 0,1056 | 9.720 MiB |
| 1 | T1 | 1e-4 | açık | 0,809 | 0,1503 / 0,1295 | 9.720 |
| 2 | T1 | 3e-4 | açık | 0,812 | 0,1921 / 0,1585 | 9.720 |
| 3 | T1 | 1e-4 | kapalı | 0,812 | 0,1503 / 0,1295 | 8.613 |
| 4 | T2 | 3e-5 | açık | 0,837 | 0,1180 / **0,2312** | 9.720 |
| 5 | T2 | 1e-4 | açık | 0,806 | 0,1374 / 0,1202 | 9.720 |
| 6 | T2 | 3e-4 | açık | 0,815 | 0,2296 / 0,1269 | 9.720 |
| 7 | T2 | 1e-4 | kapalı | 0,804 | 0,1374 / 0,1202 | 8.613 |

EMA açık ve kapalı çiftlerin (1-3 ve 5-7) eğitim kayıpları birebir aynı: EMA ayrı bir gölge kopya,
optimizasyon yörüngesini değiştirmiyor. Beklenen davranış ve tutarlılık kontrolü.

## Değerlendirme (doğrulama bölmesi)

`val_ids_ok2.txt`, 530 kompleks, hepsi işlendi, atlanan 0. Sigma 0,5/2/8/32, n_noise 4, tohum 20261201.
İşler: 49132615_[0-1] (`acc_ehpc`) ve 49172925 (`acc_debug`, `tools/mn5/ft_eval_batch.slurm`).
Kuyruk değişikliği yalnız zamanlamadır; ölçüm dondurulmuş kuralın aynısıdır.

Çıktı/girdi oranı (küçük iyi), sigma başına ve ortalama:

| Form | Ağırlık | 0,5 | 2 | 8 | 32 | Ortalama | Tabana göre |
|---|---|---|---|---|---|---|---|
| T1 | taban | 0,3496 | 0,2275 | 0,1219 | 0,0653 | **0,1911** | — |
| T1 | görev 0 (3e-5, EMA) | 0,3590 | 0,2289 | 0,1228 | 0,0610 | 0,1929 | +0,97% |
| T1 | görev 1 (1e-4, EMA) | 0,3631 | 0,2305 | 0,1239 | 0,0619 | 0,1949 | +1,98% |
| T1 | görev 2 (3e-4, EMA) | 0,3810 | 0,2469 | 0,1334 | 0,0773 | 0,2096 | +9,71% |
| T1 | görev 3 (1e-4, EMA yok) | 0,3783 | 0,2414 | 0,1284 | 0,0630 | 0,2028 | +6,12% |
| T2 | taban | 0,3467 | 0,2229 | 0,1190 | 0,0643 | **0,1882** | — |
| T2 | görev 4 (3e-5, EMA) | 0,3715 | 0,2584 | 0,2427 | 0,1493 | 0,2555 | +35,74% |
| T2 | görev 5 (1e-4, EMA) | 0,3620 | 0,2176 | 0,1218 | 0,0702 | 0,1929 | +2,50% |
| T2 | görev 6 (3e-4, EMA) | 0,3717 | 0,2228 | 0,1152 | 0,0626 | 0,1931 | +2,59% |
| T2 | görev 7 (1e-4, EMA yok) | 0,3742 | 0,2295 | 0,1245 | 0,0692 | 0,1993 | +5,91% |

Sekiz adayın hepsi `BROKEN` listesinin son maddesiyle elendi: "doğrulama skoru tabanın skorundan küçük değil".
Eğitim tarafında bozukluk yok (adımlar tam, kayıp sonlu, çerçeve hatası 0, atlanan kompleks 0).
`select_T1.json` ve `select_T2.json` içinde `selected: null`.

## Okuma

Bozulma tek düze değil, sigmaya bağlı. Küçük sigmada (0,5) sekiz ayarın hepsi tabandan kötü;
büyük sigmada bazı ayarlar tabandan iyi (görev 0 sigma 32'de 0,0610 < 0,0653; görev 6 sigma 8'de
0,1152 < 0,1190 ve sigma 32'de 0,0626 < 0,0643). Ortalama eşit ağırlıklı olduğu ve en büyük terim
sigma 0,5 olduğu için toplam skoru ince ölçek belirliyor. Yani ince ayar kaba gürültü gidermeyi
az da olsa iyileştirirken ince gürültü gidermeyi bozuyor.

Öğrenme hızı büyüdükçe bozulma artıyor (T1: +0,97% → +1,98% → +9,71%). EMA kapatmak her iki
formülasyonda da kötüleştiriyor (görev 1'e karşı 3, görev 5'e karşı 7). Görev 4 tek sapan koşu:
eğitim kaybı yükselmişti, doğrulamada da +35,74% ile en kötüsü.

Eğitim kaybının çoğu koşuda düşmesine karşın doğrulamada kazanç olmaması, modelin eğitim
bölmesine uyduğunu ama bunun tutulan bölmeye taşınmadığını gösteriyor.

## Durum

Dondurulmuş kural: "Seçimde iki formülasyon da elenirse dev'e bakılmaz ve pilot geçmemiş sayılır."
Bu noktada DURULUR ve kullanıcıyla konuşulur. Eşikler ve kurallar sonuca bakılarak değiştirilmez.

MN5 yolları (kullanıcı adı ve proje kodu yazılmaz): pilot `$MN5ROOT/runs/20261116T133500Z_plan5_pilot`,
seçim `$MN5ROOT/runs/20261117T000500Z_plan5_select`. Ham JSON'lar bu klasörün `eval/` ve
`train_report/` altında, git'e eklenmez (ADR-K2-16).
