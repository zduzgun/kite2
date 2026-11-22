# Plan 5 B4 tanı 2: gradyan patlamasının kaynağı (20.11.2026)

Girdi: sekiz pilot koşusunun eğitim günlükleri, sekiz pilot koşusunun ve atlamalı doğrulama koşusunun son kontrol noktaları (ham parametre, AdamW durumu, EMA), taban Boltz-2 ağırlıkları, taban `hparams.pt`.
**GPU kullanılmadı, yeni eğitim başlatılmadı, dev verisine dokunulmadı.** Kontrol noktaları MN5 giriş düğümünde CPU ile (4 iş parçacığı, salt okunur) okundu, hiçbir şey indirilmedi. Yerel kaynak: `tani2_gunluk.py` ve `tani2_gunluk_cikti.txt` bu klasörde; uzak okumaların sonuçları aşağıda tablo olarak. Dev bakış sayacı 1/12 (bakış 1 bu tanıdan önce yapıldı ve geçmedi).

## Kısa cevap

Patlama bir örneğe ya da bir sigma değerine bağlı değil, **parametre durumuna bağlı geçici bir kararsızlık**. Gradyan enerjisi, token dönüştürücüsündeki **`s` koşullama yolunda** (AdaLN `s_norm`, `s_scale`, `s_bias`, koşullu geçit `output_projection`, `s_to_a_linear`) toplanıyor ve bu yolun içinde de taban Boltz-2 ağırlıklarında zaten aşırı büyük olan **iki kanalda (259 ve 601)** ile kalıntı akışının birkaç kanalında (168, 610, 224). Neden-sonuç zinciri henüz kanıtlanmadı; sınanacak ana varsayım aşağıda.

## 1. Patlama örnekten değil durumdan geliyor

| Bulgu | Değer |
|---|---|
| Sekiz koşuda aynı adımda aynı kompleks ve aynı sigma ortancası | 37.348 / 37.348 adım |
| Aynı adımda patlayanların çakışması (bağımsızlıkta beklenen) | görev 4 ve 5: 47 (106); 4 ve 6: 17 (47); 5 ve 6: 7 (16) |
| Patlayan ve patlamayan adımların ortanca özellikleri (görev 4, adım 12.000-24.000) | sigma ortancası 4,66 ve 4,52; n_atom 1600 ve 1600; n_lig 27 ve 27; frame_dist 2,67 ve 2,68 |

Aynı veri, aynı gürültü çekimi, farklı öğrenme hızı ya da formülasyon: patlayan adımlar çakışmıyor, hatta bağımsızlıkta beklenenden az çakışıyor. Adım özellikleri (sigma, atom sayısı, ligand boyu, simetri, çerçeve uzaklığı) patlamayı ayırt etmiyor.

## 2. Patlamalar öbek halinde ve geçici

| Görev | Taban oran | Patlamadan sonraki adım patlıyor | 10 adım içinde yeni patlama (bağımsızlıkta) |
|---|---|---|---|
| 1 | 0,048 | 0,42 | 0,89 (0,39) |
| 4 | 0,092 | 0,74 | 0,94 (0,62) |
| 5 | 0,031 | 0,47 | 0,81 (0,27) |
| 6 | 0,014 | 0,47 | 0,76 (0,13) |

Görev 1 (T1, lr 1e-4) yaklaşık 15.000 adıma kadar temiz, 15.000-27.000 arasında %12-19 patlama, sonra %0 ve ortanca gradyan 1,7 (başlangıçta 3,5). Görev 6 (T2, lr 3e-4) ilk 6.000 adımda %3-6, sonra neredeyse hiç. Görev 4 (T2, lr 3e-5) dalgalar halinde ve toparlanmıyor (son pencerede ortanca gradyan 28,8). Patlayan adımların kaybı da yüksek: görev 4 etkin dönemde ortanca 0,242 (patlamayanlarda 0,105), Spearman(log gradyan, kayıp) = +0,54. Yani model keskin bir bölgeye giriyor, kayıp yükseliyor, bazı koşular çıkıyor.

Atlamalı doğrulama koşusu (grad > 50 atlanır) bir şey daha gösteriyor: yalnız normal adımlarla bile model sonunda adımların %98-100'ünün atlandığı bir bölgeye sürüklendi. Patlayan adımların kırpılmış güncellemeleri kararsızlığın gerekli tetikleyicisi değil. Bu koşunun son ham parametreleri tabandan %2,56, EMA'sı %2,46 (göreli) uzakta; ham ile EMA arasındaki fark küçük. Keskin bölge sağlıklı bölgeye çok yakın.

