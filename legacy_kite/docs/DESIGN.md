# KITE tasarım belgesi (R06)

Tarih: 03.10.2026. Durum: tasarım bölüm bölüm kullanıcı tarafından onaylandı (Bölüm 1 ila 4) ve LIPDock projesinde yazıldı (özgün kopya `docs/legacy_source/R06_GA_ENGINE_DESIGN.md`). Bu sürüm yalnız KITE klasör yollarına uyarlanmıştır; bilimsel içerik aynıdır. Yürürlükteki plan: `docs/PLAN1_SCORE_K0.md`.

## 0. Karar özeti

- LIP çizgisi kapatıldı (kullanıcı kararı 03.10.2026). LIPDock 0.2.1 motor kodu yeni motora taşınmaz. Hazırlanmış vakalar (`data/prepared_pb1`, R04-PB1), eşit koşul karşılaştırma sonuçları (`baselines/pb2_compare`, R04-PB2), Vina dev havuzu (`baselines/r05_dev_pool`) ve dev/test ayrımı aynen kullanılır. RMSD ölçüm mantığı (graf/stereo eşleme, simetri) `kitedock.evalkit` olarak yeniden yazılır ve LIPDock kayıtlarıyla eşdeğerliği test edilir.
- Öncelik motordur; studio en son yapılır.
- Hedef (kullanıcı seçimi "1 ve 3"): (1) Vina'yı tamamlayan motor: tek başına Vina'ya yakın, Vina'nın kaçırdığı vakaları yakalayan, önceden tanımlı uzlaşı ile top-1'i artıran; (3) GOLD/iGEMDOCK yöntem ailesinin açık, yeniden üretilebilir, belgelenmiş uygulaması.
- Yaklaşım (kullanıcı seçimi "A + C ablasyonu"): GOLD tipi H-bağı eşlemeli kromozom, en küçük kareler yerleştirme, ada modeli GA, ızgaralı ChemPLP tipi skor. GEMDOCK tipi Cauchy/Gauss sürekli iyileştirme yalnız ablasyon kolu C olarak test edilir.
- Ad (kullanıcı seçimi 03.10.2026): **KITE**, Kabsch-fitted Island Torsion Evolution. Python paket adı `kitedock` (genel `kite` adıyla çakışmayı önlemek için), sonuç sürüm etiketi `kite 0.1.0`. Proje klasörü `PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE`. "GOLD" adı ve CCDC kodu kullanılmaz; yalnız yayımlanmış yöntem tarifinden sıfırdan yazılır.
- WSL'de yeni, ayrı sanal ortam kurulumu kullanıcı tarafından onaylandı (03.10.2026). Paketler uygulama planında sabit sürümlerle listelenir.

## 1. Birincil kaynaklar

- Jones G, Willett P, Glen RC, Leach AR, Taylor R. Development and validation of a genetic algorithm for flexible docking. J Mol Biol 1997;267:727-48. doi:10.1006/jmbi.1996.0897
- Korb O, Stützle T, Exner TE. Empirical scoring functions for advanced protein-ligand docking with PLANTS. J Chem Inf Model 2009;49:84-96. doi:10.1021/ci800298z
- Yang JM, Chen CC. GEMDOCK: a generic evolutionary method for molecular docking. Proteins 2004;55:288-304. doi:10.1002/prot.20035

Kaynak dosyaları (`literature/`, SHA256):
- `korb2009_chemplp_jcim.pdf` 585bc614dcc15142a845807bd6165bb544019bc03bca187d9aa5d6903c0fded9 (ana makale)
- `korb2009_chemplp_SI.pdf` 1e258aefa79cd34860c8a33e141843a971586471e1465c7cfaa9b9952f79ad35 (Ek Bilgi)
- `jones1997_gold_jmb.pdf` f95947daa29a12ccbbc6c0cebc81dd8546b9f6c9479fdf9b49a641b8e089ebb5 (Jones 1997)

