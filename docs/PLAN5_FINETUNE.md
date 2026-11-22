# KITE2 Plan 5: sabit reseptör koşulunda difüzyon ince ayarı ve adım damıtma (MareNostrum 5)

Tarih: 28.10.2026. Durum: **DURDURULDU 22.11.2026** (kullanıcı: "Plan 5'i durdur", ADR-K2-20; motor `kite2_v1` kalır, kalan işler yapılmayacak). Önceki durum: ONAYLANDI 28.10.2026 (kullanıcı: "iskelet uygun"; "evet, onaylıyorum, eşiklerle başla"), ADR-K2-15. K2 eşikleri koşudan önce dondurulmuştur ve sonuca bakılarak değiştirilmez. DESIGN bölüm 2 ile 5 ADR-K2-15 ile güncellendi.
Dayanak: `kite2_v1` dev kapısı (`artifacts/20261022T065252Z_dev_gate_kite2_v1`: 331/684 = Vina 331/684, beraberlik, `pass_exact` false; ortanca süre 26,5 s), Plan 4'ün olumsuz sonucu (`docs/STATE.md`, 28.10.2026), ADR-K2-2 (eğitim verisi yalnız 01.06.2023 öncesi), ADR-K2-9 (MN5), ADR-K2-10 (dev bakışları ve nihai küme).

## Neden

- Seçim kolu kapandı: öğrenilmiş sıralayıcı eğitim kümesinde +9 puan verdi, dev'de F2c'yi geçmedi (F2c 111, L1 97, L2 97, Boltz öznitelikleri çıkarılmış P1 95; 228 vaka, tohum 20261201).
- Pay üretimde: dev'de aday havuzunda en az bir başarılı ("≤ 2 Å ve PB geçerli") adayı olan görev 126 (205 havuzlu görevde); bugünkü seçimin yakaladığı 93 (aynı ölçü). Havuzdaki doğru pozları seçmek öğrenilemedi; havuza daha çok ve daha doğru poz koymak ve süreyi düşürüp örnek sayısını artırmak kalan kaldıraç. 15 örnekte tavan 0,625 idi ama 60 s sürüyordu (Plan 3, 60 vaka); hedef 30 s.
- Hipotez H1: Boltz-2 sabit reseptör koşulunda eğitilmedi. Reseptörü çıkarımda sabitlemek bir müdahaledir (`docs/BOLTZ_NOTES.md` bölüm 2): sabit çerçevede ağın önerdiği protein orta gürültüde bilinen konumdan 10 ile 13 Å ötelenmiş, Kabsch sonrası 4 ile 19 Å farklı (Plan 2 Görev 5 ölçümü). Ligand bu dağılım dışı girdiye göre yerleşiyor. İnce ayar, eğitimde aynı koşulu göstererek bu uyumsuzluğu kapatır. H1 bir hipotezdir; pilot sınar.
- Hipotez H2: aynı modelle adım sayısı 30'dan 10-20'ye indirilirse (damıtma) süre payı açılır ve örnek sayısı artırılabilir.

## Plan 4'ten gelen dersler (plana bağlayıcı)

1. Eğitim kümesi metriği (PDBbind çapraz doğrulaması) dev'i öngörmedi. Bu planda hiçbir karar eğitim kaybı ya da eğitim CV'si ile verilmez; bunlar yalnız hata ayıklama ve duman denetimidir. Kararlar dev'de, önceden dondurulmuş eşikle alınır.
2. PDBbind v2020 yapıları Boltz-2'nin eğitim döneminde (PDB, 01.06.2023 öncesi) yer alıyor. Taban model bu yapıları büyük olasılıkla görmüş; ince ayar bu yüzden "yeni bilgi" değil "görev biçimi" öğretir. Kazanç beklentisi buna göre ılımlıdır ve gerçek sınav 2023 sonrası BENCH_F dev'idir.
3. Dev dilimi bu planda birçok kez kullanılacak (ADR-K2-10). Her bakış sayılır (üst sınır aşağıda), her bakışın karar kuralı bakıştan önce yazılır, dev kazancı iyimser okunur, iddia yalnız nihai kümeden gelir.

## Kısıtlar