## 3. Gradyan enerjisinin yeri (kırpma sonrası Adam ikinci momentinin payı)

Görev 4'ün toplam `sum(v)` değeri temiz görev 0'ınkinin 9,35 katı (görev 5: 1,30; görev 6: 0,19; görev 1: 0,31).

| Grup | Görev 0 (temiz) | Görev 4 (patlayan) | Görev 5 (patlayan) | Görev 6 (toparlanan) |
|---|---|---|---|---|
| token dönüştürücü, geçişli blok AdaLN | %7,5 | %33,8 | %23,4 | %8,7 |
| geçişli blok `output_projection` (geçit) | %2,0 | %16,0 | ilk dokuzda yok | %1,0 (görev 1) |
| `s_to_a_linear` | %3,9 | %9,4 | %19,2 | %2,1 |
| `output_projection_linear` | %1,4 | %6,0 | %6,3 | %0,6 |
| atom çözücü | %51,3 | %11,3 | %13,3 | %75,1 |

Tensör içinde yoğunlaşma (görev 4): `adaln.s_norm.weight` (768 kanal) için en büyük iki kanal hemen her katmanda **259 ve 601**, en büyük eleman / tensör ortancası 1,6e4 ile 7,4e5 arasında (görev 0'da aynı örüntü var ama yaklaşık on kat daha zayıf: katman 23 geçişli blokta 1,5e4'e karşı 1,4e5). Katman 23 geçişli bloğun `s_scale.weight` en büyük elemanları 259 ve 601 numaralı sütunlarda (satır 168 ve 610); `s_scale.bias` için kanallar 168, 610, 224. Bu tensörlerde görev 4 / görev 0 ortalama v oranı 6e4 düzeyinde.

## 4. Bu kanallar taban Boltz-2'de zaten aykırı

`single_conditioner.single_embed` (çıktı kanalı başına):

| Büyüklük | Kanal 259 | Kanal 601 | Ortanca | Sonraki en büyük |
|---|---|---|---|---|
| ağırlık satır normu | 49,4 | 45,6 | 4,17 | 7,0 |
| bias | 3,93 | 3,24 | 0,015 | 0,08 |
| `fourier_to_single` satır normu | 26,5 | 22,8 | 0,71 | 3,19 |

Sigma bilgisi (Fourier zaman gömmesi) `s` içine büyük ölçüde bu iki kanaldan giriyor. Her AdaLN `s`'i LayerNorm'dan geçirdiği için iki kanal normalleştirilmiş vektörün varyansını belirliyor; bu kanallara bağlı `s_norm`, `s_scale`, `s_bias` katsayıları ve gerçekleşen kalıntı kanalları, aynı Adam adım büyüklüğüne (öğrenme hızı) karşı çok daha yüksek duyarlılığa sahip.

## 5. Çürütülenler ve yan bulgu

- **Fourier gömmesinin eğitime açılması: çürütüldü.** Boltz'da `fourier_embed.proj.requires_grad_(False)`; `ft_train.trainable_parameters` hepsini açıyor, ama ağırlık ve bias'ın ham ve EMA değişimi 0,0000.
- **Yan bulgu: `single_conditioner` (19 tensör, 7,87 M parametre) hiç gradyan almıyor.** AdamW durumu yok, değişim 0. Taban `hparams.pt`'de `score_model_args.activation_checkpointing = True`; `model.train()` altında `DiffusionModule.forward` tek koşullandırıcıyı `torch.utils.checkpoint.checkpoint` ile çağırıyor ve girdilerin hiçbiri gradyan istemiyor (yeniden girişli kontrol noktasında çıktı gradyansız kalır). Neden büyük olasılıkla bu; dosyada doğrulanmadı. Sonuç: eğitim, `s` üretimini donmuş sayıyor, yalnız `s`'i tüketen katmanları değiştiriyor. `SOURCE_GAP` listesinde bu yok.
- Adam: taban eğitimin ayarları kullanılıyor (`beta1 0,9, beta2 0,95, eps 1e-8, weight_decay 0,003`). `beta2 = 0,95` ikinci momentin belleğini yaklaşık 20 adıma indiriyor; bu, tek kompleks başına bir adım atan bir ince ayarda gürültülü bir ölçek tahmini demek. Taban ayarın `weight_decay_exclude: True` olması KITE2'de uygulanmıyor (tüm parametrelere 0,003).
- Toparlanan görev 1 ve 6 ile kısmen toparlanan görev 5, kanal 259 ve 601'e bağlı `s_norm` ağırlıklarını küçülttü (katman 23 geçişli blok, ilk kanal: 0,54 -> 0,43 görev 1, 0,43 görev 5, 0,15 görev 6); toparlanmayan görev 4 ve temiz görev 0 bunları %1'den az oynattı. Görev 6'da `s_scale` diğer sütunları %82 göreli değişti, yani koşullama yolu ağır biçimde yeniden yazıldı (ince ölçekteki bozulmanın olası kaynağı).

