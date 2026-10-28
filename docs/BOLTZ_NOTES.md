# Boltz-2 2.2.1 kaynak notu (Plan 1 Görev 6; Plan 2 girdisi)

Kaynak: `third_party/boltz-2.2.1/` (salt okunur anlık görüntü, MIT). Başvurular bu kökten görelidir (`boltz/...:satır`). Okuma 21.10.2026'da yapıldı; kritik satırlar elle yeniden doğrulandı (aşağıda "doğrulandı" diye işaretli). "BELİRSİZ" işaretli noktalar kaynakta kesinleşmedi; checkpoint hiperparametrelerine bağlı değerler bölüm 6'daki ölçümde okunur.

Not: KITE2 `.gitignore` içindeki `data/` deseni ripgrep'te `boltz/data/` alt klasörüne de uyar; bu klasörde arama yaparken `rg --no-ignore` ya da `Select-String` kullanılmalı.

## 1. Uçtan uca çağrı zinciri (`boltz predict`)

1. **CLI.** `predict` komutu `boltz/main.py:817-1042`. Hız ve doğrulukla ilgili seçenekler ve varsayılanları:
   - `--recycling_steps` 3, `--sampling_steps` 200, `--diffusion_samples` 1 (`boltz/main.py:852-869`).
   - `--max_parallel_samples` 5 (`boltz/main.py:870-875`).
   - `--step_scale` verilmezse Boltz-2'de 1,5 (`boltz/main.py:876-888`, `boltz/main.py:1231`).
   - `--use_potentials` kapalı; açılınca `fk_steering` ve `physical_guidance_update` açılır (`boltz/main.py:1309-1311`, doğrulandı). `contact_guidance_update` ise varsayılan olarak açıktır (`boltz/main.py:156`, doğrulandı).
   - `--no_kernels` modele `use_kernels=not no_kernels` olarak geçer (`boltz/main.py:1321`). Çekirdekler cuequivariance üçgen işlemleridir (`boltz/model/layers/triangular_mult.py:22`, `boltz/model/layers/triangular_attention/primitives.py:199-202`); hesaplama yeteneği 8'in altındaki kartlarda zorla kapatılır (`boltz/model/models/boltz2.py:362-366`).
   - Çıkarım hassasiyeti `bf16-mixed` (`boltz/main.py:1262`); difüzyon örneklemesi fp32 (`boltz/model/models/boltz2.py:532-543`).
2. **Model bir kez yüklenir.** Klasör girdisi `glob("*")` ile açılır (`boltz/main.py:298-299`); tüm kayıtlar tek manifest ve tek DataModule'e girer; `Boltz2.load_from_checkpoint` bir kez çağrılır (`boltz/main.py:1314-1325`) ve `trainer.predict` tüm kayıtları aynı süreçte koşar (`boltz/main.py:1329-1333`). Kayıtlar birlikte yığınlanmaz; DataLoader yığın boyu 1 (`boltz/data/module/inferencev2.py:389-396`). Sonuç: tarama kipinde süreç başlatma ve ağırlık yükleme vaka başına değil, toplu iş başına bir kez ödenir.
3. **Ön işleme.** `process_inputs` (`boltz/main.py:665`, çağrı `boltz/main.py:1162`) her girdiyi `processed/` altına yazar: yapı npz, kayıt json, MSA, kalıp, kısıt, ligand pickle, manifest (`boltz/main.py:611-655`, `boltz/main.py:806-808`). Daha önce işlenmiş kayıt `--override` olsa da yeniden işlenmez (`boltz/main.py:726-732`).
   - YAML: `parse_yaml`, ardından `parse_boltz_schema` (`boltz/data/parse/yaml.py:64-68`, `boltz/data/parse/schema.py:941`).
   - `msa: empty` tek dizi kipini seçer (msa = -1) (`boltz/data/parse/schema.py:1112-1139`).
4. **Belirteçleme (tokenization).** Standart kalıntı başına 1 belirteç (`boltz/data/tokenize/boltz2.py:181-257`); ligand (NONPOLYMER) ağır atomu başına 1 belirteç (`boltz/data/tokenize/boltz2.py:259-307`); değiştirilmiş kalıntılar Boltz-2'de kalıntı başına 1 belirteç (`boltz/data/tokenize/boltz2.py:309-357`). Hidrojenler ayrıştırmada çıkarılır.
5. **Öznitelikler.** `Boltz2Featurizer.process` (`boltz/data/feature/featurizerv2.py:2163`), çıkarımda `max_tokens=None, max_atoms=None` (`boltz/data/module/inferencev2.py:277-293`); rastgelelik tohumu 42 sabit (`boltz/data/module/inferencev2.py:272-273`). Yalnız atom sayısı 32'nin katına doldurulur (`boltz/data/feature/featurizerv2.py:1503-1509`). Yapı tahmininde kırpma yok; kırpıcı yalnız afinite için kurulur (`boltz/data/module/inferencev2.py:204`, `:240`, doğrulandı).
   - Uyarı: belirteçleme ya da öznitelik hatasında veri kümesi sessizce `__getitem__(0)` döndürür, yani başka bir kayıt tahmin edilir (`boltz/data/module/inferencev2.py:236`, `:299`). Fork'ta bu hata sesli yapılmalı.
