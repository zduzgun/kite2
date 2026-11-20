# KITE2 tasarım belgesi

Tarih: 20.10.2026. Durum: ONAYLANDI (kullanıcı, 20.10.2026, "onaylıyorum"). Onaydan sonra bölüm 4 ile 7 dondurulur; değişiklik ancak kullanıcı kararıyla, sonuçlara bakılmadan ve kayıt düşülerek yapılır.

KITE2: **K**nown-receptor **I**npainting in **T**rimmed **E**nvironments. Boltz-2 tabanlı, yapısı bilinen reseptöre ve cebe koşullu, hızlı protein-ligand docking aracı. Sahibi: Zekeriya Düzgün (Giresun Üniversitesi). Özel araştırma kodu; uzak depo yok.

## 0. Bağlam

- KITE (`../KITE`, Jones 1997 GA ve Korb 2009 ChemPLP, sıfırdan yazılmış) tek başına Vina'nın altında kaldı (BENCH_F 1478 vakada KITE H0 35,7, Vina 43,9). Öğrenilmiş hakem H2 (KITE ve Vina havuzundan seçim) 50,0'a çıktı, ama kazancın çoğu Vina pozlarından geliyor ve hat yavaş (ortanca 133 s). GNINA GPU 54,7 ve 27 s ile öndeydi.
- Boltz-2 doğru cebi bulduğunda çok hassastı: değerlendirilebilen görevlerde ≤ 1 Å yüzde 34,5 (kopya hizalı ve fosfor düzeltmeli keşif), docking araçlarında yüzde 22 ile 25. Ama bütün biyolojik birimi MSA ile baştan katladı, cebi kendisi aradı; ortanca 146 s (GPU), yanlış cep, kopya zincir ve 621 gerçek kiralite ters çevirmesi hataları var.
- Fikir (kullanıcı): sıfırdan motor yazmak yerine Boltz-2'nin forku. Docking'de zaten bilinen bilgiyi (reseptör yapısı, cep) modele vererek israfı kesmek.
- 19.10.2026'da bilgisayar çöktü, WSL sanal diski kayboldu: eski venv, önbellekler, Boltz MSA dosyaları ve DESIGN_G (Argon) koşusu yok. Kod, belgeler, git geçmişi ve BENCH_F nihai çıktıları korundu. Kopyalanan dosyalar `KAYNAK.md` ve `MANIFEST_SHA256.tsv` içinde.

## 1. Amaç

Vina'dan bağımsız, tek başına çalışan, Vina'dan doğru ve hızlı bir docking aracı. GNINA'nın altında kalması kabul edilir. Hız iyi olursa aynı hedefe binlerce ligandın tarandığı sanal tarama da hedeftir.

## 2. Hedefler, hedef dışı, anti-hedefler

Hedefler (v1):
- Doğruluk: kilitli nihai kümede başarı (bölüm 6) Vina'dan anlamlı olarak yüksek.
- Hız: RTX 4070 Laptop GPU'da tek kompleks için ortanca uçtan uca süre 30 saniyenin altında.
- Tarama kipi: hedef başına hazırlık bir kez, ligandlar toplu; verimi raporlanır.
- Önceden kayıtlı, sızıntı katmanlı, yeniden üretilebilir değerlendirme; mevcut BENCH_F rakip satırlarıyla eşleşik karşılaştırma, rakipler yeniden koşulmadan.

Hedef dışı (v1): Boltz-2 ağırlıklarının yeniden eğitimi; esnek reseptör; apo ya da çapraz docking; cep bulma; afinite tahmini; kovalent docking; grafik arayüz.

Anti-hedefler (teknik olarak çalışsa bile başarısızlık sayılır):
- Ayarların nihai kümede yapılması ya da nihai küme sonucuna bakılarak bir şeyin değiştirilmesi.
- Kristal ligand koordinatlarının herhangi bir biçimde arama girdisi olması (kutu bilgisi hariç, docking araçlarıyla aynı düzeyde).
- RMSD'de başarılı ama fiziksel olarak geçersiz pozların başarı sayılması (bu yüzden başarı PoseBusters geçerliliğini içerir).
- Rakiplerle farklı girdi, farklı RMSD kuralı ya da farklı payda kullanılması.

## 3. Kısıtlar (KITE'den devralınan ve değişen kurallar)

