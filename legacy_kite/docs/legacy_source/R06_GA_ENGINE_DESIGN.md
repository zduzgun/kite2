# R06: KITE, GOLD tipi ada modeli GA motoru (tasarım belgesi)

Tarih: 03.10.2026. Durum: tasarım bölüm bölüm kullanıcı tarafından onaylandı (Bölüm 1 ila 4). Bu belge yazılı spec'tir; uygulama planı bu belge onaylandıktan sonra yazılır. Kod, kurulum veya koşu bu belgeyle başlamaz.

## 0. Karar özeti

- LIP çizgisi kapatıldı (kullanıcı kararı 03.10.2026). LIPDock 0.2.1 motor kodu yeni motora taşınmaz. Hazırlık hattı (R04-PB1), RMSD ölçümü (`tools/b_stereo_mapping.py` mantığı), eşit koşul karşılaştırma aracı (`tools/posebusters_compare.py`) ve dev/test ayrımı aynen kullanılır.
- Öncelik motordur; studio en son yapılır.
- Hedef (kullanıcı seçimi "1 ve 3"): (1) Vina'yı tamamlayan motor: tek başına Vina'ya yakın, Vina'nın kaçırdığı vakaları yakalayan, önceden tanımlı uzlaşı ile top-1'i artıran; (3) GOLD/iGEMDOCK yöntem ailesinin açık, yeniden üretilebilir, belgelenmiş uygulaması.
- Yaklaşım (kullanıcı seçimi "A + C ablasyonu"): GOLD tipi H-bağı eşlemeli kromozom, en küçük kareler yerleştirme, ada modeli GA, ızgaralı ChemPLP tipi skor. GEMDOCK tipi Cauchy/Gauss sürekli iyileştirme yalnız ablasyon kolu C olarak test edilir.
- Ad (kullanıcı seçimi 03.10.2026): **KITE**, Kabsch-fitted Island Torsion Evolution. Python paket adı `kitedock` (genel `kite` adıyla çakışmayı önlemek için), sonuç sürüm etiketi `kite 0.1.0`. "GOLD" adı ve CCDC kodu kullanılmaz; yalnız yayımlanmış yöntem tarifinden sıfırdan yazılır.
- WSL'de yeni, ayrı sanal ortam kurulumu kullanıcı tarafından onaylandı (03.10.2026). Paketler uygulama planında sabit sürümlerle listelenir.

## 1. Birincil kaynaklar

- Jones G, Willett P, Glen RC, Leach AR, Taylor R. Development and validation of a genetic algorithm for flexible docking. J Mol Biol 1997;267:727-48. doi:10.1006/jmbi.1996.0897
- Korb O, Stützle T, Exner TE. Empirical scoring functions for advanced protein-ligand docking with PLANTS. J Chem Inf Model 2009;49:84-96. doi:10.1021/ci800298z
- Yang JM, Chen CC. GEMDOCK: a generic evolutionary method for molecular docking. Proteins 2004;55:288-304. doi:10.1002/prot.20035

Kaynak dosyaları (proje kökü, kullanıcı tarafından sağlandı, SHA256):
- `korb2009.pdf` 585bc614dcc15142a845807bd6165bb544019bc03bca187d9aa5d6903c0fded9 (ana makale)
- `ci800298z_si_001.pdf` 1e258aefa79cd34860c8a33e141843a971586471e1465c7cfaa9b9952f79ad35 (Ek Bilgi)
- `Gold_dock.pdf` f95947daa29a12ccbbc6c0cebc81dd8546b9f6c9479fdf9b49a641b8e089ebb5 (Jones 1997)

Hiçbir parametre tahminle doldurulmaz. Birincil kaynakta bulunmayan her değer kodda `SOURCE_GAP` etiketiyle ve bu belgede "sapma" olarak işaretlenir.

Literatür başarı oranları (GOLD %71, PLANTS-ChemPLP Astex diverse %84 ila 87) farklı veri setlerinden gelir ve PoseBusters sonuçlarımızla doğrudan kıyaslanmaz.

## 2. Kapsam ve kapsam dışı

Kapsamda: sabit reseptör, kutusu verilmiş redocking; tek ligand; CPU; WSL (Ubuntu 24.04, Python 3.13); Numba ile derlenmiş sayısal çekirdekler.

Kapsam dışı (ilk sürüm): esnek yan zincir ve GOLD'daki OH/NH3+ dönmeleri; açık su molekülleri; kovalent docking; cep bulma; GPU; studio arayüzü; afinite tahmini. Skor kalibre değildir, Kd/IC50/serbest enerji değildir.

