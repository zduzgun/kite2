# Plan 5 B4 tanı: pilot neden geçmedi? (18.11.2026)

Girdi: 8 pilot koşusunun eğitim günlükleri (`train_log.jsonl`, adım başına kayıp, gradyan normu, sigma
ortancası, kompleks kimliği) ve seçim ölçümleri (`artifacts/20261117T000500Z_plan5_select/eval/*.json`).
Araç `tani.py`, ham çıktı `tani_cikti.txt`. **GPU kullanılmadı, yeni koşu başlatılmadı, dev'e bakılmadı,
dondurulmuş protokole dokunulmadı.** Bakış sayacı 0/12.

## Kısa cevap

Birincil neden ölçüt ya da kayıp tanımı değil, **optimizasyon kararsızlığı**. Sekiz koşudan yalnız biri
(görev 0) gradyan patlaması görmeden tamamlandı ve doğrulamada tabana en yakın olan da o. Kalan yedi
koşuda gradyan normu 12 bin ile 342 bin arasına çıkıyor, kırpma eşiği 10 olduğu için adımların
%5 ile %31'i kırpılarak atılıyor. Ölçütün sigma ağırlıklandırması sorunu büyütüyor ama yaratmıyor.

## 1. İnce ölçekteki bozulmanın kaynağı

### Eğitim gürültüsü nereye düşüyor

Eğitim sigmayı EDM log-normalinden çekiyor: `sigma = 16 * exp(-1,2 + 1,5 z)`, ortanca 4,82 Å.

| Ölçüt sigması | Eğitimde altında kalan | Kuşak payı | EDM ağırlığı |
|---|---|---|---|
| 0,5 | %6,5 | %6,5 | 4,0039 |
| 2 | %27,9 | %21,3 | 0,2539 |
| 8 | %63,2 | %35,3 | 0,0195 |
| 32 | %89,7 | %26,4 | 0,0049 |

Günlükten doğrulandı: 37.348 adımın hiçbirinde adım sigma ortancası 0,5'in altına inmiyor
(%5 dilimi 2,65; ortanca 4,55). Adım başına 32 örneğin ortalama 2'si σ<0,5 kuşağına düşüyor,
ama hiçbir adım o kuşakta merkezlenmiyor.

### Kayıp mı, ölçüt mü ince ölçeği daha ağır tartıyor

Kayıp zaten ölçeğe göre ağırlıklı: `ağırlık(sigma) = 1/sigma^2 + 1/16^2`. Taban modelin gerçek
ölçümleriyle (MSE = rmsd_out^2) her kuşağın payını kurduk:

| sigma | rmsd_out | MSE | ağırlık | kuşak payı | **kayıptaki pay** | **ölçütteki pay** |
|---|---|---|---|---|---|---|
| 0,5 | 0,302 | 0,091 | 4,0039 | %6,5 | **%25,6** | **%45,7** |
| 2 | 0,783 | 0,614 | 0,2539 | %21,3 | %35,5 | %29,8 |
| 8 | 1,684 | 2,836 | 0,0195 | %35,3 | %20,9 | %15,9 |
| 32 | 3,621 | 13,111 | 0,0049 | %26,4 | %18,1 | %8,5 |

Kuruluş tutarlı: kuşakların toplam ağırlıklı kaybı 0,0937, günlükteki gerçek ortanca kayıp 0,1335.

