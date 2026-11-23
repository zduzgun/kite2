# MareNostrum 5 ortamı (Plan 5)

Durum: hesap 16.11.2026'da açıldı; tahsis dönemi 16.11.2026 ile 15.05.2027. Proje kısaltması TURKITE2.
B1 yoklaması koşuldu (16.11.2026, `artifacts/20261116T102234Z_mn5_yoklama/`); diğer betikler MN5'te henüz koşturulmadı.

Bağlantı: dizüstü WSL'de ayrı anahtar `~/.ssh/mn5_ed25519` (TRUBA anahtarı yeniden kullanılmaz), `~/.ssh/config` içinde
`mn5` (ACC giriş düğümü) ve `mn5g` (GPP giriş düğümü) takma adları. Kullanıcı adı, proje (SLURM hesap) kodu ve düğüm adları
yalnız `~/.ssh/config`'te ve `artifacts/` altındaki yoklama çıktısındadır; izlenen dosyalara yazılmaz (ADR-K2-16).

İlgili kayıtlar: `docs/PLAN5_FINETUNE.md` (Görev 0 ve 3), ADR-K2-9 (MN5 onaylı ortam, koşullar),
`tools/truba/` (aynı düzenin TRUBA'da çalışan karşılığı; bu betikler ondan türetildi).

## Dosyalar

| Dosya | Ne yapar | Durum |
|---|---|---|
| `probe_mn5.sh` | İlk girişte bilinmeyenleri ölçer (salt okuma: dosya sistemi, kota, SLURM, modüller, GPU, dış ağ) | koşuldu (B1, 16.11.2026; `sinfo` izni yok, eksikler ek yoklamayla tamamlandı) |
| `setup_mn5_env.sh` | `boltz_venv` karşılığını kurar, ağırlıkları SHA256 ile doğrular, hızlı yükleme önbelleğini üretir | koşuldu (B2, 16.11.2026, `OFFLINE=1`, çıkış 0) |
| `sync_to_mn5.sh` | `code`: kod ağacı (git HEAD), ince ayar verisi (`targets.npz`, `*_ids_ok2.txt`), `SYNC.json`, paket dökümü `env/laptop_boltz_freeze.txt`; `cases N`: eğitim ve doğrulama vakaları N parça arşiv (klasör adı kimlik listesinin özetiyle). `STAGE_ONLY=1` yalnız yerelde hazırlar ve SHA256 ile denetler | `code` MN5'e aktarıldı (B2); `cases` henüz aktarılmadı |
| `build_wheelhouse.sh` | Çevrimdışı tekerlek önbelleği: `uv pip compile --format pylock.toml` ile hedef platform kilidi, tekerlekler kilitteki adresten indirilir ve SHA256 ile denetlenir; kurulum yapmaz. `LOCK_ONLY=1` yalnız kilit ve toplam boyut | B2'de tam kip: 112 dosya, 3,2 GB, MN5'e aktarıldı |
| `ft_pilot_array.slurm` | Pilot eğitimi: 8 bağımsız tek GPU işi (`--array=0-7`), bağımsız değişkenler dondurulmuş protokolden (`ft_pilot_gate.py grid-args`), `--max-minutes` ve `--signal=B:USR1@600` ile kontrol noktası, çıkış 75'te kendini yeniden kuyruğa alır | taslak, koşulmadı; `CC` sistem gcc'si (B2) |
| `kota.sh` (kök `kota.cmd` ile çift tıklanır; masaüstü kısayolu "MN5 kota") | Kota sayacı: `bsc_acct` (resmi, günde bir güncellenir) ve `sacct` dökümünden anlık kullanım, kalan çekirdek-saat ve GPU-saat; `--detay` ile iş iş | 16.11.2026'da koşuldu |
| `ft_eval_array.slurm` | Pilot seçimi (dev'e bakmadan): doğrulama bölmesinde `ft_eval.py`, 10 tek GPU işi (her formülasyon için taban ve dört ağırlık) | B4'te yazıldı, koşulmadı |
| `smoke_acc.slurm` | ACC ortam duman işi: GPU ve torch, cuEquivariance çekirdekli model yükleme, `data/bench_f` gerektirmeyen motor testleri; veri ve eğitim yok | koşuldu (B2, iş 2, geçti) |
| `holdout_plan.py`, `holdout_shard.py`, `holdout_run.slurm`, `sync_holdout.sh` | Nihai küme (holdout) koşusu (ADR-K2-24): vakalar 10 parçaya dağıtılır, her iş 3 tohumla kendi parçasını koşar; ön denetim DEV vakasıyla, yeniden başlatılabilir, karantina kuralı; `sync_holdout.sh` yalnız docking girdilerini aktarır | gönderildi 24.11.2026 (`artifacts/20261123T2336Z_holdout_mn5/GONDERIM.md`) |

Ölçekleme (A7, `artifacts/20261028T184446Z_ft_adim_profili/SONUC.md`): pilotta paralellik işler arasındadır; bir koşunun içinde
DDP yoktur (etkin yığın boyutu dondurulmuş öğrenme hızı ızgarasının anlamını değiştirirdi). CPU öznitelik üretimi dizüstünde
kompleks başına yaklaşık 0,23 s; Görev 3 ölçümünde adımın %30'unu aşarsa arka planda ön yükleme eklenir.

## Sıra

1. Hesap açılınca `probe_mn5.sh` koşulur, çıktısı `artifacts/<damga>_mn5_yoklama/` altına konur.
2. Aşağıdaki "Yoklama sonrası kararlar" doldurulur ve `setup_mn5_env.sh` başındaki üç değişken ayarlanır.
3. Kod aktarılır, `setup_mn5_env.sh` koşulur, `ORTAM.json` makbuzu projeye kopyalanır.
4. ACC'de kısa bir duman işi; ardından Plan 5 Görev 2 eğitim dumanı.

Adım 1 ile 4 tamam (B1 ve B2, 16.11.2026; ayrıntı STATE ve `artifacts/20261116T102956Z_mn5_b2/`). MN5 düzeni:
`$MN5ROOT/KITE2` (kod, `SYNC.json`), `$MN5ROOT/kite2_wsl` (dizüstüyle aynı ağaç; MN5 ev dizininde `~/kite2_wsl` buna
bağlantı), `$MN5ROOT/wheels` (tekerlek önbelleğine bağlantı), `$MN5ROOT/weights` (Boltz-2 ağırlıklarının SHA256 denetimli
kopyası). Çekirdek derleyicisi: dizüstünde zig cc, MN5'te `CC=$(command -v gcc)` (RHEL 9 gcc 11.5; Triton'un C başlatıcısını
derler, çekirdeklerin kendisini değil). Hızlı yükleme önbelleği (`state_dict.pt`) dizüstündekiyle bayt eşit.

## Yoklama sonrası kararlar (B1, 16.11.2026)

Kaynak: `artifacts/20261116T102234Z_mn5_yoklama/` (`mn5_yoklama_acc.txt`: `probe_mn5.sh`; `mn5_ek_yoklama_acc.txt`:
`ek_yoklama.sh`, ikisi de salt okuma, ACC giriş düğümünde). Yer tutucular: `<proje>` SLURM hesap ve grup kodu, `<kullanıcı>`
MN5 kullanıcı adı (değerleri yalnız yoklama çıktısında).

| Soru | Neden önemli | Yanıt |
|---|---|---|
| `MN5ROOT` hangi dosya sistemi? | Ağır G/Ç ve 2 TB scratch kotası oraya yazılmalı (AGENTS.md disk düzeni) | GPFS. Grup kotaları: scratch 1,95 TB (sert sınır 2,05), projects 200 GB, home 80 GB (kullanıcı). `/gpfs/scratch/<proje>` ve `/gpfs/projects/<proje>` grup klasörleri var (setgid, grup yazabilir), kullanıcı alt klasörü yok; `$SCRATCH` tanımsız. **Karar:** `MN5ROOT=/gpfs/scratch/<proje>/<kullanıcı>/kite2` (B2'de oluşturulur). Scratch yedeklenmez; silme (purge) politikası doğrulanmadı, kalıcı küçük çıktılar (rapor, makbuz, seçilen ağırlık) `/gpfs/projects/<proje>` altına da kopyalanır. |
| ACC GPU modeli, sürücü ve CUDA sürümü | CUDA 13 destekleniyorsa dizüstüyle aynı torch ve cuEquivariance çekirdekleri; desteklenmiyorsa CUDA 12 derlemesi ve `use_kernels=false` | NVIDIA H100, 64 GB (65.247 MiB), hesaplama yeteneği 9.0; sürücü 595.91.07, sürücünün desteklediği CUDA 13.2. Düğüm başına 4 GPU, 80 çekirdek (bölümde 1.120 düğüm, 4.480 GPU). **Karar:** dizüstüyle aynı `TORCH=2.14.1` (cu130), `TORCH_INDEX` boş, cuEquivariance çekirdekleri açık; B2 duman işinde doğrulanır. Giriş düğümü GPU'ları başka kullanıcılarla paylaşımlı: orada GPU işi koşulmaz. |
| Giriş düğümünde dış ağ var mı? | Yoksa `OFFLINE=1`: tekerlekler ve ağırlıklar dizüstünde indirilip aktarılacak | Yok: pypi.org ve download.pytorch.org bağlantı zaman aşımı, astral.sh ad çözümü yok. **Karar:** `OFFLINE=1`; `build_wheelhouse.sh` ile tekerlekler, `uv` ikilisi ve uv'nin yönettiği Python 3.11.17 dizüstünde hazırlanıp aktarılır; Boltz ağırlıkları dizüstü önbelleğinden SHA256 ile. |
| SLURM bölüm adları, QOS ve iş sınırları | İş betikleri ve kuyruk stratejisi | `sinfo` izni yok (`scontrol show partition` çalışıyor). Bölüm `acc`. Hesabın QOS'ları: `acc_ehpc` (en çok 3 gün, kullanıcı başına çalışan iş sınırı tanımsız, en çok 366 bekleyen iş), `acc_debug` (2 saat, aynı anda 1 iş ve en çok 1 gönderim), `acc_interactive` (2 saat, yalnız etkileşimli giriş düğümü bölümü); GPP'de `gp_*` eşleri. **Karar:** pilot ve eğitim `acc_ehpc` ile; hesap ve QOS `ft_pilot_array.slurm`'a yazılmaz, `sbatch -A "$MN5_ACCOUNT" -q acc_ehpc` ile verilir (hesap kodu izlenen dosyaya girmez). GPU başına 20 çekirdek (betikteki `--cpus-per-task=20`) düğüm oranıyla uyumlu. Kısa sınamalar `acc_debug`. |
| Dosya sayısı kotası | TRUBA'da bu kotaya takılmıştık (yaklaşık 1 milyon dosya); eğitim havuzu çok sayıda küçük dosya üretir | `bsc_quota` dosya sayısını gösteriyor (şu an scratch 1, projects 15) ama dosya sınırı sütunu yok; `mmlsquota` kullanıcıya açık değil. **Karar:** sınır bilinmiyor sayılır; vakalar `sync_to_mn5.sh cases N` ile arşiv parçaları olarak aktarılır ve scratch'te açılır, venv sayımı B2'de `bsc_quota` ile izlenir. |
| Modül sistemi ne sunuyor? | GCC (çekirdek derlemesi) ve varsa hazır CUDA | Lmod 8.7. `cuda/11.8` ile `cuda/13.3` arası (13.2 dahil), `cudnn` yalnız CUDA 11/12 derlemeleri, `python/3.11.5-gcc` ve 3.12/3.13/3.14, `nvidia-hpc-sdk` 23.9 ile 26.5, `gcc/16.2.0_nvptx-tools-cuda13.2`, `cmake/4.1.2-gcc`, `mkl`. Sistem `python3` 3.9.21; `nvcc` modülsüz yok. **Karar:** ortam modüle bağlanmaz (uv ile Python 3.11.17 ve torch tekerleği kendi CUDA çalışma kitaplıklarını getirir); derleme gerekirse `cuda/13.2` modülü. |

İşletim sistemi RHEL 9.6, glibc 2.34 (`mn5_ek_yoklama2_acc.txt`): `build_wheelhouse.sh` varsayılanı
`x86_64-manylinux_2_28` uyumlu, değişiklik gerekmez.

Ek gözlemler: giriş düğümünde 160 mantıksal çekirdek (Xeon Platinum 8460Y+), 503 GB bellek. MN5 `~/.ssh` izinleri BSC
koşuluna uygun (grup ve diğerleri için yazma kapalı). Dönem başında bütçe ACC 190 bin çekirdek-saat (9.500 GPU-saat), GPP
10 bin çekirdek-saat, kullanım 0.

## Kurallar (ADR-K2-9)

- Kaynak kod, molekül girdileri ve sonuçlar yalnız bu hesaba ve depolamasına aktarılır; başka servise gitmez.
- Her koşuda GPU modeli, kod commit'i, ağırlık ve ortam SHA256'ları kayda geçer.
- Hız ölçümleri MN5'te yapılmaz; yalnız dizüstünde, başka iş eşzamanlı koşmazken.
- Plan 5 kuralı: eğitim MN5'te, bütün dev değerlendirmeleri dizüstünde.
- Yayınlarda çağrının teşekkür metni kullanılır (metin `../MN5_PROJECT/BASVURU/1_TR_BasvuruHakkindaGenelBilgiler_PilotErisim.pdf` içinde; depo dışıdır).
