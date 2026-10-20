# KITE Plan 3: K4 tamamlayıcılık ve uzlaşı, C ablasyonu, test kümesi (uygulama planı, taslak)

> **Ajanlar için:** GEREKLİ ALT BECERİ: superpowers:executing-plans (Native). Adımlar `- [ ]` ile izlenir. Bu taslak kullanıcı onayına sunulur; kapı metinleri onaydan sonra dondurulur ve sonuca göre değişmez.

**Hedef:** DESIGN bölüm 7'deki sırayı tamamlamak: K4 (Vina'yı tamamlama ve tek uzlaşı kuralı), ardından C ablasyonu (GEMDOCK tipi sürekli iyileştirme), en son motor dondurulup test kümesinin tek seferlik koşusu.

**Dayanak:** K3 GEÇTİ (`artifacts/20261004T202817Z_k3`, dar pay); K3 hata tanısı (`artifacts/20261005T030237Z_diag`): başarısızlıkların yaklaşık %58'i skor ya da sıralama, %23'ü arama (çoğu 12 ve üstü torsiyon), %16'sı referanssız. Kullanıcı kararları (05.10.2026): sıra K4, C, test; K4 tasarlandığı gibi koşulur.

**Kapsam dışı:** studio; yeni skor fonksiyonu; test kümesine bakılarak herhangi bir ayar.

## Genel Kısıtlar

- `AGENTS.md`, Plan 1 ve Plan 2 genel kısıtları aynen geçerli (salt okunur klasörler, çıktılar yalnız `artifacts/<UTC damga>_<ad>/`, test kümesi kilitli, kristal koordinat hiçbir pozun başlangıcı olamaz, `# SOURCE_GAP:`, em-dash yok, Cowork kabuğunda git yalnız `GIT_OPTIONAL_LOCKS=0`).
- Bir kapı geçilmezse sonraki göreve geçilmez; sonuç STATE'e yazılır ve kullanıcıyla tartışılır (DESIGN bölüm 7).
- K3'ün aracı (`tools/kite_dev.py`) ve kaynak (`src/`) Görev 1 boyunca değişmez; K4 aracı ayrı dosyadır (`tools/kite_k4.py`), böylece K3 çalışması doğrulanabilir kalır.

## Önceden açıklanan beklenti (K4 koşusundan önce, 05.10.2026)

K3 betimleyicileri K4'ün ilk koşulunu doğal tanımla zaten ölçtü: Vina'nın top-1'de kaçırdığı 230 vaka-tohumun 50'sinde KITE top-1 başarılı (0,217 < 0,25); üç tohumda da kaçırılan 69 vakanın 17'si (0,246). K4 aynı K3 çıktılarını kullandığı için ilk koşulun **KALMASI beklenir**. Tanım bu bilgiye bakılarak gevşetilmez (kullanıcı kararı 05.10.2026); uzlaşı ölçümü yine de yapılır ve raporlanır.

---

### Görev 1: K4 (tamamlayıcılık ve uzlaşı) aracı, dondurma, koşu, analiz

**Dosyalar:** Oluştur `tools/kite_k4.py` (`freeze`, `run`, `analyze`), `tests/test_kite_k4.py`. Vina yardımcıları `tools/kite_k0.py`'den içe aktarılır (`VINA`, `parse_vina_stdout`, `vina_total`; K0 aracı değiştirilmez).

