# KITE2 Plan 4: öğrenilmiş poz sıralayıcı (TRUBA, MN5 öncesi)

Tarih: 22.10.2026. Durum: ONAYLANDI 22.10.2026 (ADR-K2-11). Görev 0 tamam (STATE), Görev 1 başladı.
Dayanak: Plan 3B sonuçları (`docs/STATE.md`), dev kapısı koşusu `artifacts/20261022T065252Z_dev_gate_kite2_v1`
(ilk tohum ara bakış: "≤ 2 Å ve PB" 0,487, aynı tohumda Vina 0,491, GNINA 0,526), ADR-K2-8 (poz üreticisi Boltz-2,
fiziksel puan yalnız son adım), ADR-K2-10 (nihai küme sıralayıcıdan sonraya ertelendi), ADR-K2-4 (TRUBA).

## Neden

- Darboğaz seçim: 60 vakalık ayar kümesinde 15 örneklik havuzda doğru poz vakaların yaklaşık %70'inde var, seçilen
  0,53 (Plan 3B). 10 örnek ve 30 adımda tavan dev kapısı koşusunun tanısıyla yeniden ölçülecek (Görev 0).
- Öğrenilmiş seçimin bu tür açığı kapattığı görüldü: KITE'de RMSD-Pred birleşik havuzda 0,446'dan 0,565'e
  (`legacy_kite/docs/REPORT_KITE_FINAL.md`); dev diliminde GNINA CNN havuz yeniden puanlaması 0,573, GNINA tek başına
  0,510 (ADR-K2-6 betimleyici oranlar).
- Sıralayıcı küçük bir modeldir; MN5'i beklemeden TRUBA A100 (16 GB) ve dizüstünde yapılabilir. Boltz-2 ince ayarı ve
  damıtma bu planın dışındadır (MN5, ayrı plan).

## Kısıtlar

- Plan 1, 2, 3 ve 3B kısıtları aynen. ADR-K2-8: aday havuzu yalnız Boltz örneklerinden ve onların F2c türevlerinden
  (cila, ters çevirme, çakışma giderme) oluşur; sıralayıcı yalnız bu havuzdan seçer, yeni poz üretmez.
- Boltz-2 ağırlıkları değişmez. Yeni olan tek öğrenilmiş bileşen sıralayıcıdır (DESIGN bölüm 5 "v1'de eğitim yok"
  maddesi onayla birlikte ADR-K2-11 olarak güncellenir).
- Eğitim verisi: yalnız PDBbind v2020.R1 (`../PDBbind v2020.R1/P-L.tar.gz`, 3,3 GB, yerel; bütün yapılar
  01.06.2023 öncesi) ve BENCH_F'in 1512 vakasına karşı sızıntı süzgeci (Görev 1). Dev ve nihai küme vakaları hiçbir
  biçimde eğitime girmez. Kristal ligand yalnız eğitim etiketi (RMSD) ve değerlendirmede kullanılır; motor girdisi
  olmaz.
- Dev dilimi yalnız önceden yazılmış az sayıda seçeneğin karşılaştırılmasında ve dondurulmuş dev kapısında (ADR-K2-6,
  eşikler aynen) kullanılır. Nihai küme bu planda açılmaz (ADR-K2-10).