**Sonuç:** ölçüt ince ölçeği eğitim kaybına göre yaklaşık 1,8 kat fazla tartıyor (%46'ya karşı %26),
büyük ölçeği ise yarı yarıya az tartıyor (%8,5'e karşı %18). Bu bir uyumsuzluk, ama tek başına
sonucu çevirmiyor. Üç farklı toplamayla aynı veriyi okuduk (yalnız tanı amaçlı, dondurulmuş kural
birincisidir):

| Toplama | Tabanı geçen aday |
|---|---|
| Eşit ağırlıklı ortalama (resmi kural) | 0 / 8 |
| Eğitim yoğunluğuyla ağırlıklı | 1 / 8 (T2 görev 6) |
| Yalnız sigma >= 2 | 2 / 8 (T1 görev 0, T2 görev 6) |

Ölçütü ince ölçekten tamamen arındırsak bile sekiz adaydan altısı hâlâ tabanın gerisinde kalıyor.
Yani asıl sorun başka yerde.

## 2. Asıl neden: gradyan patlamaları ve kırpma

| Görev | Ayar | İlk grad>100 | Epoch | grad>100 adım | Kırpılan % | En büyük grad | Doğrulama bozulması |
|---|---|---|---|---|---|---|---|
| 0 | T1 lr 3e-5 EMA | yok | - | 0 | %0,4 | 46,9 | **+%0,97** |
| 1 | T1 lr 1e-4 EMA | 12.830 | 1,37 | 1.789 | %16,8 | 22.310 | +%1,98 |
| 2 | T1 lr 3e-4 EMA | 4.115 | 0,44 | 636 | %10,7 | 12.449 | +%9,71 |
| 3 | T1 lr 1e-4 ham | 12.830 | 1,37 | 1.789 | %16,8 | 22.310 | +%6,12 |
| 4 | T2 lr 3e-5 EMA | 11.525 | 1,23 | 3.440 | %31,1 | **342.011** | **+%35,74** |
| 5 | T2 lr 1e-4 EMA | 5.809 | 0,62 | 1.155 | %10,2 | 66.812 | +%2,50 |
| 6 | T2 lr 3e-4 EMA | 1.471 | 0,16 | 508 | %5,5 | 123.458 | +%2,59 |
| 7 | T2 lr 1e-4 ham | 5.809 | 0,62 | 1.155 | %10,2 | 66.812 | +%5,91 |

Kırpma eşiği 10. Normu 342.011 olan bir adım kırpıldığında büyüklük bilgisi tamamen yok oluyor ve
model, patolojik bir örneğin yönünde normal büyüklükte bir adım atıyor. Bu binlerce kez tekrarlanınca
ağırlıklar rastgele yürüyüşe giriyor.

Kırpılma oranı ile doğrulama bozulması arasında Spearman **+0,69**; eğitim kaybındaki değişimle
bozulma arasında yalnız +0,48. Yani kararsızlık ölçüsü, eğitim kaybından daha iyi bir yordayıcı.

### Belirleyici kanıt: EMA çiftleri

Görev 1 ile 3 ve görev 5 ile 7 **bit düzeyinde aynı eğitimi** koşuyor; tek fark dışa yazılan ağırlığın
EMA ortalaması mı yoksa ham mı olduğu.

| Formülasyon | EMA'lı | Ham | EMA'nın geri aldığı |
|---|---|---|---|
| T1 (görev 1 / 3) | +%1,98 | +%6,12 | %68 |
| T2 (görev 5 / 7) | +%2,50 | +%5,91 | %58 |

EMA yalnız parametreleri zaman üzerinde ortalıyor; hiçbir hedefi, ölçeği ya da veriyi değiştirmiyor.
Hasarın üçte ikisini geri alabiliyorsa bozulmanın kaynağı sistematik bir yanlılık (yanlış hedef,
yanlış ölçek, yanlış hizalama) değil, **yüksek frekanslı parametre gürültüsüdür**. Bu, gradyan
patlaması tablosuyla birebir örtüşüyor.

### Patlamalar belli komplekslerden gelmiyor

Görev 4'teki 3.440 olay 3.067 ayrı kompleksten geliyor; hiçbiri üçten fazla tekrar etmiyor.
Dört T2 koşusunun hepsinde patlayan ortak kompleks yalnız 15, bunların da yalnız 3'ü T1'de patlıyor.
Yani bu bir veri temizliği sorunu değil, sayısal kararsızlık. En olası aday bf16 autocast altında
küçük sigma örneklerinde ağırlığın (1/sigma^2) büyümesi; sınanması gerekir.

## 3. Görev 4 ne zaman ıraksadı

Epoch 1 temiz: ilk 9.336 adımda gradyan normu 8-10 bandında, kırpılma %1'in altında, kayıp
0,124'ten 0,112'ye iniyor. İlk büyük patlama adım 11.525'te, yani epoch 1,23'te.

| Adım aralığı | Ortanca kayıp | Ortanca grad | p99 grad | Kırpılan % |
|---|---|---|---|---|
| 1-3.112 | 0,1244 | 3,80 | 9,9 | %0,9 |
| 6.225-9.336 | 0,1124 | 3,06 | 8,4 | %0,2 |
| 9.337-12.448 | 0,1159 | 3,28 | 28.238 | %18,5 |
| 15.561-18.672 | 0,1320 | 4,57 | 41.485 | %39,8 |
| 24.897-28.008 | 0,2132 | 29,12 | 16.156 | %85,7 |
| 34.233-37.344 | 0,2874 | 22,36 | 213 | %84,6 |

Iraksama ani değil, biriken bir çöküş: patlamalar epoch 2'de başlıyor, epoch 3'ten sonra adımların
%85'i kırpılıyor ve ortanca gradyan normu kırpma eşiğinin üstüne çıkıyor (29,12 > 10). O noktadan
sonra model neredeyse her adımda sabit büyüklükte, yönü gürültüyle belirlenen bir adım atıyor.
Kayıp hiç sonsuz olmadı, en büyük değer 7,208 (adım 36.434); yani `BROKEN` kuralı bunu yakalamıyor.

Aynı öğrenme hızıyla T1 (görev 0) hiç patlamıyor: en büyük gradyan 46,9. Demek ki tetikleyici
öğrenme hızı değil, **T2 formülasyonu** (yalnız ligand gürültüleniyor, reseptör sabit kalıyor).

## 4. Eğitim kaybı ile doğrulama arasındaki kopukluk

Sekiz koşunun altısında eğitim kaybı %12 ile %45 arasında düştü, buna karşın sekizinin hepsi
doğrulamada kötüleşti. Kayıp düşüşü ile bozulma arasındaki sıra ilişkisi zayıf (+0,48) ve işareti
ters: en çok düşüren koşu (görev 6, -%44,7) doğrulamada ikinci en iyi, ama en az düşüren koşulardan
biri (görev 5, -%12,5) en iyi T2 adayı.

Kayıp kuşak kuşak ayrıştırıldığında düşüş her kuşakta yakın çıkıyor (görev 0 için -%17 ile -%21):

| Görev | [0; 3) | [3; 4,5) | [4,5; 6) | [6; 99) |
|---|---|---|---|---|
| 0 (T1 3e-5) | -%17,0 | -%17,4 | -%19,8 | -%20,8 |
| 4 (T2 3e-5) | +%72,7 | +%88,9 | +%97,6 | +%116,1 |
| 6 (T2 3e-4) | -%45,2 | -%42,1 | -%46,3 | -%47,5 |

**Bu ayrıştırmanın sınırı önemli:** kuşaklar adımın sigma ortancasıyla kuruldu ve o ortanca hiçbir
zaman 2,65'in altına inmiyor. Yani eğitim günlüğü ölçütün σ=0,5 noktası hakkında hiçbir şey
söyleyemez. Kopukluğu doğrudan ölçmek için eğitim bölmesinde `ft_eval.py` koşturmak gerekir;
bu GPU işi gerektirdiği için yapılmadı.

## 5. Öneriler (karar kullanıcının)

Uygulanmadı, sırası önem sırasıdır.

1. **Kararsızlığı gider, ızgarayı sonra tartış.** En ucuz sınama: patlayan adımları atlamak
   (gradyan normu bir eşiği aşarsa `opt.step()` çağrılmaz). Tek temiz koşu olan görev 0'ın ayarı
   (T1, lr 3e-5, EMA) ile bir doğrulama koşusu, kararsızlığın gerçekten belirleyici olup olmadığını
   40 GPU-saatten azına gösterir.
2. **Patlamanın sayısal kaynağını bul.** Hipotez: bf16 autocast altında küçük sigma örneklerinde
   `1/sigma^2` ağırlığı taşıyor. Kayıp hesabını float32'ye almak ya da ağırlığı sınırlamak ucuz;
   patlayan adımların sigma dağılımı günlüğe yazılırsa doğrudan görülür (şu an yalnız ortanca var).
3. **T2'yi sorgula.** Dört T2 koşusunun dördünde de patlama var, T1'in birinde hiç yok. T2 reseptörü
   sabit tutuyor; bu, çıkarımla eşleşen T1'e göre daha agresif bir kurgu ve bedeli görünüyor.
4. **Ölçütü değiştirmek son çare.** Sigma ağırlıklandırması tartışılabilir, ama bu dondurulmuş
   kuralı sonuca bakarak değiştirmek olur. Değişecekse yeni bir protokol dondurması ve ADR gerekir;
   üstelik ölçütü ince ölçekten arındırmak bile adayların yalnız ikisini tabanın üstüne çıkarıyor.
5. **Eğitim bölmesinde ölçüm.** Kopukluğu sayıyla göstermek için `ft_eval.py`'yi `train_ids_ok2`
   alt kümesinde koşturmak gerekir. Yaklaşık 10 GPU-saat; kullanıcı onayı ister.

MN5 yolları kullanıcı adı ve proje kodu içermez. Ham günlükler `log/` altında, git'e eklenmez
(ADR-K2-16).