Devralınanlar:
- `data/`, `baselines/`, `literature/`, `legacy_kite/` salt okunurdur; şüphede `MANIFEST_SHA256.tsv` ile doğrulanır. Yeni çıktılar yalnız `artifacts/<UTC damga>_<ad>/` altına; başarısız ve kesilen koşular nedeniyle birlikte saklanır, yeniden koşu yeni klasöre.
- Kapılar ve analiz kuralları koşudan önce `protocol_freeze.json` (betik, girdi ve araç SHA256 değerleriyle) dondurulur; analiz tek seferliktir. Bir kapı geçilmezse durulur, STATE'e yazılır, kullanıcıyla tartışılır.
- Başarısız, zaman aşımına uğrayan ya da çöken görev paydada başarısızdır. Eşleme yapılamazsa sonuç başarısız ve nedeni kayıtlı; sıfır RMSD değil.
- Skor kalibre değildir; farklı araçların ham skorları karşılaştırılmaz. Küçük örnekten üstünlük iddiası yazılmaz; farklar eşleşik bootstrap GA ile verilir.
- Kaynak kod, molekül girdileri ve sonuçlar web servislerine ya da yapay zeka servislerine gönderilmez; telemetri yok. Halka açık belge, paket ve model ağırlığı indirmek serbesttir. Uzak MSA sunucusu (ColabFold) kullanımı ayrı kullanıcı onayı gerektirir; v1 onu kullanmaz (bölüm 5).
- Yeni paketler yalnız kullanıcı onayıyla ve sabit sürümle kurulur; kurulum betikleri `tools/wsl/` altında.
- Yerel git; uzak depo ve push yok; her plan görevi en az bir Türkçe commit; `reset --hard`, `clean`, geçmiş yeniden yazma ve force yok. Büyük veri, arşiv ve ikili dosyalar `.gitignore` ile dışarıda.
- Açıklamalar Türkçe, kod tanımlayıcıları İngilizce; yeni metinlerde em-dash kullanılmaz. Her görev sonunda `docs/STATE.md` güncellenir; kararlar `docs/decisions/DECISIONS.md`'ye ADR olarak.
- Canlı süreçler kontrol edilmeden ikinci bir koşucu başlatılmaz.

Değişenler:
- KITE'deki "yalnız yayımlanmış tariflerden sıfırdan" kuralı KITE2'de geçerli değildir: KITE2 Boltz-2'nin (MIT lisansı) forkudur. Boltz'un LICENSE ve telif bildirimleri korunur; fork edilen sürüm ve commit kaydedilir. Kurulumda kodun ve ağırlıkların lisansı dosyasından doğrulanır.
- Boltz kaynağında ve makalesinde olmayan, KITE2'nin getirdiği her ayar değeri kodda `# DEV_TUNED: <ad>` ya da `# SOURCE_GAP: <neden>` ile işaretlenir ve bu belgede listelenir.
- Ortam: WSL2 Ubuntu 24.04 (yeniden kurulacak), çalışma alanı `~/kite2_wsl/` (venv, work, cache). Ağır G/Ç orada; projeye yalnız sonuç özetleri yazılır.
- Donanım: i9-13900HX, RTX 4070 Laptop 8 GB, 64 GB RAM (eski ölçümlerle aynı makine tipi).
- Hesaplama yeri (kullanıcı kararı 20.10.2026): doğruluk koşuları (geliştirme taraması ve nihai koşu) dizüstünde ya da TRUBA'da yapılabilir. Hız ölçümleri (ara kapı (b) ve G-HIZ) yalnız dizüstünde, adil hız v2 düzeninde yapılır. TRUBA'da KITE2 dizüstüyle aynı sabit kod, ağırlık ve bağımlılık sürümleriyle (konteyner imajı, SHA256 kayıtlı) koşar; GPU modeli ve düğüm adı her görev kaydına yazılır. Nihai koşunun bütün görevleri tek bir ortamda (aynı imaj ve aynı GPU modeli) koşulur. Dizüstü ile TRUBA arasındaki sayısal fark, geliştirme diliminden 20 görevde aynı tohumla iki ortamda koşularak raporlanır (top-1 RMSD farkı ve başarı uyumu).

## 4. Veri ve bölme

- Değerlendirme evreni: BENCH_F'in 1512 vakası (`data/bench_f/inputs/<PDB>/`; seçim kayıtları `data/bench_f/selection/selected.jsonl`, 1515 kayıt, 977 `cluster_id`, katman alanı `stratum`). 1515 ile 1512 arasındaki 3 vakanın neden dışarıda olduğu `legacy_kite/docs/DESIGN_F_BENCHMARK.md` ve `STATE.md`'den belirlenip bölme makbuzuna yazılır.
- Bölme (kullanıcı kararı: geliştirme dilimi yüzde 15):
  - Birim `cluster_id`'dir; bir kümenin bütün vakaları aynı tarafa düşer.
  - Katmanlı: her katmanda (similar, known_target_new_ligand, new_target) kümelerin yaklaşık yüzde 15'i geliştirmeye. Bir kümenin üyeleri farklı katmandaysa küme, üyelerinin en "benzer" katmanına atanır (sıra: similar, known_target_new_ligand, new_target).
  - Sıra: her katmanda kümeler `sha256("KITE2-DEV-20261020:" + cluster_id)` onaltılık değerine göre artan sıralanır; vaka sayısı katmanın yüzde 15'ine ulaşana ya da onu ilk kez aşana kadar kümeler geliştirmeye alınır.
  - Bölme hiçbir RMSD, skor ya da başarı değerine bakılmadan yapılır ve ilk KITE2 koşusundan önce `splits/dev_ids.txt` ve `splits/holdout_ids.txt` olarak SHA256 makbuzuyla dondurulur.
