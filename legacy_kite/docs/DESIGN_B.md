# KITE motor B tasarımı: skor ve sıralama döngüsü (05.10.2026; kullanıcı onayı 05.10.2026)

Bu belge motor A kapanışından (`docs/REPORT_ENGINE_A.md`, etiket `motor-A-k4`) sonra açılan geliştirme döngüsünün tasarımıdır. `AGENTS.md`, `docs/DESIGN.md` ve önceki planların genel kısıtları aynen geçerlidir. Belge onaylandıktan sonra uygulama planı (`docs/PLAN4_MOTOR_B.md`) yazılır; kapı metinleri o planda koşudan önce dondurulur.

## 1. Amaç ve başarı ölçütü

- Kullanıcı kararı (05.10.2026): başarı, KITE'nin tek başına Vina düzeyine ulaşmasıdır (K3'teki top-1 farkı -0,093 [%95: -0,158, -0,029] kapanmalı).
- Dayanak: motor A'nın kendi 9 pozu içinde doğru poz bulunma oranı 0,686, Vina top-1 0,588 (K3). K3 tanısında başarısızlıkların yaklaşık %58'i skor ya da sıralama kaynaklı; K4'te iki motorun ilk üç pozunun havuzunda tavan 0,787. Kalan sorun ağırlıkla arama değil, skor ve sıralama.
- İzin verilen müdahaleler (kullanıcı kararı): kaynak boşluklarını kapatmak; kesin skorla yerel iyileştirme; yayımlanmış ek terimler; ayarlama kümesinde ağırlık ayarı. Bu kararla Plan 3'teki "yeni skor fonksiyonu kapsam dışı" sınırı bu döngü için kaldırılmıştır.
- Literatür taraması sonrası kararlar (kullanıcı onayı 05.10.2026; `docs/LITSCAN_MOTOR_B.md`): gerilim küresel tanımla; gerilim için MMFF94'ün yanında AIMNet2 (CPU PyTorch kurulumu onaylı, `tools/wsl/setup_aimnet.sh`); torsiyon için Tripos'un yanında RDKit ETKDG CSD potansiyelleri; elektrostatik, sabitleri hakemli kaynakta doğrulanırsa.
- Kapsam dışı: GA operatör değişikliği; C ablasyonu (askıda); K4'ün yeniden sorulması (bu döngüden sonra, ayrı kararla); studio; test kümesine bakılarak herhangi bir ayar.

## 2. Veri bölme ve sızıntı kuralları

- 186 dev vakası, ligandın dönebilir bağ sayısına göre katmanlanarak (0-3, 4-7, 8-11, 12+; sayım sorgu `query.pdbqt` dosyasındaki BRANCH sayısı) iki kümeye bölünür: `tune` 124 vaka, `val` 62 vaka; katman içinde sabit tohum 20261006 ile karıştırma; her katmanda `val` payı katman büyüklüğünün üçte birinin tabanı, toplamı 62'ye tamamlamak için kesirli payı en büyük katmanlardan (eşitlikte katman sırası) birer vaka eklenir. K3 başarısı ya da tanı sınıfı katmanlamada kullanılmaz.
- Bölme aracı bir kez çalışır: `artifacts/<UTC>_split/` altında `tune_ids.txt`, `val_ids.txt`, katman sayıları ve SHA256'lar. Liste sonuca bakılmadan dondurulur.
- `val` kilidi: `DockProblem.from_case` ve bütün geliştirme araçları `val` kimliklerini test kimlikleri gibi reddeder. Yalnız dondurulmuş B3 kapı aracı `val` vakalarını açar, o da kapı koşusunda bir kez. Geliştirme araçlarındaki reddetme denetimi testle sınanır.
- Sınır: K3 ve tanı sonuçları `val` vakaları için de görüldü. Bölme bundan sonraki ayarları korur, geçmiş bilgiyi silmez; bağımsız son söz test kümesindedir.

## 3. Poz kütüphanesi (yalnız `tune`)

