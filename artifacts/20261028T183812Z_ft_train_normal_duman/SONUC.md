# Plan 5 A5: normal yolun duman testi (28.10.2026)

Amaç: pilotta kullanılacak yolun (EMA açık, öğrenme hızı ve ısınma checkpoint'ten) ağırlıkları sağlıklı yazdığını, donuk
modüllere dokunmadığını ve motorun bu ağırlığı SHA256 denetimiyle yüklediğini göstermek. Öğrenme kanıtı değildir.

## Koşu (`kanit/kosu.sh`)

20 vakalık gövde önbelleğindeki kimliklerden `train_ids_ok2.txt` içinde olanlar (20/20, `ids.txt`), T1, 40 adım, çokluk 4,
öğrenme hızı ve ısınma checkpoint'ten (`max_lr` 1e-3, ısınma 1.000; 40. adımda lr 4e-5), EMA açık (decay 0,999, gölge kopya CPU'da),
`--ckpt-every 20`. Git 8788e67, `ft_train.py` SHA256 254c219f... Çıkış kodları: eğitim 0, `make-config` 0, denetim 0, değerlendirme 0.
Adım ortancası 1,04 s, tepe bellek 6.482 MiB, bellek ve çerçeve hatası 0, gradyan normu en çok 18,3. Kontrol noktaları adım 20 ve 40
(4,41 GB). Ağırlık SHA256 72c3f8cf...d851.

## Bağımsız ağırlık denetimi (`kanit/agirlik_denetim.py`, `agirlik_denetim.json`): ok

- 5.102 tensör, anahtarlar tabanla aynı, hepsi sonlu.
- Değişen 720 tensörün hepsi `structure_module` içinde; gövde, güven ve afinite modüllerinde değişen tensör 0 (bit düzeyinde).
  720 = 660 eğitilen parametre + 60 paylaşılan parametre takma adı (`output_projection`); eğitimde değişen tampon yok
  (`kanit/takma_ad_denetim.py`).
- Yazılan ağırlık son kontrol noktasındaki EMA gölgesine birebir eşit, ham parametrelerden farklı: EMA gerçekten uygulandı.
- `ft_pilot_gate.py make-config` çıktısı (`config_v2_aday.json`, `kite2_v1` + ağırlık alanları) `fastload.resolve_cache` tarafından
  kabul edildi; yanlış SHA256 `E_WEIGHT_CACHE` ile reddedildi.

## Sabit gürültülü ölçüm (`eval_T1_base_normal.json`, ilk 4 kimlik, 8 örnek; yalnız sağlık denetimi)

| sigma | girdi | taban | normal yol, 40 adım |
|---|---|---|---|
| 0,5 | 0,865 | 0,353 (0,41) | 0,351 (0,41) |
| 2 | 3,432 | 1,053 (0,31) | 1,015 (0,30) |
| 8 | 14,015 | 2,123 (0,15) | 2,064 (0,15) |
| 32 | 55,103 | 4,127 (0,07) | 3,873 (0,07) |

Isınmanın başında (lr en çok 4e-5) ağırlık tabana çok yakın; bozulma yok. Bu vakalar eğitim kümesindendir; sonuç hiçbir kapıda sayılmaz.
Dev'e bakılmadı (sayaç 0).