- TRUBA: ADR-K2-4 koşulları (aynı kod, ağırlık, sabit sürümlü ortam; SHA256 makbuzu). Hız ölçümü yalnız dizüstünde.
- Yeni paket: MMseqs2 `18-8cc5c` (BENCH_F'te kullanılan sürüm; dizi benzerliği için) kullanıcı onayıyla, sabit sürüm,
  kurulum betiği üzerinden. Sıralayıcı için scikit-learn 1.6.1 (boltz_venv'de Boltz bağımlılığı olarak kurulu)
  kullanılır; başka öğrenme paketi eklenmez.

## Görevler

### Görev 0: Dev kapısı sonucu ve havuz tavanı (GPU yok)
- `kite2_v1` kapı sonucu STATE'e yazılır (geçse de geçmese de nihai küme koşulmaz, ADR-K2-10).
- Dev kapısı koşusunun üç tohumdaki `poses.sdf` havuzlarında (F2c havuzunun bütün adayları kayıtlı) tavan:
  süzgeçten geçen adaylar içinde en iyi RMSD ≤ 2 Å ve PB geçerli oranı; seçilenle fark. Sıralayıcının önündeki
  gerçek pay budur. Tavan seçilenden 5 puandan az yüksekse durulur ve kullanıcıyla konuşulur (sıralayıcı yetmez;
  sorun üretimdedir, MN5 ince ayarına öncelik).

### Görev 1: Eğitim kümesi ve sızıntı süzgeci (CPU)
- PDBbind v2020.R1 P-L arşivinden kompleksler; BENCH_F seçim ölçütlerinin eğitimde uygulanabilir olanları aynen:
  çözünürlük ≤ 2,5 Å, tek ligand, ligand ağır atom sayısı ve element süzgeci (DESIGN_F'teki eşiklerle).
- Sızıntı: her kompleks için BENCH_F'in 1512 vakasına en yüksek dizi kimliği (MMseqs2, %30 kimlik,
  `-c 0.5 --cov-mode 0`, DESIGN_F ile aynı) ve en yakın ligand ECFP4 Tanimoto. Katmanlar DESIGN_F tanımıyla.
  Varsayılan: "benzer" katmanı (dizi ≥ 0,30 ve Tanimoto ≥ 0,70) eğitimden çıkarılır (kullanıcı kararı K1).
- Hazırlık: BENCH_F girdileriyle aynı hat (`kite-judge 2.0.0 prepare`, `legacy_kite/tools/bench_f/f2_prep.py`).
  Eşdeğerlik: 20 BENCH_F dev vakası aynı hatla yeniden hazırlanır; dosyalar `data/bench_f/inputs` ile aynı olmalı
  (geçmezse durulur). Ölçüt (koşudan önce, 22.10.2026): `tools/prep_cases.py equiv`; `docking_girdileri` dosyaları
  bayt eşit, `prep.json` yalnız `seconds` ve `trace` dışında alan eşit (BENCH_F F2'de kullanıcı onaylı kapsamla aynı),
  `reseptor_hazirlanmis.pdb` yalnız OpenMM'in yazım tarihi satırı ("REMARK 1 CREATED WITH OPENMM 8.6.1, <tarih>")
  dışında bayt eşit, `kristal_ligand.sdf` bayt eşit. Vakalar: girdisi olan dev vakalarından kimlik sırasıyla ilk 20.
  Ortam: `tools/wsl/setup_prep_env.sh` (KITE `envs/prep.lock` sürümleri, kod `kite-judge-v2.0.0`).
- Çıktı: `artifacts/<damga>_train_set/` (kimlik listesi, sızıntı tablosu, SHA256 makbuzu), dondurulur.

### Görev 2: TRUBA ortamı ve eşdeğerlik
- boltz_venv'in TRUBA karşılığı (aynı sürümler; sürücü CUDA 13'ü desteklemiyorsa aynı PyTorch sürümünün CUDA 12
  derlemesi, kayıtlı sapma). Ağırlık önbelleği SHA256 ile.
- Eşdeğerlik (dondurulmuş ölçüt, koşudan önce): 20 dev vakası, tohum 20261201, `kite2_v1`. Farklı GPU mimarisinde
  bayt eşitliği beklenmez; ölçüt: top-1 RMSD farkı ≤ 0,5 Å en az 18/20 vakada ve başarı sınıflaması 20/20 aynı.
  Geçmezse TRUBA yalnız eğitim için kullanılır, havuz üretimi dizüstünde.
- Uygulama notu (22.10.2026, koşudan önce): TRUBA GPU'ları Tesla V100 16 GB (sm_70, sürücü 565.57, CUDA 12.7);
  A100 değil. CUDA 13 ve cuEquivariance çekirdekleri kullanılamaz: `torch==2.14.1+cu126`, TRUBA koşuları
  `configs/kite2_v1_nokernels.json` (`kite2_v1` ile tek fark `use_kernels: false`). Karşılaştırma referansı dizüstü
  dev kapısı koşusunun tohum 20261201 satırları (`artifacts/20261022T065252Z_dev_gate_kite2_v1/report_s20261201`,
  çekirdekli). Vakalar `configs/truba_equiv20_ids.txt` (Görev 1 hazırlık eşdeğerliğiyle aynı 20). Ölçüt aynen.
  Kurulum `tools/truba/setup_truba_env.sh`, aktarım `tools/truba/sync_to_truba.sh`, iş `tools/truba/equiv20.slurm`.

### Görev 3: Havuz üretimi ve öznitelik kaydı
- Motor, F2c havuzunun her adayı için öznitelikleri `features.jsonl` olarak yazar (yeni çıktı; sıralama
  değişmez, mevcut testler aynen geçmeli): ChemPLP terimleri ayrı ayrı (cila sonrası), ChemPLP toplamı ve havuz içi
  sırası, aday türü (örnek, cilalı, ters çevrilmiş, çakışma giderilmiş), Boltz güven ölçüleri (ligand pLDDT, iPTM,
  ligand iPTM, karmaşık pLDDT, güven puanı), PB'ye yakın geometri denetimleri, havuz uzlaşısı (adayın havuzdaki
  diğer adaylara 2 Å içindeki oranı) ve ligand başına Boltz gövde temsilinin havuzlanmış özeti (Görev 4 L2 için).
- PDBbind eğitim kümesinde `kite2_v1` ile iki tohum (20261101, 20261102; dev ve nihai tohumlarından ayrı).
  TRUBA iş dizisi; tahmini 10-12 bin kompleks x 2 tohum, A100'de görev başına 15-20 s ile yaklaşık 100 GPU-saat.
- Etiket: her adayın kristal ligandına RMSD'si (değerlendirme koduyla aynı yol, `kite2.eval`) ve PB geçerliliği.

### Görev 4: Sıralayıcı eğitimi (CPU veya tek GPU)
- Önceden yazılmış iki seçenek (yalnız bunlar):
  - L1: tablo öznitelikleri (gövde temsili hariç) üzerinde gradyan artırmalı ağaç (scikit-learn
    `HistGradientBoostingClassifier`), hedef "RMSD ≤ 2 Å ve PB geçerli".
  - L2: L1 öznitelikleri ve gövde temsili özeti üzerinde küçük çok katmanlı ağ (scikit-learn `MLPClassifier`), aynı
    hedef.
- Model seçimi ve hiperparametreler yalnız eğitim kümesinde, MMseqs2 kümelerine göre gruplu 5 katlı çapraz
  doğrulamayla; ölçüt: kompleks başına top-1 başarı. Dev dilimi bu adımda kullanılmaz.
- Çıktı: model dosyası, SHA256, öznitelik listesi, CV raporu.

### Görev 5: Dev karşılaştırması ve motora bağlama
- Çevrimdışı (GPU yok): dev kapısı koşusunun tohum 20261201 havuzlarında L1, L2 ve bugünkü F2c seçimi; "≤ 2 Å ve
  PB", eşleşik bootstrap. Tek bakış; daha iyi olan seçilir (eşitlikte L1, daha basit). Hiçbiri F2c'yi geçmezse
  durulur ve kullanıcıyla konuşulur.
- Seçilen sıralayıcı `EngineConfig.rescore = "learned"` olarak motora bağlanır (model SHA256'sı yapılandırmada);
  birim, GPU duman ve belirlenimcilik testleri. Süre bütçesi: sıralayıcı görev başına < 1 s.

### Görev 6: Dev kapısı (ADR-K2-6, aynen)
- `configs/kite2_v2.json`; 228 dev vakası, tohumlar 20261201/02/03, dizüstünde; `tools/dev_gate.py check` ve
  aynı girdilerle `tools/dev_gate_exact.py` (ADR-K2-11; karar `pass_exact`, beraberlik geçmez). Geçerse motor dondurulur ve nihai küme planı (DESIGN bölüm 6 kapıları, bir kez) ayrı onaya sunulur. Geçmezse
  durulur.

## Kullanıcı kararları

- Plan onayı ve kapı (a) tam sayı denetimi: KARAR 22.10.2026 "evet, plan 4'ü onaylıyorum, tam sayı denetimi de
  eklensin" (ADR-K2-11).

- K1 sızıntı süzgecinin sertliği: KARAR 22.10.2026 "varsayılan süzgeç olsun": BENCH_F'e karşı "benzer" katmanı
  (dizi ≥ 0,30 ve Tanimoto ≥ 0,70) eğitimden çıkarılır.
- K2 MMseqs2 `18-8cc5c` kurulumu (WSL ve TRUBA): KARAR 22.10.2026 "mmseqs kurulumunu onaylıyorum". İkili:
  GitHub soedinglab/MMseqs2 sürüm `18-8cc5c`, `mmseqs-linux-avx2.tar.gz` (17.375.777 bayt); indirme ayrıca dosya
  adı ve boyutuyla onaylandı (22.10.2026); kuruldu: `tools/wsl/setup_mmseqs.sh`, `~/kite2_wsl/bin/mmseqs-18-8cc5c/`,
  SHA256 bd9b0234da5949ad528d5b5f9ea4cda9c1e23dce14b46c0791d4d919a76e61ce, `mmseqs version` 8cc5ce36.
- K3 PDBbind kullanım koşulları akademik araştırma içindir; yayında atıf ve sürüm belirtilir.

## Takvim (tahmin)

Görev 0 ve 1: 1 hafta. Görev 2: 1 hafta (TRUBA kuyruğuna bağlı). Görev 3: 1-2 hafta. Görev 4 ve 5: 1-2 hafta.
Görev 6: 1 gün koşu. Toplam 5-6 hafta; MN5 dönemi (Aralık 2026) başlamadan bitirilmesi hedeflenir.

## Riskler

- Tavan beklenenden düşükse (10 örnek, 30 adım) sıralayıcının kazancı sınırlı kalır; Görev 0 bunu baştan ölçer.
- PDBbind (2019 öncesi, çoğu tek ligandlı ve iyi çözünürlüklü) ile BENCH_F (2023 sonrası) arasında dağılım farkı;
  öğrenilmiş puanlayıcılar yeni hedeflere zor genelleyebilir. Sızıntı katmanlarına göre dev sonuçları ayrı raporlanır.
- Dev dilimi birden çok sürümde kullanılıyor (ADR-K2-10); dev kazancı iyimser okunur, iddia yalnız nihai kümeden.
- TRUBA eşdeğerliği geçmezse havuz üretimi dizüstüne kalır (yaklaşık 2 x 12 bin x 30 s = 200 saat; tek tohuma
  düşürülebilir).