- Geliştirme dilimi (yaklaşık 227 vaka): bütün ayarlar, ablasyonlar ve seçimler yalnız burada. Rakip satırları bu vakalarda serbestçe kullanılabilir.
- Kilitli nihai küme (yaklaşık 1285 vaka): motor dondurulmadan hiçbir KITE2 koşusu yapılmaz; dondurulduktan sonra bir kez, üç tohumla.
- Görülmüşlük (kullanıcı kararı 20.10.2026): BENCH_F'te rakiplerin toplu ve vaka bazındaki sonuçları ile Boltz-2'nin hata kalıpları (yanlış cep, kopya zincir, kiralite) görüldü. Bu kabul edilir; KITE2 hiçbir vakada koşulmadı ve ayarlanmadı. Bu kalıplara karşı alınan genel önlemler (bilinen reseptör, cep, kiralite süzgeci) bu belgede önceden yazılıdır; nihai kümeden vaka bazında hiçbir bilgi KITE2 ayarına girmez. Makalede bu durum açıkça yazılır.
- 1512 vakanın 116'sında hazırlık başarısız olduğu için docking girdisi yoktur (bütün kollarda başarısız). Bölmede kalırlar, KITE2'de de başarısız sayılırlar, eşleşik farka etki etmezler.
- PoseBusters V1 (`data/posebusters_v1`, `data/prepared_pb1`): yapıları Boltz-2'nin eğitim kesim tarihinden (01.06.2023) önce yayımlandığı için KITE2'nin nihai sınavı olamaz. Yalnız teknik duman testi ve etiketli ikincil rapor; ayar seçimine girmez. 222 test ve 62 val kimlikleri ikincil rapor için de ayrıca kullanıcı kararı olmadan açılmaz.

## 5. Yöntem

Kararlaştırılan:
- Taban: Boltz-2, sabit sürüm ve commit. Ağırlıklar v1'de değiştirilmedi; ADR-K2-15 (Plan 5) ile difüzyon modülü, yalnız 01.06.2023 öncesi yayımlanmış ve BENCH_F'in 1512 vakasına karşı sızıntı süzgecinden geçmiş komplekslerle, sabit reseptör koşulunda ince ayarlanabilir (gövde, güven ve afinite modülleri donuk; `weights_cache` ve `weights_sha256` boşken v1 ile aynı). Aday havuzu ve seçim ADR-K2-8 sınırları içindedir (`rescore = chemplp_flip`). ADR-K2-11'in öngördüğü öğrenilmiş poz sıralayıcısı dev diliminde F2c'yi geçmediği için motora bağlanmadı (Plan 4 kapandı, 28.10.2026).
- Girdiler: rakiplerle aynı dosyalar: `docking_girdileri/receptor.pdbqt` ve hazırlanmış reseptör (`reseptor_hazirlanmis.pdb`), `box.json`, `query.sdf` (ligand kimyası ve stereo buradan; SMILES buradan türetilir). Kristal ligand (`kristal_ligand.sdf`) yalnız değerlendirmede kullanılır.
- Bilinen reseptör: protein atomları difüzyon boyunca hazırlanmış reseptörün koordinatlarında sabit tutulur (inpainting); yalnız ligand üretilir. Çıktı pozu hazırlanmış reseptörün koordinat çerçevesindedir; hizalama yapılmaz.
- Protein dışı bileşenler (benim kararım; rakiplerle aynı girdi ilkesi): hazırlanmış reseptördeki su dışı HETATM bileşenleri (metal iyonları, kofaktörler, glikanlar) kırpma bölgesine düşüyorsa modele kendi CCD kodlarıyla ayrı varlıklar olarak verilir ve koordinatları proteinle birlikte sabit tutulur. Hazırlanmış reseptörde su yoktur (ADR-R04-1). CCD karşılığı bulunamayan bileşen görev hatası değildir; dışarıda bırakılır ve sayısı raporlanır.
- Yedek yol (benim kararım): sıkı inpainting geliştirme diliminde çalışmazsa (bölüm 7 ara kapısı), Boltz-2'nin kendi cep kısıtı ve kalıp koşullamasıyla kırpılmış cep tahmini, ardından cep C-alfa atomları üzerinden Kabsch ile hazırlanmış reseptör çerçevesine taşıma (BENCH_F Boltz kolundaki `f3_rows_boltz.py` kuralı) denenebilir. Bu durumda PB denetimi yine hazırlanmış reseptörle yapılır. Hangi yolun seçildiği dondurmaya yazılır.
- Kırpma: modele yalnız kutu çevresindeki kalıntılar verilir.
- Hız ayarları: geri dönüş (recycling) sayısı, difüzyon adım sayısı, örnek sayısı ayarlanabilir.
- Çok örnek ve süzgeç: gövde bir kez, difüzyondan birden çok örnek; kiralitesi ya da bağlantısı `query.sdf` ile uyuşmayan örnek atılır. Hiç geçerli örnek kalmazsa görev hata koduyla başarısızdır (sessiz geri dönüş yok).
- Sıralama: kalan örnekler tek bir ölçütle sıralanır, en iyisi top-1; ölçüt geliştirme diliminde seçilir.
- İsteğe bağlı son işlem: sabit reseptörde kısa yerel iyileştirme (aday: `legacy_kite/src/kitedock` ChemPLP ve Nelder-Mead); açık ya da kapalı olması geliştirme diliminde seçilir.
- MSA: v1 MSA kullanmaz (tek dizi kipi). Gerekçe: bilinen reseptör sabitlendiği için MSA'nın katkısının küçük olması beklenir (hipotez) ve uzak MSA sunucusu gizlilik kuralı gereği ayrı onay ister. Geliştirme dilimi MSA'sız kalitenin yetmediğini gösterirse durulur ve kullanıcıya sorulur.
- Tarama kipi: hedef başına kırpılmış cep ve protein öznitelikleri bir kez hazırlanıp önbelleğe alınır; ligandlar GPU'ya toplu verilir; tek kompleks kipiyle aynı sonucu (aynı tohumla aynı top-1) vermesi testle denetlenir.
- Belirlenimcilik: aynı tohum, aynı girdi ve aynı ortamda top-1 bayt olarak aynı (GPU belirlenimcilik ayarları dahil); sağlanamazsa nedeni ve sapma büyüklüğü raporlanır.