**Girdiler:** K3 çalışması (karar GEÇTİ, `analysis.json` SHA256'sı dondurulur; KITE pozları `runs/<vaka>/s<tohum>/poses.pdbqt`, kesin skorlar `run.json`); R05 havuz arşivi (Vina pozları, SHA256 dondurulmuş); Vina ikilisi (SHA256, R05/K0 dondurmalarıyla aynı olmalı).

**Kurallar (dondurma metni; onay sonrası değişmez).** Kural 1 ila 7 kullanıcı tarafından 05.10.2026'da onaylandı; bağımsız inceleme (05.10.2026) sonrası aşağıdaki düzeltmeler yapıldı ve yeniden onaya sunuldu: kural 2'ye hesaplanamayan RMSD, kural 3'e Vina skorunun kutu argümanları ve 0,001 yuvarlaması, Vina pozunda polar H'lerin dosyadan alınması (seçenek B) ve eşitlik bozucunun açık tanımı, kural 4'e hatalı vaka-tohum, kural 6'ya KITE tarafı bütünlük koşulları (poz dosyası SHA256'ları, KITE çapası, K3 toplamları), yinelenen kayıt ve "hatalar yeniden denenmez", kural 7'ye ev sahibi avantajı betimleyicisi. Kodda `K4_RULES` metniyle birebir aynıdır.

1. Eşleşme: KITE tohumu s ile R05 Vina tohumu s (20260926, 20260927, 20260928); n = 186 vaka, 558 vaka-tohum.
2. Yakalama ölçütü (DESIGN K4, birinci koşul): M = Vina top-1 (R05 tohum dosyasının 1. modeli) RMSD > 2 Å olan ya da RMSD'si hesaplanamayan vaka-tohum sayısı; Y = bunlardan KITE top-1 (K3 `poses.pdbqt` 1. modeli) RMSD <= 2 Å olanlar. GEÇER1: `4*Y >= M`.
3. Uzlaşı kuralı (DESIGN bölüm 7, tek ve sabit): her motorun ilk 3 pozu (Vina dosya sırası; KITE kesin skor sırası; 3'ten azsa olanlar) havuzlanır, havuz sırası V1, V2, V3, K1, K2, K3. Her poz iki skorla puanlanır, minimizasyon yok:
   - Vina skoru: `vina --score_only --cpu 1`, vaka kutusu (center/size) argümanlarıyla, ekrandaki (1)+(2) INTER + INTRA (ADR-K0-1), 0,001 kcal/mol'e yuvarlanmış. KITE pozu K3 `poses.pdbqt` modelinden, Vina pozu dosya modelinden (REMARK satırları atılarak) verilir.
   - ChemPLP skoru: kesin `ReferenceScorer` (M5, K3 ile aynı kaynak özeti). KITE pozu için K3 `run.json` kesin skoru (aynı pozun yuvarlanmamış koordinatları); Vina pozu için `lig.fit` ile ağır atomlarına uydurulan tam atomlu model (uydurma RMSD'si > 0,05 Å ise hata); polar H'ler Vina dosyasındaki konumlarından alınır (H ile bağlı ağır atom arası uzaklık sorgu konformerindekinden 0,1 Å'dan fazla saparsa hata), apolar H'ler modelden.
   - Sıralar: her skorda artan sıra (eşitlikte havuz sırası). Seçim: sıra toplamı en küçük poz; eşitlikte Vina skoru sırası (motor değil) küçük olan; o da eşitse havuz sırası.
   - Uzlaşı top-1 başarısı: seçilen pozun RMSD'si <= 2 Å (evalkit, fitsiz, graf/stereo eşlemeli, simetri dahil).
4. Uzlaşı ölçütü (DESIGN K4, ikinci koşul): C = uzlaşı toplam başarı (558 vaka-tohum; hatalı vaka-tohum uzlaşıda başarısız), V = Vina toplam top-1 başarı. GEÇER2a: `20*(C - V) >= 3*n` (oran farkı >= 0,05); GEÇER2b: vaka eşleşik bootstrap (vaka yeniden örnekleme, vaka başına tohum ortalaması farkı, 10000 örnek, tohum 20261005) %95 yüzdelik alt sınırı > 0.
5. K4 GEÇTİ: GEÇER1 ve GEÇER2a ve GEÇER2b.
6. Geçerlilik (SONUÇSUZ): vaka-tohum hata oranı > 0,05 (hata = havuzdaki bir pozun skorlanamaması ya da Vina veya KITE dosyasındaki herhangi bir modelin RMSD'sinin hesaplanamaması; paydada başarısız; hatalar yeniden denenmez); eksik > 0; yinelenen kayıt > 0; araç doğrulanamaz (kaynak özeti, araç SHA256, sürümler, K3 `analysis.json`, `results.jsonl`, `protocol_freeze.json` ve her vaka-tohumun `poses.pdbqt` ile `run.json` SHA256'ları, tanı kayıtları, havuz arşivi, Vina ikilisi, vaka girdileri); Vina çapası uyuşmazlığı > 0 (tohum 20260926 1. model dosya RMSD'si = R05 S0, 1e-6; 186 vakanın hepsinde sınanır); KITE çapası uyuşmazlığı > 0 (KITE top-1 RMSD'si = tanı kayıtlarındaki `kite_rmsd[0]`, 1e-6; 558 vaka-tohumun hepsinde sınanır); K3 toplamları yeniden üretilemez (K = 276, V = 328, M = 230, Y = 50); ölçek denetimi başarısız > 0,05 (hatasız vaka-tohumların Vina havuz pozlarında `--score_only` INTER + INTRA ile dosyadaki INTER + INTRA farkı <= 0,05).
7. Betimleyiciler (kapı değil): uzlaşının seçtiği pozun kaynağı (Vina/KITE) dağılımı; 6'lı havuzun en iyisi (oracle) oranı; tohum başına oranlar; Vina'ya göre kazanılan ve kaybedilen vaka-tohumlar; yalnız Vina skoruyla ve yalnız ChemPLP ile 6'lı havuzdan seçimin oranları; Vina'nın üç tohumda da kaçırdığı vakalarda uzlaşı başarısı; tanı sınıflarına göre uzlaşı başarısı; ev sahibi avantajı (ChemPLP sırasında üç KITE pozunun üç Vina pozunun önünde, Vina skoru sırasında üç Vina pozunun üç KITE pozunun önünde olduğu ve ikisinin birlikte olduğu vaka-tohum sayıları).

- [x] Adım 1 ila 4 (araç, testler; `608017c`). Adım 5 bağımsız inceleme yapıldı (05.10.2026), düzeltmeler uygulandı.
- [ ] (ilk plan) Adım 1: Testler: `test_k4_integer_forms` (sınırlar), `test_consensus_rule` (sentetik skorlar: eşitlik kuralları, 3'ten az poz), `test_k4_analyze_synthetic` (hata paydada), `test_vina_score_only_matches_file` (1 dev vakası; ölçek denetimi), `test_k4_tamper`, `test_k4_selftest_two_cases` (2 dev vakası x 1 tohum uçtan uca).
- [ ] Adım 2: RED. Adım 3: Uygula. Adım 4: GREEN + tüm testler; commit.
- [ ] Adım 5: Bağımsız inceleme (araç ve dondurma metni).
- [ ] Adım 6: Dondurma metni kullanıcı onayına; `freeze`, `run`, `analyze`. Sonuç STATE'e. KALIRSA dur ve tartış (beklenen).

**Görev 1 sonucu (05.10.2026):** K4 KALDI (geçerli; `artifacts/20261005T042443Z_k4`). Kapanış raporu `docs/REPORT_ENGINE_A.md`.

### Görev 2: C ablasyonu (yalnız K4 geçerse)

**Durum: ASKIDA** (K4 kaldı; kullanıcı kararı 05.10.2026: skor ve sıralama döngüsü önce).

**Ön koşul:** Yang ve Chen 2004 GEMDOCK makalesi `literature/` içine eklenir (kullanıcı); Cauchy ve Gauss mutasyon ölçekleri, uygulanan birey sayısı ve adım kuralları bu kaynaktan alınır, kaynakta olmayan her değer `SOURCE_GAP`.

**Taslak kural (DESIGN):** aynı GA; her neslin en iyi bireylerine GEMDOCK tipi Cauchy ve Gauss mutasyonuyla sürekli iyileştirme; tüm değerlendirmeler bütçeye sayılır, A ve C eşit değerlendirme bütçesiyle karşılaştırılır; C'nin süresi K2 eşiğini aşmamalı. Kapı: C - A dev top-1 farkının vaka eşleşik bootstrap %95 aralığı sıfırı içermezse ve fark pozitifse C varsayılan, aksi halde A. Ayrıntılı görev listesi Görev 1 sonucundan sonra yazılır.

### Görev 3: Test kümesi (tek seferlik; yalnız K4 ve C kapıları tamamlanıp motor dondurulduktan sonra)

**Durum: ASKIDA.** Test kümesi kilitli kalır; yeni döngünün kapıları geçilip motor dondurulduktan sonra bir kez koşulur.

**Taslak kural:** `data/posebusters_v1/test_ids.txt` (222, manifest SHA256'sıyla doğrulanır), tohumlar 20260926/27/28, dondurulmuş motor (A ya da C) ve ayar (10 koşu, cila 5000; değişirse yeniden K2); Vina, QVina ve GNINA sonuçları `baselines/pb2_compare` (aynı girdiler); birincil ölçüt top-1 <= 2 Å, uzlaşı K4'teki kuralla; bir kez koşulur, sonuca göre ayar yapılmaz. Ayrıntılı görev listesi Görev 2 sonucundan sonra yazılır.
