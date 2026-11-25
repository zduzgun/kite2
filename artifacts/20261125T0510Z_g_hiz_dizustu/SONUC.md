# G-HIZ dizüstü ölçümü sonucu (25.11.2026)

Motor `kite2_v1` (dondurulmuş, ADR-K2-24). Ön kayıt `ONKAYIT.md` (koşudan önce itildi, f2fad2d) ve Ek 1 (tekrardan önce itildi, 2a2eebd). Cihaz: RTX 4070 Laptop 8 GB, WSL2, AC güç, yüksek performans planı. Küme: holdout'un girdisi olan 1183 vakasından sabit tohumlu (`random.Random(20261125)`) rastgele 150 vaka, motor tohumu 20261201, görev başına ayrı süreç, GPU'da tek işçi. YALNIZ SÜRE ölçüldü; poz, RMSD ve PB okunmadı.

## Karar: G-HIZ SAĞLANDI (geçerli koşu: tekrar)

Kapı: girdili görevlerin `wall_s` ortancası < 30 s VE ölçüm geçerli (kirli örnek <= %5).

| Koşu | Ortanca | %95 GA (bootstrap) | Ortalama | p90 | En az, en çok | Geçerlilik | Sınıf |
|---|---:|---|---:|---:|---|---|---|
| Koşu 1 (`kosu/`) | 28,649 s | [27,427; 29,038] | 28,394 s | 34,4 s | 6,5; 41,0 | GEÇERSİZ (kirli örnek 10/144 = %6,94) | kapı sayılmaz |
| **Tekrar (`kosu_tekrar/`)** | **28,234 s** | **[27,636; 29,159]** | 28,288 s | 33,6 s | 10,4; 39,4 | geçerli (ön kayıtlı kirli %0,0; sıkı ağaç dışı yük %0,69) | **G-HIZ SAĞLANDI** |

Tekrar koşusu 150/150 görev, durumlar `ok` 145, `E_NO_VALID_SAMPLE` 3, `E_RES_NUMBERING` 2, zaman aşımı 0, çıkış 0. Koşu 1 ile aynı. Üst GA sınırı 29,16 s < 30 s. Ön kayıtlı "sınıra yakın" notu geçerlidir (ortanca 28 ile 30 s arasında): kapı kararı noktasal ortancaya göredir ve sağlandı, ama pay 1,8 s'dir ve görevlerin %32'si tek tek 30 s'yi aşar.

## Neden iki koşu

Koşu 1 ön kayıtlı geçerlilik kuralına takıldı: kirli örneklerin hepsi başka bir oturumun aynı WSL'deki `rustc` derlemesiydi (108 ile 360 % CPU, yük ortalaması 7,25'e kadar). Ek olarak makine koşu sırasında 147 dk uykuya geçti (keep-awake oturum boşta kalınca bitmişti; süreler monotonik saatle ölçüldüğünden etkilenmedi, en uzun görev 41,0 s). Ön kayıtlı hüküm gereği (Ek 1) nedeni gidererek aynı 150 kimlikle yeni klasörde bir kez yeniden koşuldu: görev öncesi yabancı yük bekletmesi, süreç ağacına duyarlı izleme (python dahil), tur boyunca keep-awake. Bekletme koşuda yalnız bir kez devreye girdi (15 s, başka bir oturumun ~95 % CPU `python` süreci). İki koşu da raporlanır; kapı yalnız geçerli koşuya dayanır.

## Betimleyici (kapı değil)

| | Koşu 1 | Tekrar |
|---|---:|---:|
| `ok` görevlerin ortancası | 28,724 s | 28,383 s |
| İlk 10 görev (soğuk başlangıç) ortancası | 31,398 s | 30,005 s |
| Kalan 140 görev ortancası | 28,373 s | 28,056 s |
| 30 s ve üstü görev oranı | %34,7 | %32,0 |
| Aşama ortancaları (model yükleme / `predict` / cila) | 4,13 / 17,91 / 1,98 s | 3,77 / 17,64 / 3,50 s |
| GPU ısısı en çok | 67 °C | 59 °C |
| Görev sonrası GPU kısıtlama kodu | 0x1 (boşta) 145, 0x400 5 | 0x1 146, 0x400 4 |