Yapıcıya bırakılan (geliştirme diliminde seçilir, sonra dondurulur):
- Kırpma yarıçapı ya da kalıntı seçme kuralı, zincir kopukluklarının temsili.
- İnpainting uygulaması: Boltz örnekleyicisinin her adımdaki rastgele dönme ve öteleme artırımıyla (AlphaFold3 tarzı) uyumlu sabitleme; protein koordinatlarının gürültü düzeyine göre yeniden yazılması. Asıl mühendislik riski budur.
- Geri dönüş, adım ve örnek sayıları; sıralama ölçütü (Boltz güveni, ChemPLP ya da başka); yerel iyileştirme açık mı.
- Hız ile doğruluk arasındaki seçim kuralı: geliştirme diliminde hız kapısını (ortanca < 30 s) sağlayan ayarlar içinde "≤ 2 Å ve PB geçerli" başarısı en yüksek olan seçilir; eşitlikte daha hızlı olan.
- Kod yapısı, paket adı (öneri `kite2`), CLI biçimi.

## 6. Değerlendirme ve kapılar

Ortak kurallar (BENCH_F F3 ile aynı):
- Tohumlar 20261201, 20261202, 20261203.
- RMSD: ağır atomlar, reseptör çerçevesinde, fit yok, graf ve stereo eşlemeli, simetri dahil; docking kollarıyla aynı değerlendirme yolu (`legacy_kite/tools/bench_f/f3_rows.py`, `f3_mapping.py`, `legacy_kite/src/kitedock/evalkit`).
- PoseBusters: docking kollarıyla aynı sürüm, aynı yapılandırma ve aynı protein dosyası (hazırlanmış reseptör, F3 ile aynı). Sürüm ve yapılandırma eski belgelerden belirlenir.
- **Başarı (kullanıcı kararı): RMSD ≤ 2,0 Å ve PoseBusters geçerli.** Görev hata verirse, zaman aşımına uğrarsa ya da eşlenemezse başarısız.
- Vaka değeri üç tohumun ortalaması; oran vaka ortalaması. Eşleşik fark, bootstrap 10000 tekrar, tohum 20261004, yüzde 95 yüzdelik GA (`f3_analysis.py` ile aynı).
- Zaman aşımı: görev başına 900 s (kite-judge Vina sınırıyla aynı); aşan görev başarısız.

Ön koşul kapıları (yeni ortamda, KITE2 ölçümünden önce; geçilmezse durulur):
- E1 RMSD eşdeğerliği: `../KITE/BENCH_F_KOMPLEKSLER/01_DOCKED_LIGANDLAR` altındaki bütün `ok` docking pozlarının (h2, vina, gnina) RMSD'si yeniden hesaplanır; dondurulmuş `rmsd_A` ile her görevde fark ≤ 1e-3 Å, `ok` ve eşleme durumu aynı.
- E2 PoseBusters eşdeğerliği: aynı pozların rastgele 300 görevinde (tohum 20261020) PB geçerliliği dondurulmuş `pb_gecerli` ile 300/300 aynı.
- E3 hız denetimi (yalnız rapor): adil hız v2'nin 60 vakasında GNINA GPU yeniden zamanlanır; ortanca ve eski değer (25,7 s) yan yana raporlanır.