6. **İleri geçiş** (`boltz/model/models/boltz2.py:401-722`):
   - Girdi gömücü bir kez, geri dönüş döngüsünün dışında (`boltz/model/models/boltz2.py:414`, `boltz/model/modules/trunkv2.py:158-208`).
   - Geri dönüş döngüsü `recycling_steps+1` kez (varsayılan 4) (`boltz/model/models/boltz2.py:439-444`); her turda `s = s_init + s_recycle(...)`, `z = z_init + z_recycle(...)` (`:454-455`), ardından kalıp modülü, MSA modülü ve 64 bloklu Pairformer (`:458-489`; blok sayısı `boltz/main.py:79-88`).
   - Difüzyon koşullaması gövde çıktısından bir kez hesaplanır ve tüm adımlarda yeniden kullanılır (`boltz/model/models/boltz2.py:515-530`, `boltz/model/modules/diffusion_conditioning.py:83-116`).
   - Yapı örneklemesi `structure_module.sample` (`boltz/model/models/boltz2.py:532-544`; ayrıntı bölüm 2).
   - Güven modülü her örnek için ayrı, kendi Pairformer'ıyla (`boltz/model/models/boltz2.py:585-606`, `boltz/model/modules/confidencev2.py:121-137`).
   - `predict_step`: `confidence_score = (4*complex_plddt + iptm)/5` (iptm sıfırsa ptm) (`boltz/model/models/boltz2.py:1085-1094`); bellek taşmasını yakalar ve kaydı atlar (`:1123-1128`).
7. **Çıktı.** `BoltzWriter.write_on_batch_end` (`boltz/data/write/writer.py:49`): örnekler `confidence_score` ile azalan sıralanır, `model_0` en iyisidir (`boltz/data/write/writer.py:74-79`, `:159`); koordinatlar dolgu maskesiyle ayıklanıp `structure.atoms` sırasına yazılır (`:99-128`).
8. **Hesap darboğazları.** Çift temsili B×N×N×token_z; üçgen çarpım O(N³) (`boltz/model/layers/triangular_mult.py:116-119`, `:204-207`) ve üçgen dikkat O(N³) (`boltz/model/layers/pairformer.py:86-100`). N > 384 belirteçte üçgen dikkat 128'lik parçalarla koşar (`boltz/data/const.py:433`, `boltz/model/layers/pairformer.py:180-186`). Gövde maliyeti: 4 tur × (64 Pairformer katmanı + MSA modülü + kalıp modülü). Difüzyon maliyeti: adım × (atom kodlayıcı + 24 katmanlı belirteç dönüştürücü + atom kod çözücü) (`boltz/model/modules/diffusionv2.py:51`, `:115-176`). Belirteç ve atom boyutları (`token_s`, `token_z`, `atom_s`, `atom_z`) yalnız checkpoint hiperparametrelerinde (`boltz/model/models/boltz2.py:45-49`); bölüm 6'da okunur.

## 2. Difüzyon örnekleyicisi ve protein sabitleme (inpainting) müdahale noktası

`AtomDiffusion.sample` `boltz/model/modules/diffusionv2.py:295-530` (doğrulandı).

- **Çıkarım parametreleri** `Boltz2DiffusionParams`'tan gelir (`boltz/main.py:128-144`): gamma_0 0,8; gamma_min 1,0; noise_scale 1,003; rho 7; sigma_min 1e-4; sigma_max 160; sigma_data 16; `alignment_reverse_diff` True. Sınıftaki varsayılanlar (`boltz/model/modules/diffusionv2.py:183-199`) kullanılmaz.
- **Gürültü çizelgesi** Karras rho enterpolasyonu, sigma_data ile çarpılır, sonuna 0 eklenir (`boltz/model/modules/diffusionv2.py:276-293`); etkin sigma yaklaşık 2560 Å'dan 0,0016 Å'a iner. Adım başı "churn" `gammas = where(sigmas > gamma_min, gamma_0, 0)` (`:336`).
- **Başlangıç** `atom_coords = init_sigma * randn(shape)`, şekil (B·çoklukluk, M_pad, 3); dolgu atomları dahil (`:344-345`). Döndürmeler çoklukluk başına üretildiğinden B = 1 varsayılır (`:351-353`).
- **Adım döngüsü** (`:350-528`):
  1. Rastgele döndürme ve öteleme (`compute_random_augmentation`, öteleme N(0,1) Å, `boltz/model/modules/utils.py:46-53`). Koordinatlar maskesiz ortalamaya (dolgu dahil) merkezlenir, döndürülür, ötelenir (`:351-357`). Önceki x0 tahmini de kendi ortalamasına merkezlenip aynı dönüşümü alır (`:358-363`). Bu artırım koşulsuzdur; `coordinate_augmentation_inference` saklanır ama `sample` içinde okunmaz (`:224-228`).
  2. Gürültü yükseltme: `t_hat = sigma_tm*(1+gamma)`, `atom_coords_noisy = atom_coords + eps` (`:374-378`).
  3. Gürültü giderici çağrısı `no_grad` altında (`:380-396`). EDM ön koşullaması `c_skip, c_out, c_in, c_noise` (`:239-249`), x0 = `c_skip*x + c_out*F(c_in*x, c_noise)` (`:264-274`).
  4. FK yönlendirme ve gradyan yönlendirme (açıksa) (`:398-510`).
  5. Gürültülü koordinatlar x0 tahminine Kabsch ile hizalanır, tüm gerçek atomlar üzerinden (`:512-521`).
  6. Birinci derece Euler adımı (Heun yok): `x_next = x_noisy + step_scale*(sigma_t - t_hat)*(x_noisy - x0)/t_hat` (`:523-528`). step_scale > 1 tahmine doğru aşırı adım atar; çeşitlilik düşer.
