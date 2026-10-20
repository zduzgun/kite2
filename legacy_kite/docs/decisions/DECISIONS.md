# KITE karar günlüğü

En yeni karar en üsttedir. LIPDock dönemi kararları kaynağıyla birlikte özetlenmiştir (özgün metinler `../LIPDOCK/LIPDock_Codex/docs/decisions/DECISIONS.md`).

## 11.10.2026 ADR-F2-GNINA-LOCAL: GNINA yerelde, süre kazanımı varsa GPU

Kullanıcı GNINA'nın yerelde çalıştırılmasını ve hız kazandırıyorsa GPU kullanılmasını onayladı; Boltz-2 TRUBA için bekler. GNINA'nın mevcut yerel 1.3.3 statik ikilisi (SHA256 `3340c1f49cd3c7c84d8699182a1c6af13c7fa2a22448d1204640446106f72172`, master:6fe1ce2) ve mevcut CUDA 12/cuDNN 9 önbellekleri kullanılır; kurulum veya indirme yapılmaz. Bu ikili, aynı sürüm etiketli TRUBA SIF ikilisinden farklı derlemedir ve protokolde ayrı tanımlanır. Hazırlanmış girdiler, kutu, üç tohum, exhaustiveness 8, num_modes 9, CPU 1 ve CNN varsayılanları korunur. Üç vaka yalnız kimlik hash'inden seçilerek CPU/GPU süreleri ölçülür; GPU denemeleri başarılı, GPU etkin ve ortanca GPU süresi daha kısaysa yalnız `--no_gpu` kaldırılır. Deneme çıktıları F3'e verilmez; poz, skor veya RMSD incelenmez. Koşu ve hash mühürleri yeni `artifacts/20261011T031647Z_bench_f2_gnina_local/` çalışmasında tutulur; eski TRUBA bundle'ları değiştirilmez.

## 04.10.2026 ADR-K1-1: Aramada ızgara, son sıralamada kesin PLP