- İçerik: her `tune` vaka-tohumu (124 x 3 = 372) için K3'ün 9 KITE pozu ve R05'in ilk 5 Vina pozu (dosya sırası). Kütüphane yalnız başlangıç koordinatlarıdır; mevcut arşivlerden okunur ve SHA256'larıyla bağlanır. Yeni docking yapılmaz. Kristal koordinat hiçbir pozun başlangıcı olmaz.
- Değişken: "işle ve sırala" boru hattı (cila türü ve bütçesi, skor terimleri, ağırlıklar). Değişken her poza baştan uygulanır. Cila pozu oynattığı için RMSD cila sonrası yeniden hesaplanır (evalkit, fitsiz, graf/stereo eşlemeli, simetri dahil).
- Birincil ölçüt: her vaka-tohumda yalnız 9 KITE pozu içinden değişkenin seçtiği top-1 pozun başarısı (RMSD <= 2 Å), 372 vaka-tohum üzerinden oran. Bu, motor B'nin gerçekte yapacağı işin vekilidir.
- İkincil ölçüt: 9 KITE ve 5 Vina pozu birlikteyken top-1 başarısı (K0 tipi ayırt etme).
- Betimleyiciler: tanı sınıflarına göre kırılım, tohum başına oranlar, değişken başına süre.
- Ağırlık ayarı: yalnız `tune` içinde, vaka düzeyinde 5 katlı çapraz doğrulama (kat ataması sabit tohum 20261007). Kayıp: her vaka-tohumda doğru (<= 2 Å) ve yanlış (> 2 Å) poz çiftleri üzerinde lojistik çiftli sıralama kaybı. Ağırlıklar M5 değerlerine doğru L2 cezasıyla düzenlenir, negatife düşmez; ceza katsayısı iç katlarla seçilir. Bildirilen değer kat dışı tahmindir; tüm `tune` ile yeniden uydurulan son ağırlıkların kendi uyum değeri ayrıca raporlanır.

## 4. Müdahaleler ve birincil kaynaklar