- **Parçalama hatası.** `sample_ids.chunk(multiplicity % max_parallel_samples + 1)` (`:383-385`, doğrulandı) parça sayısını `ceil(mult/max)` değil `mult % max + 1` yapar; 10 örnek ve en çok 5 için tek parça 10 örnek koşar. Bellek sınırı gerçek bir üst sınır değildir; fork'ta düzeltilmeli.
- **Protein sabitlemenin neden basit olmadığı.**
  1. Her adımda çerçeve rastgele değişir (`:354-357`).
  2. `alignment_reverse_diff` her adımda veriye bağlı ikinci bir katı hareket uygular (`:512-519`).
  3. `weighted_rigid_align` yalnız hizalanmış koordinatları döndürür, R ve t'yi döndürmez (`boltz/model/loss/diffusionv2.py:9-84`); bilinen koordinatlara "aynı dönüşüm" doğrudan uygulanamaz.
  4. Ağ mutlak koordinat okur (`boltz/model/modules/encodersv2.py:466-467`); eşdeğişkenlik yalnız artırımla öğrenilmiş, yaklaşık bir özelliktir.
- **Müdahale seçenekleri.**
  - (a) x_t'de değiştirme (RePaint tarzı). En temiz yol: rastgele artırımı kapatmak (R = I, t = 0), protein atomlarına merkezlemek ve `alignment_reverse_diff` ağırlıklarını yalnız protein atomlarıyla sınırlamak (`:351-357`, `:512-519`). Böylece çerçeve kristal çerçeve olarak kalır ve `atom_coords_noisy[:, prot] = K + t_hat*z` her adımda yazılabilir (`:378` sonrası).
  - (b) x0'da değiştirme: yönlendirmeden sonra (`:466`) `atom_coords_denoised[:, prot]` bilinen koordinatlarla değiştirilir. Bilinen proteini tahmin edilen proteine hizalamak ağın ligand-protein yerleşimini korur.
  - (c) Her adımda ya da sonda Kabsch hizalama: ucuz ama proteinin iç geometrisini kısıtlamaz.
  - Öneri: (a) ile (b) birlikte, çerçeve sabit; sonuçta (c) yalnız denetim için.
  - Ölçüm (Plan 2 Görev 5): (b) hizalamasız uygulanırsa çalışmaz. Sabit çerçevede ağın önerdiği protein, orta gürültüde (t_hat ~20 ile 200 Å) bilinen konumdan ~10 ile 13 Å ötelenmiş ve Kabsch sonrası 4 ile 19 Å farklıdır; düşük gürültüde sıfıra iner. Ligand önerilen proteine göre yerleştiği için hizalamasız değiştirmede kutudan uzaklaşır. Doğru biçim: `x0` bütünüyle önerilen proteini bilinen konuma oturtan katı dönüşümle taşınır, sonra sabit atomlar yazılır (`src/kite2/engine/sampler.py`).
- **`sample()` içinde maske için kullanılabilir tensörler.** `atom_mask` (argüman); `network_condition_kwargs["feats"]` içinde `atom_to_token`, `mol_type`, `asym_id`, `atom_pad_mask`, `atom_resolved_mask`, `coords` (`boltz/data/feature/featurizerv2.py:1543-1562`). Atom düzeyi zincir türü eğitim kaybındaki gibi `bmm(atom_to_token, mol_type[...,None])` ile kurulur (`boltz/model/modules/diffusionv2.py:618-625`); PROTEIN = 0, NONPOLYMER = 3 (`boltz/data/const.py:5-11`).
- **Bilinen koordinatların girişi.** YAML'da koordinat girme yolu yok: ayrıştırıcı tüm atom koordinatlarını (0,0,0) yazar (`boltz/data/parse/schema.py:733`, `:880`, doğrulandı). Öznitelikleyicide `override_coords` kancası var (`boltz/data/feature/featurizerv2.py:1127`, `:1491-1492`, `:2194`, `:2276`, doğrulandı). Fork'ta kristal reseptör koordinatları Boltz atom sırasıyla bu kancadan ya da `StructureV2`'yi programla kurarak verilmeli.
- **Yeniden kullanılabilir hizalama.** `weighted_rigid_align(true, pred, weights, mask)` ağırlıklı Kabsch, yansıma düzeltmeli (`boltz/model/loss/diffusionv2.py:9-84`); çıkarımda zaten kullanılıyor.

## 3. Koşullama

- **`pocket`** (`binder`, `contacts`, `max_distance` varsayılan 6,0, `force` varsayılan False) (`boltz/data/parse/schema.py:1527-1561`). Polimer teması 1 tabanlı kalıntı numarası, ligand teması atom adı (`:929-938`). Çift özniteliği `contact_conditioning` (BINDER>POCKET / POCKET>BINDER) ve `contact_threshold` (`boltz/data/feature/featurizerv2.py:716-735`), `z_init`'e gömülür (`boltz/model/modules/trunkv2.py:37-62`, `boltz/model/models/boltz2.py:429`).
- **`contact`** (yalnız Boltz-2) (`boltz/data/parse/schema.py:1562-1594`), öznitelik `CONTACT` sınıfı (`boltz/data/feature/featurizerv2.py:737-762`).
- **`force: true`** (pocket ya da contact) tüm atom çiftlerini `contact_pair_index` ile `ContactPotentital`'e verir (`boltz/data/feature/featurizerv2.py:2067-2157`, `boltz/model/potentials/potentials.py:653-667`); bu potansiyel varsayılan olarak açık (`boltz/main.py:156`). Ağırlık t > 0,75'te 1,0, 0,25 ile 0,75 arasında 0,5, sonra 0 (`boltz/model/potentials/potentials.py:760-775`).
- **`bond`** COVALENT bağ olarak yapıya eklenir (`boltz/data/parse/schema.py:1517-1526`, `:1757-1758`).
- **Kalıp (`templates`).** Anahtarlar `cif`/`pdb`, `chain_id`, `template_id`, `force`, `threshold`; `force: true` eşik ister (`boltz/data/parse/schema.py:1611-1701`). Yalnız protein zincirleri (`:1652-1691`). Hizalama Macar eşleme ve boşluksuz yerel hizalama (`:524-527`, `:543-625`). Kalıp yalnız gövdedeki çift temsiline eklenir: CB distogramı ve birim vektörler (katı harekette değişmez), kalıp Pairformer'ı (`boltz/model/modules/trunkv2.py:449-509`, `boltz/model/models/boltz2.py:458-466`).
  - `force: true` iken `TemplateReferencePotential` örnekleme sırasında x0'ı çeker: kalıp CB'leri her belirtecin temsilci atomuna Kabsch ile hizalanır, eşiği aşan sapma cezalandırılır; ağırlık 0,1, aralık 2 (`boltz/model/potentials/potentials.py:599-650`, `:776-784`). Yumuşak ve belirteç düzeyindedir; yan zincirleri kısıtlamaz.
  - Tüm reseptörü kapsayan kalıp mümkün; bu, DESIGN'daki yedek yolun (kalıp koşullama + Kabsch) kaynaktaki karşılığıdır.