## 6. Bilinmeyenler (sınanmadı)

1. ~~Gradyanın büyümesi sayısal mı, eniyileme kaynaklı mı?~~ **Çözüldü, bölüm 8: sayısal değil.**
2. Neden T2 daha kötü (4/4 T2 koşusu patlıyor, T1 lr 3e-5 hiç patlamıyor)? Olası: T2'de reseptör gürültüsüz olduğundan sigma bilgisi ağırlıklı olarak bu kanallardan geçiyor (varsayım).
3. Patlamanın başlama anı ve tetikleyicisi.

## 7. Önerilen sonraki adım: gradyan sondası (kullanıcı onayı ister)

Tek kısa GPU işi (acc_debug, tahmini 15-30 dk, 0,5 GPU-saatten az): görev 4 kontrol noktasındaki ham (patlayan) parametrelerle ve tabanla, sabit 32 eğitim adımında (günlükteki kimlikler, sabit tohum) toplam ve grup başına gradyan normu, üç kipte: (a) eğitimdeki bf16 autocast, (b) tam fp32, (c) bf16 ama `s` koşullama yolu fp32. Karar:

- (b) normal, (a) patlıyorsa: **sayısal**. Çözüm: koşullama yolunu fp32 yapmak (ucuz), sonra tek doğrulama koşusu.
- (b) de patlıyorsa: **eniyileme**. Çözüm: bu koordinatlar için öğrenme hızı ölçeği ya da dondurma (ucuz), sonra tek doğrulama koşusu.

Her iki durumda yeni aday yeni ADR ve pilotun kalan tek dev bakışı ister; bu tanı hiçbir kuralı, eşiği ya da seçili adayı değiştirmez.

## 8. Gradyan sondası sonuçları (iş 49273436, acc_debug, 6 dk 7 sn; çıktı `gradprobe.jsonl`, özet `gradprobe_oku_cikti.txt`)

Düzenek: 24 sabit eğitim örneği (görev 4 günlüğünün son 24 adımının kimlikleri, sabit sigma ve gürültü çekimi, T2, çokluk 32, parça 8), `opt.step` yok. İlk deneme (iş 49272931) benim kanal dizini hatamla 107 sn'de düştü, ölçüm üretmedi; aynı günlükte `None of the inputs have requires_grad=True` uyarısı `single_conditioner` bulgusunu (bölüm 5) doğruladı.

| Durum | Kip | Gradyan normu ortanca (p10 - p90) | en büyük | > 50 | > 1000 |
|---|---|---|---|---|---|
| taban | bf16 | 4,45 (2,3 - 6,0) | 11,1 | 0 | 0 |
| taban | fp32 | 4,50 | 11,5 | 0 | 0 |
| görev 4 son ham | bf16 | 18,1 (10,7 - 65,7) | 160,9 | 7 | 0 |
| görev 4 son ham | fp32 | 18,6 | 142,1 | 6 | 0 |
| atlamalı koşu son ham | bf16 | 27.426 (12.928 - 46.426) | 142.970 | 24 | 24 |
| atlamalı koşu son ham | `s` yolu fp32 | 37.026 | 121.367 | 24 | 24 |
| atlamalı koşu son ham | fp32 (autocast ve TF32 kapalı) | 30.912 | 455.276 | 24 | 24 |

**Sonuç 1: sayısal (bf16) değil.** Aynı örnekte fp32 / bf16 gradyan normu oranı ortancası taban 1,03, görev 4 0,995, atlamalı koşu 0,975 (`s_fp32` de aynı). Atlamalı koşunun son ham ağırlıklarında gradyan tam fp32'de de tabanın yaklaşık 7.000 katı. Tek tek örneklerde oran bu keskin durumda 0,2 ile 9,8 arasında dağılıyor (işlev o kadar duyarlı ki kayan nokta gürültüsü tek örneğin gradyanını on katına kadar değiştirebiliyor), ama büyüklük düzeyini durum belirliyor.

