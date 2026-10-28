# Plan 5 Görev 2 sağlama koşusu: sonuç (28.10.2026)

Amaç: düzeltilmiş eğitim döngüsünün (çerçeve: `feats.fixed_coords`) öğrendiğini ve ince ayarlı ağırlığın motorda
çalıştığını göstermek. Bu bir EZBERLEME testidir (4 eğitim kompleksi); genelleme kanıtı DEĞİLDİR ve Plan 5 kapılarında
(pilot, tur, damıtma) sayılmaz. Dev dilimine bakılmadı (dev bakış sayacı 0).

## Koşu

`tools/ft_train.py`, formülasyon T1, kompleksler 10gs, 13gs, 16pk, 1a0q (gövde önbelleği
`~/kite2_wsl/work/20261028T130000Z_ft_cache_deneme`), 120 adım, çokluk 4, `--lr 3e-4 --warmup 20 --no-ema`
(EMA'sız ham ağırlık; yalnız sağlama koşuları için), tohum 20261201. Çıkış 0, bellek hatası yok, çerçeve hatası yok.
Ağırlıklar (2 GB) `~/kite2_wsl/work/20261028T163504Z_ft_train_saglama/weights`, `state_dict.pt` SHA256
`983d996f6e4f43471e1b69be78482e93018f362a7b9b71761137a4f240376fde`. Süre 1.530 s (ilk 10 adım yavaştı: aynı anda
CPU'da çerçeve denetimi koşuyordu).
Eğitim kaybı (ağırlıklı, gürültü düzeyine bağlı, bu yüzden yalnız bilgi): ilk 24 adım ortancası 0,199, son 24 adım
0,101. Gradyan normu 1 ile 11 arası; hatalı ilk koşuda (`GECERSIZ.md`) kayıp 0,30 ile 12,68, gradyan 937'ye çıkıyordu.

## Asıl ölçü: sabit gürültülü gürültü giderme hatası (`tools/ft_eval.py`, `eval_base_vs_saglama.json`)

Aynı 4 kompleks, aynı gürültü (8 örnek), atom başına RMS hata (Å); parantez içinde çıktı/girdi oranı:

| sigma | girdi | taban | sağlama sonrası |
|---|---|---|---|
| 0,5 | 0,865 | 0,353 (0,41) | 0,352 (0,41) |
| 2 | 3,432 | 1,053 (0,31) | 0,623 (0,18) |
| 8 | 14,015 | 2,123 (0,15) | 0,883 (0,06) |
| 32 | 55,103 | 4,127 (0,07) | 1,081 (0,02) |

Büyük sigmada hata %74'e kadar düşüyor, gürültü tabanına yakın küçük sigmada değişmiyor. Döngü öğreniyor.
Taban model 20 kompleksta (4 gürültü örneği): 0,336 / 0,888 / 1,902 / 3,253 Å (σ 0,5 / 2 / 8 / 32).

## Motor uçtan uca (kayıt: `~/kite2_wsl/work/20261028T163504Z_motor_ft`)

`kite2_v1` (sampling_steps 20, diffusion_samples 2) + `weights_cache` ve `weights_sha256` ile eğitim vakası 10gs:

- Aynı ağırlık ve tohumla iki koşu: `poses.sdf` bayt eşit, koordinatlar birebir aynı.
- Tabanla karşılaştırma: poz koordinatları belirgin farklı (RMS 4,5 ve 5,1 Å; azami |dx| 7,3 ve 9,0 Å), yani
  motor ince ayarlı ağırlığı kullanıyor. (Poz doğruluğu ölçülmedi; bu ağırlık 4 kompleksi ezberletmek için eğitildi.)
- `result.json`: durum ok, `config_sha` taban yapılandırmadan farklı, `weights_sha256` yazılı, model yükleme 4,9 s.
- Yanlış SHA256 ile model yüklenmez (`E_WEIGHT_CACHE`, testle doğrulandı).
- GPU testleri `tests/engine/test_ft_weights.py -m gpu`: 2 geçti.

## Dikkat: bu koşuda bulunan iki test hatası (ürün kodunda değil)

1. `poses.sdf` her poza `KITE2_CONFIG_SHA` yazar ve ağırlık alanları yapılandırma özetini değiştirir; bu yüzden iki
   yapılandırmanın dosyaları bayt eşit olamaz. Test yalnız bu özellik satırını çıkarıp karşılaştırır.
2. RDKit özellik başlığı `>  <KITE2_CONFIG_SHA>  (1) ` biçimindedir (iki boşluk ve indeks); ilk ayıklayıcı eşleşmedi.
   Bu yüzden yazdığım ilk "tabanla farklı" sonucu geçerli kanıt değildi; koordinatlar doğrudan karşılaştırılarak
   yeniden doğrulandı (yukarıdaki sonuç).