Nihai kapılar (kilitli nihai kümede, bir kez):
- G-DOĞRULUK: KITE2 eksi Vina, başarı (≤ 2 Å ve PB) eşleşik farkının yüzde 95 GA alt sınırı > 0. Vina kolu: BENCH_F `vina` satırları (kite-judge Vina, motor sırası 1).
- G-HIZ: görev başına uçtan uca sürenin ortancası < 30 s. Uçtan uca: tek görev için süreç başlangıcından top-1 SDF yazılana kadar (model yükleme, öznitelik, kırpma, çıkarım, süzgeç, sıralama, yerel iyileştirme dahil; RMSD ve PB değerlendirmesi hariç); görev başına bir süreç, GPU'da tek işçi, başka iş eşzamanlı koşmaz (adil hız v2 düzeni). Hazırlık hatası nedeniyle girdisi olmayan vakalar zamanlamaya girmez, doğrulukta paydada kalır.

Betimleyici (kapı değil, her durumda raporlanır):
- KITE2 ile GNINA, GNINA havuz, H2, H0 farkları (aynı başarı tanımı); yalnız ≤ 2 Å başarısı; katmanlara göre sonuçlar; 0 ile 5 Å eşik eğrileri; tohum tutarlılığı; tarama kipinde hedef başına saatte ligand.
- KITE2 satırları docking kollarıyla aynı yoldan değerlendirilir (sabit reseptör çerçevesi; zincir permütasyonu gerekmez). Boltz-2 için hem dondurulmuş satırlar (31,5) hem kayıt 24 düzeltilmiş satırlar (48,8) yan yana ve etiketli verilir (benim kararım).
- Boltz-2 ile karşılaştırma: 1478 vakalık birincil küme ile nihai kümenin kesişiminde; dondurulmuş Boltz-2 PB değeri .cif artefaktı yüzünden 0 olduğundan PB'li karşılaştırmada keşif PB değeri (`kesif_pb_pdb`) etiketli olarak kullanılır. BIG (34 vaka) Boltz-2'de koşulmadı; KITE2 onlarda da koşulur ve docking kollarıyla karşılaştırmada yer alır.
- PoseBusters V1 ikincil rapor (bölüm 4 kısıtıyla).

Güç notu: nihai kümede (yaklaşık 1285 vaka) eşleşik farkın GA yarı genişliği yaklaşık ±2 puan; daha küçük farklar ayırt edilemez. Olumsuz sonuç "fark yok" değil "ayırt edilemedi" olarak yazılır.

## 7. Aşamalar ve sıra

1. Ortam: WSL2 ve git kurulumu, yeni proje deposu (`KITE2`, yerel git), KITE2 AGENTS.md (bölüm 3), değerlendirme ortamı (eski sürümler) ve Boltz-2 çalışma ortamı; ayrı ortam olabilirler.
2. Bölme dondurma (bölüm 4).
3. E1, E2, E3.
4. Fork: Boltz-2 sürümünün sabitlenmesi ve olduğu gibi duman testi; ardından kırpma, inpainting, süzgeç, sıralama, tarama kipi; birim testleri.
5. Geliştirme diliminde ayar seçimi (bölüm 5 kuralı); motor dondurma. Ayar taramasında maliyeti düşürmek için tek tohum (20261201) kullanılabilir; seçilen son ayar geliştirme diliminde üç tohumla doğrulanır (benim kararım).
   - Ara kapı (benim kararım, nihai koşudan önce): seçilen son ayar geliştirme diliminde üç tohumla (a) başarıda (≤ 2 Å ve PB) Vina'nın nokta tahmininden yüksek ve (b) ortanca uçtan uca süre < 30 s olmalı. Sağlanmazsa nihai kümeye geçilmez; durulur ve kullanıcıyla tartışılır. Bu ara kapı, ilk geliştirme koşusundan önce eşikleriyle dondurulur.
6. `protocol_freeze.json`; nihai kümede tek koşu ve tek seferlik analiz; rapor.

## 8. Riskler

- İnpainting, Boltz örnekleyicisiyle sanıldığından zor uyuşabilir ya da sabit protein modelin dağılımı dışına düşüp ligand kalitesini düşürebilir.
- Kırpılmış cep ve MSA'sız giriş dağılım dışıdır; doğruluk düşebilir.
- 8 GB GPU belleği büyük ligand ya da geniş kırpmada yetmeyebilir.
- Boltz-2 eğitim verisinde BENCH_F'in benzer katmanındaki proteinlerin homologları var; katman sonuçları bu yüzden ayrı verilir.
- Hız hedefi model yükleme süresiyle sınırlanabilir; tarama kipi bu maliyeti dağıtır ama G-HIZ tek görev üzerinden ölçülür.

## 9. Sapma ve ayar listesi

(Uygulama sırasında doldurulur: her `DEV_TUNED` ve `SOURCE_GAP` değeri, gerekçesi ve geliştirme dilimi kanıtıyla.)