**Sonuç 2: büyüme yukarı akışta, çıktıda değil.** Grup gradyan normu ortancası (bf16), taban -> atlamalı koşu: atom çözücü 2,96 -> 3,64 (x1,2); atom kodlayıcı 0,40 -> 11.369 (x28.000); `tt.adaln.trans` 0,75 -> 19.276; `s_to_a_linear` 0,72 -> 9.706; `tt.adaln.attn` 2,74 -> 6.590; `tt.gate.trans` 0,14 -> 4.607; `tt.gate.attn` 0,16 -> 1.061. Çıktıya yakın kayıp sinyali normal (kayıp ortancası 0,15 -> 0,32), token dönüştürücüden geriye geçen sinyal 3 ile 4 mertebe büyüyor. Bu, derin kalıntı yığınının geri geçişinde kazancın katman başına 1'in üstüne çıkmasıyla (24 katman, örneğin 1,5^24 ~ 1,7e4) uyumlu; katman başına profil ölçülmedi.

**Sonuç 3: büyük kanallar ölçüldü.** Ortalama |aktivasyon|, ilk geçiş: `s[259]` 393,5 ve `s[601]` 349,5 (kanal ortancası 0,86; yaklaşık 450 kat), bütün durumlarda aynı çünkü `single_conditioner` donuk. AdaLN'in LayerNorm'ı bu iki kanalı normalleştirilmiş `s`'in neredeyse tamamı yapıyor; bu kanallara bağlı `s_norm`, `s_scale`, `s_bias` katsayılarının payı gradyan normunun %90-94'ü, taban dahil her durumda. Kalıntı akışında: katman 23 çıktısı kanal 168 / 610 / 224 ortalama |a|: taban 10,5 / 17,8 / 10,8; görev 4 son ham 148 / 148 / 154; atlamalı koşu 51,5 / 42,0 / 26,2. Katman 11 kanal 168: taban 3,3, atlamalı koşu 50,0. Yani çöken durumlarda kalıntı akışındaki büyük kanallar bir mertebe büyüyor.

Kod okumasıyla birlikte (`transformersv2.py`: `b = self.output_projection(s) * b` ve `a = self.output_projection(s) * self.b_to_a(b)`): geçit doğrusalları **ham** `s`'i, yani 400 kat büyük iki kanalı da okuyor. Bu kanallara bağlı ağırlıkların bir birimlik değişimi geçit öncesi değeri 400 birim değiştiriyor.

### Çıkarım (varsayım H*, nedensellik kanıtlanmadı)

Adam her koordinatı ölçekten bağımsız aynı `lr` büyüklüğünde itiyor. `s`'in kanal 259 ve 601'ini okuyan ağırlıklar (48 geçit doğrusalının, `s_norm`, `s_scale`, `s_bias`'ın bu sütunları) için 3e-5 ile birkaç bin adımda biriken küçük bir kayma, işlev uzayında 400 kat büyüyor; geçitler ve kalıntı büyük kanalları kayıyor, geri geçiş kazancı patlıyor. Tutarlı gözlemler: (a) patlama başlangıcı `lr x adım` birikimi 0,35-0,58 civarında sabit (görev 4: 3e-5 x 11.525 = 0,35; görev 5: 1e-4 x 5.809 = 0,58; görev 6: 3e-4 x 1.471 = 0,44; T1'de görev 1 ve 2 için 1,28 ve 1,23, yani T1 yaklaşık 2-3 kat geç, bu T1 ile T2 farkıyla uyumlu ama açıklamıyor); (b) bozulan durum tabana yalnız %2,5 uzaklıkta; (c) atlamalı koşu normal adımlarla da oraya gidiyor; (d) fp32 farkı yok. Açıklanmayan: T2'nin neden daha kötü olduğu.

## 9. Önerilen sonraki adım: nedensellik sınaması (kullanıcı onayı ister)

H*'ı çürütebilecek ya da doğrulayacak tek ucuz deney: aynı eğitimi (T2, lr 3e-4, tohum 20261201, görev 6 ayarı: ilk patlama adım 1.471) iki kolda 3.000 adım koşmak, ikinci kolda `s`'in 259 ve 601 kanallarını okuyan ağırlıkları donmuş (ya da `lr` ölçeği 1/400) tutmak; ölçüt patlama oranı (grad > 100) ve ortanca gradyan. Maliyet yaklaşık 2 x 50 dakika GPU (acc_debug; ikisi tek işte sığmaz, iki iş), `ft_train.py`'ye bir seçenek (`--freeze-massive`, imzaya girer, varsayılan kapalı). Katman başına gradyan profilini de aynı işte ölçmek ucuz (sondaya eklenir). Her sonuçta yeni aday yeni ADR ve pilotun kalan tek dev bakışı ister; bu tanı hiçbir kuralı değiştirmez.

