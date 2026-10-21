# KITE2 Plan 2: Boltz-2 forku (sürücü, hızlı başlatma, kırpma, reseptör sabitleme, süzgeç, sıralama, tarama kipi) ve geliştirme pilotu

Tarih: 21.10.2026. Durum: ONAYLANDI (kullanıcı, 21.10.2026, "evet uygun, onaylıyorum"; hızlı başlatmanın kritikliği ve tarama kipinde v1'in ligandları tek tek işlemesi dahil).

> **Ajanlar için:** GEREKLİ ALT BECERİ: görev görev uygulamak için superpowers:subagent-driven-development (önerilen) veya superpowers:executing-plans. Adımlar `- [ ]` onay kutularıyla izlenir.

**Hedef:** DESIGN bölüm 5'teki motoru kurmak: değiştirilmemiş Boltz-2 2.2.1 ağırlıklarıyla, hazırlanmış reseptöre ve kutuya koşullu, kırpılmış cepte, reseptörü kristal çerçevede sabit tutarak yalnız ligandı üreten, süzgeçli ve sıralamalı tek görev ve tarama kipi. Ardından ara kapıyı dondurmak ve geliştirme diliminde küçük bir pilotla hattın uçtan uca çalıştığını görmek. Ayar taraması, motor dondurma ve ara kapı koşusu Plan 3'tür.

**Mimari:** Proje kökü `$PROJECT` (Plan 1 ile aynı). İnce fork: kurulu `boltz==2.2.1` paketi olduğu gibi içe aktarılır; yalnız değiştirilmesi gereken işlevler `src/kite2/engine/` altına kopyalanıp değiştirilir (MIT bildirimi ve her değişiklikte `# KITE2:` işareti). Taban sürümün değişmediği her koşu başında `third_party/boltz-2.2.1/SOURCE.json` SHA256'larıyla denetlenir. Motor `boltz_venv`'de, değerlendirme `eval_venv`'de koşar; aralarındaki tek arayüz çıktı klasörüdür (`poses.sdf`, `result.json`).

**Teknoloji:** Plan 1 ortamları; yeni paket yok (Görev 10 hariç, ayrı onayla). Boltz-2 2.2.1, torch 2.14.1+cu130, RDKit (Boltz bağımlılığı), `--no_kernels` eşdeğeri.

**Spec:** `docs/DESIGN.md` bölüm 5 ile 7; `docs/BOLTZ_NOTES.md` (dosya ve satır başvuruları buradan).

**Kapsam dışı (Plan 3 ve sonrası):** ayar taraması ve seçimi, isteğe bağlı yerel iyileştirme (ChemPLP), kalıp koşullamalı yedek yol (yalnız gerekirse), motor dondurma, ara kapı koşusu, dizüstü ile TRUBA karşılaştırması, nihai koşu.

## Genel Kısıtlar

- Plan 1 genel kısıtları aynen geçerlidir (salt okunur klasörler, `artifacts/<UTC damga>_<ad>/`, ağır G/Ç `~/kite2_wsl/work`, önbellek `~/kite2_wsl/cache`, Türkçe commit, push yok, em-dash yok, koşudan önce betik SHA256'sı, canlı süreç denetimi).
- Bu planda KITE2 yalnız `splits/dev_ids.txt` vakalarında ve sentetik test girdilerinde koşar. `splits/holdout_ids.txt`, PoseBusters test ve val vakalarında koşmaz.
- Motor kodu (`src/kite2/engine/`) kristal ligandı okumaz; yalnız `reseptor_hazirlanmis.pdb`, `docking_girdileri/box.json` ve `docking_girdileri/query.sdf` alır. Bu bir testle denetlenir (Görev 3).
- Görev 8'deki ara kapı dondurmasından önce hiçbir KITE2 çıktısı kristal ligandla karşılaştırılmaz (RMSD ya da PB yok). Önceki görevlerin testleri yalnız kristalden bağımsız denetimler kullanır (sabit atomların yerinde kalması, ligandın kutuda olması, stereo).
- Boltz kaynağında ve makalesinde olmayan her değer kodda `# DEV_TUNED: <ad>` ya da `# SOURCE_GAP: <neden>` ile işaretlenir ve DESIGN bölüm 9'a yazılır.
- Hata sessiz geçilmez: her başarısızlık `result.json`'da bir hata koduyla kaydedilir, görev başarısız sayılır (DESIGN bölüm 5 "sessiz geri dönüş yok").
- Test komutu (motor): `cd $PROJECT && PYTHONPATH=src:tools ~/kite2_wsl/boltz_venv/bin/python -m pytest tests/engine -q`. GPU gerektiren testler `@pytest.mark.gpu` ile işaretlidir; GPU koşusu varken `-m "not gpu"` ile koşulur. Test komutu (değerlendirme): Plan 1'deki eval komutu.
- GPU koşuları sırayla, başka GPU işi yokken; uzun koşular arka planda ve betik dosyasından (WSL tırnak sorunu, STATE 20.10.2026).

## Review Focus

1. Reseptör sabitleme çerçevesi: örnekleyicide rastgele artırım ve yeniden hizalama kapalıyken sabit atomlar çıktıda girdiyle aynı (≤ 1e-4 Å) ve ligand reseptör çerçevesinde; ek döndürme yok. Test: Görev 5 `test_inpaint_fixed_atoms_exact` ve `test_free_mode_matches_boltz_sample`.
2. Boşluklu ve ekleme kodlu kalıntı numaraları (örneğin 98, 100, 100A, 101): `res_idx` boşluğu korur, ekleme kodu benzersiz ve artan bir indeks alır. Test: Görev 3 `test_res_idx_gaps_and_insertion_codes`.
3. Ayna görüntüsü ligand (tüm kiral merkezler ters), tek merkezi ters ligand ve E/Z çevrilmiş çift bağ atılır; doğru poz ve stereo merkezi olmayan ligand atılmaz. Test: Görev 6 `test_stereo_filter_cases`.
4. Kırpma bölgesindeki metal iyonu sabit ayrı varlık olarak girer; CCD karşılığı olmayan bileşen hata değil, düşürülür ve sayılır. Test: Görev 3 `test_hetatm_components`.
5. `max_parallel_samples` parçalama: 10 örnek ve en çok 5 için 2 parça, 7 ve 5 için 2 parça (5 ve 2). Test: Görev 5 `test_sample_chunking`.
6. Tarama kipi tek görev kipiyle aynı tohumla aynı top-1'i bayt olarak verir. Test: Görev 7 `test_screen_equals_single`.
7. Öznitelik hatasında başka bir kaydın tahmin edilmemesi (Boltz'un `__getitem__(0)` yedeği): hata kodu `E_FEATURIZE`, çıkış kodu 0 değil. Test: Görev 6 `test_no_silent_fallback`.

---

### Görev 1: Fork düzeni, taban denetimi ve Trainer'sız sürücü

**Dosyalar:**
- Oluştur: `src/kite2/engine/__init__.py`, `src/kite2/engine/BOLTZ_LICENSE` (`third_party/boltz-2.2.1/LICENSE` kopyası), `src/kite2/engine/base.py`, `src/kite2/engine/driver.py`, `tests/engine/conftest.py` (`gpu` işaretini kaydeder), `tests/engine/test_base.py`, `tests/engine/test_driver.py`
- Değiştir: `docs/decisions/DECISIONS.md` (ADR-K2-5: ince fork)

**Arayüzler:**
- Üretir:
  - `base.verify_boltz_base() -> None`: kurulu `boltz` paketindeki her `.py` dosyasının SHA256'sı `SOURCE.json` ile aynı değilse `RuntimeError("E_BOLTZ_BASE: <ilk farklı dosya>")`.
  - `driver.require_cuda()` (Plan 1 `boltz_profile.require_cuda` ile aynı davranış).
  - `driver.load_model(cache: Path, use_kernels: bool = False) -> Boltz2`: `boltz/main.py:1314-1325` ile aynı `predict_args`, `Boltz2DiffusionParams`, `PairformerArgsV2`, `MSAModuleArgs`, `steering_args` değerleriyle; `eval()` ve GPU'da.
  - `driver.predict(model, feats: dict, settings: InferenceSettings, seed: int) -> dict`: Lightning Trainer olmadan; `seed_everything(seed)` ve `torch.autocast("cuda", dtype=torch.bfloat16)` ile Trainer'ın `bf16-mixed` hassasiyetini taklit eder; `model.predict_step` çıktısıyla aynı sözlük.
  - `InferenceSettings` (dataclass): `recycling_steps, sampling_steps, diffusion_samples, max_parallel_samples, step_scale`; varsayılanlar Boltz CLI varsayılanları (3, 200, 1, 5, 1,5).
  - `driver.featurize_yaml_record(...)`: yalnız eşdeğerlik testi için, Boltz'un kendi işleme ve `inferencev2` öznitelik yoluyla tek kayıt.

- [ ] **Adım 1: Başarısız testler yaz** `test_base.py`: gerçek kurulumda `verify_boltz_base()` hata vermez; `SOURCE.json` kopyasında bir SHA256 değiştirilince `E_BOLTZ_BASE` atar.
- [ ] **Adım 2:** `base.py` yaz; testler geçer. ADR-K2-5 yaz: ince fork, değiştirilen işlevlerin listesi bu planla sınırlı, MIT bildirimi, taban denetimi.
- [ ] **Adım 3: Başarısız GPU testi yaz** `test_driver.py::test_driver_matches_boltz_cli`: dev 9PSQ, Plan 1 `make_yaml` çıktısı (`msa: empty`), fast ayar (`recycling_steps 0`, `sampling_steps 50`, 1 örnek), tohum 20261201. Aynı girdi önce `boltz predict` ile iki kez (`--no_kernels`), sonra `driver` ile koşulur. Kabul: `driver` çıktısının atom koordinatları ile CLI çıktısı arasındaki en büyük mutlak fark ≤ max(1e-3 Å, CLI'nin kendi iki koşusu arasındaki fark). Bu bir kristal karşılaştırması değildir (iki tahmin birbirine karşı).
  - Uygulamada düzeltildi (21.10.2026): ilk biçim 1,56 Å farkla başarısız oldu (CLI'nin iki koşusu arası 0,0). Neden: Boltz öznitelikte her başvuru konformer grubuna küresel torch CPU RNG'sinden rastgele katı dönüşüm uygular (`boltz/data/feature/featurizerv2.py:1495-1500`); CLI bunu DataLoader işçisinde, model kurulumundan sonra türetilen tohumla yapar. Test iki parçaya bölündü, eşik değişmedi: (1) CLI aynı süreçte koşulur, gerçek yığını yakalanır; aynı yığın ve tohumla sürücü tahmini CLI ile ≤ 1e-3 Å; (2) sürücü öznitelikleri `ref_pos` dışında bayt olarak aynı, `ref_pos` her grupta katı dönüşüm farkıyla ≤ 1e-4 Å.
- [ ] **Adım 4:** `driver.py` yaz; testi geçir. Fark çıkarsa önce rastgelelik sırası (öznitelik tohumu 42 `boltz/data/module/inferencev2.py:272-273`, `seed_everything` yeri) incelenir; eşik değiştirilmez, açıklanamayan fark STATE'e yazılır ve kullanıcıya sorulur.
- [ ] **Adım 5: Commit.** `git add src/kite2/engine tests/engine docs && git commit -m "Plan 2 Görev 1: ince fork düzeni, Boltz taban denetimi ve Trainer'sız sürücü"`

### Görev 2: Hızlı başlatma

Gerekçe: G-HIZ (DESIGN bölüm 6) görev başına bir süreç ölçer ve model yüklemeyi içerir. Plan 1'de süreç başlatma ve yükleme vaka başına 21 ile 24 s idi; 30 s hedefinde çıkarıma çok az pay bırakıyor. Bu görev o sabit maliyeti küçültür. Hedef sayı kapı değildir, raporlanır.

**Dosyalar:**
- Oluştur: `src/kite2/engine/fastload.py`, `tools/startup_probe.py`, `tests/engine/test_fastload.py`
- Değiştir: `src/kite2/engine/driver.py` (`load_model` hızlı yolu kullanır)
- Çıktı: `artifacts/<damga>_startup_probe/`, önbellek `~/kite2_wsl/cache/kite2/`

**Arayüzler:**
- Üretir:
  - `fastload.build_weight_cache(ckpt: Path, out: Path) -> dict`: checkpoint'ten yalnız model `state_dict`'i ve hiperparametreleri ayrı dosyalara yazar; makbuzda kaynak checkpoint SHA256'sı (`boltz2_conf.ckpt` 090e82ac...) ve önbellek dosyalarının SHA256'ları.
  - `fastload.load_fast(cache_dir: Path, use_kernels: bool = False) -> Boltz2`: model `meta` cihazda kurulur, ağırlıklar `torch.load(weights_only=True, mmap=True)` ve `load_state_dict(assign=True)` ile doğrudan GPU'ya; makbuzdaki SHA256 tutmazsa `RuntimeError("E_WEIGHT_CACHE")`.
  - Uygulamada düzeltildi (21.10.2026): (1) her yüklemede 2 GB'lık SHA256 hesabı ~1,5 s süreceği için `load_fast` yalnız boyut ve değişiklik zamanını denetler (`check_weight_cache`); tam SHA256 denetimi `verify_weight_cache` ile toplu koşu başında ve testlerde. (2) Model `meta` yerine doğrudan GPU'da kurulur (`meta`'da da Boltz'un scipy ilklendirmesi ~9 s sürüyor ve kalıcı olmayan tamponlar yeniden üretilmek zorunda kalırdı); kurulum sırasında Boltz'un `trunc_normal_init_` ilklendirmesi atlanır (ağırlıkların hepsi hemen ardından ezilir). (3) `boltz.main` içe aktarılmaz; gereken varsayılanlar `fast_model_kwargs`'ta sabit kopya, eşitliği testle denetlenir. Üçünün de bayt eşdeğerliği `test_fast_model_and_prediction_identical` ile gösterildi.
  - `tools/startup_probe.py`: süreç başından itibaren işaretler: Python başlangıcı, `import torch`, `import boltz`, CUDA bağlamı, model hazır, öznitelik, çıkarım, yazım; satırlar JSONL.

- [ ] **Adım 1: Ölç.** `startup_probe.py` Görev 1 sürücüsüyle 3 dev vakasında (9PSQ, 9RLY, 8X46), her biri ayrı süreçte, fast ayar. Aşama dökümü raporlanır.
- [ ] **Adım 2: Başarısız testler yaz** `test_fastload.py`: `load_fast` modelinin her parametresi ve tamponu `load_model` (Lightning yolu) modelininkiyle bayt olarak aynı (`torch.equal`, dtype ve şekil); `test_fast_predict_identical` (GPU): 9PSQ fast ayarda iki yolun `predict` çıktı koordinatları bayt olarak aynı; makbuz SHA256'sı bozulunca `E_WEIGHT_CACHE`.
- [ ] **Adım 3:** `fastload.py` yaz; gereksiz içe aktarmaları (Trainer, afinite modülü, kullanılmayan yazıcılar) sürücü yolundan çıkar; testler geçer.
- [ ] **Adım 4: Yeniden ölç** (Adım 1 ile aynı düzen); önce ve sonra yan yana STATE'e. Kalan en büyük sabit maliyet yazılır.
- [ ] **Adım 5: Commit.** `git add src/kite2/engine tools/startup_probe.py tests/engine docs && git commit -m "Plan 2 Görev 2: hızlı başlatma ve ağırlık önbelleği"`

### Görev 3: Girdi okuma ve yapı kurma (bilinen reseptör, bileşenler, ligand)

**Dosyalar:**
- Oluştur: `src/kite2/engine/inputs.py`, `src/kite2/engine/structure.py`, `tests/engine/test_inputs.py`, `tests/engine/test_structure.py`, `tests/engine/data/` (küçük sentetik PDB ve SDF dosyaları)
- Çıktı: `artifacts/<damga>_dev_build_scan/`

**Arayüzler:**
- Üretir:
  - `inputs.CaseInputs` (dataclass, frozen): `receptor_pdb: Path, box_json: Path, query_sdf: Path`; `inputs.from_case_dir(case_dir) -> CaseInputs` yalnız bu üç dosyayı arar; yoksa `InputError("E_INPUT_MISSING")`.
  - `inputs.Box` (`center: np.ndarray`, `size: np.ndarray`); `Box.distance(points) -> np.ndarray` (eksen hizalı kutuya Öklid uzaklığı, içeride 0).
  - `structure.build_target(case: CaseInputs, seed: int, mols_dir: Path) -> KiteTarget`. `KiteTarget`: Boltz `Target` (yapı `StructureV2`), `known_mask` (atom başına bool), `known_coords` (reseptör çerçevesinde), `ligand_chain` adı, `ligand_atom_order` (Boltz ligand atomu → `query.sdf` ağır atom indeksi), `report` (düşürülen bileşenler, eşlenemeyen atomlar).
  - Kurma kuralı:
    1. Reseptör PDB'sindeki su dışı polimer kalıntıları zincir başına sırayla; standart amino asitler dizi harfi, standart dışı polimer kalıntıları Boltz `modifications` ile CCD koduyla. Şema `msa: empty` ile Boltz'un kendi `parse_boltz_schema` yoluna verilir (bileşen ayrıştırma ve CCD şablonları Boltz'dan).
    2. Ayrıştırmadan sonra her zincirin `res_idx`'i PDB numarasından yeniden yazılır: `resSeq - ilk resSeq`, ekleme kodlu her kalıntı ve sonrasındakiler için 1 kaydırılır (boşluk korunur, benzersiz ve artan) (BOLTZ_NOTES bölüm 4).
    3. Bilinen koordinatlar (zincir, kalıntı sırası, atom adı) ile eşlenir. Boltz şablonunda olup PDB'de olmayan atom bilinmeyen (serbest) kalır ve sayılır. Bir kalıntıda N, CA ya da C eşlenemiyorsa `E_RECEPTOR_MAP`.
    4. Su dışı HETATM bileşenleri (metal, kofaktör, glikan) CCD koduyla ayrı ligand varlığı olarak, koordinatları bilinen ve sabit (DESIGN bölüm 5). Boltz `mols` klasöründe CCD karşılığı yoksa bileşen düşürülür, `report["dropped_components"]`'e yazılır; hata değildir.
    5. Sorgu ligandı `query.sdf` grafiği ve stereosundan (kanonik izomerik SMILES); başvuru konformeri Boltz'un SMILES yolundaki ETKDGv3 ile (`boltz/data/parse/schema.py:200-250`) ama `randomSeed=seed` ile tohumlu (BOLTZ_NOTES bölüm 5). Ligand atom koordinatları sıfır kalır.
  - Öznitelik çıkarımı bu görevde değil, Görev 4'te (kırpmadan sonra).

- [ ] **Adım 1: Başarısız testler yaz:**
  - `test_res_idx_gaps_and_insertion_codes`: 98, 100, 100A, 101 numaralı dört kalıntılı sentetik zincir için `res_idx` [0, 2, 3, 4].
  - `test_known_coords_mapping`: sentetik PDB'de her ağır atom `known_coords`'ta ve PDB koordinatıyla aynı; bir yan zincir atomu silinince o atom serbest ve sayılıyor; CA silinince `E_RECEPTOR_MAP`.
  - `test_hetatm_components`: ZN içeren sentetik reseptörde ZN ayrı varlık, koordinatı bilinen; uydurma CCD kodlu bileşen düşürülüyor ve sayılıyor, hata yok.
  - `test_ligand_stereo_and_seeded_conformer`: bir dev `query.sdf` için kurulan ligandın kanonik izomerik SMILES'i sorguyla aynı; aynı tohumla iki kurma aynı `ref_pos`, farklı tohumla farklı.
  - `test_engine_never_reads_crystal_ligand`: bir dev vakasının yalnız üç girdi dosyası `tmp_path`'e kopyalanır, `build_target` çalışır; ayrıca `src/kite2/engine` altındaki hiçbir dosyada `kristal_ligand` dizgesi geçmez. (Uygulamada düzeltildi: ilk biçim `kristal` arıyordu ve motorun "kristal ligandı okumaz" diyen açıklama satırına takıldı; aranan dosya adıdır.)
- [ ] **Adım 2:** `inputs.py` ve `structure.py` yaz; testler geçer.
- [ ] **Adım 3: Dev taraması** (yalnız kurma, çıkarım yok, kristal okunmaz): 228 dev vakasında `build_target`; hata kodu sayıları, düşürülen bileşen türleri, serbest atom sayıları, toplam belirteç sayısı dağılımı. Girdisi olmayan vakalar `E_INPUT_MISSING` olarak sayılır.
- [ ] **Adım 4: Commit.** `git add src/kite2/engine tests/engine docs && git commit -m "Plan 2 Görev 3: bilinen reseptör, bileşen ve ligand yapı kurma"`

### Görev 4: Ligand merkezli cep kırpma ve öznitelik çıkarımı

**Dosyalar:**
- Oluştur: `src/kite2/engine/crop.py`, `src/kite2/engine/featurize.py`, `src/kite2/engine/config.py`, `tests/engine/test_crop.py`, `tests/engine/test_featurize.py`
- Çıktı: `artifacts/<damga>_dev_crop_scan/`

**Arayüzler:**
- Üretir:
  - `config.EngineConfig` (dataclass, frozen): `mode` ("inpaint" | "free_kabsch"), `crop_neighborhood`, `crop_max_tokens`, `crop_max_tokens_protein`, `crop_max_atoms`, `pocket_condition` (bool), `recycling_steps`, `sampling_steps`, `diffusion_samples`, `max_parallel_samples`, `step_scale`, `guidance` ("none" | "chiral"), `rank_by`. `load_config(path)`, `config_sha(cfg)`. Kırpma varsayılanları kaynaktaki `AffinityCropper` değerleri: komşuluk 10, protein belirteci en çok 200 (`boltz/data/crop/affinity.py:16-17`), `max_tokens` 256 ve `max_atoms` 2048 (`boltz/data/module/inferencev2.py:238-244`); diğerleri Boltz CLI varsayılanları. Her alan `DEV_TUNED` işaretli.
  - `crop.select_tokens(tokenized, dists, cfg) -> np.ndarray`: `AffinityCropper.crop` seçim döngüsünün (`boltz/data/crop/affinity.py:58-164`) kopyası: belirteçler uzaklığa göre sıralanır (eşitlikte belirteç indeksi, belirlenimci), her belirteç için zincirin tamamı ya da `res_idx` üzerinde komşuluk penceresi eklenir, `max_tokens`, `max_atoms` ya da protein belirteci sınırı ilk aşıldığında durulur; NONPOLYMER belirteçleri protein sınırına sayılmaz. Uzaklık dışarıdan verilir.
  - `crop.pocket_crop(tokenized, box, cfg) -> Tokenized`: sorgu ligandının bütün belirteçlerine uzaklık -1 (kutu içindeki protein belirteçleriyle eşitliğe düşmeden her zaman ilk seçilir), diğer belirteçlere merkezlerinin (`center_coords`, bilinen koordinatlardan) kutuya uzaklığı (`Box.distance`) verilerek `select_tokens`. Kaynaktan tek fark budur: ligand koordinatı bilinmediği için ligand belirteçlerine uzaklık yerine kutuya uzaklık. Özgün `res_idx` korunur. Ligand tek başına `crop_max_tokens`'ı aşarsa `E_LIGAND_TOO_LARGE`.
  - `pocket_condition` açıksa kutunun içinde atomu olan protein belirteçleri Boltz `pocket` kısıtı (binder = sorgu ligandı, `max_distance` 6,0, `force` false; `boltz/data/parse/schema.py:1527-1561`) olarak öznitelikte işaretlenir.
  - `featurize.featurize(target, cfg, seed) -> dict`: Boltz2 belirteçleyici, `pocket_crop`, `Boltz2Featurizer.process` (`boltz/data/module/inferencev2.py:277-293` ile aynı argümanlar), sabit atomların koordinatı `feats["coords"]`'a (çıkarımda model bu alanı okumaz: `boltz/model/models/boltz2.py:550-583` yalnız eğitim yolu), `known_mask` atom düzeyinde. Herhangi bir istisna `FeaturizeError("E_FEATURIZE: ...")` olarak yükselir. Öznitelikleyici `ref_pos`'a küresel torch CPU RNG'sinden rastgele katı dönüşüm uygular ve gerçek koordinatları çözülmüş atomların ortalamasına merkezler (`boltz/data/feature/featurizerv2.py:1486-1500`, Görev 1 bulgusu); bu yüzden çağrı `torch.random.fork_rng(devices=[])` içinde `torch.manual_seed(seed)` ile yapılır (model yükleme sırasından bağımsız belirlenimcilik) ve sabit koordinatların çerçevesi `featurize` çıktısında ayrıca saklanır.

  - Uygulamada düzeltildi (21.10.2026):
    1. Kırpma belirteç düzeyinde değil yapı düzeyinde yapılır (`crop.crop_structure`): seçilen belirteçlerin atomlarıyla yeni bir `StructureV2` kurulur, zincir, kalıntı, bağ ve kalıntı kısıtı indeksleri yeniden yazılır. Neden: Boltz kalıntı kısıtları (`chiral_atom_index` vb.) yapı atom indeksleriyle tutulur (`featurizerv2.py:1923-2015`); yalnız belirteç kırpılınca öznitelik atomlarıyla uyuşmazlar. `pocket_crop` bu yüzden `(KiteTarget, rapor)` döndürür.
    2. MSA'sız zincirde Boltz sahte MSA'yı kalıntı sırasıyla kurar ama sütunu `res_start + res_idx` ile okur (`featurizerv2.py:190-211`, `:566`); boşluklu `res_idx`'te dizinin dışına taşar ve öznitelik `msa >= 0` denetiminde düşer. `featurize` çağrısında `dummy_msa` yerine kalıntıları `res_idx` konumuna yerleştiren kopya kullanılır; bitişik numaralamada kaynakla bayt olarak aynı (`test_dummy_msa_matches_boltz_on_contiguous_res_idx`).
    3. `select_tokens` komşuluk döngüsü boşluklu `res_idx`'te pencerede yeterli belirteç yoksa kaynakta sonsuza döner; pencere tükenince durur (`test_select_tokens_gapped_window_terminates`). Kaynak döngünün sonlandığı her durumda sonuç aynı (`test_select_tokens_matches_affinity_cropper`, 6 rastgele yapı).
    4. `featurize` imzası `featurize(kt, seed, molecules) -> Features` (kırpma ayrı adım); sabit atomlar `feats["coords"]`'a değil ayrı `fixed_mask`/`fixed_coords` alanlarına yazılır.
    5. Koşullama yokken Boltz bütün çiftleri `UNSPECIFIED` yapar (`featurizerv2.py:1018-1022`); test buna göre.
- [ ] **Adım 1: Başarısız testler yaz:**
  - `test_crop_keeps_ligand_and_res_idx`: sentetik yapıda bütün ligand belirteçleri kalır; kırpılan protein belirteçlerinin `res_idx`'i özgün değerler.
  - `test_crop_order_and_limits`: kutu içindeki kalıntılar önce; `crop_max_tokens_protein` ve `crop_max_atoms` aşılmaz; girdi sırası karıştırılınca sonuç aynı.
  - `test_select_tokens_matches_affinity_cropper`: ligand koordinatları bilinen sentetik bir `Tokenized` üzerinde, uzaklık olarak ligand belirteç merkezlerine en küçük uzaklık verildiğinde `select_tokens` Boltz `AffinityCropper.crop` ile aynı belirteç kümesini verir (kopyanın kaynağa sadakati).
  - `test_featurize_error_is_loud`: bozuk hedefte `E_FEATURIZE`.
  - `test_pocket_condition_feature`: açıkken `contact_conditioning` beklenen belirteç çiftlerinde işaretli, kapalıyken boş.
- [ ] **Adım 2:** `config.py`, `crop.py`, `featurize.py` yaz; testler geçer.
- [ ] **Adım 3: Dev taraması** (çıkarım yok): 228 dev vakasında kırpma sonrası belirteç ve atom sayısı dağılımı (ortanca, en büyük), `E_LIGAND_TOO_LARGE` sayısı, kırpmada kalan sabit bileşen sayısı.
- [ ] **Adım 4: Commit.** `git add src/kite2/engine tests/engine docs && git commit -m "Plan 2 Görev 4: ligand merkezli cep kırpma ve öznitelik çıkarımı"`

### Görev 5: Reseptör sabitleme örnekleyicisi (inpainting) ve serbest kip

**Dosyalar:**
- Oluştur: `src/kite2/engine/sampler.py`, `src/kite2/engine/kabsch.py`, `tests/engine/test_sampler.py`
- Değiştir: `src/kite2/engine/driver.py` (yapı modülünün `sample` çağrısı `sampler`'a yönlendirilir)

**Arayüzler:**
- Tüketir: `boltz/model/modules/diffusionv2.py:295-530` (`AtomDiffusion.sample`, kopyalanır), `boltz/model/loss/diffusionv2.py:9-84` (`weighted_rigid_align`, içe aktarılır).
- Üretir:
  - `sampler.kite_sample(module, *, fixed_coords=None, fixed_mask=None, potentials=None, **boltz_sample_kwargs) -> dict`: `AtomDiffusion.sample`'ın kopyası. Değişiklikler (`# KITE2:` işaretli):
    1. Parçalama `ceil(multiplicity / max_parallel_samples)` (kaynakta `multiplicity % max + 1`, `:383-385`).
    2. `fixed_mask` verilirse: rastgele artırım kapalı (R = I, t = 0, `:351-363`); `alignment_reverse_diff` kapalı (`:512-521`); başlangıçta sabit atomlar `K + init_sigma * eps`; her adımda gürültü eklendikten sonra sabit atomlar `K + t_hat * eps` (`:378` sonrası); gürültü giderici çıktısında `x0[sabit] = K` (`:466` sonrası); son adımdan sonra sabit atomlar tam olarak `K`. Bu BOLTZ_NOTES bölüm 2 (a)+(b) seçeneğidir.
    3. Çerçeve: bütün koordinatlar sabit atomların ortalaması `c` çıkarılarak örneklenir, çıktıya `c` eklenir (eğitimdeki merkezleme ile uyum; `# SOURCE_GAP: merkez seçimi kaynakta yok`).
    4. `potentials` verilirse yalnız o liste, FK yönlendirme kapalı, gradyan yönlendirme açık (`:398-510`). `guidance="chiral"` için liste yalnız `ChiralAtomPotential` (`boltz/model/potentials/potentials.py:553-570`).
    5. Tanı: her örnek için son adımda ağın sabit atomlar için önerdiği `x0` ile `K` arasındaki Kabsch RMSD (`prot_x0_rmsd_A`); sonuçlara eklenir.
  - `fixed_mask` verilmezse ve `potentials` yoksa davranış, parçalama düzeltmesi dışında kaynakla bayt olarak aynıdır.
  - Uygulamada düzeltildi (21.10.2026): (1) İlk biçim `x0[sabit] = K` değiştirmesini hizalamasız yapıyordu; 9PSQ'da ligand 4 örneğin 4'ünde kutunun 29 ile 34 Å dışına itildi (`artifacts/20261021T084333Z_inpaint_debug`). Adım izi: ağın önerdiği reseptör orta gürültüde bilinen konumdan ~10 Å kayık ve ~4 Å dönük; ligand bu önerilen proteine göre yerleştiği için değiştirme onu yanlış çerçevede bırakıyor. Düzeltme (BOLTZ_NOTES bölüm 2 (b)'nin tam biçimi): `x0` bütünüyle, önerilen sabit atomları `K`'ya oturtan ağırlıklı Kabsch dönüşümüyle (`weighted_rigid_align`) taşınır, sonra sabit atomlar `K`'ya yazılır (`align_x0`, varsayılan açık). Sonrasında 9PSQ, 9RLY, 8X46'da hızlı ayarda 12 örneğin 12'sinde ligand merkezi kutuda (`artifacts/20261021T084621Z_inpaint_debug`; kristal kullanılmadı). (2) `extra_potentials` verilince yönlendirme bloğu her durumda çalışır; sabit atomların yönlendirme güncellemesi sıfırlanır. (3) İsteğe bağlı adım izi (`driver.predict(trace=True)`). (4) Parçalama testinde `torch.chunk` 7 örneği 4 ve 3 olarak böler (planda "5 ve 2" yazıyordu); ölçüt, parça sayısı `ceil(mult/max)` ve her parça ≤ max.
  - `kabsch.align_ligand_by_pocket(pred_ca, ref_ca, ligand_xyz) -> (np.ndarray, float)`: serbest kipte (`free_kabsch`) tahmin edilen cep C-alfa atomlarının hazırlanmış reseptör C-alfa atomlarına Kabsch dönüşümü ligand koordinatlarına uygulanır; RMSD raporlanır (DESIGN bölüm 5 yedek yol kuralı, kalıpsız biçim).

- [ ] **Adım 1: Başarısız testler yaz** (CPU, gürültü giderici yerine girdiyi küçük bir doğrusal dönüşümle döndüren sahte ağ):
  - `test_free_mode_matches_boltz_sample`: `max_parallel_samples ≥ multiplicity` iken aynı tohumla `kite_sample` (sabitsiz) ile Boltz `AtomDiffusion.sample` çıktısı bayt olarak aynı.
  - `test_sample_chunking`: 10 ve 5 için 2 parça; 7 ve 5 için 5 ve 2; ağ çağrı sayısı buna uygun.
  - `test_inpaint_fixed_atoms_exact`: sabit atomlar çıktıda `K` ile ≤ 1e-4 Å; sabit olmayan atomlar sonlu; artırım fonksiyonu hiç çağrılmıyor.
  - `test_kabsch_align`: bilinen döndürme ve ötelemede ligand özgün konumuna ≤ 1e-6 Å döner.
- [ ] **Adım 2:** `sampler.py` ve `kabsch.py` yaz; testler geçer.
- [ ] **Adım 3: GPU testi yaz ve geçir** `test_inpaint_on_dev_case` (9PSQ, fast ayar, 2 örnek): reseptör atomları girdiyle ≤ 1e-4 Å; ligand ağır atom merkezi kutunun içinde; NaN yok; `prot_x0_rmsd_A` raporlanır. Kristal ligand kullanılmaz.
- [ ] **Adım 4: Commit.** `git add src/kite2/engine tests/engine docs && git commit -m "Plan 2 Görev 5: reseptör sabitleme örnekleyicisi, serbest kip ve parçalama düzeltmesi"`

### Görev 6: Süzgeç, sıralama, çıktı ve tek görev CLI

**Dosyalar:**
- Oluştur: `src/kite2/engine/filters.py`, `src/kite2/engine/rank.py`, `src/kite2/engine/writer.py`, `src/kite2/engine/dock.py`, `src/kite2/engine/cli.py`, `configs/pilot_v0_inpaint.json`, `configs/pilot_v0_free.json`, `tests/engine/test_filters.py`, `tests/engine/test_rank.py`, `tests/engine/test_cli.py`

**Arayüzler:**
- Üretir:
  - `filters.pose_mol(query_mol, ligand_xyz, atom_order) -> Chem.Mol`: `query.sdf` ağır atom topolojisi, örnek koordinatları.
  - `filters.check(query_mol, pose) -> tuple[bool, str]`: (1) bağlantı: `rdDetermineBonds.DetermineConnectivity` ile 3D'den çıkarılan ağır atom komşuluğu sorgu grafiğiyle aynı, değilse `"connectivity"`; (2) stereo: 3D'den atanan kiral merkez etiketleri (CIP) ve çift bağ E/Z etiketleri sorgununkilerle aynı, değilse `"chirality"` ya da `"double_bond_stereo"`. Sorguda tanımsız stereo denetlenmez.
  - `rank.CRITERIA`: `confidence_score` (Boltz, `boltz/model/models/boltz2.py:1085-1094`), `iptm`, `ligand_iptm`, `complex_plddt`, `ligand_plddt` (ligand atomlarının pLDDT ortalaması); hepsi büyük olan iyi. `rank.order(samples, rank_by) -> list[int]`, eşitlikte örnek indeksi.
  - `writer.write(out_dir, ranked_poses, result)`: `poses.sdf` (yalnız süzgeçten geçen örnekler, top-1 ilk; SDF alanları `KITE2_RANK`, `KITE2_RANK_BY`, ölçüt değeri, güven değerleri, `KITE2_CONFIG_SHA`, `KITE2_SEED`; süre bilgisi SDF'e yazılmaz) ve `result.json` (durum, hata kodu, aşama süreleri, belirteç ve atom sayıları, kırpma raporu, düşürülen bileşenler, süzgeç ret nedenleri, `prot_x0_rmsd_A`, Boltz taban SHA'sı, yapılandırma). `result.json` başarısızlıkta da yazılır.
  - `dock.run_dock(inputs, cfg, seed, out_dir) -> int`: taban denetimi, CUDA denetimi, model yükleme, kurma, öznitelik, çıkarım, (serbest kipte Kabsch), süzgeç, sıralama, yazım. Hiç geçerli örnek kalmazsa `E_NO_VALID_SAMPLE`. GPU bellek taşması `E_OOM`.
  - CLI: `python -m kite2.engine.cli dock --receptor R --box B --ligand Q --config C --seed S --out DIR`. Çıkış kodları: 0 başarılı, 2 girdi hatası, 3 geçerli örnek yok, 4 bellek taşması, 5 diğer.
  - Pilot yapılandırmaları: `pilot_v0_inpaint` = `inpaint`, kırpma kaynak değerleri, `pocket_condition` false, `recycling_steps` 3, `sampling_steps` 200, `step_scale` 1,5, `diffusion_samples` 5 (`DEV_TUNED`; Boltz varsayılanı 1), `max_parallel_samples` 5, `guidance` none, `rank_by` confidence_score. `pilot_v0_free` aynı, `mode` free_kabsch.

  - Uygulamada düzeltildi (21.10.2026): (1) Stereo karşılaştırması RDKit'in yeni CIP etiketleyicisiyle (`rdCIPLabeler`) yapılır; RDKit 2025.09 çift bağı CIS/TRANS (referans atoma göre) işaretleyebildiği için bağ stereo değeri doğrudan karşılaştırılamadı (ilk biçim E/Z çevrilmesini kaçırdı). (2) Poz ağır atomlu ve sorgu yükleriyle yazılır; BENCH_F Boltz kolu da PoseBusters'a ağır atomlu poz vermişti (`legacy_kite/tools/bench_f/f3_rows_boltz.py:341-383`). (3) `ligand_plddt` belirteç düzeyinde (sorgu ligandında atom başına bir belirteç). (4) `result.json` her örnek için ölçütleri, süzgeç nedenini, ligand merkezinin kutuya uzaklığını (kristalsiz denetim), sabitleme tanısını ya da serbest kipte cep C-alfa RMSD'sini taşır.
- [ ] **Adım 1: Başarısız testler yaz:**
  - `test_stereo_filter_cases`: iki kiral merkezli ve bir E çift bağlı sentetik ligand için doğru poz kabul; tüm merkezleri ayna görüntüsü, tek merkezi ters ve E/Z çevrilmiş pozlar ilgili nedenle ret; stereosuz ligand kabul.
  - `test_connectivity_filter`: bir bağı 3 Å'a uzatılmış poz `"connectivity"` ile ret.
  - `test_rank_order`: bilinen değerlerle sıralama ve eşitlik kuralı.
  - `test_no_silent_fallback` (GPU değil, öznitelik sahte hata): çıkış kodu 5, `result.json` durum `E_FEATURIZE`, `poses.sdf` yok.
  - `test_cli_determinism` (GPU): 9PSQ, `pilot_v0_inpaint`, tohum 20261201, iki koşu: `poses.sdf` bayt olarak aynı. Aynı değilse DESIGN bölüm 5 gereği sapma büyüklüğü ve nedeni raporlanır; test belirlenimcilik ayarları (`torch.use_deterministic_algorithms` ve cuBLAS ayarı) denenmeden gevşetilmez.
- [ ] **Adım 2:** Modülleri yaz; testler geçer.
- [ ] **Adım 3: Commit.** `git add src/kite2/engine configs tests/engine docs && git commit -m "Plan 2 Görev 6: süzgeç, sıralama, çıktı ve tek görev CLI"`

### Görev 7: Tarama kipi

**Dosyalar:**
- Oluştur: `src/kite2/engine/screen.py`, `tests/engine/test_screen.py`, `tools/screen_throughput.py`
- Değiştir: `src/kite2/engine/cli.py` (`screen` alt komutu)
- Çıktı: `artifacts/<damga>_screen_throughput/`

**Arayüzler:**
- Üretir:
  - CLI `screen --receptor R --box B --ligands L.sdf|DIR --config C --seed S --out DIR`: model bir kez yüklenir; reseptör kurma ve protein belirteçlerinin kutuya uzaklıkları hedef başına bir kez hesaplanıp önbellekte tutulur; ligand başına yalnız ligand kurma, `select_tokens` (ucuz, ligandın belirteç ve atom sayısı sınırları etkilediği için her ligandda yeniden) ve çıkarım yapılır. Her ligand `DIR/<ligand_adı>/` altında tek görev kipiyle aynı çıktıyı alır. Bir ligandın hatası diğerlerini durdurmaz; özet `screen_summary.jsonl`.
  - v1'de ligandlar GPU'da tek tek (yığın boyu 1) işlenir. Birden çok ligandın aynı GPU yığınında (B > 1) işlenmesi bu planda yoktur (Boltz örnekleyicisi B = 1 varsayar, `boltz/model/modules/diffusionv2.py:351-353`); DESIGN bölüm 5'teki "GPU'ya toplu" ifadesinden sapma olarak kullanıcı onayına sunulur.

- [ ] **Adım 1: Başarısız GPU testi yaz** `test_screen_equals_single`: bir dev hedefi (9PSQ reseptörü ve kutusu) ve 3 ligand (9PSQ sorgusu ve iki başka dev vakasının `query.sdf`'i, yalnız teknik deneme): her ligand için `screen` top-1'i, aynı tohumla `dock` top-1'iyle bayt olarak aynı.
- [ ] **Adım 2:** `screen.py` yaz; test geçer.
- [ ] **Adım 3: Verim ölçümü** (betimleyici, kapı değil): 9PSQ hedefinde 50 dev `query.sdf`'i, `pilot_v0_inpaint`; saatte ligand, ligand başı süre ortancası, ilk ligand ile sonrakilerin farkı. Poz kalitesi bakılmaz.
- [ ] **Adım 4: Commit.** `git add src/kite2/engine tools/screen_throughput.py tests/engine docs && git commit -m "Plan 2 Görev 7: tarama kipi"`

### Görev 8: KITE2 değerlendirme ve zamanlama araçları; ara kapının dondurulması

**Dosyalar:**
- Oluştur: `src/kite2/eval/kite2_rows.py`, `src/kite2/eval/compare.py`, `tools/kite2_run.py`, `tools/dev_gate.py`, `tests/eval/test_kite2_rows.py`, `tests/eval/test_compare.py`, `tests/engine/test_run_harness.py`
- Çıktı: `artifacts/<damga>_dev_gate/protocol_freeze.json`

**Arayüzler:**
- Tüketir: `mapped_rmsd`, `PBChecker`, `load_rows`, `success_pb` (Plan 1 Görev 2); `legacy_kite/tools/bench_f/f3_analysis.py` (yalnız başvuru).
- Üretir:
  - `kite2_rows.evaluate(case_id, run_dir, seed, arm) -> BaselineRow`: `result.json` durumu; başarılıysa `poses.sdf` ilk kaydı için `mapped_rmsd` (`kristal_ligand.sdf`) ve `PBChecker.valid` (`reseptor_hazirlanmis.pdb`); eşleme hatası `E_MAPPING` ve başarısız. Çıktı `tum_gorevler.tsv` sütunları ve ek `wall_s`.
  - `compare.case_success(rows, ids, seeds) -> dict[str, float]` (vaka değeri tohum ortalaması; girdisi olmayan ya da satırı olmayan vaka 0); `compare.paired_bootstrap(a, b, ids, n=10000, seed=20261004) -> (diff, lo, hi)`, `f3_analysis.py` ile aynı yöntem.
  - `tools/kite2_run.py --ids FILE --config C --seed S --out DIR`: her görev için ayrı süreç (`cli dock`), sırayla, GPU'da tek işçi, 900 s zaman aşımı (aşan görev öldürülür ve `E_TIMEOUT`); `wall_s` süreç başlatmadan çıkışa (DESIGN G-HIZ tanımını kapsar, model yükleme dahil); başlangıç yükü ve 30 s aralıklı süreç izlemesi (adil hız v2 ve E3 düzeni). Ağır çıktılar `~/kite2_wsl/work/`, özet ve satırlar `artifacts/`.
  - `tools/dev_gate.py freeze --out DIR`: ara kapı (DESIGN bölüm 7 aşama 5) dondurması:
    - (a) Seçilen son ayarın dev 228 vakada üç tohumla (20261201 ile 20261203) başarı oranı (≤ 2 Å ve PB, vaka ortalaması, girdisi olmayan vakalar paydada başarısız) Vina'nın aynı vakalardaki nokta tahmininden yüksek. Vina nokta tahmini dondurmada `tum_gorevler.tsv` `vina` satırlarından hesaplanıp sayı olarak yazılır; GNINA değeri betimleyici olarak yanına.
    - (b) Aynı ayarla dev vakalarında görev başına uçtan uca süre ortancası < 30 s; dizüstü, `kite2_run.py` düzeni, tohum 20261201, girdisi olmayan vakalar zamanlamaya girmez.
    - Dondurma dosyası: kurallar, Vina ve GNINA dev değerleri, `dev_ids.txt` SHA256, değerlendirme ve koşucu dosyalarının SHA256'ları, eval ortamı freeze çıktısı.

- [ ] **Adım 1: Başarısız testler yaz:**
  - `test_compare_reproduces_frozen_analysis`: `paired_bootstrap` ve `case_success`, dondurulmuş `tum_gorevler.tsv` üzerinde `baselines/bench_f/analysis/` içindeki bir GNINA eksi Vina farkını ve güven aralığını aynen üretir (hangi satırın kullanılacağı `f3_analysis.py` okunarak testte sabitlenir).
  - `test_kite2_rows_on_fake_run`: sahte çıktı klasöründe `poses.sdf` ilk kaydı kristal ligandın kendisi iken RMSD < 1e-9 ve satır alanları doğru; `result.json` durumu `E_NO_VALID_SAMPLE` iken satır başarısız ve RMSD boş. (Bu test kristal ligandı değerlendirici içinde kullanır, motorda değil.)
  - `test_run_harness_timeout` (CPU, sahte komut): zaman aşımında süreç öldürülür, satır `E_TIMEOUT`.
- [ ] **Adım 2:** Araçları yaz; testler geçer.
- [ ] **Adım 3: Dondur.** `dev_gate.py freeze`; ardından commit (pilottan önce): `git add src/kite2/eval tools/kite2_run.py tools/dev_gate.py tests && git commit -m "Plan 2 Görev 8: KITE2 değerlendirme ve koşucu araçları, ara kapı dondurma"`. Dondurma dosyasının SHA256'sı STATE'e ve ADR-K2-6'ya.

### Görev 9: Geliştirme pilotu (uçtan uca entegrasyon; ayar seçimi yok)

**Dosyalar:**
- Oluştur: `tools/pilot_report.py`
- Çıktı: `artifacts/<damga>_pilot_v0/`

Amaç: hattın gerçek dev vakalarında çalıştığını, hata kodlarının ve sürelerin beklendiği gibi olduğunu görmek ve Plan 3 için ilk sayıları almak. Pilot sonucuna bakılarak bu planda hiçbir ayar seçilmez; ara kapı burada uygulanmaz.

- [ ] **Adım 1: Vakalar.** `random.Random(20261021).sample(dev_ids, 40)`; liste ve SHA256 koşudan önce `artifacts/<damga>_pilot_v0/ids.txt`'ye.
- [ ] **Adım 2: Koş** (arka planda, betik dosyasından, canlı süreç denetimiyle): `kite2_run.py` ile `pilot_v0_inpaint` ve `pilot_v0_free`, tohum 20261201, görev başına bir süreç.
- [ ] **Adım 3: Değerlendir** (eval_venv): `kite2_rows`; `pilot_report.py` raporu: başarı (≤ 2 Å ve PB), yalnız ≤ 2 Å, PB geçerlilik oranı, RMSD dağılımı, hata kodları, süzgeç ret nedenleri, `prot_x0_rmsd_A` dağılımı, süre ortancası ve aşama dökümü, belirteç sayısı; aynı 40 vakada Vina ve GNINA satırlarıyla eşleşik fark ve güven aralığı (betimleyici; 40 vakadan üstünlük iddiası yazılmaz).
- [ ] **Adım 4: Karar noktası.** Rapor STATE'e. İki kipten biri hattın bozuk olduğunu düşündüren bir örüntü gösterirse (örneğin çoğu görev hata kodlu, ya da ligandlar sistematik olarak kutu dışında) Plan 3'e geçilmez; neden incelenir ve kullanıcıyla tartışılır.
- [ ] **Adım 5: Commit.** `git add tools/pilot_report.py docs && git commit -m "Plan 2 Görev 9: geliştirme pilotu raporu"`

### Görev 10 (isteğe bağlı, kullanıcı kararı 21.10.2026): hızlandırılmış üçgen çekirdekleri

**Dosyalar:**
- Oluştur: `tools/wsl/setup_cueq.sh`, `tests/engine/test_kernels.py`
- Çıktı: `artifacts/<damga>_cueq_env/`, `artifacts/<damga>_kernels_check/`

- [ ] **Adım 1: Uyumluluk.** boltz 2.2.1'in `cuda` ekstrası ve torch 2.14.1+cu130 ile uyumlu `cuequivariance_torch` ve işlem paketi sürümleri belirlenir (yalnız halka açık paket sayfaları). Uyumlu bir tekerlek yoksa görev "uygulanamadı" olarak kapanır, STATE'e yazılır.
- [ ] **Adım 2: Onay.** Paket adları, sürümler ve indirme boyutu kullanıcıya sunulur; açık onay olmadan kurulmaz.
- [ ] **Adım 3:** Onaylanırsa `setup_cueq.sh` (yalnız `boltz_venv`, sabit sürümler, `uv pip install --no-deps`, freeze kaydı); `verify_boltz_base` yine geçer (Boltz kaynağı değişmez).
- [ ] **Adım 4: Eşdeğerlik ve hız** (dev, pilot vakalarından ilk 10, `pilot_v0_inpaint`, tohum 20261201): çekirdekli ve çekirdeksiz top-1 koordinat farkı (kristalsiz, iki tahmin birbirine karşı), süzgeç sonucu uyumu, gövde süresi ve uçtan uca süre. Benimseme kararı Plan 3'teki ayar seçimine bırakılır (DESIGN bölüm 5 kuralı).
- [ ] **Adım 5: Commit.** `git add tools/wsl/setup_cueq.sh tests/engine/test_kernels.py docs && git commit -m "Plan 2 Görev 10: üçgen çekirdekleri denetimi"`

## Uygulama durumu (21.10.2026)

- Görev 1 ile 8 tamam. Görev 9 koşuldu; karar noktasında Plan 3'e geçilmedi (iki hat hatası düzeltildi: SDF Kekulé yazımı, fosfat sözde kiraliteleri; bir yöntem açığı: pozların proteine fazla yakınlığı, PoseBusters `minimum_distance_to_protein`). Görev 10 kurulum düzeyinde kaldı (`pynvml` için ek onay). Ayrıntı `docs/STATE.md`.

## Görev sırası ve bağımlılıklar

1 → 2 → 3 → 4 → 5 → 6 → 7 ve 8 → 9. Görev 7 ve 8 birbirinden bağımsızdır. Görev 10, Görev 6'dan sonra herhangi bir anda yapılabilir; Görev 9'dan önce yapılırsa pilot çekirdeksiz koşar (pilot yapılandırması değişmez).

## Plan 2 sonrası

Görev 9 raporu hattın sağlıklı olduğunu gösterirse Plan 3 yazılır ve onaya sunulur: geliştirme diliminde ayar taraması (kırpma değerleri, `pocket_condition`, kip, geri dönüş, adım ve örnek sayısı, yönlendirme, sıralama ölçütü, çekirdekler, isteğe bağlı ChemPLP iyileştirmesi), DESIGN bölüm 5 seçim kuralı, son ayarın üç tohumla doğrulanması ve ara kapı, motor dondurma, dizüstü ile TRUBA farkı. Nihai koşu Plan 4'tür.
