# MN5 öncesi TRUBA provası: sonuç (28.10.2026)

Plan ve önceden yazılmış ölçüt: `OLCUT.md` (koşudan önce commit'lendi, 463fb6b). Dev'e bakılmadı (sayaç 0 / 12).

## Aktarım

`HOST=truba MN5ROOT=/arf/scratch/zduzgun/Studies/kite2 bash tools/mn5/sync_to_mn5.sh code`: `AKTARIM_TAMAM` (uzakta
SHA256 denetimi), 297 dosya, 6,0 MB, git 463fb6b. MN5 aktarım betiğinin gerçek uzak sunucuya ilk kullanımı. Kimlik listeleri ve
`protocol_freeze.json` ayrıca kopyalandı (SHA256 iki tarafta aynı, 14ef085c...).

## İş 1 (6866438, debug, akya1 Tesla V100-SXM2-16GB, sürücü 565.57.01; 23 dk, COMPLETED 0:0; günlük `truba/is1.log`)

- Vakalar: 140/140 Plan 4 parçalarından açıldı (parça SHA256 denetimi geçti).
- Gövde önbelleği (çekirdeksiz, `KITE2_NO_KERNELS=1`): 140 yazıldı, hata 0; vaka başına ortanca 3,24 s, ortalama 25,8 MB
  (`truba/cache_report.json`). Dizüstünde çekirdeksiz aynı iş 3,5 s.
- Maliyet (`truba/train_report_m32.json`): T1, çokluk 32, EMA açık ve GPU'da, kaynak lr ve ısınma, 200 adım: adım ortancası
  3,55 s (p90 4,03), PyTorch tepe belleği 9.573 MiB, bellek hatası 0, çerçeve hatası 0, kontrol noktası iki kez 4,41 GB
  (paylaşımlı dosya sisteminde), toplam 738 s. V100'de bf16 sorun çıkarmadı.
- `ft_eval.py` doğrulama diliminde (`ids_val20.txt`, 20 tutulan kompleks; `truba/eval_val.json`): taban ile 200 adımlık ağırlık
  σ 0,5 / 2 / 8 / 32 için 0,316 / 0,836 / 1,692 / 3,886 ve 0,317 / 0,763 / 1,485 / 2,926 Å. Yalnız yolun çalıştığını gösterir;
  20 kompleks, tek koşu, ısınmanın ortası (lr en çok 2e-4): hiçbir kapıda sayılmaz.

## Gövde önbelleği çapraz denetimi (önceden yazılmış ölçüt; `karsilastirma_truba_asil.json`): GEÇTİ

Dizüstünde aynı 20 vaka, taban ağırlık, aynı gürültü (`dizustu_eval.sh`; 4 sigma, 8 örnek, tohum 20261201):

| sigma | dizüstü çekirdeksiz önbellek | TRUBA önbelleği (çekirdeksiz, V100) | bağıl fark (eşik 0,05) |
|---|---|---|---|
| 0,5 | 0,334 | 0,334 | 0,0002 |
| 2 | 0,909 | 0,912 | 0,0033 |
| 8 | 1,904 | 1,891 | 0,0070 |
| 32 | 3,104 | 3,079 | 0,0080 |

Kompleks 20/20, atlanan 0, bağımsız değişkenler aynı. Tensör farkı (betimleyici): `s_inputs` ortanca %0,008, `s_trunk` %0,16
(en çok %0,36), `z_trunk` %0,51 (en çok %1,7).

Ek bilgi, karar değil (`karsilastirma_cekirdek_etkisi.json`): dizüstü çekirdekli ile çekirdeksiz önbellek arasında hata farkı
her sigmada %0,5'in altında, `z_trunk` ortanca %0,56. Yani donanım farkı (V100 ve dizüstü) ile çekirdek farkı aynı
büyüklükte ve ikisi de eşiğin yaklaşık onda biri.

## İş 2 (kesip sürdürme, MN5 dizi şablonu): GEÇTİ

`tools/mn5/ft_pilot_array.slurm` aynen, dizi öğesi 0 (dondurulmuş protokolden T1, lr 1e-4, EMA açık), `STEPS=50`,
`LIMIT_MIN=2`, `-p debug -C akya-cuda -c 10 -t 00:40:00`: iş 6866750 (akya1). İlk koşu süre sınırında adım 32 kontrol noktasıyla 75 çıktı ve `scontrol requeue` ile kendini yeniden kuyruğa aldı; ikinci koşu `--resume` ile adım 32den sürüp 50de çıkış 0 ile bitti (`resumed_at` [32], bellek ve çerçeve hatası 0; `truba/is2_ozet.txt`, `truba/is2_train_report.json`). Bağımsız değişkenler dondurulmuş protokolden geldi (`grid-args`, freeze SHA256 14ef085c...). Ölçüt karşılandı. Not: TRUBA `sacct` `Restarts` alanını tanımıyor (yalnız özet komutu).

## MN5 için çıkarımlar

- Çapraz denetim ölçütü ve aracı (`ft_cache.py compare`) gerçek bir uzak önbellekle çalıştı; MN5'te aynı akış kullanılır
  (CUDA 13 ve çekirdekli ise dizüstü çekirdekli önbellekle karşılaştırılır).
- V100'de çokluk 32 adımı 3,55 s; 4 epoch (37.348 adım) V100'de yaklaşık 37 GPU-saat olurdu. H100 bundan hızlıdır; pilotun koşu
  başına 40 GPU-saat sınırı bağlayıcı görünmüyor. Gerçek değer MN5'teki 200 adımlık ölçümden gelir (ADR-K2-17).
- 16 GB V100'de çokluk 32 ve EMA GPU'da sığdı (tepe 9,6 GB); H100'de bellek sorunu beklenmez.
