# Seçim farkı tanısı: Apex havuzunda doğru poz var ama birinci seçilmiyor, neden? Ön kayıt (22.11.2026)

Bu belge poz RMSD'leri hesaplanmadan ve kural sınanmadan ÖNCE yazıldı ve itildi. Kullanıcı kararı: "Seçim farkını araştır".
Bu bir TANI çalışmasıdır, aday ya da yeni KITE2 kuralı değildir. Yeni docking ve GPU yok; kural, eşik, aday ve dev bakış sayacı (1/12) değişmez; KITE3 klasörleri salt okunur, çıktı yalnız bu klasöre yazılır; holdout vakalarına dokunulmaz.

## Soru ve arka plan

Önceki sonuç (`artifacts/20261122T1700Z_apex_k2_havuz_ust_sinir/`): KITE2 dev 228 vakanın Apex kaydı olan 213'ünde Apex havuzunda ≤ 2 Å poz 189/213 (%88,7), Apex birinci poz (≤ 2 Å ve PB) 131/213 (%61,5): 58 vakada havuzda doğru poz var ama birinci seçilmiyor, 24 vakada havuzda hiç yok. KITE2 pozlarını eklemek seçimi iyileştirmedi (131 -> 133/132/131, gösterilmiş fark yok).
Bu çalışma 58 vakalık seçim kaybının yapısını soruyor.

## Veri (salt okunur)

- Apex 4 motorlu havuz: `KITE3_PRODUCT/deliveries/apex-truba-dual-fbench-20261120/results/linux/shard-*.tar.gz` (`cases/<id>/poses.sdf`, `run.json`: poz başına üç model skoru, `cnn_score` (üç ortalaması), `source_engine`, `engine_rank`, `native_score`, `cnn_rank`). Alıcı ve girdiler: aynı teslimatın `inputs/shards`.
- Panel: KITE2 dev 228 vakanın Apex kaydı olan aynı 213 vaka (geliştirme paneli; bağımsız test değildir).
- Değerlendirici: KITE2'nin `mapped_rmsd` (≤ 2 Å) ve havuzun bütün pozları için; PB yalnız seçilen pozlar için ve yalnız raporlanacak kurallar için ayrıca hesaplanır. Tanı başarısı yalnız RMSD ≤ 2 Å (PB'siz); Apex birinci poz PB'li sayısı (131) ayrıca anılır.

## Yapılacak analizler (sonuca bakmadan sabit)

- **A1 kayıp anatomisi (kural R0 = mevcut Apex kuralı: üç CNN ortalaması):** havuzda doğru poz olup birinci yanlış olan vakalarda (a) seçilen pozun RMSD dağılımı (2 ile 3 Å yakın ıska, 3 ile 5 Å, > 5 Å); (b) en iyi doğru pozun CNN sırası (ortanca, dağılım) ve skor farkı (birinci eksi en iyi doğru poz); (c) havuzdaki doğru poz sayısı ve oranı; (d) seçilen pozun ve en iyi doğru pozun kaynak motoru.
- **A2 sırayla başarı:** CNN sırasına göre ilk k pozdan en az biri doğru olan vaka sayısı (k = 1, 2, 3, 5, 10).
- **A3 tek sinyal kuralları** (hepsi önceden yazıldı, yeni kural eklenmez, parametre taraması yok). Her biri birinci pozu seçer; tie: `pool_index` küçük olan:
  - R0: üç CNN modelinin ortalaması (mevcut).
  - R1, R2, R3: `dense_1_3`, `dense_1_3_PT_KD_3`, `crossdock_default2018_KD_4` modellerinin her biri tek başına.
  - R4: üç modelin en küçüğü (muhafazakâr uzlaşı).
  - R5 (yoğunluk bandı): CNN ortalaması en yüksek skorun %90'ına ya da üzerine çıkan pozlar arasında, ≤ 2 Å komşu poz sayısı (havuzdaki diğer pozlar, ağır atom RMSD'si, simetri düzeltmesiz, aynı atom sırası şartıyla) en çoğu olan poz; eşitlikte CNN ortalaması yüksek olan.
  - R6 (saf yoğunluk): ≤ 2 Å komşu sayısı en çok olan poz; eşitlikte CNN ortalaması yüksek olan.
  - Her kural için birinci poz başarısı (≤ 2 Å), R0'a göre eşleşik kazanılan/kaybedilen vaka ve kesin McNemar p. Çoklu karşılaştırma (6 kural) bu belgede bildirilir: Bonferroni eşiği 0,05/6 ≈ 0,0083.
- **A4 katmanlama:** seçim kaybı ligand burulma sayısına (panel `torsions`) ve seçilen pozun motoruna göre; kayıp esnek ligandlarda mı yoğun?
- Ek betimleyici: aynı 213 vakada KITE2 havuzunda (≤ 10 poz) doğru poz var (140/138/133) ama KITE2 birinci poz 111/110/110: KITE2 tarafındaki seçim kaybı sayısı.

## Yorum kuralı (önceden)

- Bu çalışma R1-R6'dan birini ancak şu iki koşul birlikte sağlanırsa "dev'de görülen iyileşme" diye işaretler: R0'a göre net kazanç ≥ 6 vaka (213 vakanın yaklaşık %3'ü) ve McNemar p < 0,0083 (Bonferroni). Aksi halde: "dev'de bu kurallarla görülen iyileşme yok".
- Görülen her iyileşme bir HİPOTEZDİR: 213 vakalık geliştirme paneli üzerinde 6 kuraldan en iyisi seçilmiş olur, bağımsız bir doğrulama paneli bu oturumda yoktur (KITE2 holdout'u ve diğer F_Bench vakaları nihai değerlendirmeyi kirletmemek için kullanılmaz). Rapor bunu açıkça yazar; "üstünlük" iddiası yazılmaz.
- Yeni kural benimsenmez ve KITE2/Apex yapılandırması değişmez; sonuç yalnız bir sonraki adımın (bağımsız doğrulama ya da başka yön) gerekçesidir.

## Sınırlar (baştan)

- Dev paneli; Apex mod seçimi geçmişi ve KITE2 dev ayarı var. Tek Apex koşusu.
- Yoğunluk kuralları simetri düzeltmesiz RMSD kullanır (simetrik ligandlarda komşu sayısı eksik sayılabilir, tutucu yönde).
- PB seçilen pozlar için; tanı RMSD temellidir.

Maliyet: yalnız CPU, havuzdaki yaklaşık 28 bin poz için dakikalar düzeyinde.