- Plan 1 ile 4 kısıtları aynen. Kristal ligand yalnız eğitim hedefi ve değerlendirmede kullanılır; motor girdisi olmaz.
- Eğitim verisi: Plan 4'ün dondurulmuş kümesi (`artifacts/20261022T134824Z_train_set`, hazırlanmış 10.161 kompleks `artifacts/20261022T134919Z_train_prep`, MMseqs2 grupları `artifacts/20261027T152935Z_train_groups`; BENCH_F'in 1512 vakasına karşı sızıntı süzgeci uygulanmış). 01.06.2023 sonrası yapı eklenmez (ADR-K2-2; bkz. açık soru K3). Dev ve kilitli nihai küme vakaları eğitime girmez.
- Kilitli holdout bu planda açılmaz. Dondurulmuş dev kapısı dosyaları (`dev_gate.FROZEN_FILES`) değişmez; eşikler sonuca bakılarak değiştirilmez.
- ADR-K2-9: kaynak kod, girdi ve sonuçlar yalnız projeye tahsisli MN5 hesabına gider. Her MN5 koşusunda donanım (GPU modeli), kod commit'i, ağırlık ve ortam SHA256'ları kayda geçer. Nihai koşu tek ortamda yapılır. Hız ölçümü yalnız dizüstünde, başka iş eşzamanlı koşmazken.
- Kural (bu plan): eğitim MN5'te, bütün dev değerlendirmeleri dizüstünde yapılır (bir tohum yaklaşık 1,7 saat, üç tohum yaklaşık 5,5 saat). Böylece MN5 ile dizüstü arasındaki sayısal fark sonucu etkilemez; yalnız ağırlık dosyası aktarılır.
- Boltz-2 MIT lisansı korunur; ince ayarlı ağırlıklar türev eserdir, LICENSE ve telif bildirimi ağırlık klasörüne konur, her ağırlık SHA256 ile kaydedilir.
- Yeni paket yalnız kullanıcı onayıyla ve sabit sürümle, kurulum betikleri üzerinden. Yeni ayar `# DEV_TUNED` ya da `# SOURCE_GAP` ile işaretlenir ve `docs/DESIGN.md` bölüm 9'a yazılır.
- Başvurudaki iş paketi tanımından sapma: MN5 başvurusundaki WP2 (öğrenilmiş sıralayıcı, 1.200 GPU-saat) Plan 4 sonucuyla kapandı; payı bu plana kayar (toplam kota aynı, 9.500 GPU-saat ve 10.000 GPP çekirdek-saat). Dönem raporuna not düşülür.

## Tasarım (Görev 2'de koda dökülür; pilot sınar)

- Kapsam: yalnız difüzyon modülü (`structure_module`) eğitilir. Gövde (girdi gömücü, MSA, Pairformer), güven modülü ve afinite modülü donuk. Gerekçe: Boltz-2 doğru cebi buluyor; sorun örnekleyicinin koşuludur. Gövde donuk olduğu için çıktısı bir kez hesaplanıp önbelleğe alınır ve eğitim maliyeti belirgin düşer.
- Gövde önbelleği: Plan 4 kümesinin her kompleksi için `kite2_v1` kırpmasıyla (`pocket_crop`) tek ileri geçiş; difüzyon koşullaması (`diffusion_conditioning`) çıktıları bf16 olarak diske. Boyut belirteç sayısına bağlı (kırpma en çok 256 belirteç); kompleks başına onlarca MB mertebesi beklenir, yaklaşık 0,2 ile 1 TB (scratch 2 TB). Pilot gerçek boyutu ölçer; çok büyükse yalnız gövde çıktıları saklanıp koşullama eğitimde yeniden hesaplanır.
- Eğitim formülasyonu (önceden yazılmış iki aday, yalnız bunlar):
  - T1, çıkarımla eşleşen: reseptör çerçevesi, rastgele döndürme ve öteleme artırımı yok; koşul atomları her adımda `K + sigma * z` (çıkarımdaki `sampler.py` ile aynı); gürültü giderme kaybı yalnız ligand atomlarında; hizalama yalnız sabit atomlara.
  - T2, temiz reseptör: koşul atomları gürültüsüz; yalnız ligand gürültülenir; aynı ligand-yalnız kayıp.
  - T1 ve T2 pilotta karşılaştırılır; eşitlikte T1 (çıkarım yoluyla birebir tutarlı, daha basit).