- **`properties: affinity`** yalnız tek kopyalı tek ligand; ayrı bir checkpoint ve ikinci bir örnekleme geçişi (200 adım × 3 örnek) çalıştırır (`boltz/main.py:1336`, `:1372-1402`). KITE için gereksiz; kapalı kalmalı.

## 4. Kırpma ve kalıntı numaralandırma

- **Eğitim kırpıcısı** `BoltzCropper` (`boltz/data/crop/boltz.py`): komşuluk boyu `range(0, 41, 2)`'den örneklenir (`:130-148`, `:188`); sorgu belirteci arayüz, zincir ya da rastgele seçilir (`:213-226`); belirteçler sorguya uzaklıkla sıralanır (`:229-230`); zincir komşuluktan kısaysa tümü, değilse bitişik `res_idx` penceresi eklenir (`:244-270`); `max_tokens`/`max_atoms` dolunca durur (`:278-281`). Kırpılmış yapıda özgün `res_idx` korunur (`:288`). Model eğitimde boşluklu kalıntı indeksleriyle karşılaşmıştır.
- **Ligand merkezli kırpıcı** `AffinityCropper`: afinite ligandının belirteçlerinden uzaklık, komşuluk 10, protein belirteci üst sınırı 200 (`boltz/data/crop/affinity.py:14-18`, `:71-81`, `:138-146`). Çıkarımda yalnız afinite geçişinde `max_tokens=256, max_atoms=2048` ile kullanılır (`boltz/data/module/inferencev2.py:238-244`). KITE cep kırpması için başlangıç tarifi budur.
- **Dizi girişi bitişik indeks dayatır:** `res_idx = enumerate(sequence)`, 0..L-1 (`boltz/data/parse/schema.py:839-840`, doğrulandı). YAML ile boşluk ifade edilemez.
- **Göreli konum kodlaması** aynı zincirde kalıntı indeksi farkını ±32'de kırpar, farklı zincire ayrı kutu verir (`boltz/model/modules/encodersv2.py:60-80`); `entity_id` ve `sym_id` kullanır (`:96-107`). Boşluklu `res_idx` doğrudan işlenir. Kırpılmış zincir için yol: `StructureV2`'yi programla kurup özgün `res_idx` değerlerini korumak (alanlar `boltz/data/types.py:122`, `:139-141`, `:743`; belirteçte `boltz/data/tokenize/boltz2.py:230`). Parçaları ayrı zincire bölmek zincir içi konum bilgisini kaybettirir; önerilmez.
- MSA sütunları da `res_idx` ile aranır (`boltz/data/feature/featurizerv2.py:459-460`, `:566`). Düzeltme (Plan 2 Görev 4, ölçüldü): ilk okumada "KITE MSA kullanmadığı için sorun doğurmaz" yazılmıştı; yanlış. MSA'sız zincirde de Boltz sahte bir MSA kurar (`dummy_msa`, `:190-211`) ve kalıntıları sırayla dizer; boşluklu `res_idx`'te sütun araması dizinin dışına taşar, öznitelik `msa >= 0` denetiminde düşer (`:1618`). KITE2 sahte MSA'yı kalıntıları `res_idx` konumlarına yerleştirerek kurar (`src/kite2/engine/featurize.py`).
- Kalıntı kısıtları (`ResidueConstraints`) yapı atom indeksleriyle tutulur (`featurizerv2.py:1923-2015`); belirteç düzeyinde kırpma bu indeksleri bozar. KITE2 kırpmayı yapı düzeyinde yapar.

## 5. Ligand, metal, kofaktör ve kiralite