## 3. Korunan kısıtlar

- `src/lipdock`, 0.2.1 koruma paketi, `baseline/ENGINE_SHA256.json`, mevcut testler, örnekler, referans veriler ve eski sonuçlar değiştirilmez; manifest güncellenmez.
- AppData kurulumu, mevcut `.venv` ve `.venv-native` değiştirilmez. Yeni paketler yalnız WSL içinde ayrı bir sanal ortama, kullanıcı onayıyla, sabit sürümlerle kurulur.
- Kaynak kod, molekül girdileri ve sonuçlar GitHub'a veya dış servislere gönderilmez.
- Eski deney klasörleri silinmez veya üzerine yazılmaz; her koşu yeni zaman damgalı klasöre yazar.
- Kristal koordinatlar hiçbir aşamada arama başlangıcı olarak kullanılmaz. Tek istisna K0 skor testindeki "yerel düzeltilmiş kristal poz" adayıdır; bu bir arama değil, skor sınamasıdır ve öyle etiketlenir.

## 4. Mimari ve veri akışı (Bölüm 1)

Ayrı paket `src/kitedock/`. Modüller:

1. `typing`: ligand ve reseptör atomlarını ChemPLP sınıflarına ayırır (donör, akseptör, donör-akseptör, apolar, metal). Kimya RDKit ile ligand SDF'inden ve reseptör kalıntı adlarından okunur; PDBQT AD tipleri tek başına yeterli sayılmaz.
2. `site`: kutu içindeki reseptör H-bağı gruplarından ve metallerden polar uydurma noktaları, apolar çevreden hidrofobik uydurma noktaları üretir.
3. `grids`: reseptör tarafı mesafe terimlerini ligand atom sınıfı başına haritalara bir kez hesaplar; reseptör ve parametre hash'iyle diske önbelleğe alır.
4. `pose`: kromozomdan pozu kurar (torsiyonlar; eşleşmelerden en küçük kareler dönme ve öteleme).
5. `score`: ızgara okuması, seyrek komşu listesiyle açısal terimler, ligand iç terimleri ve kutu duvarı.
6. `ga`: ada modeli, belirlenimci göç.
7. `refine`: yalnız ablasyon kolu C.
8. `io`: SDF pozlar, ham çıktı ve özet JSON; `posebusters_compare.py` adaptör sözleşmesine uygun.

Kod `src/kitedock/` altında, testler `tests_kite/` altında. Girdiler diğer motorlarla aynıdır: R04-PB1 `receptor.pdbqt`, `query.pdbqt` (aynı başlangıç konformeri ve dönebilen bağlar), aynı kutu.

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

Izgara kuralı:
- PLP mesafe terimleri: ligand sınıfı başına harita, 0,3 Å aralık, trilineer okuma.
- Açısal H-bağı ve metal terimleri: ligand geometrisine bağlı oldukları için haritalanmaz. Bir kez hazırlanan seyrek hücre listesi (yalnız reseptör polar atomları ve metaller) ile her değerlendirmede tam hesaplanır.
- Ligand iç terimleri: her değerlendirmede hesaplanır.

Doğruluk güvencesi: ızgarasız, çift çift hesaplayan NumPy referans skorer ayrıca yazılır; ızgaralı skor testlerde buna karşı ölçülür.

## 6. GA araması (Bölüm 3)

Kaynak: Jones 1997 (s. 740 ila 742).

Kromozom: (a) torsiyon dizisi: her dönebilen bağ bir bayt, -180° ile 180° arası 1,4° adım, ikili kodlama (Gray kodu yok); (b) ligand akseptörlerinden protein donör hidrojenlerine eşleme tamsayı dizisi; (c) ligand donör hidrojenlerinden protein akseptörlerine eşleme tamsayı dizisi. Eşleme değeri boş (null) olabilir. Metaller GOLD'daki gibi donör benzeri noktalar olarak (b) dizisine katılır.

Uydurma noktaları: her donör hidrojen için bağ doğrultusunda donörden 2,9 Å uzakta sanal nokta; her akseptör merkezinde nokta. Yerleştirme iki geçişli en küçük kareler (Kabsch): ikinci geçişte 1,5 Å'dan yakın nokta çiftleri kullanılır; üç çift bulunamazsa en yakın üç çift kullanılır. Konum doğrudan kodlanmaz.

