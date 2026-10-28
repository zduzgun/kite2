# Plan 5 A7: eğitim adımının profili ve ölçekleme kararı (28.10.2026)

## Ölçüm (`profil.py`, `profil.json`, `profil.log`; çıkış 0)

Dizüstü RTX 4070 Laptop, başka GPU işi yok. A5'in 20 eğitim kompleksi, T1. Her kompleks iki kez geçildi, ikinci tur ölçüldü.
(a) CPU öznitelik üretimi (`ft_cache.build_feats`: yapı, kırpma, öznitelik), (b) adımın tamamı (`Batcher.step` ve geri yayılım,
GPU eşzamanlı; iyileştirici adımı hariç).

| çokluk | (a) ortanca s | (b) ortanca s | GPU kısmı (b - a) | CPU payı (ortanca) | tepe bellek (iyileştiricisiz) |
|---|---|---|---|---|---|
| 4 | 0,231 | 0,480 | 0,25 | %48 | 3.417 MiB |
| 8 | 0,253 | 0,707 | 0,45 | %36 | 3.641 MiB |
| 16 | 0,231 | 1,115 | 0,88 | %21 | 4.091 MiB |

- CPU kısmı çokluktan bağımsız (yaklaşık 0,23 s); GPU kısmı çoklukla doğrusal (örnek başına yaklaşık 0,055 s bu GPU'da).
- Çokluk 32 dizüstünde yaklaşık 1,8 s GPU kısmı ve AdamW ile birlikte 8 GB sınırına yakın bellek demektir; pilotun çokluk 32
  ayarı yalnız MN5 içindir (dizüstü sağlama koşuları çokluk 4).

## Ölçekleme kararı (pilot için)

1. Pilot sekiz bağımsız tek GPU işidir (`tools/mn5/ft_pilot_array.slurm`, `ft_pilot_gate.py grid-args`); paralellik işler
   arasındadır (2 ACC düğümü x 4 GPU). Bir koşunun içinde DDP gerekmez ve eklenmedi: DDP etkin yığın boyutunu değiştirir,
   bu da dondurulmuş öğrenme hızı ızgarasının anlamını değiştirirdi.
2. Kaba maliyet: H100'de çokluk 32 ile adım yaklaşık 0,6 ile 1,0 s beklenirse (ölçülmedi; GPU kısmı 3 ile 4 kat hızlı
   varsayımı), 4 epoch (37.348 adım) koşu başına 6 ile 10 GPU-saat, sekiz koşu 50 ile 85 GPU-saat; dondurulmuş üst sınır
   (koşu başına 40) bağlayıcı olmaz. Gerçek değer Görev 3'te 200 adımlık ölçümle yazılır.
3. CPU öznitelik üretimi H100'de adımın yaklaşık %25 ile %40'ı olabilir. Arka planda ön yükleme (öznitelikleri sonraki
   kompleks için işçi süreçte hazırlamak) adımı en çok 1,3 ile 1,6 kat hızlandırır. Pilot için gerekli değil; Görev 3
   ölçümünde pay %30'u aşar ve Görev 4 bütçesi bağlayıcı olursa eklenir (seçim ölçüsünün dondurulmuş tanımlarına,
   `Batcher.inputs/noise/denoise`, dokunmadan, `Batcher.step` düzeyinde).
4. Görev 4 için çok GPU'lu eğitim (DDP, `torchrun`) ancak tek GPU'lu tur süresi takvimi aşarsa açılır; o zaman etkin yığın
   değişikliği bir tur değişikliği sayılır ve kayda geçer.
