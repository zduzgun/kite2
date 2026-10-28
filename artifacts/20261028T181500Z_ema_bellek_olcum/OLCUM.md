# EMA gölge kopyası ve 8 GB dizüstü GPU: bellek taşması ölçümü (28.10.2026)

Soru: Görev 2'deki 46 dakikalık açıklanamayan duraklama ve A3 sınamasının ilk denemesindeki takılma
(`artifacts/20261028T180217Z_ft_resume_sinama/DURDURULDU.md`) neden oldu?

Koşu: `ema_olcum.sh` (aynı 4 kompleks, 3 adım, çokluk 4, EMA açık), bir kez gölge kopya GPU'da (`--ema-device cuda`),
bir kez CPU'da (`--ema-device cpu`). Başka GPU işi yoktu. Betik SHA256 `script_sha256.txt` (çalışma ağacındaki `ft_train.py`).

| | EMA GPU'da | EMA CPU'da |
|---|---|---|
| 1. adım (model yüklemeden sonra) | 63 s | 3 s |
| 3 adım | tamamlanmadı (elle durduruldu) | 4 s, çıkış 0, adım ortancası 0,90 s |
| GPU (WSL `nvidia-smi`) | 7.847 / 8.188 MiB, %100, 27,6 W | |
| PyTorch tepe ayrılan bellek | | 6.446 MiB (`cpu_train_report.json`) |

Windows GPU sayaçları (EMA GPU'dayken, `Get-Counter '\GPU Adapter Memory(*)\...'`): NVIDIA bağdaştırıcısında ayrılmış kullanım
7.866 MiB (dolu), paylaşımlı kullanım koşu öncesi 47 MiB iken koşuda 948 MiB; bunun 900 MiB'ı WSL sanal makine sürecinde
(`vmwp`). Yani taşan bellek hata vermeden sistem belleğine kondu ve her erişim PCIe üzerinden yapıldı.

Sonuç: EMA kopyası (279,6 M parametre, fp32, 1,1 GB) 6,4 GB'lık eğitim belleğine eklenince 8 GB GPU taşıyor ve WDDM paylaşımlı
belleğe düşüyor; koşu durmuyor ama yaklaşık 20 kat ve daha fazla yavaşlıyor. Görev 2'deki duraklamanın nedeni büyük
olasılıkla budur (o koşu da EMA açıktı, aynı bellek ve güç tablosu). Önlem: dizüstünde `--ema-device cpu`
(`ft_train.EMA(device=...)`; matematik aynı, testli). MN5 H100'de (80 GB) gerekmez.
Not: `nvidia-smi` WSL içinden paylaşımlı kullanımı göstermez; taşma yalnız Windows sayaçlarında görünür.
Not: klasör damgası (18:15) ölçümden önce elle seçildi; koşular yaklaşık 18:09 ile 18:12 UTC arasında yapıldı.
