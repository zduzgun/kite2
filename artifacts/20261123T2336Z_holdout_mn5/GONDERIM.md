# Nihai küme (holdout) MN5 koşusu: gönderim makbuzu (24.11.2026, 02:4x yerel / 23:4x UTC 23.11.2026)

Kullanıcı kararı (24.11.2026): "mn5 de 10 tane 3 saatlik kur yapıları her birine dağıt". Dondurulmuş protokol ADR-K2-24 (`protocol_freeze_final.json`,
kopyası bu klasörde, SHA256 60a743ce...) değişmedi. Bu belge koşu SONUCUNDAN ÖNCE yazıldı ve itildi; hiçbir sonuç görülmedi.

## Ne gönderildi
- Ön denetim işi `49360391` (`acc_debug`, 20 dk, `PREFLIGHT_ONLY=1`): yalnız dondurma SHA256, ağırlık önbelleği ve DEV vakası 10QH ile uçtan uca koşu; holdout'a dokunmaz.
- Holdout dizisi `49360393_[0-9]` (`acc_ehpc`, bölüm `acc`, 1 GPU + 20 çekirdek, 3:00:00 her biri). Parça k = `shard_k.txt`; her iş kendi vakalarını sırayla 20261201, 20261202, 20261203 tohumuyla koşar.
- Hesap kodu ve kullanıcı adı izlenen dosyalara yazılmaz (ADR-K2-16); `sbatch -A <hesap>` uzakta `id -Gn` ile bulunur.

## Dağıtım (`PLAN.json`, `holdout_plan.py`)
1284 holdout vakası, 10 parça: girdisi olan 1183 vaka (parça başına 118-119 vaka, 354-357 görev, toplam 3549), girdisi olmayan 101 vaka (CLI hemen `E_INPUT_MISSING` yazar; paydada başarısız).
Maliyet tahmini parçalar arasında 3180,1-3183,0 s/tohum (dev'den uydurulan, yalnız girdi boyutuna dayanan vekil; sonuca bakılmadı). Toplam görev 3852 (1284 x 3).
Dizüstü ölçeğinde görev ~26,5 s; H100'de daha kısa beklenir (ölçülmedi; hız ölçümü MN5'te yapılmaz). Süre bütçesi: iş 9800 s sonra yeni görev başlatmaz (çıkış 10, kalan görevler için aynı komut yeniden gönderilir).