- **CCD ligandı.** `mols.tar`'dan `<CCD>.pkl` (`boltz/data/mol.py:16-39`, `boltz/data/parse/schema.py:628-637`); `parse_ccd_residue` ağır atomları molekül sırasıyla tutar, RDKit sınırları ile kiral, stereo bağ ve düzlemsellik kısıtlarını hesaplar (`boltz/data/parse/schema.py:704-795`). Öznitelikte rastgele bir konformer seçilir (`boltz/data/feature/featurizerv2.py:1190-1200`).
- **Metal ve iyon.** Tek ağır atomlu CCD girdisi orijinde tek atom, kısıtsız (`boltz/data/parse/schema.py:671-702`); atom başına belirteç; `VDWOverlapPotential` dışında (`boltz/model/potentials/potentials.py:447-448`).
- **SMILES ligandı.** `MolFromSmiles`, `AddHs`, `AssignStereochemistry(force=True, cleanIt=True)` (`boltz/data/parse/schema.py:1242-1247`); `compute_3d_conformer` ETKDGv3, `randomSeed` verilmeden (`boltz/data/parse/schema.py:200-250`, doğrulandı: `EmbedMolecule` `:229`, `:238`), başarısızsa rastgele koordinat yedeği, UFF 1000 yineleme. Sonuç: referans konformer koşudan koşuya değişebilir; `--seed` bunu sabitlemez. Fork'ta tohumlanmalı.
- **Kiralite bilgisi modele nasıl gidiyor.**
  - `ref_chirality` özniteliği üretilir (`boltz/data/feature/featurizerv2.py:1436`, `:1549`, doğrulandı) ama `boltz/model` altında hiçbir yerde okunmaz (arama, doğrulandı). Atom kodlayıcı yalnız `ref_pos`, yük, element ve atom adı karakterlerini kullanır (`boltz/model/modules/encodersv2.py:313-339`). El yönü modele yalnız referans konformerin `ref_pos` farkları üzerinden dolaylı gider (`:354-383`).
  - Kiral kısıtlar `_CIPRank` ve `FindMolChiralCenters` ile, yalnız sp3 merkezler (`boltz/data/parse/schema.py:342-387`); `chiral_atom_index`/`chiral_atom_orientations` (`boltz/data/feature/featurizerv2.py:1949-1957`). Herhangi bir atomda `_CIPRank` yoksa kısıtlar uyarısız düşer (`boltz/data/parse/schema.py:344`).
  - `ChiralAtomPotential` işaretli dihedral açıyı R için en az +0,52 rad, S için en çok -0,52 rad ister (`boltz/model/potentials/potentials.py:553-570`, doğrulandı). Bu ve diğer fiziksel potansiyeller yalnız `--use_potentials` ile etkindir.