Hiçbir parametre tahminle doldurulmaz. Birincil kaynakta bulunmayan her değer kodda `SOURCE_GAP` etiketiyle ve bu belgede "sapma" olarak işaretlenir.

Literatür başarı oranları (GOLD %71, PLANTS-ChemPLP Astex diverse %84 ila 87) farklı veri setlerinden gelir ve PoseBusters sonuçlarımızla doğrudan kıyaslanmaz.

## 2. Kapsam ve kapsam dışı

Kapsamda: sabit reseptör, kutusu verilmiş redocking; tek ligand; CPU; WSL (Ubuntu 24.04, Python 3.13); Numba ile derlenmiş sayısal çekirdekler.

Kapsam dışı (ilk sürüm): esnek yan zincir ve GOLD'daki OH/NH3+ dönmeleri; açık su molekülleri; kovalent docking; cep bulma; GPU; studio arayüzü; afinite tahmini. Skor kalibre değildir, Kd/IC50/serbest enerji değildir.

## 3. Korunan kısıtlar

`AGENTS.md` geçerlidir. Özetle: `data/`, `baselines/`, `literature/`, `third_party/`, `legacy_reference/` salt okunur; yeni çıktılar yalnız `artifacts/<damga>_<ad>/`; paketler yalnız `~/kite_wsl` ortamına, kullanıcı onayıyla, sabit sürümle; veri ve kod dış servise gönderilmez; kristal koordinatlar arama başlangıcı olarak kullanılmaz (K0 kristal adayı etiketli istisnadır).

## 4. Mimari ve veri akışı (Bölüm 1)

Ayrı paket `src/kitedock/`. Modüller:

1. `typing`: ligand ve reseptör atomlarını ChemPLP sınıflarına ayırır (donör, akseptör, donör-akseptör, apolar, metal). Kimya RDKit ile ligand SDF'inden ve reseptör kalıntı adlarından okunur; PDBQT AD tipleri tek başına yeterli sayılmaz.
2. `site`: kutu içindeki reseptör H-bağı gruplarından ve metallerden polar uydurma noktaları, apolar çevreden hidrofobik uydurma noktaları üretir.
3. `grids`: reseptör tarafı mesafe terimlerini ligand atom sınıfı başına haritalara bir kez hesaplar; reseptör ve parametre hash'iyle diske önbelleğe alır.
4. `pose`: kromozomdan pozu kurar (torsiyonlar; eşleşmelerden en küçük kareler dönme ve öteleme).
5. `score`: ızgara okuması, seyrek komşu listesiyle açısal terimler, ligand iç terimleri ve kutu duvarı.
6. `ga`: ada modeli, belirlenimci göç.
7. `refine`: yalnız ablasyon kolu C.
8. `io`: SDF pozlar, query.pdbqt sırasında PDBQT pozlar, ham çıktı ve özet JSON; `kitedock.evalkit` ile analiz edilebilir.

Kod `src/kitedock/` altında, testler `tests/` altında. Girdiler diğer motorlarla aynıdır: `data/prepared_pb1/cases/<id>/` içindeki `receptor.pdbqt`, `query.pdbqt` (aynı başlangıç konformeri ve dönebilen bağlar), `query.sdf` ve `result.json` içindeki kutu.

Akış: girdi okuma, tipleme, site, ızgara (önbellekli, bir kez) ve ardından adalarda GA, kümeleme, sıralama, çıktı.

Hata yönetimi: desteklenmeyen atom tipi, boş uydurma noktası kümesi, en az 3 eşleşme kurulamaması, kutu dışı başlangıç ve benzeri durumlarda açık hata kodu ile durulur. Sessiz geri dönüş yoktur. Başarısız koşu analizde paydada kalır.

## 5. Skor ve ızgara (Bölüm 2)