- Plan 2 Görev 3 (`src/kite2/engine/structure.py`), kaynakta karşılığı olmayan yapı kurma seçimleri:
  - Kalıntı indeksi: `resSeq - ilk resSeq`, ekleme kodlu kalıntı ve sonrası 1 kaydırılır; artmayan numaralama `E_RES_NUMBERING`. Gerekçe: Boltz YAML yolu boşluk ifade edemez (`schema.py:839-840`); eğitim kırpıcısı özgün `res_idx`'i korur (BOLTZ_NOTES bölüm 4).
  - MSE: Boltz dizide MET okur (`schema.py:843`); bilinen koordinatta SE konumu SD atomuna verilir.
  - HETATM bileşenleri (glikan, ACE başlığı dahil) proteine kovalent bağ olmadan ayrı ligand varlığıdır.
  - Sorgu ligandı birden çok parçalıysa `E_LIGAND_PARSE` (dev 213 kurulumda görülmedi).
  - Başvuru konformeri Boltz'un ETKDGv3 yolu, `randomSeed` = koşu tohumu (Boltz tohumsuz).
  - PDB'de olup Boltz şablonunda olmayan atomlar düşer (dev'de yalnız OXT, 115 atom); şablonda olup PDB'de olmayan atomlar serbest (sabitlenmez).
- Plan 2 Görev 4 (`src/kite2/engine/{config,crop,featurize}.py`):
  - Kırpma değerleri (`DEV_TUNED`, başlangıç = kaynak `AffinityCropper`): komşuluk 10, protein belirteci en çok 200, belirteç en çok 256, atom en çok 2048.
  - `SOURCE_GAP`: kırpma uzaklığı, belirteç merkezinin kutuya Öklid uzaklığı (kaynakta ligand belirteçlerine uzaklık); sorgu ligandı belirteçleri uzaklık -1 ile her zaman ilk.
  - `SOURCE_GAP`: eşit uzaklıkta kararlı sıralama (kaynakta tanımsız).
  - `SOURCE_GAP`: `pocket_condition` açıkken cep kalıntıları, merkezi kutunun içinde olan protein belirteçleri; `max_distance` 6,0 (Boltz varsayılanı), `force` false.
  - Sahte MSA `res_idx` konumlu (Boltz davranışının boşluklu numaralamaya genellenmesi; bitişikte aynı).
- Plan 2 Görev 5 (`src/kite2/engine/sampler.py`):
  - `SOURCE_GAP`: sabitleme çerçevesinin merkezi, sabit atomların ortalaması.
  - `SOURCE_GAP`: sabit atomlar gürültülü girdide `K + t_hat * z` (yeni gürültü), başlangıçta `K + sigma_0 * z`.
  - `SOURCE_GAP`: ağın `x0` önerisi önerilen sabit atomlar üzerinden `K`'ya katı hizalanır, sonra sabit atomlar `K` (Görev 5 ölçümüyle seçildi; hizalamasız biçim ligandı cepten iter).
  - Parçalama `ceil(mult/max)` (kaynaktaki hata düzeltmesi).
  - `guidance="chiral"`: `ChiralAtomPotential`, Boltz'un fiziksel yönlendirmedeki parametreleriyle (ağırlık 0,1, aralık 1, tampon 0,5236), FK kapalı.
- Plan 4 Görev 5 (`src/kite2/engine/{config,ranker,rerank,dock}.py`):
  - `DEV_TUNED`: `rescore="learned"`; `ranker_model` (joblib demeti, depo köküne göre yol) ve `ranker_sha256` (demet SHA256 denetiminden önce açılmaz). Boşken `config_sha`'ya girmez; eski yapılandırmaların özeti ve `poses.sdf` dosyaları değişmez.
  - `SOURCE_GAP`: havuz F2c ile aynı (`rerank.chemplp_flip`); seçim modelin en yüksek olasılıklı adayı (eşitlikte küçük cand), seçilene F2c'deki son adım (çakışma gidericisi; süzgeci bozarsa seçilen poz kalır), havuz boşsa güven sırasının ilk örneği. Çevrimdışı dev karşılaştırmasında (`tools/ranker_dev_compare.py`) L adayları çakışma gidericisinden geçmeden etiketlendi; motorun sonucu Görev 6 dev kapısında ölçülür.
  - `SOURCE_GAP`: tahmin tek iş parçacığıyla (`threadpool_limits(1)`; en çok 40 aday). Dolu çekirdeklerde OpenMP iş parçacıkları görev başına 4,95 s kaybettiriyordu; tek iş parçacığıyla 0,08 s (öznitelik + tahmin, etiketleme yükü altında).
