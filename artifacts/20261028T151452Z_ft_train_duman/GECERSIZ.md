# BU KOŞU GEÇERSİZDİR (28.10.2026)

Plan 5 Görev 2 ilk duman koşusu (200 adım, T1, 20 kompleks). `train_report.json` ve `train_log.jsonl` yalnız
hatanın kanıtı olarak saklanır; sonuçlarına dayanılmaz.

## Neden geçersiz

Eğitim betiği reseptör koordinatlarını `batch["coords"]`'tan aldı. Öznitelikleyici bu koordinatları kaydırır:
5 kompleksta sabit atomlarda `feats.fixed_coords` ile fark 22 ile 82 Å (en iyi katı hizalama RMSD'si 0,0000),
yani aynı yapı başka bir konumda. Hedef ligand (kristal, reseptör çerçevesinde) bu çerçevede reseptörden 11 ile
65 Å uzakta kalıyor. Doğru çerçevede (`fixed_coords`) en yakın ligand-reseptör uzaklığı 2,55 ile 2,80 Å.
Koşu bu yüzden ligandı reseptörden kopuk bir düzenle eğitti. Kanıt: `ft_cerceve_denetimi.py` çıktısı
(`artifacts/20261028T163504Z_ft_train_saglama/`; çerçeve denetimi için `docs/BOLTZ_NOTES.md` ve `docs/DESIGN.md` bölüm 9) ve `docs/STATE.md`.

Belirti, yani koşu sırasında görülmesi gereken ipucu: küçük sigmada (0,23 Å) ağırlıksız hata (yaklaşık 0,87 Å; kayıp bölü EDM ağırlığından türetilmiş tahmin) gürültünün
kendisinden (yaklaşık 0,40 Å) büyüktü; taban modelle doğru çerçevede ölçülen hata gürültünün altındadır.

## Düzeltme

`tools/ft_train.py`: reseptör `feats.fixed_coords`'tan, ligand kristal hedeften (`training_coords`);
`check_frame` her adımda ligand-reseptör uzaklığını [1,0 6,0] Å aralığında denetler ve tutarsız kompleksi atlar.
Testler: `tests/engine/test_ft_train.py`.

## Diğer notlar

- Süre 3.812 s (tahmin yaklaşık 25 dk). Adım 61 ile 80 arasında yaklaşık 46 dakikalık duraklama vardı. Neden
  belirlenemedi: aralıktaki 20 adımda 20 kompleksin hepsi birer kez görüldü (kompleks kaynaklı değil); Windows
  güç olay günlüğünde 18:30'da dizüstünün üretici yazılımı güç planını üç kez değiştirmiş (Casper Excalibur
  Control Center), uyku ya da kapanma olayı yok. Nedeni kanıtlanmış değildir.
- Ağırlıklar (2 GB) `~/kite2_wsl/work/20261028T151452Z_ft_train_duman_GECERSIZ/weights` altına taşındı
  (SHA256 doğrulandı: 17a2f538...ea00); silinmedi.