## 10. Nedensellik sınaması sonucu (iş 49274594, acc_debug, 54 dk 35 sn; `donuk_karsilastir_cikti.txt`)

Düzenek: pilot görev 6 ayarı (T2, lr 3e-4, ısınma 1000, çokluk 32, tohum 20261201, EMA açık, aynı kimlik listesi), 3.600 adım, tek fark `--freeze-massive` (kod 4d337dd). Kontrol pilot görev 6'nın günlüğü. Her adımda aynı kompleks ve aynı sigma ortancası (3.600 / 3.600), yani veri ve gürültü çekimi birebir aynı; adım 1 kaybı iki kolda aynı (0,0205).

| Pencere | Kontrol: grad > 100 (> 1000) / en büyük | Donuk kol: grad > 100 (> 1000) / en büyük (tam norm) |
|---|---|---|
| 1-1.000 | 0 (0) / 14,0 | 0 (0) / 14,2 |
| 1.001-1.500 | 1 (0) / 122,9 | 0 (0) / 10,3 |
| 1.501-2.000 | 8 (0) / 381,8 | 0 (0) / 11,8 |
| 2.001-2.500 | 4 (0) / 647,0 | 0 (0) / 75,9 |
| 2.501-3.000 | 63 (36) / 22.563 | 0 (0) / 49,8 |
| 3.001-3.600 | 5 (0) / 404 | 0 (0) / 34,0 |
| Toplam | 81, ilk patlama adım 1.471 | **0**, patlama yok |