Skor, Korb 2009 denklem 3'teki PLANTS-ChemPLP toplamıdır: f = f_plp + f_hb + f_hb-ch + f_hb-CHO + f_met + f_met-ch + f_met-coord + f_met-coord-ch + f_clash + f_tors + c_site.

Kaynaktan alınanlar:
- Atom tipleme: Tablo 1 (donor, acceptor, don./acc., nonpolar, metal; ChemPLP ek tipleri H, charged H, CH-donor, charged acc.; nitro gibi özel durumlarda yük ataması geçersiz sayılır).
- PLP ve rep fonksiyonları: denklem 4 ila 6; etkileşim matrisi Tablo 2; A ila F mesafe parametreleri Tablo 3.
- Ligand iç çakışma: denklem 7 ve 8, Tablo 4 (class1/2/3, r_clash 2,50/2,75/3,00 Å), w = 50, w_clash = 1,0.
- H-bağı: denklem 10 ila 13 (parçalı doğrusal f; mesafe 1,85 Å ve CHO için 2,35 Å; açı eşikleri metinde verilen değerler); her donör H yalnız en iyi akseptörle bir etkileşim yapar.
- Metal: Mg ve Ca için denklem 14 (f(p_r, 2,6, 3,0) ve akseptör komşu açısı); diğer metaller için denklem 15: koordine eden protein atomlarına Kabsch ile tetrahedron veya oktahedron uydurulur, boş köşelerde metalden 2,2 Å uzakta uydurma noktaları, f(p_rf, 0,6, 0,8); her uydurma noktasına yalnız en iyi akseptör; yüklü akseptörde denklem 16 ve 17 ölçekleri.
- Ağırlıklar: Tablo 6, **model M5 önceden kaydedildi** (w_plp-hb -0,50, w_plp-met -0,50, w_plp-bur -0,10, w_plp-nonp -0,40, w_plp-rep 1,00, w_tors 2,00, w_hb -3,00, w_hb-ch 2,00, w_met -6,00, w_met-ch 2,00, w_hb-CHO -3,00). Gerekçe: makalenin kendi Astex diverse sonucunda en yüksek doğru sayısı (74/85) ve en düşük ortalama RMSD (1,24 Å). Bu seçim bizim verimize bakılmadan yapılmıştır; diğer modeller yalnız dev verisinde ve ayrı bir sapma kaydıyla denenebilir.
- Izgara: makale PLP potansiyellerini 0,3 Å çözünürlüklü dört ızgarada trilineer enterpolasyonla, açısal H-bağı ve metal terimlerini uzaysal düzenli ızgara veri yapılarıyla hesaplar. KITE de **0,3 Å** kullanır (önceki taslaktaki 0,375 Å değeri kaynakla uyum için değiştirildi).

Belgelenmiş sapmalar:
- c_site: PLANTS küre tanımı yerine eşit koşul karşılaştırmasındaki kutu kullanılır. Ligand referans noktası kutu dışındaysa kutuya olan mesafenin karesi eklenir; herhangi bir ağır atom kutu dışındaysa bir kez 50 eklenir (makaledeki sabit). -20 kaydırma sıralamayı değiştirmediği için uygulanmaz.
- f_tors: makale Tripos kuvvet alanı torsiyon parametrelerini (Clark ve ark. 1989) kullanır; bu kaynak klasörde yok. Kaynak sağlanana kadar her dönebilen bağ için RDKit MMFF94 torsiyon terimlerinden 1° çözünürlüklü arama tablosu kullanılır, w_tors M5 değeriyle çarpılır ve `SOURCE_GAP` olarak etiketlenir.
- CH-donor ve CH···O: PDBQT girdilerinde apolar hidrojen yoktur. Gerekli C-H hidrojenleri (aromatik halkada akseptör azota komşu karbonlar) ideal geometriyle yeniden kurulur; yöntem birim testle denetlenir.

