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

1. Gradyanın 1e4-1e5 kat büyümesi **sayısal mı** (bf16 altında büyük kanalların LayerNorm ve çarpımları) **yoksa eniyileme kaynaklı mı** (Adam'ın koordinat başına ölçekten bağımsız adımı, yüksek eğrilikli koordinatlarda kararsız)? İkisi de bu veriyle uyumlu.
2. Neden T2 daha kötü (4/4 T2 koşusu patlıyor, T1 lr 3e-5 hiç patlamıyor)? Olası: T2'de reseptör gürültüsüz olduğundan sigma bilgisi ağırlıklı olarak bu kanallardan geçiyor (varsayım).
3. Patlamanın başlama anı ve tetikleyicisi.

## 7. Önerilen sonraki adım: gradyan sondası (kullanıcı onayı ister)

Tek kısa GPU işi (acc_debug, tahmini 15-30 dk, 0,5 GPU-saatten az): görev 4 kontrol noktasındaki ham (patlayan) parametrelerle ve tabanla, sabit 32 eğitim adımında (günlükteki kimlikler, sabit tohum) toplam ve grup başına gradyan normu, üç kipte: (a) eğitimdeki bf16 autocast, (b) tam fp32, (c) bf16 ama `s` koşullama yolu fp32. Karar:

- (b) normal, (a) patlıyorsa: **sayısal**. Çözüm: koşullama yolunu fp32 yapmak (ucuz), sonra tek doğrulama koşusu.
- (b) de patlıyorsa: **eniyileme**. Çözüm: bu koordinatlar için öğrenme hızı ölçeği ya da dondurma (ucuz), sonra tek doğrulama koşusu.

Her iki durumda yeni aday yeni ADR ve pilotun kalan tek dev bakışı ister; bu tanı hiçbir kuralı, eşiği ya da seçili adayı değiştirmez.