- Patlama içeren 100 adımlık blok: kontrolde 12 / 36, donuk kolda **0 / 36**. Kırpılan adım (tam norm > 10): 485 ve 108. Son 720 adımda ortanca kayıp 0,616 (kontrol çöküyor) ve 0,180 (donuk kol; başlangıç 0,143). Ortanca gradyan 6,63 ve 2,40.
- Dondurma kesin ve seçici: son kontrol noktasında (EMA kopyasından önce, ham parametreler) donuk 222.820 öğe (195 tensör, parametrelerin %0,08'i) tabanla bit düzeyinde aynı; aynı tensörlerin donuk olmayan 85.340.060 öğesinin 85.340.022'si değişmiş. (`train_report.json`'daki `max_abs_change` 4,05e-6 EMA kopyasından sonra ölçülür; EMA gölgesinin fp32 yuvarlama birikimidir, donukluk kaybı değil.)
- Maskelenmiş / tam gradyan normu oranı ortancası 0,80: gradyan enerjisinin yaklaşık %20'si (norm olarak; kare payı daha yüksek) donuk öğelerden geliyordu.

**Yorum:** `s`'in kanal 259 ve 601'ini okuyan %0,08'lik ağırlık kümesini dondurmak, aynı veri ve gürültüyle pilot görev 6'nın 81 patlamasını 0'a indirdi. H* bu düzenekte **nedensel olarak doğrulandı**: bu koşuldaki kararsızlığın gerekli bileşeni bu koordinatların Adam ile hareket etmesi.

**Sınırlar:** tek koşu, tek tohum, yalnız T2 lr 3e-4 ve 3.600 adım. Görev 6'nın kendi kararsızlığı da yaklaşık 18.000. adımda dinmişti; donuk kolun 3.600 adımın ötesinde ve T2 lr 3e-5'te (37.348 adım, görev 4 ve atlamalı koşu ayarı) kararlı kalıp kalmayacağı ölçülmedi. Kümenin içinde hangi alt küme (geçit sütunları, AdaLN `s_norm`/`s_scale`/`s_bias`, `s_to_a_linear`) belirleyici, ayrılmadı. **Doğrulama bölmesinde model kalitesi ölçülmedi**: kararlı eğitimin taban Boltz-2'den iyi bir model üretip üretmediği ve `s` koşullamasının uyum yeteneğini kaybetmenin bedeli bilinmiyor.

## 11. Donuk koşunun doğrulama kalitesi (20.11.2026, sayaç 1/12)

Donuk koşunun EMA ağırlığı doğrulama bölmesinde (530 kompleks, dondurulmuş `ft_eval.py` ölçümü, üç ölçüm tohumu) tabandan **kötü** çıktı: ortalama çıktı/girdi oranı tabana göre +%11,7 / +%11,0 / +%11,4. Sigma 0,5 +%12,1, sigma 2 +%19,2, sigma 8 +%3,2, yalnız sigma 32 -%1,4. Eğitim kaybı donuk ve kontrol kolda ilk 1.000 adımda aynı (0,146 ve 0,148) ve her ikisinde 0,123'ten 0,16'ya yükseliyor; donuk kolun son 720 adımı 0,180. Yükseliş patlamadan bağımsız.

**Yorum:** bölüm 10'daki kararlılık, bu ayarda (T2, lr 3e-4, 3.600 adım) tabandan iyi bir model getirmedi; kararlılık gerekli ama yeterli değil. Donmanın kalite bedeli ayrılamadı (3.600. adımda donmasız ağırlık yok). lr 3e-4'ün payı sınanmadı. Aday ayarda (lr 3e-5, 37.348 adım) donmanın etkisi ölçülmedi. Ayrıntı: `artifacts/20261120T1830Z_plan5_donuk_olcum/SONUC.md`.

## 12. Donmasız eşleşik kontrol (22.11.2026, sayaç 1/12)

Bölüm 11'in açık sorusu için aynı eğitim (T2, lr 3e-4, tohum 20261201, 3.600 adım, EMA) donmasız koşuldu. Kontrol pilot görev 6'nın ilk 3.600 adımıyla bit düzeyinde aynı çıktı (kayıp farkı 0; 81 patlama, ilki adım 1.471; donuk koşuda 0). Doğrulama bölmesinde (530 kompleks, dondurulmuş ölçüm, üç tohum) tabandan **+%165,0 / +%163,9 / +%164,9 kötü**; donuk koşu +%11,7 / +%11,0 / +%11,4. Dört sigmanın hepsinde ve her tohumda kontrol tabandan kötü, donuk kontrolden 2,4 kat iyi.

**Yorum:** donma bu ayarda kalite kaybettirmiyor, çöküşü önlüyor; bölüm 11'deki "donmanın kalite bedeli" sorusu kazanç olarak kapandı. Donuk koşudaki kalan +%11,7'nin payı (lr 3e-4, kısa koşu, olası donma etkisi) ayrılamadı, çünkü bu ayarda kararlı donmasız referans yok. Kontrol, kayıp yükselirken (adım 3.001-3.600 ortanca 0,570) alınmış bir kesittir; aynı koşu 37.348 adımda +%2,6'da bitti. Ayrıntı: `artifacts/20261122T1140Z_plan5_donmasiz_kontrol/SONUC.md`.

## 13. Kısa donuk koşu, aday ayarda (22.11.2026, sayaç 1/12)

Aday ayarın (T2, lr 3e-5, EMA) ilk 8.000 adımı donma açık, skip-spike 0 koşuldu (ön kayıt `artifacts/20261122T1225Z_plan5_donuk_kisa/ONKAYIT.md`). Doğrulama bölmesinde (530 kompleks, dondurulmuş ölçüm, üç tohum) tabandan **-%5,7 / -%6,0 / -%5,4 iyi**; dört sigmanın hepsinde ve her tohumda taban aşıldı. Karşılaştırma: atlamalı 37k adayı -%5,2, donuk lr 3e-4 +%11,7, donmasız kontrol +%165, görev 4 +%35,7.

Eğitim günlüğünde donmaya rağmen tam norm > 100 olan **29 adım** var, hepsi adım 6.367-6.479 arasında (donmuş sonrası norm 21 adımda 100'ü aştı, en büyük 485); dalga kendiliğinden söndü. Aynı veri sırasında donmasız görev 4'te ilk 8.000 adımda patlama yoktu (ilk patlama adım 11.525). Rapordaki `n_spike 0` yalnız skip-spike ile atlananları sayar, yanıltıcıdır.

**Yorum:** ön kaydın kuralı gereği aday ayarda donmuş eğitim erken aşamada tabandan iyi; ama (i) donma lr 3e-5'te patlamayı tümüyle önlemiyor (bölüm 10'daki "0 patlama" lr 3e-4 ve 3.600 adım için), (ii) vekil kazancı -%5,7, dev'de 115/228 alan atlamalı adayın vekil kazancıyla (-%5,2) aynı düzeyde, yani kapıyı (117) öngörmüyor, (iii) 11.000. adım sonrası rejim sınanmadı. Ayrıntı: `artifacts/20261122T1225Z_plan5_donuk_kisa/SONUC.md`.