Belgelenmiş uzantı: (d) apolar ligand atomlarını hidrofobik uydurma noktalarına eşleyen dizi. Jones 1997 tartışmasında hidrofobik bağlanma baskın ligandlarda başarısızlıklar bildirilir; bu dizi, üçten az polar eşleşme kurulabilen ligandların yerleştirilebilmesi için eklenir ve yalnız polar eşleşme sayısı üçün altındaysa kullanılır.

GOLD 1997'nin kendi uygunluk fonksiyonu (GoldScore tipi H-bağı enerji tabloları, 4-8 potansiyeli ve bunların GA boyunca değişen max_distance ve scale çizelgeleri) kullanılmaz; uygunluk ChemPLP'dir.

Operatörler: parça başına çaprazlama; torsiyon ve eşleme mutasyonu; niş ile değiştirme; doğrusal normalize uygunluk ile rulet seçimi; halka düzeninde göç.

Başlangıç ayarları (Jones 1997): 5 ada x 100 birey; çaprazlama ve mutasyon eşit olasılıkla, göç %5; komşu adaya kopyalayan göç; 100.000 genetik operasyon; doğrusal normalize uygunluk, seçim basıncı 1,1; niş: donör ve akseptör atomları arası RMSD 1,0 Å'dan küçükse aynı niş, yeni birey nişteki en kötü bireyin yerine geçer. Ligand başına 20 bağımsız GA koşusu. Çaprazlama ve mutasyonun ayrıntıları Jones 1995a'dadır ve klasörde yoktur; KITE'de parça başına tek noktalı çaprazlama ve gen başına bit/eşleme mutasyonu kullanılır (`SOURCE_GAP`).

Bütçe kuralı: K2 hız kapısı 20 koşuyla geçilmezse koşu sayısı önceden belirlenen sırayla 10 ve 5'e indirilir; K2'yi geçen en büyük değer seçilir. Bu ayar yalnız dev verisinde yapılır.

Belirlenimcilik: her adanın kendi rastgele sayı akışı; adalar senkron dönemlerde paralel; sonuç iş parçacığı sayısından bağımsız. İş parçacığı sayısı diğer motorlarla aynı (4); 5 ada 4 iş parçacığına dağıtılır.

Çıktı: her GA koşusunun en iyi pozu ve son popülasyonların iyi bireyleri toplanır; simetri duyarlı 1 Å ile kümelenir, skora göre sıralanır; en fazla 9 poz.

Ablasyon kolu C: aynı GA; her neslin en iyi bireylerine GEMDOCK tipi Cauchy ve Gauss mutasyonuyla sürekli iyileştirme. Bu değerlendirmeler bütçeden düşülür; A ve C eşit bütçeyle karşılaştırılır.

## 7. Veri, kapılar ve değerlendirme (Bölüm 4)

Veri: geliştirme = 186 vakalık dev kümesi (R05 dondurması) ve B bankası; test = 222 vakalık ortak hazır küme (`data/benchmark_bank/posebusters_v1/common_ready_ids.txt`). Test yalnız kapılar geçildikten sonra, bir kez, tohumlar 20260926/27/28 ile koşulur. Vina, QVina ve GNINA test sonuçları R04-PB2'den (aynı girdiler) kullanılır. Bilinen sınır: dev metalce zengin, test çoğunlukla metalsiz.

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

Sıra: K0, sonra K1 ve K2, sonra K3, K4 ve C ablasyonu. Bir kapı geçilmezse sonraki aşamaya geçilmez, durum ve neden STATE.md'ye yazılır, kullanıcıyla tartışılır. Test kümesine kapılar geçilmeden dokunulmaz.

RMSD ve ölçütler R04-PB2 ile aynıdır: reseptör çerçevesi, fit yok, grafik ve stereo eşlemeli, simetri dahil; başarısızlık paydada.

## 8. Yazılım testleri

Atom tipleme (bilinen moleküller); en küçük kareler yerleştirmenin bilinen dönüşümü geri bulması; ızgaralı ile referans skorun uyumu; aynı tohumla aynı çıktı ve 1 ile 4 iş parçacığında aynı sonuç; bütçe sayımı; çıktı sözleşmesi; hata kodları. Testler yeni bir `tests_kite/` klasöründe tutulur; mevcut test klasörleri değiştirilmez.

## 9. Açık girdiler (engelleyici değil)

1. İsteğe bağlı: Clark, Cramer, Van Opdenbosch 1989 (Tripos kuvvet alanı) torsiyon parametreleri. Sağlanırsa f_tors sapması kaldırılır.
2. İsteğe bağlı: Jones ve ark. 1995a (GA operatörlerinin ayrıntısı). Sağlanırsa çaprazlama/mutasyon sapması kaldırılır.