- İki koşunun görev bazında eşleşik farkı (tekrar eksi koşu 1): ortanca -0,12 s, ortalama -0,11 s; Pearson r = 0,60 (süre büyük ölçüde vakaya bağlı, token sayısıyla r = 0,47 ile 0,61). Birleştirilmiş 300 görev ortancası 28,448 s. İlk 50 görev her iki koşuda daha yavaş (30 ile 32 s): görevler aynı sırada koşuldu, bu vaka bileşiminden geliyor görünüyor; ısı ya da önbellekle açıklanmadı.
- Cila ortancası tekrarda 1,98 yerine 3,50 s (paralel cila CPU'ya duyarlı); uçtan uca ortancayı belirgin değiştirmedi.
- Karşılaştırma bilgisi: MN5 H100 ortancası 17,19 s (hız kapısı değil); dev dizüstü ortancası 26,5 s (`kite2_v1`, n=10, kayıtlı), 25,7 s (TF32 yapılandırması, benimsenmedi). Holdout örneği dev'den yaklaşık 1,7 s yavaş (vaka bileşimi).

## Sınırlar (baştan yazılanlara ek)

- 150 vakalık örnek; tam 1183 girdili görev ölçülmedi. Sonuç bu örnek, bu cihaz (RTX 4070 Laptop) ve bu motor için geçerlidir; başka cihazlara genellenmez.
- Tek motor tohumu; tek makine; Windows tarafı CPU yükü WSL kaydında görünmez (koşu öncesi ve sonrası Windows CPU: koşu 1 için 8 ve 5 %, tekrar için 7 ve 11 %).
- Sıcak sayfa önbelleği (görev başına süreç için temsilî) ve sıralı koşu; ilk görev dahil bütün görevler ortancaya girdi (tekrarda ilk görev 38,1 s).
- Holdout girdilerine ikinci kez dokunuldu: yalnız süre için, kullanıcı onayıyla (ADR-K2-26). Pozlar `~/kite2_wsl/work/20261125T0510Z_g_hiz_dizustu/` altında kaldı, değerlendirilmedi ve doğruluk analizine girmedi.

## Dosyalar ve SHA256

| Dosya | SHA256 |
|---|---|
| `sonuc_gercek.json` (koşu 1) | de6d61e7b570aeeac2f0c0f7f0af823e3d9311928125a55e3e49086e0170be24 |
| `sonuc_tekrar.json` (tekrar) | 1617964de253b6d52423f3c7e539c79df5f316327a8044abaae952d8c93baf2e |
| `kosu/rows.jsonl` | e11357fba50da3b115b315246b8ffde2988f728362172be3a6f2514e41def0c0 |
| `kosu_tekrar/rows.jsonl` | dafb1c49b15fa6032408c55302b438e1ded7e04157f58feb6687773ee8a11f18 |
| `kosu_tekrar/load_log.json` | 21a4e2279b6c9522876545a5496aca2275f6c1e5285589dd64a972e27230c695 |
| `hiz_ids.txt` (150 kimlik) | b7662e676090b0fdef53f5b2ecdce5c1b35538919b8516013cec22588beda2ff |

Her koşunun `run.json` dosyasında 61 dondurulmuş dosya özeti denetimi (hepsi eşleşti), git başı, yapılandırma ve motor özetleri vardır; betik özetleri `sha256_gercek.txt` ve `sha256_tekrar.txt`.

## Sıradaki (kullanıcı kararı)

Her iki nihai kapı da kapandı: G_DOGRULUK geçti (Vina karşısında +4,49 puan, GA [1,79; 7,17]) ve G-HIZ sağlandı (dizüstü ortanca 28,23 s). Açık işler: yayın metnine işleme (ayrı iş), C1/C2/C3 ikincil bulgusunun ürün için değerlendirilmesi (yeni ön kayıt ve yeni doğrulama kümesi ister), GNINA'nın KITE2'den anlamlı iyi olması (betimleyici) bakımından ürün konumlandırması.