## Ortam (ADR-K2-9 koşul 2)
- Kod: git `ad4d1cfd` (`SYNC.json`), dondurulmuş 61 dosyanın 59'u MN5'te SHA256 ile doğrulandı (docs/DESIGN.md ve baselines tsv MN5'e aktarılmaz; dizüstünde doğrulandı).
- Girdiler: yalnız `reseptor_hazirlanmis.pdb`, `box.json`, `query.sdf` (kristal ligand aktarılmadı), 1183 holdout + 1 DEV ön denetim vakası, SHA256 denetimli.
- Paketler: MN5 boltz_venv dondurulmuş dizüstü ortamıyla aynı, farklar: `cuda-bindings` 13.5.0 (dizüstü 13.4.4), `cuda-pathfinder` 1.9.0 (1.8.3), `nvidia-nvjitlink` 13.5.37 (13.4.92) ve fazladan `wheel`; torch 2.14.1 cu130, cuEquivariance 0.13.0, boltz 2.2.1, rdkit, numpy, numba aynı. Her işin makbuzu (`receipt_<iş>_<parça>.json`) GPU modeli, sürücü, paket dökümü SHA256 ve ağırlık önbelleği SHA256'sını kaydeder.
- GPU: ACC düğümü NVIDIA H100 64 GB (dizüstü RTX 4070 değil). Sayısal çıktı dizüstüyle bayt düzeyinde aynı olmaz (ADR-K2-13 dersi: difüzyon kaotik); nihai koşu tek ortamda (MN5), karışık ortam yok.
- G-HIZ bu koşuda ölçülmez; yalnız dizüstünde (adil hız v2), ayrı adım.

## Sonuç okuma kuralı
Sonuçlar bitince dizüstüne çekilir ve dondurulmuş değerlendirme koduyla (`kite2.eval`, `pilot_report.py`/`dev_gate.py` mantığı, G_DOGRULUK: eşleşik bootstrap GA alt sınırı > 0, 10000 tekrar) tek seferde analiz edilir; ikincil analizler S1/S2 karar vermez. Çöken ya da zaman aşımına uğrayan görev paydada başarısızdır ve sessizce yeniden denenmez; yalnız `result.json`'u olmayan yarım görevler (süre dolması) yeniden koşulur. Art arda 5 bilimsel olmayan hata (ok, E_NO_VALID_SAMPLE, E_INPUT_MISSING dışı) ortam bozuk sayılır: görevler `quarantine/`'e taşınır, iş durur (çıkış 4), bitmiş sayılmaz.

## Ek 1 (24.11.2026, 00:5x UTC): ilk ön denetim işi başarısız oldu, eksik girdi tamamlandı (holdout'a dokunulmadı, hiçbir sonuç görülmedi)
- `49360391` (ön denetim, DEV vakası 10QH): durum `E_RESCORE_INPUT`, çıkış 3, holdout görevi başlamadı. Neden: ChemPLP cilası `receptor.pdbqt` (kutu dosyasının klasöründe) ve `query.pdbqt` (sorgu SDF'inin yanında) ister (`rerank.py:82`); `sync_holdout.sh` ilk sürümü yalnız `reseptor_hazirlanmis.pdb`, `box.json` ve `query.sdf` göndermişti (benim eksiğim; dizüstü dev koşuları bu dosyaları klasörde buluyordu).
- Düzeltme: `sync_holdout.sh` pdbqt dosyalarını da gönderir; `ONLY_PDBQT=1` ile yalnız eksik 2368 dosya (1184 vaka x 2, 550 MB) MN5'e eklendi (`cp -n`: var olan dosyaya dokunulmaz, SHA256 denetimli, `SHA256SUMS.pdbqt`). Kod, yapılandırma, plan ve bekleyen dizi `49360393_[0-9]` değişmedi (kuyruk sırası korundu); dondurulmuş protokol etkilenmedi (girdiler dev koşusundakiyle aynı hazırlık dosyaları).
- Yeni ön denetim işi `49361378` (acc_debug) gönderildi; dizi bu denetim geçmeden de başlayabilir (her iş kendi ön denetimini yapar; tutmazsa holdout'a dokunmaz).

## Ek 2 (24.11.2026, 15:4x UTC): 3 saatlik dizi iptal edildi, 40 dakikalık parçalara geçildi (kullanıcı kararı "40 dk parça"; hiçbir sonuç görülmedi)
- Neden: `49360393_[0-9]` ~19 saat PENDING kaldı, Slurm tahmini başlangıç 2026-12-04 15:49 (öncelik 63.511 kötü değil; aynı hesaptaki 40 dakikalık `rldiff` işleri sürekli başlıyor, 3 saatlik işler başlamıyor). Kullanıcı kararı: diziyi iptal et, 40 dakikalık parçalara çevir. Dizi `scancel` ile iptal edildi (hiç koşmadı, çıktı yok).
- Değişiklik (commit 078927e, yalnız organizasyon; dondurulmuş motor, yapılandırma, protokol ve 59 dosya SHA256'sı aynı): `holdout_shard.py` aynı parçayı birden çok kopyanın paylaşması için görev kilidi (`runs/<kimlik>_<tohum>.lock`, atomik `mkdir`, 1500 s'den eski kilit devralınır), `--budget-s 2340` (kalan süre < 150 s ise yeni görev yok; görev zaman aşımı kalan süreye sığdırılır ve SIĞDIRILMIŞ zaman aşımı gerçek sonuç sayılmaz: görev atılır, sonraki kopya yeniden koşar), alınabilir görev yoksa ön denetimsiz çıkış, çıkış kodları 10 (süre doldu) ve 11 (kalanlar başka kopyalarda); `holdout_run.slurm` 40 dakika, 10 ve 11 Slurm'da başarılı sayılır (yalnız 3 ön denetim ve 4 ortam bozuk FAILED). Birim testleri `tests/engine/test_holdout_shard.py` 6/6 (kilit, bayat kilit, tam koşu, başka kopyada kalanlar, sığdırılmış zaman aşımı atılır, gerçek zaman aşımı ve karantina). Kod MN5'e eşitlendi (git 078927e), MN5'te dondurulmuş SHA256 59/59.
- Gönderim: 6 dizi x `--array=0-9` (dizi k = parça k), yani 60 iş x 40 dk: `49378916` ile `49378921` (`acc_ehpc`, 1 GPU). Sayı bilerek ılımlı tutuldu (aynı hesapta başka oturumun işleri var; H100 kararlı görev süresi henüz bilinmiyor); biten görev atlanır, bitince kalan görev varsa aynı komutla ek kopya gönderilir (kullanıcı kararının kapsamında: aynı sbatch, yalnız kopya sayısı).
- Kaçınılan: kopyaların aynı görevi iki kez koşması (kilit), yarım dizinin sonuç sayılması (result.json yoksa yeniden koşulur), bütçeye sığdırılmış zaman aşımının başarısızlık sayılması (atılır).