Plan 1 uygulamasında eklenen sapmalar ve kararlar (03.10.2026; kodda `SOURCE_GAP` veya STATE kararı):
- Kapsam kuralı: ligand atomu ızgara kapsamı (kutu ± 2,0 Å) dışındaysa o atomun PLP, H-bağı, CH···O ve metal katkıları 0 (Korb: bölge dışında etkileşim potansiyeli hesaplanmaz). Kapsam payı 2,0 Å kaynakta yok.
- c_site referans noktası: ligand koordinat sisteminin orijini yerine kök parçanın ağır atom merkezi (`Ligand.center`, katı dönme merkezi).
- PLP yalnız ağır atom çiftleri.
- f_tors: MMFF94 torsiyon terimleri (Tripos yerine); MMFF'in terim tanımlamadığı dörtlüler 0 katkı; ham enerji, kaydırma yok; 1° tablo, bölmeler arası doğrusal enterpolasyon. Terminal H-bağı donör dalları (ağır atomla tanımlanamayan torsiyonlar) f_tors dışında (denklem 9). MMFF94 parametresi eksik ligand açık hata (E_TORS_PARAMS).
- Ligand iç çakışma katı parçaları yalnız ağır atomla tanımlı dönebilen bağlarla ayrılır.
- Tipleme: H taşıyan nötr sp3 amin N DONACC (kullanıcı kararı); reseptörde H'li N'nin ortaklanmamış çifti PDBQT `NA` tipinden okunur. Ligand protonasyonu değiştirilmez.
- Reseptör yükleri hazırlıktaki protonasyondan: 4 komşulu H'li N +1, H'siz karboksilat O -1, tam protonlu Arg +1, çift protonlu His +1; fosfat ve sülfat yükü çıkarılmaz. Reseptör CH-donörü yalnız His CE1/CD2.
- Metale 1,6 Å'dan yakın polar H'ler hazırlık hatası sayılır ve yok sayılır (kullanıcı kararı; 76/186 dev vakasında 216 H).
- Metal elementleri `receptor.METALS`. Koordine eden atom: metalden 2,8 Å içindeki N/O/S (kofaktör dahil). İkiden az koordine eden atomda denklem 14; altıdan fazlada boş köşe yok; tetrahedron ve oktahedron sapması eşitse tetrahedron.