K1 (dondurulmuş eşik: |ızgara - referans| p95 ≤ 1) dev koşusunda kaldı (p95 2,86; Spearman ortancası 0,997). Fark yalnız PLP teriminde ve neredeyse hep pozitif (10127 adayın 5'inde negatif, en küçük -0,064): parçalı doğrusal PLP kuyularının dışbükey kırıklarında 0,3 Å trilineer enterpolasyon değeri yukarı tahmin eder; itici çekirdek ve A-B rampası 3B'de içbükey olabildiğinden işaret bir garanti değil, ampirik sonuçtur (0,15 Å'da fark üçte bir ile dörtte bire iner). Karar (kullanıcı, 04.10.2026): arama Korb'daki gibi 0,3 Å ızgarada kalır; her yerel aramanın son pozu referans skorerle yeniden skorlanır ve poz seçimi, sıralama ve raporlanan skor kesin değerdir. K1 FAIL kaydı ve eşiği değişmez. Bu tasarımın sınavı K3'tür; K0 dev verisindeki referans seçim sonucu (111/186) karardan önce görüldüğü için kanıt sayılmaz.

## 04.10.2026 ADR-K0-1: K0/K1 uygulama protokolü

K0 kapısı DESIGN bölüm 7'deki haliyle kalır. Vina kolu skoru tüm adaylarda INTER + INTRA'dır (dosyadaki VINA RESULT tohuma özgü UNBOUND çıkardığı, tek poz kipleri pozun kendi iç enerjisini çıkardığı için karşılaştırılamaz; 5SIS_JSM ölçümleri STATE 04.10.2026). Ön denetimde `--local_only` aynı pozu dosyaya göre 0,04 ile 0,24 kcal/mol kötüleştirdiği için (5/5 vaka) her aday, havuz pozları dahil, aynı başlangıçtan `--local_only` ile küçültülür ve Vina skoru ile RMSD'si bu çıktıdan alınır (simetrik kural, kullanıcı kararı 04.10.2026). Kristal aday tüm graf/stereo eşlemelerinden en küçük uydurma RMSD'li olanla kurulur. Kristalsiz K0-P ve kurtarma dökümü önceden kayıtlı rapordur; yalnız kristal seçimleriyle taşınan geçiş kurtarma kanıtı sayılmaz. Geçerlilik: vaka hatası > %5, bütçeye takılan iyileştirme > %20, ölçek denetimi başarısız > %5, çapa uyuşmazlığı, eksik vaka veya doğrulanamayan araç K0 ve K1'i SONUÇSUZ yapar; hiçbir ayar değiştirilmez. Nelder-Mead aynı bütçede en iyi noktadan yeniden başlatılır; bütçe aday başına 20000 değerlendirmedir (SOURCE_GAP; 2000'de Vina pozlarındaki bükük amidlerin MMFF torsiyon gevşemesi yarım kalıyordu, STATE 04.10.2026). Bilinen sınır: havuz tuzakları Vina minimumlarıdır; K0 geçişi K3 için gerekli, yeterli değildir.

## 03.10.2026 ADR-K-1: Ayrı proje, yerel git, veri arşiv politikası

KITE, `DOCKING_ALGORITHM_PROJECT/KITE` altında LIPDock'tan bağımsız bir projedir. Yerel git kullanılır; uzak depo yoktur. Hazırlanmış vakalar ve temel sonuçlar bir kez kopyalanıp salt okunur kabul edilir; büyük veri, PDF ve arşivler git dışında, `MANIFEST_SHA256.json` ile izlenir. Ham poz kümeleri YandexDisk dosya sayısını ve G/Ç yükünü azaltmak için `.tar.gz` arşivlerindedir; araçlar bunları gerektiğinde `~/kite_wsl/work/` altına açar. KITE kodu LIPDock paketlerine (`lipdock`, `lipdock_studio`, `lipdock_research`) bağımlı değildir; gerekli değerlendirme mantığı `kitedock.evalkit` olarak yeniden yazılır ve LIPDock'un kayıtlı RMSD değerleriyle eşdeğerliği test edilir.

## 03.10.2026 ADR-R06-2: ChemPLP ağırlık modeli verimize bakılmadan M5

Korb 2009 Tablo 6 modelleri arasında makalenin kendi Astex diverse sonucuna göre (74/85, ortalama RMSD 1,24 Å) M5 önceden kaydedildi. Başka modeller yalnız dev verisinde ve sapma kaydıyla denenebilir.

## 03.10.2026 ADR-R06-1: LIP çizgisi kapatılır, KITE yazılır

R04-PB2'de LIPDock 0.2.1 top-1 %27,8, Vina %55,1; R05 seçici deneyleri ve 0.2.1-m1 metal yeniden skorlama negatif. LIPDock motor geliştirmesi durdu. GOLD 1997 ve PLANTS-ChemPLP yayımlanmış tariflerinden sıfırdan yazılan KITE geliştirilir. Önce motor, studio en son. Hedef: Vina'yı tamamlama ve GOLD/iGEMDOCK ailesinin açık uygulaması. Yaklaşım: GOLD tipi çekirdek, GEMDOCK Cauchy/Gauss iyileştirme yalnız ablasyon kolu C.

## 03.10.2026 ADR-R05-1 (LIPDock, tarihsel): Vina çekirdeği üzerine özgün katman

Vina 1.2.7 araması üzerine poz seçim katmanı denendi (R05-SEL, SEL2); iki deney de dev kümesinde kontrolü anlamlı geçemedi. Test kümesine dokunulmadı. Bu yol KITE'de sürdürülmez.

## 02.10.2026 ADR-R04-3 (LIPDock, geçerli): Ortak hazır küme ve varsayılan ayarlar

Eşit koşul karşılaştırması 222 ortak hazır vakada; her motor kendi varsayılanıyla (Vina/QVina exhaustiveness 8, GNINA varsayılan CNN yeniden skorlama); iş parçacığı 4; tohumlar 20260926-28. Bütçeler eşit iş değildir ve bu her tabloda yazılır. GNINA `--cnn_scoring none` yalnız etiketli ablasyondur. PoseBusters test sonuçlarıyla hiperparametre seçilmez. Ortak küme ağırlıklı olarak metalsizdir; sonuç yalnız bu küme için geçerlidir. KITE test koşusu aynı protokolü izler.

## 02.10.2026 ADR-R04-2 (LIPDock, geçerli): Hazırlık sonucu ve amend ilkesi

428 vakadan 408 hazır, 20 hazır değil (17 başarısız, 3 motor reddi), hepsi paydada. Kayıt silinmez ve üzerine yazılmaz; yalnız araç hatası (süreç çökmesi) yeniden koşu nedenidir; eski klasör `.attemptN` olarak saklanır.

## 02.10.2026 ADR-R04-1 (LIPDock, geçerli): Reseptör bileşen politikası

PoseBusters `protein.pdb` kristalizasyon katkılarını da içerir. Kural: su çıkar; metal, kofaktör listesi, referans ligandın 6 Å içindeki bileşenler ve polimere ≤2,0 Å temaslı bileşenler kalır; diğerleri çıkar, her karar kaydedilir. 6 Å eşiği referans pozu kullanır (kutu ile aynı bilgi düzeyi); aramaya koordinat verilmez. Bu hazırlık `data/prepared_pb1` içinde donmuştur.