- Plan 5 Görev 2 (`src/kite2/engine/{config,fastload,dock}.py`, `tools/{ft_data,ft_cache,ft_train}.py`):
  - `DEV_TUNED`: `weights_cache` (ince ayarlı ağırlık önbelleği, `fastload` biçimi, depo köküne göre yol) ve `weights_sha256` (`state_dict.pt` SHA256'sı; uyuşmazsa model yüklenmez, `fastload.resolve_cache`). İkisi birlikte verilir; boşken Boltz-2 ağırlığı kullanılır ve `config_sha`'ya girmez, yani `kite2_v1` özeti (c3f959b7...) ve eski `poses.sdf` dosyaları değişmez (`tests/engine/test_ft_weights.py`).
  - `SOURCE_GAP`: eğitilen parametre kümesi yalnız `structure_module` (279,6 M); gövde, güven ve afinite donuk. Kaynakta iki kip var (`structure_prediction_training` true: her şey, false: yalnız güven başlığı; yayımlanan checkpoint false ile üretilmiş), üçüncüsü yok.
  - `SOURCE_GAP`: eğitim çerçevesi (yalnız T1). Kaynak `center_random_augmentation` ile merkezler, rastgele döndürür ve öteler; burada sabit atomların ortalamasına merkezleme var, döndürme ve öteleme yok. Çıkarımda `fixed_mask` verildiğinde örnekleyici de böyle davranır (`sampler.kite_sample`); eğitimi çıkarımın gördüğü koşula taşır.
  - `SOURCE_GAP`: kayıp maskesi. Ağırlıklı MSE yalnız ligand atomlarında (kaynakta çözülmüş bütün atomlarda, ligand ağırlığı 10); hizalama yalnız sabit atomlarda (kaynakta çözülmüş bütün atomlarda), çıkarımdaki `align_x0` ile aynı. EDM sigma ağırlığı kaynaktan aynen.
  - `SOURCE_GAP`: simetri. Hedefin bütün simetri eşleşmeleri arasından kaybı en küçük olan alınır (`ft_data.py` saklar; ortanca 2, azami 64). Kaynakta difüzyon kaybında simetri düzeltmesi yoktur; sabit bir eşleşme seçmek simetrik gruplarda fiziksel olarak aynı pozu cezalandırır.
  - `SOURCE_GAP`: EMA. `boltz/model/optim/ema.py` Lightning geri çağrısıdır; aynı matematik (decay 0,999, ısınma `min(decay, (1+adım)/(10+adım))`) Trainer'sız uygulandı.
  - Kaynaktan değiştirilmeden alınanlar: hiperparametreler (checkpoint `hparams.pt` -> `training_args`), `AlphaFoldLRScheduler`, tek adımlı gürültü giderme yolu (`AtomDiffusion.preconditioned_network_forward`), log-normal gürültü dağılımı (`P_mean` -1,2, `P_std` 1,5).
  - Önbellek (B1, ölçüm `artifacts/20261028T122746Z_ft_govde_olcum`): gövde çıktısından yalnız `s_inputs`, `s_trunk`, `z_trunk` saklanır; `relative_position_encoding` ve koşullama eğitimde yeniden hesaplanır. Eşdeğerlik 20 kompleksta bit düzeyinde doğrulandı (`artifacts/20261028T135659Z_ft_cache_esdegerlik`).
  - `SOURCE_GAP`: gradyan kırpma global norm 10,0 (`tools/ft_train.py` `GRAD_CLIP`). Boltz eğitim yapılandırması paket anlık görüntüsünde yok; değer AF3 ve Boltz-1 yapılandırmasından anımsanan değerdir ve kaynaktan DOĞRULANMADI. Duman koşusunda adımların yaklaşık %13'ünde gradyan normu 100'ü aştı (azami 937), yani kırpma sık devreye giriyor; pilotta (Görev 3) kırpmanın etkisi ölçülür.
  - `SOURCE_GAP` (20.11.2026, B4 tanı 2): `single_conditioner` (19 tensör, 7,87 M parametre) eğitimde hiç gradyan almıyor ve değişmiyor. Taban `hparams.pt`'de `score_model_args.activation_checkpointing` true; `model.train()` altında `DiffusionModule.forward` koşullandırıcıyı `torch.utils.checkpoint.checkpoint` ile çağırıyor ve girdilerin hiçbiri gradyan istemiyor, PyTorch "None of the inputs have requires_grad=True. Gradients will be None" uyarısı veriyor (gradyan sondası günlüğünde görüldü). Sonuç: sigma (Fourier) ve gövde koşullaması donuk sayılıyor, yalnız onu tüketen katmanlar eğitiliyor. Kaynaktaki eğitim bunu yapmaz. Pilot ve doğrulama koşuları böyle koştu; düzeltilmedi (aday ağırlıklar bu davranışla üretildi, ADR-K2-19).
  - `SOURCE_GAP` (20.11.2026, B4 tanı 2): `--freeze-massive` (varsayılan kapalı). `s` koşullama vektörünün kanal 259 ve 601'i taban ağırlıkta ~450 kat büyük (ortalama |s| 393,5 ve 349,5, ortanca 0,86); bu kanalları okuyan ağırlıklar (`adaln.s_norm.weight` ve `s_to_a_linear.0` öğeleri; `adaln.s_scale/s_bias.weight`, ham `s`'i okuyan geçit doğrusalları ve `s_to_a_linear.1.weight` sütunları) gradyanı sıfırlanarak ve her adımdan sonra eski değerine döndürülerek dondurulur. Patlama nedeni varsayımı H*'ın nedensellik sınaması içindir (`artifacts/20261120T150000Z_plan5_tani2/TANI2.md` bölüm 8-9); kaynakta karşılığı yok.
  - Eğitim çerçevesi kuralı (duman koşusunda bulunan hata): reseptör koordinatları `feats.fixed_coords`'tan alınır, `batch["coords"]`'tan değil. Öznitelikleyici `batch["coords"]`'u kaydırır (5 kompleksta sabit atomlarda 22 ile 82 Å fark; kristal ligand reseptörden 11 ile 65 Å uzakta kalır); `fixed_coords` çıkarımda örnekleyicinin kullandığı reseptör çerçevesidir ve kristal hedefler bu çerçevededir. `ft_train.check_frame` her adımda ligand-reseptör en küçük uzaklığını [1,0 6,0] Å aralığında denetler (yanlış çerçevede ligand ya reseptörün içine girer ya da onlarca Å uzakta kalır); tutarsız kompleks atlanır ve sayılır, çok sık olursa koşu durur. Aynı denetim `ft_cache.py check-targets` içinde gerçek veride çalışır.