- **BENCH_F'te görülen kiralite ters çevirmesinin olası kaynakları** (önem sırasıyla, BELİRSİZ):
  1. Fiziksel potansiyeller (kiral dahil) varsayılan olarak kapalı.
  2. Açık kiralite özniteliği model tarafından kullanılmıyor; el yönü yalnız `ref_pos` üzerinden.
  3. `_CIPRank` eksikliğinde kısıtların sessizce düşmesi.
  4. Eski CIP algılama çağrısının yeni RDKit etiketleriyle uyuşmaması.
  - Pratik sonuç: çıktı kiralite süzgeci (DESIGN'da var) zorunlu; ek olarak yalnız `ChiralAtomPotential`'ı (FK olmadan, gradyan yönlendirmesi olarak) açmak ucuz bir aday.
- **`ref_pos` artırımı (Plan 2 Görev 1 bulgusu, ölçüldü).** Öznitelikleyici gerçek koordinatları çözülmüş atomların ortalamasına merkezler, sonra her `ref_space_uid` grubunun başvuru konformerine rastgele döndürme ve öteleme uygular (`boltz/data/feature/featurizerv2.py:1486-1500`). Rastgelelik küresel torch CPU RNG'sindendir; CLI'de DataLoader işçisinde, model kurulumundan sonra türetilen tohumla çalışır. Döngü `range(torch.max(ref_space_uid))` olduğu için en büyük kimlikli grup artırılmaz (kaynakta bir fazlalık eksik; davranış olduğu gibi korunur). Sonuç: aynı `--seed` ile `boltz predict` kendi içinde belirlenimcidir (9PSQ'da iki koşu farkı 0,0 Å), ama öznitelik başka bir süreçte çıkarılırsa `ref_pos` katı dönüşüm kadar farklıdır.
- **Potansiyellerin maliyeti.** FK yönlendirme çoklukluğu `num_particles` (3) ile çarpar, yani 3 kat ağ çağrısı (`boltz/model/modules/diffusionv2.py:311-316`, doğrulandı; `boltz/main.py:152`). Gradyan yönlendirmesi adım başına 20 analitik gradyan yinelemesi, ağ çağrısı yok (`:444-473`). `VDWOverlap` O(M²) çift listesi kurar (`boltz/model/potentials/potentials.py:437-495`).

## 6. Görev 5 profilinden süre dağılımı

Uçtan uca süreler (`artifacts/20261020T203643Z_boltz_profile/profile_summary.json`): default medyan 93,4 s (8I6I hariç 76,5 s), fast medyan 36,5 s; 949 belirteçli 8I6I default'ta 7541 s ve 7894/8188 MiB, fast'ta CUDA hatası.

**Aşama ölçümü** (tek seferlik keşif, git dışı betik; kopyası ve sonuçlar `artifacts/20261021T010114Z_boltz_stage_probe/`, betik SHA256 5d8734b2...). Değiştirilmemiş Boltz sınıf metotları süreç içinde sarmalandı; her çağrı öncesi ve sonrası `torch.cuda.synchronize`. 3 dev vakası tek `boltz predict` çağrısında (model bir kez yüklenir), default ve fast ayrı süreçler; tohum 20261201, `msa: empty`, `--no_kernels`, RTX 4070 Laptop 8 GB. Vaka sırası tahmin dosyası zaman damgalarıyla doğrulandı.

Checkpoint hiperparametreleri (ölçümde okundu): `token_s` 384, `token_z` 128, `atom_s` 128, `atom_z` 16, `num_bins` 64, `use_templates` True, güven Pairformer'ı 8 blok, skor modeli belirteç dönüştürücüsü 24 katman, `alpha_pae` 1.

Süreç düzeyi: `process_inputs` 0,14 s (3 vaka), checkpoint yükleme 15,0 s (default) ve 14,4 s (fast); süreç toplamı ile tahmin toplamı arasındaki fark yaklaşık 19 s.

Vaka başı tahmin süresi (s; `predict_step`, model yüklü):

| Vaka (belirteç) | Ayar | Gövde Pairformer | MSA modülü | Kalıp | Difüzyon | Güven | Toplam | Ayrı süreçte (Görev 5) |
|---|---|---|---|---|---|---|---|---|
| 9PSQ (284) | default | 11,9 | 0,9 | 0,4 | 8,6 | 0,5 | 23,1 | 44,0 |
| 9RLY (451) | default | 35,3 | 2,7 | 0,9 | 13,9 | 1,1 | 54,1 | 76,5 |
| 8X46 (607) | default | 83,6 | 6,1 | 2,0 | 29,8 | 2,7 | 124,5 | 148,4 |
| 9PSQ (284) | fast | 2,9 | 0,2 | 0,2 | 2,2 | 0,5 | 6,7 | 28,0 |
| 9RLY (451) | fast | 8,8 | 0,7 | 0,2 | 3,6 | 1,1 | 14,5 | 36,5 |
| 8X46 (607) | fast | 20,9 | 1,5 | 0,5 | 7,4 | 2,7 | 33,3 | 55,7 |

(İlk vakada girdi gömücü 0,6 s ısınma içerir; sonrakilerde 0,01 s.)

Çıkarımlar (3 vaka; eğilim, kanıt değil):
1. **Süreç başlatma ve yükleme vaka başına 21 ile 24 s.** Ayrı süreçte ölçülen süre ile model yüklü süre farkı. fast ayarda bu, toplamın yüzde 40 ile 76'sı. Model yüklü tutulunca fast medyanı bu 3 vakada 14,5 s.
2. **Gövde baskın.** Default'ta gövde (Pairformer + MSA + kalıp) toplamın yüzde 57 (284 belirteç) ile yüzde 74'ü (607 belirteç); difüzyon yüzde 37 ile 24; güven yaklaşık yüzde 2.
3. **Gövde belirteç sayısıyla yaklaşık N^2,6 büyür** (tur başı Pairformer 3,0, 8,8, 20,9 s; 607/284 oranı 2,14 iken süre oranı 7,0). 8I6I'daki bellek taşması (949 belirteç) bununla tutarlı. Kırpmanın getirisi süper doğrusal.
4. **Difüzyon adım başı** 43, 70, 149 ms (284, 451, 607 belirteç); adım sayısıyla doğrusal (fast 50 adımda aynı adım başı süre). Örnek sayısı artırmak yalnız difüzyon ve güven kısmını çoğaltır; gövde paylaşılır.
5. **Geri dönüş:** `recycling_steps 0` gövdeyi 4 kat kısaltır (4 tur yerine 1).
6. Hızlandırılmış üçgen çekirdekleri (`cuequivariance_torch`) bu ortamda kurulu değil; tüm ölçümler çekirdeksiz.

## 7. Plan 2 için öneri

Kaldıraçlar, beklenen kazanç ve risk; önerilen uygulama sırası. Kazanç tahminleri bölüm 6'nın 3 vakasından kaba yansıtmadır; Plan 2'de dev kümesinde ölçülmeden iddia edilmez.

| Sıra | Kaldıraç | Beklenen hız kazancı | Doğruluk riski | Kaynakta müdahale |
|---|---|---|---|---|
| 1 | **Tarama kipi:** model bir kez yüklenir, kalıcı süreç; bir klasör ya da kuyruk | Vaka başı 21 ile 24 s; fast ayarda toplamın yarısından fazlası | Yok (aynı hesap) | `boltz/main.py:298-299`, `:1314-1333` zaten destekliyor; fork'ta sürekli çalışan bir sürücü |
| 2 | **Ligand merkezli cep kırpma** (BENCH_F kutu merkezi, Vina ve GNINA ile aynı bilgi) | Gövde ~N^2,6: 607'den ~250 belirtece inmek gövdeyi ~10 kat, difüzyonu ~4 kat kısaltır (difüzyon adım süresi ~N^1,6); 8 GB bellek sınırı ortadan kalkar | Orta: bağlam kaybı. Model eğitimde boşluklu uzamsal kırpma gördü (`boltz/data/crop/boltz.py:288`). Kırpma yarıçapı dev'de taranmalı | YAML yetmez; `StructureV2` programla, özgün `res_idx` korunarak (bölüm 4). Tarif `AffinityCropper` |
| 3 | **Reseptör sabitleme (inpainting)** | Doğrudan az; geri dönüş ve adım sayısını düşürmeye olanak verebilir | Doğruluk kaldıracı: reseptör tahmin hatası ve hizalama hatası kalkar. Risk: ağın görmediği dağılım (sabit çerçeve) | Bölüm 2 (a)+(b): artırım kapalı, protein maskesi, `override_coords` |
| 4 | **Geri dönüş, adım, örnek sayısı** | fast ayar ~2 kat (ölçüldü); birkaç örnek ucuz (gövde paylaşılır) | Orta: fast'ın doğruluğu ölçülmedi | CLI seçenekleri; `max_parallel_samples` parçalama hatası düzeltilmeli (`boltz/model/modules/diffusionv2.py:383-385`) |
| 5 | **Kiralite süzgeci ve kiral potansiyel** | Maliyet küçük (ağ çağrısı yok) | Doğruluk ve PB geçerliliği kaldıracı | Yalnız `ChiralAtomPotential` gradyan yönlendirmesi (FK kapalı); ETKDG tohumlanması (`boltz/data/parse/schema.py:200-250`); çıktı süzgeci |
| 6 | **Sıralama** | Yok | `confidence_score` ligand pozu için kalibre değil; dev'de ipTM, ligand pLDDT ve fiziksel denetimlerle karşılaştırılmalı | `boltz/model/models/boltz2.py:1085-1094` |
| 7 | **Üçgen çekirdekleri** (`cuequivariance_torch`) | Bilinmiyor; gövdede olası büyük kazanç | Sayısal fark olabilir; E1 benzeri eşdeğerlik denetimi gerekir | Yeni paket, kullanıcı onayı gerekir |
| 8 | **Sağlamlık** | Yok | Yanlış kayıt tahmini riski | Sessiz `__getitem__(0)` yedeği hata yapılmalı (`boltz/data/module/inferencev2.py:236`, `:299`) |

Önerilen sıra: 1 ve 8 (risksiz altyapı) → 2 (en büyük hız kaldıracı, dev'de doğruluk etkisi ölçülür) → 3 (doğruluk) → 4 ve 5 (hız/doğruluk dengesi, dev'de tek tohumla tarama) → 6 → 7 (onayla). Bölüm 6'ya göre yalnız 1 ve fast ayarla 451 belirtece kadar vakalar 30 s'nin altına iniyor; 2 ile medyan hedefinin (< 30 s) rahat sağlanması beklenir. Doğruluk hedefi (Vina'dan iyi) için asıl belirsizlik 2 ve 3'ün etkisidir.

## 8. Eğitim (Plan 5 Görev 0; okuma 28.10.2026)

Kaynak: `third_party/boltz-2.2.1/` ve indirilen checkpoint'in hiperparametreleri
(`~/kite2_wsl/cache/kite2/boltz2_conf/hparams.pt`, `fastload` önbelleği). Köken denetlendi: önbellek makbuzundaki
`source_checkpoint_sha256` 090e82ac8c92f5e943fa1b39e7410a44027bea7243c0bbb3caa67a77fc1428e1,
`fastload.CKPT_SHA256` ile aynı; `hparams.pt` SHA256 bc713f0ff806b1d6053db44680900b8d79dca78dde7c1559535d45ec787f58e6.
Aşağıdaki değerler kaynaktan ve bu checkpoint'ten okunmuştur, tahmin değildir.

### 8.1 Eğitim hiperparametreleri checkpoint'in içindedir

`hparams.pt` içindeki `training_args` (yayımlanan Boltz-2 ağırlığının kendi eğitim ayarları), doğrulandı:

| Alan | Değer | Alan | Değer |
|---|---|---|---|
| `base_lr` | 0,0 | `max_lr` | 1e-3 |
| `lr_scheduler` | `af3` | `lr_warmup_no_steps` | 1000 |
| `lr_start_decay_after_n_steps` | 50000 | `lr_decay_every_n_steps` | 50000 |
| `lr_decay_factor` | 0,95 | `weight_decay` | 0,003 (`weight_decay_exclude` true) |
| `adam_beta_1` | 0,9 | `adam_beta_2` | 0,95 |
| `adam_eps` | 1e-8 | `diffusion_multiplicity` | 32 |
| `diffusion_loss_weight` | 4,0 | `confidence_loss_weight` | 0,3 |
| `distogram_loss_weight` | 0,03 | `bfactor_loss_weight` | 0,001 |
| `sampling_steps_random` | [20, 50, 200] | `recycling_steps` | 3 |

`diffusion_loss_args`: `ligand_loss_weight` 10,0, `nucleotide_loss_weight` 5,0, `add_smooth_lddt_loss` true,
`add_bond_loss` false, `filter_by_plddt` 0,0.
Eğitim zamanı `diffusion_process_args`: `P_mean` -1,2, `P_std` 1,5, `coordinate_augmentation` true,
`sigma_data` 16,0, `step_scale_random` [1,0 ... 1,5], `synchronize_sigmas` false. (Çıkarımda bu blok
`Boltz2DiffusionParams` ile değiştirilir, bölüm 2.)
EMA açık, `ema_decay` 0,999 (`boltz/model/optim/ema.py`, Lightning geri çağrısı; `configure_callbacks`
`boltz2.py:1255`). Öğrenme hızı çizelgesi `AlphaFoldLRScheduler` (`boltz/model/optim/scheduler.py`): doğrusal
ısınma, plato, üstel azalma.

**Sonuç:** Plan 5'teki "eğitim yapılandırması kaynak anlık görüntüsünde belirsiz" riski kapandı. Hiperparametreler
tahmin edilmeyecek, bu tablodan alınacak. Yalnız ince ayara özgü sapmalar (`# DEV_TUNED`) ayrıca işaretlenir.

### 8.2 Yayımlanan ağırlık yapı eğitimiyle bitmemiştir

`hparams.pt`: `structure_prediction_training = False`, `confidence_prediction = True`, `affinity_prediction = False`.
`training_step` (`boltz2.py:793-905`) bu bayrak kapalıyken distogram, difüzyon ve bfactor kayıplarını tümüyle
atlar (`:843-846`); yalnız güven kaybı kalır. `configure_optimizers` (`:1132-1146`) aynı bayrakla iki kip sunar:

- `True`: `requires_grad` olan bütün parametreler (gövde dahil).
- `False`: yalnız adında `out_token_feat_update` ya da `confidence_module` geçen parametreler.

Yani yayımlanan checkpoint'in son aşaması güven başlığı eğitimidir; difüzyon modülü o aşamada donmuştur.

**Plan 5 için SOURCE_GAP:** İstediğimiz kip ("yalnız `structure_module`, gövde ve güven donuk") kaynakta yoktur.
Üçüncü bir parametre seçimi yazılacak ve `# SOURCE_GAP` ile işaretlenecektir. Gövde donuk olduğu için
`s_inputs`, `s_trunk` ve `diffusion_conditioning` önbelleğe alınabilir (Plan 5 Görev 1); kaynakta buna
hazır bir yol yoktur, ama `AtomDiffusion.forward` bu üçünü argüman olarak aldığından ek değişiklik gerekmez.

### 8.3 Eğitim adımı tek adımlı gürültü gidermedir

`AtomDiffusion.forward` (`diffusionv2.py:544-590`), çıkarımdaki `sample` döngüsünden tümüyle ayrıdır:

1. `sigmas = noise_distribution(batch * multiplicity)`: log-normal, `sigma_data * exp(P_mean + P_std * N(0,1))`
   (`:535-542`). Örnek başına bağımsız (`synchronize_sigmas` false).
2. `center_random_augmentation` (`modules/utils.py:67-92`): maskeli ortalamaya merkezleme, rastgele döndürme,
   N(0, 1 Å) öteleme. `coordinate_augmentation` true olduğu için eğitimde açıktır.
3. **Bütün atomlara** aynı sigma ile gürültü: `noised = atom_coords + sigma * noise` (`:570-571`).
4. Gürültü gidericiye **tek** çağrı (`preconditioned_network_forward`); örnekleyici döngüsü, FK yönlendirmesi ve
   `alignment_reverse_diff` yoktur.

**Maliyet sonucu:** Eğitim adımı başına difüzyon maliyeti bir ağ çağrısıdır (çıkarımdaki 30 adım değil). Gövde
donuk ve önbellekliyse adım maliyeti yalnız `score_model` ileri ve geri geçişidir; `diffusion_multiplicity` 32
ile tek kompleksten 32 gürültü örneği üretilir. Bu, Plan 5 bütçesinin neden ılımlı olabileceğinin teknik
gerekçesidir; gerçek sayı Görev 3'te ölçülecektir.

### 8.4 Kayıp ve üç müdahale noktası

`AtomDiffusion.compute_loss` (`diffusionv2.py:593-693`), doğrulandı:

- `align_weights = 1 + 5 * (DNA + RNA) + 10 * NONPOLYMER` (`:628-642`). Ligand ağırlığı zaten 10 katıdır.
- Gerçek koordinatlar tahmine `weighted_rigid_align` ile hizalanır; maske `atom_resolved_mask`, yani
  **çözülmüş bütün atomlar** (`:645-653`).
- Ağırlıklı MSE yalnız `resolved_atom_mask` üzerinde (`:661-666`), ardından `loss_weight(sigma)` çarpanı
  (`:669`, EDM: `(sigma^2 + sigma_data^2) / (sigma * sigma_data)^2`).
- Yardımcı `smooth_lddt_loss` (`:676-684`).

Plan 5'in T1 formülasyonu için gereken üç değişiklik (hepsi `# SOURCE_GAP`):

| Nokta | Kaynak davranışı | Plan 5 (T1) |
|---|---|---|
| Hizalama maskesi (`:649`) | bütün çözülmüş atomlar | yalnız sabit (reseptör) atomlar; çıkarımdaki `align_x0` ile aynı |
| MSE maskesi (`:665`) | bütün çözülmüş atomlar | yalnız ligand atomları |
| Artırım (`:567`) | rastgele döndürme ve öteleme açık | kapalı; çerçeve reseptör çerçevesi (çıkarımla aynı, bölüm 2) |

Üçüncü madde eğitim ile çıkarım arasındaki asıl uyumsuzluktur: çıkarımda `fixed_mask` verildiğinde artırım ve
`alignment_reverse_diff` kapalıdır (`src/kite2/engine/sampler.py`), eğitimde ikisi de açıktır. Buna karşılık
reseptörün gürültülenmesi iki tarafta aynıdır: eğitimde bütün atomlar `K + sigma * z` olur (`:570`), çıkarımda
sabit atomlar her adımda aynı biçimde yazılır. Yani T1, eğitimi çıkarımın gördüğü koşula taşımaktır.

### 8.5 Veri yolu: eğitim kendi veri modülünü ister

`boltz/data/module/trainingv2.py`: `TrainingDataset`, `ValidationDataset`, `BoltzTrainingDataModule`,
`collate` (`:125`). Bu yol Boltz'un kendi işlenmiş veri düzenini (manifest, npz, MSA, kalıp) bekler.

KITE2'nin `featurize.featurize` çıktısı (`src/kite2/engine/featurize.py:72-123`) `Boltz2Featurizer.process`
ile üretilir ve `training=False` ile çağrılır. Eğitim için iki fark Görev 1'de ele alınacaktır:

1. `coords` alanı: çıkarımda yapıdaki koordinatlar reseptör için bilinen, ligand için kristal değildir
   (`structure.py:262-263` yalnız `known_mask` atomlarını yazar). Eğitimde hedef kristal ligand koordinatlarıdır;
   eğitim verisi yolu yapıyı kristal ligandla kurmalıdır. Bu, AGENTS.md'nin "kristal ligand arama girdisi olmaz"
   kuralına aykırı değildir: eğitim hedefi ve değerlendirme serbesttir, motor girdisi değildir. Eğitim ve çıkarım
   yolları ayrı tutulacak, eğitim yolu motora bağlanmayacaktır.
2. `training=True` bayrağı öznitelikleyicide davranışı değiştirir (kırpma ve artırım); Görev 1'de hangi değerin
   kullanıldığı ölçülerek kaydedilecektir. KITE2 kırpmayı kendisi yaptığı için `training=False` ile devam etmek
   büyük olasılıkla doğrudur, ama bu bir karardır ve denetlenecektir.

### 8.6 Plan 5 Görev 2 için özet

Yazılacak eğitim betiği şunları kullanır: checkpoint'ten okunan `training_args` ve `diffusion_loss_args`
(8.1), yeni parametre seçimi (8.2), `AtomDiffusion.forward` ile tek adımlı gürültü giderme (8.3), üç maske
değişikliğiyle `compute_loss` (8.4), KITE2'nin kendi veri yolu (8.5). EMA ve `AlphaFoldLRScheduler` kaynaktan
olduğu gibi alınır. Kaynak dosyaları değiştirilmez; `src/kite2/` içinde ayrı modül yazılır (ADR-K2-5 ince fork).