Izgara kuralı:
- PLP mesafe terimleri: ligand sınıfı başına harita, 0,3 Å aralık, trilineer okuma.
- Açısal H-bağı ve metal terimleri: ligand geometrisine bağlı oldukları için haritalanmaz. Her değerlendirmede tam hesaplanır. Uygulamada hücre listesi yerine kapsam ± 3,5 Å içine önceden elenmiş reseptör polar atomları ve metaller üzerinde doğrudan döngü kullanılır (aday sırası referans skorerle aynı; Görev 6 kararı).
- Ligand iç terimleri: her değerlendirmede hesaplanır.
- Son sıralama (ADR-K1-1, 04.10.2026): her yerel aramanın son pozu referans skorerle yeniden skorlanır; poz seçimi, sıralama ve raporlanan skor kesin değerdir. Gerekçe: 0,3 Å trilineer PLP, kuyu kırıklarında skoru sistematik olarak yukarı tahmin eder (ampirik; 10127 adayın 5'inde negatif) (K1 dev ölçümü: ortanca +1,27, p95 2,86).

Doğruluk güvencesi: ızgarasız, çift çift hesaplayan NumPy referans skorer ayrıca yazılır; ızgaralı skor testlerde buna karşı ölçülür.

## 6. GA araması (Bölüm 3)

Kaynak: Jones 1997 (s. 740 ila 742).

Kromozom: (a) torsiyon dizisi: her dönebilen bağ bir bayt, -180° ile 180° arası 1,4° adım, ikili kodlama (Gray kodu yok); (b) ligand akseptörlerinden protein donör hidrojenlerine eşleme tamsayı dizisi; (c) ligand donör hidrojenlerinden protein akseptörlerine eşleme tamsayı dizisi. Eşleme değeri boş (null) olabilir. Metaller GOLD'daki gibi donör benzeri noktalar olarak (b) dizisine katılır.

Uydurma noktaları: her donör hidrojen için bağ doğrultusunda donörden 2,9 Å uzakta sanal nokta; her akseptör merkezinde nokta. Yerleştirme iki geçişli en küçük kareler (Kabsch): ikinci geçişte 1,5 Å'dan yakın nokta çiftleri kullanılır; üç çift bulunamazsa en yakın üç çift kullanılır. Konum doğrudan kodlanmaz.

Belgelenmiş uzantı: (d) apolar ligand atomlarını hidrofobik uydurma noktalarına eşleyen dizi. Jones 1997 tartışmasında hidrofobik bağlanma baskın ligandlarda başarısızlıklar bildirilir; bu dizi, az polar eşleşme kurulabilen ligandların yerleştirilebilmesi için eklenir ve eşlenebilir polar özellik (akseptör + donör H) sayısı 5'in altındaysa kullanılır (Jones 1997 s. 744 küçük ligand eşiği; kullanıcı kararı 04.10.2026).

GOLD 1997'nin kendi uygunluk fonksiyonu (GoldScore tipi H-bağı enerji tabloları, 4-8 potansiyeli ve bunların GA boyunca değişen max_distance ve scale çizelgeleri) kullanılmaz; uygunluk ChemPLP'dir.

Operatörler: parça başına çaprazlama; torsiyon ve eşleme mutasyonu; niş ile değiştirme; doğrusal normalize uygunluk ile rulet seçimi; halka düzeninde göç.

Başlangıç ayarları (Jones 1997): 5 ada x 100 birey; çaprazlama ve mutasyon eşit olasılıkla, göç %5; komşu adaya kopyalayan göç; 100.000 genetik operasyon; doğrusal normalize uygunluk, seçim basıncı 1,1; niş: donör ve akseptör atomları arası RMSD 1,0 Å'dan küçükse aynı niş, yeni birey nişteki en kötü bireyin yerine geçer. Ligand başına 20 bağımsız GA koşusu. Çaprazlama ve mutasyonun ayrıntıları Jones 1995a'dadır ve klasörde yoktur; KITE'de parça başına tek noktalı çaprazlama ve gen başına bit/eşleme mutasyonu kullanılır (`SOURCE_GAP`).

Bütçe kuralı: K2 hız kapısı 20 koşuyla geçilmezse koşu sayısı önceden belirlenen sırayla 10 ve 5'e indirilir; K2'yi geçen en büyük değer seçilir. Bu ayar yalnız dev verisinde yapılır.

Belirlenimcilik: her adanın kendi rastgele sayı akışı; adalar senkron dönemlerde paralel; sonuç iş parçacığı sayısından bağımsız. İş parçacığı sayısı diğer motorlarla aynı (4); 5 ada 4 iş parçacığına dağıtılır.

Çıktı: her GA koşusunun en iyi pozu ve son popülasyonların iyi bireyleri toplanır; simetri duyarlı 1 Å ile kümelenir, skora göre sıralanır; en fazla 9 poz.

Plan 2 sapmaları (kullanıcı onayı 04.10.2026; ayrıntı `docs/PLAN2_GA_K2K3.md`): bağımsız GA koşuları süreç havuzunda paralel, adalar tek süreçte sırayla (belirlenimcilik); boşluk tespiti yerine kutu içindeki hedefler; metal hedefleri yalnız polihedron boş köşeleri; hidrofobik noktalar apolar PLP ızgarasının yerel minimumları (en iyi 64); torsiyon geni xyz0'a göre fark açısı; son pozlar ızgarada kısa Nelder-Mead cilası ve kesin skorla sıralama (ADR-K1-1).

Görev 4 ve 5 uygulama kararları (`SOURCE_GAP`; inceleme ve kullanıcı kararları 04.10.2026): niş RMSD'si ligand akseptör ve donör ağır atomlarının birleşimi üzerinden, bu küme 3'ten küçükse tüm ağır atomlar; yerleştirme koşulsuz (nişte birden çok birey varsa nişin en kötüsü, yoksa adanın en kötüsü), kopya çocuk skorlanmadan atılır; çözümü geçersiz (-1/-2) çocuk ceza yerine atılır; başlangıçta geçersiz ya da kopya birey yeniden üretilir (birey başına en çok 1000 deneme, aşılırsa `E_NO_FIT`); çaprazlamada iki ebeveyn farklı birey; mutasyon geni torsiyon genleri ve hedefi olan eşleme genleri arasından; göçte sıralama seçimiyle seçilen bireyin kopyası halka komşusu adaya (ada + 1). Aday pozlar: her koşudan nişleri farklı en iyi 10 birey, parametreler çözücünün R ve t'sinden; ızgarada Nelder-Mead cilası (bütçe Görev 6 kalibrasyonuyla); kesin skor; tüm koşuların adayları kesin skora göre, sorgu molekülünün ağır atom otomorfizmleri üzerinden 1,0 Å açgözlü kümeleme, en çok 9 poz; otomorfizm sayısı 4096'yı aşarsa yalnız özdeşlikle kümeleme ve `symmetry_fallback` işareti. Numba önbellek klasörü kaynak özetine bağlıdır (`kitedock.SOURCE_DIGEST`; modüller arası bağımlılık önbellekte izlenmediği için). Uygulanan değerler (Görev 6, 04.10.2026): cila bütçesi 5000 (kalibrasyon kuralı); ligand başına GA koşu sayısı 10 (Jones 1997'deki 20 yerine; K2 hız kapısı bütçe kuralı 20 -> 10; sapma).

Ablasyon kolu C: aynı GA; her neslin en iyi bireylerine GEMDOCK tipi Cauchy ve Gauss mutasyonuyla sürekli iyileştirme. Bu değerlendirmeler bütçeden düşülür; A ve C eşit bütçeyle karşılaştırılır.

## 7. Veri, kapılar ve değerlendirme (Bölüm 4)

Veri: geliştirme = `data/posebusters_v1/dev_ids.txt` (186; LIPDock B bankası gerekirse `../LIPDOCK` arşivinden ayrıca alınır); test = `data/posebusters_v1/test_ids.txt` (222, kilitli). Test yalnız kapılar geçildikten sonra, bir kez, tohumlar 20260926/27/28 ile koşulur. Vina, QVina ve GNINA test sonuçları `baselines/pb2_compare`'den (aynı girdiler) kullanılır. Bilinen sınır: dev metalce zengin, test çoğunlukla metalsiz.

Kapılar (koşudan önce `protocol_freeze.json` ile dondurulur):

| Kapı | Ölçüt | Geçme koşulu |
|---|---|---|
| K0 skor | Dev vakalarında aday havuzu: yerel düzeltilmiş kristal poz + Vina havuz pozları. Skorumuzun ve Vina skorunun en iyi seçtiği pozun ≤2 Å oranı | Vina'dan en fazla 10 puan düşük ve Vina'nın yanıldığı vakaların ≥%10'unda doğru |
| K1 ızgara | Izgaralı skor ile referans skorer | Vaka başına Spearman ortancası ≥0,99; mutlak hata 95. yüzdeliği ≤1 skor birimi |
| K2 hız | Vaka başına ortanca süre, 4 iş parçacığı | ≤ 3 x Vina ortancası (aynı makine, aynı vakalar) |
| K3 tek başına | Dev top-1 ≤2 Å (tohum ortalaması) | ≥ Vina dev oranı - 10 puan |
| K4 tamamlayıcılık | Vina'nın kaçırdığı dev vakaları; tek uzlaşı kuralı | Kaçırılanların ≥%25'i yakalanır; uzlaşı top-1'i ≥5 puan artırır ve eşleşik bootstrap (10000) %95 alt sınırı >0 |
| C ablasyonu | C - A dev top-1 farkı | Güven aralığı sıfırı içermezse C varsayılan, aksi halde A |

Uzlaşı kuralı (tek, sabit): her iki motorun ilk 3 pozu her iki skorla puanlanır (Vina skoru `--score_only`, minimizasyonsuz); iki skordaki sıraların toplamı en küçük olan poz seçilir; eşitlikte Vina sırası önce gelir.

K0 ve K1 uygulama kuralları (04.10.2026, ADR-K0-1; tam metin `tools/kite_k0.py` `gate_spec()` ve dondurma dosyası):

- Aday havuzu: R05 havuzunun üç tohum dosyasındaki pozlar (tohum ve dosya sırasıyla) ve en sonda etiketli kristal aday. Kristal aday sorgu konformerinin tüm eşlemelerden en küçük uydurma RMSD'li olanla kristale uydurulmasıdır; iki kola aynı başlangıç verilir.
- KITE kolu: her aday ızgaralı ChemPLP (M5, MMFF94 torsiyonlu) ile Nelder-Mead (20000 değerlendirme, yeniden başlatmalı; 04.10.2026 ölçümüyle 2000'den yükseltildi) iyileştirilir; son pozun skoru ve RMSD'si kullanılır. Vina kolu (simetrik, 04.10.2026): her aday aynı başlangıçtan `vina --local_only` ile küçültülür; skor ekrandaki (1)+(2) (INTER + INTRA), RMSD çıktı pozundan; dosya değerleri betimleyici. Seçim: en düşük skor; eşitlikte aday sırasında ilk.
- Hata: KITE kolu hata verirse yalnız KITE başarısız sayılır; bağlam veya havuz hatası iki kolda başarısız; tüm hatalar paydada; yeniden denenmez.
- Geçerlilik (SONUÇSUZ koşulları): vaka hatası > %5, bütçeye takılan iyileştirme > %20, ölçek denetimi (S0 1. pozda score_only ile dosya INTER + INTRA farkı ≤ 0,05) başarısız > %5, çapa (S0 1. poz dosya RMSD'si R05 kaydıyla 1e-6) uyuşmazlığı, eksik vaka, doğrulanamayan araç kaynağı, sınırlı havuz.
- Önceden kayıtlı rapor (kapı değil): K0-P (kristalsiz), kurtarma dökümü, 2 Å eşik geçişleri, referans skorla seçim, ızgara ve referans ilk seçim uyumu, eşleşik bootstrap aralıkları.

Sıra: K0, sonra K1 ve K2, sonra K3, K4 ve C ablasyonu. Bir kapı geçilmezse sonraki aşamaya geçilmez, durum ve neden STATE.md'ye yazılır, kullanıcıyla tartışılır. Test kümesine kapılar geçilmeden dokunulmaz.

RMSD ve ölçütler R04-PB2 ile aynıdır: reseptör çerçevesi, fit yok, grafik ve stereo eşlemeli, simetri dahil; başarısızlık paydada.

## 8. Yazılım testleri

Atom tipleme (bilinen moleküller); en küçük kareler yerleştirmenin bilinen dönüşümü geri bulması; ızgaralı ile referans skorun uyumu; aynı tohumla aynı çıktı ve 1 ile 4 iş parçacığında aynı sonuç; bütçe sayımı; çıktı sözleşmesi; hata kodları. Testler `tests/` klasöründedir.

## 9. Açık girdiler (engelleyici değil)

1. İsteğe bağlı: Clark, Cramer, Van Opdenbosch 1989 (Tripos kuvvet alanı) torsiyon parametreleri. Sağlanırsa f_tors sapması kaldırılır.
2. İsteğe bağlı: Jones ve ark. 1995a (GA operatörlerinin ayrıntısı). Sağlanırsa çaprazlama/mutasyon sapması kaldırılır.