- Kayıp: Boltz'un kendi difüzyon kaybı (ağırlıklı MSE ve yumuşak lDDT, `boltz/model/modules/diffusionv2.py:593`, ligand ağırlığı varsayılan 10,0); yalnız maske değişir. Kaynakta olmayan her değişiklik `# SOURCE_GAP`.
- Hiperparametreler: başlangıç değerleri kaynak depodan ve makaleden Görev 0'da okunur (paket anlık görüntüsünde `boltz/model/optim/ema.py` ve eğitim adımı var, eğitim yapılandırma dosyaları belirsiz). Pilot, önceden yazılan en çok 4 ayarlık küçük bir ızgara tarar (öğrenme hızı ve EMA).
- Ağırlık biçimi: `fastload` önbellek biçimi (`state_dict.pt`, `hparams.pt`, `receipt.json`); motor `EngineConfig` alanları `weights_cache` ve `weights_sha256` (boşken Boltz-2; boşken `config_sha` değişmez, eski yapılandırmalar ve `poses.sdf` aynı kalır). SHA256 uyuşmazsa model yüklenmez (`ranker.py` deseni).
- Seçim: `rescore = chemplp_flip` (F2c) aynen kalır. Plan 4'ün `rescore = learned` kodu motorda durur, kullanılmaz.

## Görevler

### Görev 0: Kaynak okuma ve ortam hazırlığı (MN5 öncesi, GPU hafif)
- Boltz eğitim kodu: `boltz/model/models/boltz2.py:793` (`training_step`), `diffusionv2.py:593` (`compute_loss`), `boltz/data/module/trainingv2.py` (`TrainingDataset`, `ValidationDataset`, `BoltzTrainingDataModule`), `boltz/model/optim/ema.py`; kaynak depodaki eğitim yapılandırması ve Boltz-2 makalesinin eğitim bölümü. `docs/BOLTZ_NOTES.md`'ye "Eğitim" bölümü eklenir; yapılandırma kaynakta yoksa `# SOURCE_GAP` ve DESIGN bölüm 9'a yazılır.
- MN5 ortam taslağı: sabit sürümler (boltz_venv ile aynı), çevrimdışı tekerlek önbelleği (giriş düğümünün dış ağ erişimi doğrulanmadı), sürücü CUDA 13'ü desteklemiyorsa aynı PyTorch sürümünün CUDA 12 derlemesi (kayıtlı sapma). Kurulum betiği `tools/mn5/`; MN5 hesabı açılana kadar TRUBA'da deneme.

### Görev 1: Eğitim verisi ve gövde önbelleği (CPU/TRUBA ya da dizüstü)
- Plan 4 kümesi eğitim biçimine çevrilir; MMseqs2 gruplarına göre yaklaşık %95 eğitim ve %5 doğrulama (grup bölünmez). Kristal ligand yalnız hedef.
- Gövde önbelleği (yukarıda). Eşdeğerlik: önbellekten okunan koşullama, motorun `dock` yolundaki koşullamayla 20 kompleksta sayısal olarak aynı (birim test).
- Çıktı: `artifacts/<damga>_ft_data/` (kimlik listesi, bölme, SHA256 makbuzu), dondurulur.

### Görev 2: Eğitim betiği, motor bağlama ve duman (TRUBA debug, dizüstü)
- `tools/ft_train.py` (ad önerisi): T1 ve T2 maskeleri, çerçeve, yinelenebilir tohum, kontrol noktası, SHA256 makbuzlu ağırlık yazımı. Birim testleri: maske yalnız ligand atomlarında, T1 koşul atomları çıkarım örnekleyicisiyle aynı dağılımda, ağırlık yazma ve yükleme turu, boş `weights_cache` ile eski çıktının bayt eşitliği.
- Motor: `weights_cache` ve `weights_sha256` alanları, SHA256 denetimi, `kite2_v1` `config_sha` değişmez testi.
- Duman: TRUBA debug kuyruğunda (akya 4 + barbun 4 kuralı) 20 kompleksle birkaç yüz adım; kayıp azalır, ağırlık motorda yüklenir, aynı tohumla iki koşuda `poses.sdf` bayt eşit. Doğrulama bölümünde yalnız bozuk koşuyu yakalamak için (ayırt edici değil) çıkarım RMSD'si bakılır.

### Görev 3: MN5 ortamı, maliyet ölçümü ve pilot
- MN5 ortamı kurulur; `kite2_v1` 20 dev vakasıyla eşdeğerlik yalnız bilgi amaçlı (dev değerlendirmeleri dizüstünde; geçmezse ADR-K2-13 yolu).
- Maliyet ölçümü: epoch başına GPU-saat, bellek, 1 ile 4 düğüm ölçeklenmesi. Bu plandaki tek ölçülmemiş büyüklük budur; bütçe üst sınırları ölçümle güncellenir.
- Pilot: T1 ve T2, küçük ızgara (en çok 4 ayar), tam küme üzerinde kısa eğitim. Önce eğitim doğrulama bölümünde bozuk koşu elenir; ardından her formülasyonun en iyi ayarı dizüstünde dev'de, tek tohum (20261201), `kite2_v1` motor ayarları ve ince ayarlı ağırlıkla ölçülür (tek bakış).
- Pilot kapısı (önerilen eşik, pilot başlamadan `protocol_freeze.json` ile dondurulur): başarı sayısı ≥ 117 (F2c'nin aynı tohumdaki 111'ine +6 vaka); eşitlikte ve altında geçmez. En iyi formülasyon geçerse Görev 4'e, hiçbiri geçmezse durulur ve kullanıcıyla konuşulur (kullanıcı kararı K1).

