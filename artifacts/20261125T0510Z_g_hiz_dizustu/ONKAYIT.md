# G-HIZ dizüstü ölçümü: ön kayıt (25.11.2026, koşudan ve hiçbir holdout süresi görülmeden önce)

Bu belge ölçümden ÖNCE yazıldı ve itildi. Kullanıcı kararları: "Evet, geçelim" (G-HIZ dizüstü ölçümüne geçilsin) ve küme sorusuna "Holdout'tan 150 vaka". Motor `kite2_v1` dondurulmuştur (ADR-K2-24); bu ölçüm motoru, protokolü, doğruluk sonucunu ya da kapıları değiştirmez.

## Soru

Dondurulmuş `kite2_v1`, adil hız v2 düzeninde dizüstünde (RTX 4070 Laptop 8 GB, WSL2) görev başına uçtan uca süre ortancası bakımından G-HIZ'ı (ortanca < 30 s) sağlıyor mu? Dondurulmuş protokol küme belirtmez; DESIGN bölüm 6 "kilitli nihai kümede" der.

## Küme ve holdout kuralı (bilinçli, kullanıcı onaylı istisna)

- Holdout'un (1284 vaka) girdisi olan 1183 vakasından sabit tohumla rastgele 150 vaka: `random.Random(20261125).sample(sorted(girdili), 150)` (`hiz_sec.py`; `hiz_ids.txt`, SHA256 `b7662e676090b0fdef53f5b2ecdce5c1b35538919b8516013cec22588beda2ff`). Seçim yalnız kimliğe ve girdi dosyasının varlığına dayanır; hiçbir sonuç okunmadı.
- Motor tohumu 20261201, tek tohum. 150 görev, görev başına ayrı süreç.
- AGENTS.md "holdout bir kez" kuralı doğruluk koşusu içindir (MN5'te 3 tohumla koşuldu). Bu ölçüm holdout girdilerine ikinci kez dokunur ama YALNIZ SÜRE ÖLÇER: poz, RMSD ve PB bu koşu için hiçbir aşamada okunmaz ve değerlendirilmez; çıktılar `~/kite2_wsl/work/20261125T0510Z_g_hiz_dizustu/kosu/` altında kalır ve doğruluk analizine girmez. Kristal ligand zaten motor girdisi değildir. Bu istisna ADR-K2-26'da yazılacaktır.

## Motor ve ortam (sabit)

- `configs/kite2_v1.json` (dondurulmuş; `skip_confidence` ve TF32 kapalı, paralel cila varsayılan açık, `KITE2_RESCORE_WORKERS` ayarlanmaz), koşucu parçaları dondurulmuş `tools/kite2_run.py` (`dock_cmd`, `run_task`, `_monitor`). Yeni kod yalnız `hiz_kos.py` (kimlik denetimi, sıra, devam, GPU durumu kaydı), `hiz_degerlendir.py` ve `hiz_sec.py`.
- Başta 61 dondurulmuş dosya özeti denetlenir (uyuşmazlıkta durur), commitlenmemiş değişiklik (`src tools configs splits`) varsa başlamaz.
- Başka koşu yok, yük 1,0 altında üç ardışık 30 s denetim sonrası başlar; tek işçi; AC güç, yüksek performans planı (kayıt `guc_durumu_*`). Koşu sırasında dizüstünde başka iş çalıştırılmaz (bu oturum yalnız bekler).
- `wall_s` süreç başlangıcından çıkışa (model yükleme dahil), RMSD ve PB hariç; zaman aşımı 900 s.

## Kapı (ölçüt sonuca bakılarak değişmez)

- **Birincil sayı:** girdili 150 görevin `wall_s` ortancası (görevin durumu ne olursa olsun, zaman aşımı dahil).
- **G-HIZ sağlandı:** ortanca < 30,0 s VE ölçüm geçerli.
- **Ölçüm geçerliliği:** 30 s'lik yük örneklerinin `python` ve `ps` dışındaki bir sürecin >= %25 CPU kullandığı oranı <= %5 (tf32 ön kaydındaki tanım). Geçersizse sonuç kapı sayılmaz; nedeni giderilir ve yeni klasörde bir kez yeniden koşulur, iki koşu da raporlanır.
- **G-HIZ sağlanmadı:** ortanca >= 30,0 s ve ölçüm geçerli. AGENTS.md gereği durulur, STATE'e yazılır, kullanıcıyla tartışılır; hiçbir ayar sonuca bakılarak değiştirilmez.
- İlk görev soğuk, sonrası sıcak sayfa önbelleğidir (görev başına süreç için temsilî: üretimde de önbellek sıcak olur); ilk görev dahil bütün görevler ortancaya girer, ilk 10 görev ayrıca raporlanır. Duman denemesi (1 dev vakası, sayılmaz) önbelleği ısıtmış olabilir.

## Betimleyici (kapı değil, her durumda raporlanır)

Bootstrap %95 GA'sı (10000 tekrar, tohum 20261125), yalnız `ok` görevlerin ortancası, ortalama, p90, aşama ortancaları, ilk 10 görev ile kalanın ortancası, görev sonrası GPU ısısı ve SM saati. H100 (MN5) ortancası 17,19 s hız kapısı değildir; karşılaştırma yalnız bilgi içindir. Dev dizüstü ortancaları: 26,5 s (`kite2_v1` n=10, kayıtlı), 25,7 s (TF32 yapılandırması, benimsenmedi).

## Yorum kuralı (önceden)

- Sağlandıysa: "G-HIZ, 150 holdout vakalık örnekte dizüstü RTX 4070 Laptop için sağlandı (ortanca X s, GA [a, b])" yazılır. Başka makineler ve tüm 1183 görev için genellenmez; tam küme ölçülmedi.
- Ortanca 28 ile 30 s arasındaysa "sınıra yakın" notu eklenir; kapı kararı yine noktasal ortancaya göredir.
- Hiçbir sonuç yeni kapı, ek koşu, holdout doğruluk yeniden koşusu ya da motor değişikliği başlatmaz.

## Sınırlar (baştan)

150 vaka örneği (tam 1183 görev değil); tek tohum; Windows tarafı CPU yükü WSL yük kaydında görünmez (öncesi ve sonrası Windows CPU yüzdesi kaydedilir); laptop GPU güç ve ısı sınırı koşu sırasında oynayabilir (görev sonrası GPU durumu kaydedilir); tek makine.

## Kuru deneme (sonuçtan bağımsız)

`hiz_degerlendir.py`, tf32 aşama 2 dev koşusuyla denendi (ortanca 25,683 s, STATE'teki 25,7 ile aynı). `hiz_kos.py` tek dev vakasıyla (10QH) uçtan uca denendi (çıkış 0, 61 dondurulmuş dosya denetimi geçti); bu sayı sayılmaz. Betikler, bu ön kayıt itildikten sonra gerçek koşu başlayana kadar değiştirilmez; SHA256'lar `sha256_gercek.txt` içine koşu başında yazılır.

## Yöntem ve kayıt

Sıra: ön kayıt ve betikler itilir, `kos.sh` (parametresiz) 150 görevi koşar, `hiz_degerlendir.py` `sonuc_gercek.json` yazar, SONUC.md ve STATE yazılır. Ham çıktılar `~/kite2_wsl/work/20261125T0510Z_g_hiz_dizustu/kosu/`; satırlar ve yük günlüğü `artifacts/20261125T0510Z_g_hiz_dizustu/kosu/`.

## Ek 1 (25.11.2026, tekrar koşusundan ÖNCE): ilk koşu geçersiz çıktı, ön kayıtlı tekrar kuralı uygulanıyor
- **Koşu 1** (`kosu/`, 05:12 ile 08:57 UTC, çıkış 0, 150/150 görev): ortanca 28,649 s, bootstrap %95 GA [27,427; 29,038], `ok` görevlerin ortancası 28,724 s, p90 34,4 s, en az 6,5 en çok 41,0 s; durumlar `ok` 145, `E_NO_VALID_SAMPLE` 3, `E_RES_NUMBERING` 2; zaman aşımı 0. Ön kayıtlı geçerlilik: kirli örnek 10/144 = %6,94 > %5, yani ölçüm GEÇERSİZ ve kapı sayılmaz (ön kayıtlı kural). Noktasal ortanca 30 s altında olsa da koşu 1'e dayanarak kapı kararı verilmez.
- **Neden:** on kirli örneğin hepsi `rustc` (108 ile 360 % CPU, yük ortalaması 7,25'e kadar; koşunun 36,0 ile 38,7 ve 44,2 ile 45,8. dakikaları): aynı WSL'de başka bir oturumun cargo derlemesi. Ayrıca (a) makine koşu sırasında yaklaşık 147 dk uykuya geçti (keep-awake oturum 5 dk boşta kalınca bitti; yük kaydında 146,8 dk boşluk; süreler monotonik saatle ölçüldüğünden hiçbir görev süresi şişmedi, en uzun 41,0 s); (b) ön kayıtlı kirli tanımı `python`'u saymadığından başka oturumların `python` işleri (bu oturum sırasında KITE3 değerlendirmesi ~105 % CPU) görünmezdi. İlk 50 görevin ortancası 31,9 s, sonraki 100 görevin 25 ile 27 s: açıklanamadı (WSL kaydında yabancı yük yok; Windows tarafı görünmez).
- **Karar (ön kayıtta yazılı hüküm):** nedeni gidererek yeni klasörde (`kosu_tekrar/`) BİR kez yeniden koş. Aynı 150 kimlik (`hiz_ids.txt`), aynı motor ve tohum, aynı kapı ve yorum kuralı. Yalnız koşu yönetimi değişir: (1) `--bekle-yabanci`: her görevden önce süreç ağacımız dışında, `ps` dışında, pcpu >= 25 olan süreç (python dahil) varsa 15 s aralıkla beklenir (görev başına en çok 1800 s; bekleme satıra yazılır); (2) yük kaydı süreç ağacına duyarlı `yabanci` alanı taşır; (3) geçerlilik: ön kayıtlı tanım VE ağaç dışı (python dahil) örnek oranı; ikisinden KATI olan belirler (<= %5); (4) keep-awake koşu boyunca tutulur. Görev başına Windows CPU kaydı denendi ama powershell başlangıcı 21 s sürdüğü için bırakıldı (koşu öncesi ve sonrası Windows kaydı kalır).
- Bekletme görev sürelerini kısaltmaz, yalnız yabancı yük varken başlatmayı geciktirir; kirliliği azaltır, kapı lehine yanlı değildir. Tekrar da geçersiz çıkarsa "ölçüm geçersiz" yazılır, daha fazla tekrar yapılmaz ve karar kullanıcıya kalır. İki koşu da raporlanır.