- Plan 5 A2 ile A7 (`tools/{ft_cache,ft_train,ft_pilot_gate}.py`, `tools/mn5/`):
  - Veri: eğitim listeleri `train_ids_ok2.txt` (9.337) ve `val_ids_ok2.txt` (530). `ft_cache.py frame-scan` 41 vakayı `check_frame` ölçütüyle ([1,0 6,0] Å, önceden yazılı) çıkardı; 38'i kovalent bağlı ligand (bağlanma atomu kristal ligand dosyasında, nükleofilik kalıntı atomuyla aynı konumda), 3'ü ağır çakışma (`artifacts/20261028T175549Z_ft_frame_scan`).
  - Uygulama (ayar değil): `--ema-device cpu` EMA gölge kopyasını CPU'da tutar; matematik aynı. 8 GB dizüstü GPU'da kopya sığmıyor ve WDDM paylaşımlı belleğe taşıyordu (`artifacts/20261028T181500Z_ema_bellek_olcum`). Kontrol noktası ve devam (`--ckpt-every`, `--resume`, SIGTERM/SIGUSR1, `--max-minutes`, çıkış 75) kesintisiz koşuyla bit düzeyinde aynı sonucu verir (`artifacts/20261028T181225Z_ft_resume_sinama`).
  - `DEV_TUNED` (pilot, `ft_pilot_gate.GRID`; plan "en çok 4 ayar, öğrenme hızı ve EMA"): öğrenme hızı {1e-4, 3e-4} x EMA {açık (kaynak decay 0,999), kapalı}. Gerekçe: kaynak `max_lr` 1e-3 baştan eğitim içindir; önceden eğitilmiş ağın tek modülünü ince ayarlarken daha küçük değerler olağandır ve 3e-4 sağlama koşularında kararlıydı (gradyan normu 1 ile 11). Kısa pilotta EMA ısınması (`(1+n)/(10+n)`) 0,999 sınırına ancak yaklaşık 9.000 adımda ulaşır, bu yüzden decay değeri değil EMA'nın varlığı eksen yapıldı.
  - Kaynaktan aynen (pilot): çokluk 32 (`diffusion_multiplicity`; bellek yetmezse 16, sapma makbuza), ısınma 1.000 adım, AF3 zamanlayıcısı, AdamW betaları ve ağırlık bozunumu.
  - `DEV_TUNED` (pilot süresi): koşu başına en çok 40 GPU-saat ve en çok 4 epoch (adımda bir kompleks, tek GPU); adım sayısı ölçülen adım süresinden ve sekiz koşuda aynı. Gerekçe: 8 koşu en çok 320 GPU-saat, pilot bütçesi 500.
  - `DEV_TUNED` (pilot seçimi, dev'e bakmadan): doğrulama bölmesinde `ft_eval.py` (σ 0,5 / 2 / 8 / 32, 4 gürültü örneği, tohum 20261201, eğitimle aynı formülasyon); skor sigma başına çıktı/girdi oranlarının ortalaması. Bozuk koşu (tamamlanmamış, sonlu olmayan kayıp, çerçeve hatası, doğrulamada atlanan kompleks, tabandan iyi olmayan skor) elenir. Eşitlikte küçük öğrenme hızı, sonra EMA açık. Kurallar ve eşikler `protocol_freeze.json` içinde (A6).