Her terimin işlevsel biçimi ve parametreleri yalnız `literature/` içindeki PDF'den alınır; kaynakta olmayan değer `SOURCE_GAP` olur, terim tahminle doldurulmaz, değişkenden çıkarılır. Kullanıcının eklediği kaynaklar (05.10.2026; SHA256'ları `MANIFEST_SHA256.json` içinde): `clark1989_tripos52_jcc.pdf` (Clark, Cramer ve Van Opdenbosch 1989, *J Comput Chem* 10:982; Tablo V torsiyon, Tablo I atom tipleri); `halgren1996_mmff94_part1_jcc.pdf` (Halgren 1996, *J Comput Chem* 17:490; yalnız bölüm I: işlevsel biçim); `huey2007_autodock4_jcc.pdf` (Huey ve ark. 2007, *J Comput Chem* 28:1145; Tablo 1 desolvasyon, Tablo 3 ağırlıklar); `jones1995a_ga_desolvation_jmb.pdf` (Jones, Willett ve Glen 1995, *J Mol Biol* 245:43). MMFF94 parametre değerleri bölüm II ile V'tedir ve klasörde yoktur; gerilim terimi RDKit'in MMFF94 uygulamasını kullanır ve bu `SOURCE_GAP` olarak işaretlenir (motor A'nın torsiyon tablosundaki mevcut sapmayla aynı tür).

1. Kaynak boşlukları: f_tors Tripos parametrelerine (Clark 1989) geçirilir. Bu terim GA yüzeyini değiştirdiği için kütüphanede yalnız ön işaret verir; asıl sınavı B-tune. Jones 1995a yalnız `DESIGN.md` sapma kaydını düzeltmek için okunur; bu döngüde değişken değildir.
2. Kesin skorla yerel iyileştirme: son cila ızgara yerine kesin `ReferenceScorer` üzerinde (Nelder-Mead; terminal OH ve NH rotorları zaten değişken); kümeleme ve sıralama cila sonrası kesin skorla. Bütçe, Plan 2 kalibrasyon kuralıyla (bütçeye takılan oranı <= %20 olan en küçük bütçe; adaylar 1000, 2000, 5000, 20000) `tune` alt kümesinde seçilir.
3. Yayımlanmış ek terimler: ligand iç gerilimi, küresel tanımla (Gu ve ark. JCIM 2021; StrainRelief, JCIM 2025): `strain = E(hafif gevşetilmiş poz) - min E(serbest ligandın 20 gevşetilmiş konformeri)`; konformerler RDKit ETKDG ile (tohum 20261009); gevşetme adım sayıları planda `SOURCE_GAP` olarak sabitlenir. İki enerji modeli seçeneği: MMFF94 (Halgren 1996; RDKit uygulaması, parametreler `SOURCE_GAP`) ve AIMNet2 (Anstine ve ark. Chem Sci 2025; model ağırlıkları SHA256 ile sabitlenir; toplam yük formal yüklerden). Eski yerel tanım (poz eksi aynı pozdan yerel minimum) kullanılmaz; desolvasyon ve elektrostatik (AutoDock4, Huey 2007; parametreler makale tablolarından, kısmi yükler hazırlanmış PDBQT dosyalarından). Elektrostatik (perdelenmiş Coulomb, Mehler ve Solmajer 1991 uzaklığa bağlı dielektriği; AutoDock3, Morris ve ark. 1998): yalnız biçim ve sabitler hakemli kaynakta (Mehler ve Solmajer 1991 ya da Morris 1998) basılı bulunursa; aksi halde dışarıda. Torsiyon için ek seçenek: RDKit ETKDG CSD torsiyon potansiyelleri (Riniker ve Landrum, JCIM 2015; Wang ve ark., JCIM 2020). Vina terimleri bilinçli olarak alınmaz (iki motorun bağımsızlığını ve ileride sorulacak tamamlayıcılığı korumak için).
4. Ağırlık ayarı: ChemPLP M5 terim ağırlıkları ve eklenen terimlerin ağırlıkları, bölüm 3'teki çapraz doğrulamayla.

Değişken menüsü (en çok 12; kütüphane koşusundan önce planda dondurulur, her değerlendirme başarısızlar dahil kayda geçer):

| Kod | Değişken |
|---|---|
| V0 | Motor A (ızgara cila 5000, M5 ağırlıkları, MMFF torsiyon tablosu); referans |
| V1 | V0 + Clark 1989 torsiyonları |
| V2 | V0 + kesin skorla cila |
| V3 | V1 + V2 |
| V4 | V3 + MMFF94 küresel gerilim (ağırlık ayarlı) |
| V5 | V3 + AD4 desolvasyon (ağırlık ayarlı) |
| V6 | V3 + elektrostatik (ağırlık ayarlı; koşullu: sabitler hakemli kaynakta doğrulanırsa) |
| V7 | V3 + MMFF94 gerilim + desolvasyon (+ elektrostatik, V6 geçerliyse) (yalnız yeni terim ağırlıkları ayarlı) |
| V8 | V3, ChemPLP ağırlıkları ayarlı (yeni terim yok) |
| V9 | V7, bütün ağırlıklar ayarlı |
| V10 | V2 + ETKDG CSD torsiyonları (Tripos yerine) |
| V11 | V9'da gerilim enerji modeli AIMNet2 |

Bir kaynak eksik ya da terim kaynakta tam tanımlı değilse ona bağlı değişkenler menüden çıkarılır (yerine yenisi eklenmez). Seçim kuralı: birincil ölçütte (ağırlık ayarlılarda kat dışı değer) en yüksek değişken motor B olur; eşitlikte daha az müdahale içeren; o da eşitse menü sırası küçük olan.

## 5. Kapılar

Her kapının eşiği koşudan önce dondurulur, sonuca göre değişmez. Bir kapı kalırsa durulur ve kullanıcıyla tartışılır; "bir sonraki değişkeni dene" yolu yoktur.

- B-tune (`tune`, 124 vaka x 3 tohum 20260926/27/28, tam docking, 10 koşu): motor B'nin top-1 başarı sayısı aynı vaka-tohumlarda motor A'nın K3 değerinden büyük olmalı (`K_B,tune > K_A,tune`). Kütüphanenin GA yüzeyini temsil edip etmediğini sınar.
- B2 (hız): K2 kuralı motor B ile yeniden: `tune`, tohum 20260926, vaka ortancası <= 15,45 s (Vina tabanı 5,15 s x 3; aynı makine ve işçi düzeni).
- B3 (ana kapı, `val`, 62 vaka x 3 tohum = 186 vaka-tohum, bir kez):
  - G1 (Vina düzeyi, nokta tahmini): `K_B >= V` (tamsayı biçimi; V, R05 Vina top-1 başarı sayısı).
  - G2 (motor A'ya göre iyileşme): vaka eşleşik bootstrap (vaka yeniden örnekleme, vaka başına tohum ortalaması farkı, 10000 örnek, tohum 20261008) ile `K_B - K_A` farkının %95 yüzdelik alt sınırı > 0 (K_A, `val` vakalarının K3 değerleri).
  - B3 GEÇTİ: G1 ve G2. Raporda `K_B - V` farkının güven aralığı da verilir; 62 vakayla aralık geniş olacağından "Vina'ya eşdeğer" ya da "Vina'dan iyi" iddiası yazılmaz.
- Geçerlilik (SONUÇSUZ), her kapıda: vaka-tohum hata oranı > 0,05 (paydada başarısız); eksik > 0; yinelenen kayıt > 0; araç doğrulanamaz (kaynak özeti, araç SHA256, sürümler, girdi dosyaları, bölme listeleri); Vina çapası uyuşmazlığı > 0. B3'e ek: `val` listesinin SHA256'sı bölme dondurmasıyla aynı; `val` vakalarının B3 koşusundan önce hiçbir araçta açılmadığı (geliştirme araçlarının reddetme denetimi ve araç kayıtları).

## 6. Sonrası

- B3 geçerse motor B dondurulur (git etiketi). Test kümesi (222 vaka x 3 tohum, `baselines/pb2_compare` Vina, QVina, GNINA sonuçlarıyla aynı girdiler) bir kez koşulur; motor A da aynı koşuda yer alır. Birincil ölçüt motor B ve Vina top-1 başarısı; test sonucuna göre hiçbir ayar yapılmaz.
- B-tune, B2 ya da B3 kalırsa: durulur, STATE ve rapor yazılır, kullanıcıyla tartışılır. Test kümesi kilitli kalır.
- K4 (tamamlayıcılık) motor B ile ancak ayrı bir kararla ve yeni dondurulmuş kuralla sorulabilir.

## 7. Yazılım ve test

- Yeni modüller ayrı dosyalarda: bölme aracı (`tools/kite_split.py`), poz kütüphanesi ve değişken değerlendirici (`tools/kite_lib.py`), ek terimler (`src/kitedock/terms_*.py`, her biri kaynak etiketli), ağırlık ayarı (`tools/kite_fit.py`), B kapı araçları (`tools/kite_b.py`). Motor A kodu (`src/` ve K3, K4 araçları) değişmeden kalır; motor B seçenekleri yapılandırmayla açılır ve varsayılan motor A davranışıdır (K3 ve K4 çalışmaları doğrulanabilir kalır; mevcut testler değişmeden geçmeli).
- Her terim için birim testi: kaynak makaledeki örnek ya da tablodan elle hesaplanan değerle karşılaştırma; sayısal türev değil, değer testi.
- Her görev sonunda testler WSL iş kuyruğunda koşulur, commit edilir, STATE güncellenir; kapılardan önce bağımsız inceleme.

## 8. Riskler ve bilinen sınırlar

- Kesin skorla cila yavaş olabilir; B2'de kalırsa durulur.
- Kütüphane yalnız motor A ve Vina pozlarını içerir; GA'nın yeni skorla bulacağı pozları temsil etmez (B-tune bunun için).
- 124 vakalık ayarlama kümesinde ağırlık ayarı aşırı uyum riski taşır; L2 cezası ve kat dışı değer bunu azaltır, ortadan kaldırmaz.
- 62 vakalık `val` ile istatistik güç sınırlıdır; G1 nokta tahminidir.
- Ek terim parametreleri farklı atom tiplemesi varsayıyorsa (AutoDock tipleri) eşleme açıkça yazılır; kaynakta karşılığı olmayan tip `SOURCE_GAP` ve o terim için hata kodu olur.