### Görev 4: Tam ince ayar (en çok üç tur)
- Tur menüsü ve sırası şimdiden yazılı: Tur 1: pilotun kazanan formülasyonu ve ayarı, doğrulama kaybı düzleşene kadar tam eğitim. Tur 2: kırpma çeşitliliği (eğitimde kırpma yarıçapı ve belirteç sınırı değişimi). Tur 3: güven modülünün de ince ayarı. Bir turda yalnız bir değişiklik.
- Her tur sonrası dev'de tek tohum, tek bakış. İlerleme kuralı (önerilen, dondurulur): bir sonraki tur ancak bu turun başarı sayısı önceki turdan en az +3 fazlaysa açılır; değilse durulur ve en iyi tur seçilir.
- Tur başına GPU-saat üst sınırı bütçe tablosunda; aşılırsa tur durur.

### Görev 5: Adım damıtma (en çok iki deneme; yalnız Görev 4 sonucu pilot eşiğini geçmişse)
- Öğretmen: Görev 4'ün seçilen ağırlığı, 30 adım (`kite2_v1`: `sampling_steps` 30, `diffusion_samples` 10, `recycling_steps` 1). Öğrenci: 10 ile 20 adım.
- Deneme 1: aşamalı damıtma (adım sayısını yarıya indirme; Salimans ve Ho 2022). Deneme 2: tutarlılık tipi hedef (Song ve ark. 2023). İki deneme önceden yazılı, başka yöntem eklenmez.
- Kapı (önerilen, dondurulur): öğrenci dev'de başarı sayısında öğretmenden en çok 3 vaka geride ve ortanca süresi öğretmenden en az %25 düşük. Geçen öğrenci için serbest kalan süre, `kite2_v2` ayarında örnek sayısı artırımına çevrilebilir (ayar `# DEV_TUNED`, ortanca < 30 s sınırı içinde).

### Görev 6: Dev kapısı (ADR-K2-6, aynen)
- `configs/kite2_v2.json` (Plan 4'ün hiç kurulmayan `kite2_v2` adı bu planın yapılandırmasıdır): `kite2_v1` ile aynı ayarlar, ince ayarlı (ve varsa damıtılmış) ağırlık. 228 dev vakası, tohumlar 20261201/02/03, dizüstünde, başka iş eşzamanlı koşmazken; `tools/dev_gate.py check` ve aynı girdilerle `tools/dev_gate_exact.py` (karar `pass_exact`, beraberlik geçmez; Vina 331/684).
- Geçerse motor dondurulur ve nihai küme planı (DESIGN bölüm 6 kapıları, bir kez; koşu ortamı kararı K4) ayrı onaya sunulur. Geçmezse durulur ve kullanıcıyla konuşulur.

### Görev 7: Ablasyonlar ve rapor (yalnız dev)
- Önceden yazılı liste: ince ayar katkısı (`kite2_v1` karşı `kite2_v2`, damıtma kapalı), damıtma katkısı (adım sayısı), T1 karşı T2. Eşleşik bootstrap GA ile; her ablasyon bir dev bakışıdır.
- Çıktı: tek bir sürüm raporu; dev kazancının iyimser okunması gerektiği ve iddianın yalnız nihai kümeden geleceği açıkça yazılır.

## Kaynak bütçesi (MN5 ACC GPU-saat; üst sınırlar, Görev 3 ölçümüyle güncellenir)

| Kalem | Üst sınır |
|---|---|
| Görev 1 gövde önbelleği | 50 |
| Görev 3 ortam, eşdeğerlik, maliyet ölçümü ve pilot | 500 |
| Görev 4, üç tur (tur başına en çok 2.000) | 6.000 |
| Görev 5, iki deneme (deneme başına en çok 1.000) | 2.000 |
| Yedek | 950 |
| Toplam (kayıtlı kota 9.500) | 9.500 |

GPP: veri hazırlığı, önbellek ve CPU işleri en çok 2.000 çekirdek-saat (kota 10.000). Kullanım çağrı kuralına göre dönem boyunca dengeli ve ilk haftalarda başlar; başvurudaki aylık dağılım (ACC 1.300 ile 1.800 GPU-saat) hedeftir. Dev değerlendirmeleri dizüstünde olduğundan bütçeden düşmez.

## Dev bakış sayacı

Üst sınır 12: pilot en çok 2 (T1, T2), Görev 4 en çok 3, Görev 5 en çok 2, Görev 6 üç tohumlu kapı 1, Görev 7 en çok 3, yedek 1. Sayaç `docs/STATE.md`'de tutulur; sınır aşılırsa durulur.

## Kullanıcı kararları

- K1 (karar, 28.10.2026, "iskelet uygun"): gövde donuk, yalnız difüzyon modülü eğitilir; pilot geçmezse plan durur ve kullanıcıyla konuşulur; ince ayar turları en çok üç. (Üç madde iskeletle birlikte açıkça sorulmuştu.)
- K2 (KARAR 28.10.2026, "evet, onaylıyorum, eşiklerle başla"; donduruldu, sonuca bakılarak değiştirilmez): pilot eşiği F2c'ye +6 vaka (≥ 117, eşitlik geçmez); tur ilerleme eşiği +3 vaka; damıtma toleransı en çok 3 vaka geri ve süre en az %25 düşük; dev bakış üst sınırı 12. Gerekçe: 228 vakada eşleşik fark GA yarı genişliği yaklaşık ±5 puandır (Plan 4 karşılaştırması); bu eşikler istatistiksel kanıt değil, harcamanın devamı için asgari işaretlerdir.
- K3 (açık soru): 01.06.2023 sonrası yayımlanmış, BENCH_F'te olmayan ve sızıntı süzgecini geçen PDB yapıları eğitime alınsın mı? Taban modelin görmediği tek veri bu olabilir ve Plan 4 dersinin en doğrudan yanıtıdır; ama ADR-K2-2 kuralını değiştirir ve yeni sızıntı denetimi ister. Bu plan varsayılan olarak almaz; pilot olumsuz çıkarsa ayrıca sorulur.
- K4 (açık soru): nihai kümenin koşulacağı ortam (dizüstü ya da MN5); Görev 6 geçerse sunulacak nihai küme planında karara bağlanır.

## Takvim (tahmin)

- 28.10 ile 15.11.2026: Görev 0, 1, 2 (MN5 dışında; TRUBA debug ve dizüstü).
- 16.11 ile 15.12.2026: Görev 3, pilot kapısı en geç 10.12 civarı.
- 16.12.2026 ile 15.03.2027: Görev 4 (üç tur).
- 16.03 ile 15.04.2027: Görev 5.
- 16.04 ile 15.05.2027: Görev 6, 7, rapor ve nihai küme planı.

## Riskler

- Taban modelin eğitim verisiyle örtüşme: kazanç BENCH_F'e taşınmayabilir (Plan 4'te seçim kolunda olan buydu). Önlem: kararlar yalnız dev'de; pilot ucuz ve erken "hayır" diyebilir; K3 yedek yol.
- İnce ayar maliyeti ölçülmedi. Önlem: pilot ilk haftalarda ölçer, üst sınırlar tabloda; ek kaynak gerekirse mn5@ulakbim.gov.tr'ye ölçümle yazılır (kabul edilip edilmeyeceği bilinmiyor).
- MN5 ACC sürücüsünün CUDA 13 desteği ve giriş düğümünün dış ağ erişimi doğrulanmadı. Önlem: CUDA 12 derlemesi, çevrimdışı tekerlek önbelleği.
- Donuk güven modülü ince ayarlı örneklerde kalibrasyonunu yitirebilir; F2c seçimi ChemPLP'ye dayandığından etkisi sınırlı beklenir. Önlem: pilotta güven ile RMSD ilişkisi raporlanır; Tur 3 güven modülünü ince ayarlar.
- Dev dilimi çok kez kullanılıyor; dev kazancı iyimserdir. Önlem: bakış sayacı, önceden yazılı kurallar, iddia yalnız nihai kümeden.
- n = 228 ile küçük farklar ayırt edilemez; eşikler (+6, +3) kanıt değil asgari işaret. Olumsuz sonuç "fark yok" değil "ayırt edilemedi" olarak yazılır.
- Boltz eğitim yapılandırması kaynak anlık görüntüsünde eksikse hiperparametreler makaleden ve kaynak depodan yeniden kurulur; sapma `# SOURCE_GAP` olarak kayda geçer.
