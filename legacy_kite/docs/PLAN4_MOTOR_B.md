# KITE Plan 4: motor B (skor ve sıralama döngüsü) uygulama planı

> **Ajanlar için:** GEREKLİ ALT BECERİ: superpowers:subagent-driven-development (önerilen) ya da superpowers:executing-plans. Adımlar `- [ ]` ile izlenir.

**Hedef:** Motor A'nın aramasını koruyup skor ve sıralamayı birincil kaynaklı müdahalelerle iyileştirerek KITE'yi tek başına Vina düzeyine getirmek ve bunu dondurulmuş kapılarla (B-tune, B2, B3) sınamak.

**Mimari:** Bütün müdahaleler tek bir `ScoreConfig` nesnesiyle açılır; varsayılanı motor A'dır ve motor A çıktısı bit düzeyinde aynı kalır. Geliştirme `tune` kümesinin sabit poz kütüphanesinde yapılır (cila türü, torsiyon kaynağı, son sıralama ağırlıkları); seçilen yapılandırma tam docking ile `tune`'da, sonra kilitli `val`'da bir kez sınanır. GA ve cila her zaman ChemPLP ile çalışır (torsiyon kaynağı yapılandırmaya göre); ek terimler ve ayarlı ağırlıklar yalnız son sıralamaya girer.

**Teknoloji:** Python 3.13 (`~/kite_wsl`), NumPy, SciPy, RDKit 2025.9.4, Numba; yeni: AIMNet2 (`aimnet==0.2.0`) ve CPU PyTorch (`torch==2.14.1+cpu`), `tools/wsl/setup_aimnet.sh` ile (kullanıcı onayı 05.10.2026; mevcut paket sürümleri değişmez).

**Tasarım belgesi:** `docs/DESIGN_B.md` (kullanıcı onayı 05.10.2026; literatür taraması sonrası değişiklikler onaylı, `docs/LITSCAN_MOTOR_B.md`). Bu plan onu uygular; yürütücüler ikisini birlikte okur. Yürütme yöntemi: görev başına alt ajan (kullanıcı kararı 05.10.2026).

## Genel Kısıtlar

- `AGENTS.md` ve Plan 1 ila 3 genel kısıtları aynen: `data/`, `baselines/`, `literature/`, `third_party/`, `legacy_reference/` salt okunur; çıktılar yalnız `artifacts/<UTC damga>_<ad>/`; test kümesi kilitli; kristal koordinat hiçbir pozun başlangıcı olamaz; RMSD graf/stereo eşlemeli, reseptör çerçevesinde, fitsiz, başarısızlıklar paydada.
- Birincil kaynakta olmayan her değer `# SOURCE_GAP:` ile işaretlenir; tahminle doldurulmaz. GOLD/PLANTS kodu veya adı kullanılmaz. Em-dash yok.
- Komutlar WSL iş kuyruğuyla (etkin çalıştırıcı klasörü: `alive` dosyası taze olan en son `artifacts/<UTC>_runner/`; `queue/NNN_ad.sh`, ilk satır `# KITE-JOB`, atomik `mv`); Cowork kabuğunda git yalnız `GIT_OPTIONAL_LOCKS=0` ile ve yalnız okuma.
- Motor A kodu davranışça değişmez: `ScoreConfig.motor_a()` ile `dock` çıktısı K3 dondurmasındaki parmak iziyle aynı olmalı (`tools/kite_fingerprint.py`). K3 ve K4 araçları (`tools/kite_dev.py`, `tools/kite_k4.py`) değişmez.
- `val` kimlikleri yalnız B3 kapı aracında açılır; yeni geliştirme araçları ve `DockProblem.from_case` onları reddeder (`E_LOCKED`).
- Bölme tohumu 20261006; ağırlık ayarı kat tohumu 20261007; B3 bootstrap tohumu 20261008; tohumlar 20260926/27/28.
- Değişken menüsü en çok 12; dondurulduktan sonra değişmez; bağlı kaynak eksikse değişken çıkar, yerine yenisi eklenmez.
- Her görev sonunda: tüm testler kuyrukta, yerel commit, `docs/STATE.md` (komutlar, çıkış kodları, test sayıları, sınırlar, sıradaki iş).

## Kaynaktan sabitlenen değerler (05.10.2026 okuması)

- Tripos 5.2 torsiyon (Clark 1989, s. 991 ila 992, Tablo V ve dipnotu): `E = k * (1 + (s/|s|) * cos(|s| * θ))`, k kcal/mol, her bağlı i-j-k-l dörtlüsü katkı verir; dış atomlarda tam eşleşme yoksa joker (`*`) satırı; iç iki atom için satır yoksa k = 0,2, s = 3 (kaynakta yazılı, SOURCE_GAP değil). Bağ türleri 1, 2, 3, ar, am.
- Sybyl atom tipleme kuralları (hangi N'nin N.am, N.pl3 olduğu vb.) Tablo I'de yalnız ad ve geometri olarak var; atama algoritması kaynakta yok: `SOURCE_GAP`.
- AutoDock4 desolvasyon (Huey 2007, s. 1146 ila 1147): ligand-protein çiftleri üzerinden `Σ (S_i V_j + S_j V_i) exp(-r_ij² / (2σ²))`, σ = 3,5 Å; `S_i = ASP_i + QASP * |q_i|`, QASP = 0,01097; Tablo 1 ASP: C -0,00143, A -0,00052, N -0,00162, O -0,00251, H 0,00051, S -0,00214; diğer tipler için ASP = altı tipin ortalaması; hacim = temas yarıçaplı küre (C/A 2,00, N 1,75, O 1,60, S 2,00 Å). H ve diğer tiplerin yarıçapı kaynakta yok: `SOURCE_GAP`, bu atomlar hacim tarafında (V) katkı vermez, S tarafında verir.
- AutoDock4 elektrostatik: Huey 2007 yalnız "AutoDock3 ile aynı perdelenmiş Coulomb" der, ε(r) biçimini vermez. Biçim Mehler ve Solmajer 1991'dedir; sabitler (A, λ, k, ε0) hakemli kaynakta (Mehler ve Solmajer 1991 ya da Morris 1998) basılı bulunursa V6 menüde kalır, bulunmazsa terim ve V6 çıkar (Görev 5b). AutoDock 3.0.5 kullanıcı kılavuzu hakemsizdir, tek başına kaynak sayılmaz.
- Küresel gerilim (Gu 2021; StrainRelief 2025): `strain = E(gevşetilmiş poz) - min E(20 gevşetilmiş serbest konformer)`; konformerler RDKit ETKDGv3, tohum 20261009; gevşetme: poz için en çok 50, konformerler için en çok 500 küçültme adımı (`SOURCE_GAP`: kaynak "gevşek küçültme" der, adım sayısı vermez). Enerji modeli `mmff` (RDKit MMFF94) ya da `aimnet2` (toplam yük formal yüklerin toplamı; model ağırlık dosyasının SHA256'sı kodda sabit).
- ETKDG CSD torsiyonları (Riniker ve Landrum 2015; Wang ve ark. 2020): RDKit'in deneysel torsiyon tercihleri; biçim `E = Σ_k V_k (1 + s_k cos(kφ))`, k = 1..6 (uygulayıcı RDKit API'sinden ve kaynak PDF'ten doğrular; doğrulanamazsa V10 çıkar).
- MMFF94 (Halgren 1996 bölüm I) işlevsel biçim; parametreler bölüm II ile V'te, klasörde yok: RDKit uygulaması, `SOURCE_GAP`.

## İnceleme Odağı

1. `val` kimliğinin bir geliştirme aracına dolaylı yoldan girmesi (örneğin `dev_ids` fixture'ı, K3 `runs/` klasörü): araçlar kimlik listesini kendi süzer; testle sınanır (Görev 1, `test_new_tools_refuse_val`).
2. Sybyl tiplemesi tanımadığı bir atomla karşılaşınca sessizce yanlış tip vermesi: tanınmayan durum `E_SYBYL_TYPE` hatası olur, varsayılan tip yok (Görev 3, `test_sybyl_unknown_raises`).
3. Ek terim bir vakada tanımsız (yükü eksik PDBQT, bilinmeyen AD tipi): o vaka-tohum hata olur ve paydada kalır, terim sıfır sayılmaz (Görev 5, `test_desolv_missing_charge_raises`).
4. Ağırlık ayarında bir katta hiç doğru poz yoksa (çift yok): o kat kayıp hesabından düşmez, kayıtta sayılır; kat dışı değerlendirmede o vaka-tohumlar başarısız sayılır (Görev 7, `test_fit_fold_without_pairs`).
5. Kesin cila sonucunun sonlu olmaması ya da bütçe dolması: aday düşmez, `hit_budget` ve sonlu olmayan sayısı kaydedilir, kümeleme sonlu olmayanı dışarıda bırakır (motor A ile aynı kural) (Görev 4, `test_exact_polish_nonfinite`).

---

### Görev 1: Bölme ve `val` kilidi

**Dosyalar:** Oluştur `tools/kite_split.py`, `splits/motorB/` (git içinde: `tune_ids.txt`, `val_ids.txt`, `split.json`), `tests/test_kite_split.py`. Değiştir `src/kitedock/evalkit.py` (`IDS`, `load_ids`, `refuse_locked`), `src/kitedock/dock.py` (`_refuse_test` yerine `evalkit.refuse_locked`), `tests/conftest.py` (`tune_ids` fixture'ı).

**Arayüzler:**
- Üretir: `kite_split.n_rot(case) -> int` (sorgu `query.pdbqt` BRANCH sayısı); `kite_split.make_split(ids: list[str], nrot: dict[str, int], seed=20261006, n_val=62) -> tuple[list[str], list[str]]`; `evalkit.load_ids("tune" | "val")` (`split.json` SHA256 denetimiyle); `evalkit.refuse_locked(ident: str, allow_val: bool = False) -> None` (`KiteError("E_LOCKED")`); `DockProblem.from_case(case, cache_dir=..., allow_val=False)`.

- [ ] Adım 1: Testler: `test_make_split_strata` (katmanlar 0-3, 4-7, 8-11, 12+; her katmanda `val` = taban(n/3), toplam 62'ye kesirli payı en büyük katmanlardan, eşitlikte katman sırası; aynı tohumla aynı çıktı; `tune ∪ val = dev`, kesişim boş), `test_load_ids_val_sha` (bozulan liste `ValueError`), `test_refuse_locked` (test ve val kimliği `E_LOCKED`, `allow_val=True` yalnız val'ı açar, test hiçbir zaman), `test_dock_refuses_val`, `test_new_tools_refuse_val` (Görev 6, 7, 9 araçlarının giriş noktaları; görevleri geldikçe bu teste eklenir).
- [ ] Adım 2: RED (kuyruk): `pytest tests/test_kite_split.py -q` beklenen: toplama hatası.
- [ ] Adım 3: Uygula. `kite_split.py run` bir kez çalışır, `splits/motorB/` varsa reddeder; `split.json`: tohum, katman sınırları, katman sayıları, iki listenin SHA256'sı, dev listesinin SHA256'sı, git HEAD.
- [ ] Adım 4: GREEN ve tüm testler (kuyruk); ardından `kite_split.py run` (kuyruk, bir kez); çıktıdaki katman sayıları STATE'e.
- [ ] Adım 5: Commit (`splits/motorB/` dahil).

### Görev 2: `ScoreConfig` ve motor A özdeşliği

**Dosyalar:** Oluştur `src/kitedock/scoreconfig.py`, `tests/test_scoreconfig.py`. Değiştir `src/kitedock/reference.py`, `src/kitedock/fastscore.py`, `src/kitedock/torsion.py`, `src/kitedock/dock.py`, `tools/kite_dock.py` (`--score-config <json>`).

**Arayüzler:**
- Üretir: `ScoreConfig` (dondurulmuş dataclass): `torsion: str = "mmff"` (`"mmff" | "tripos" | "etkdg"`), `polish: str = "grid"` (`"grid" | "exact"`), `polish_evals: int = 5000`, `rank_weights: dict[str, float] | None = None` (None: ChemPLP terimlerinin toplamı, motor A), `extra_terms: tuple[str, ...] = ()` (`"strain_mmff"`, `"strain_aimnet2"`, `"desolv"`, `"elec"`); `ScoreConfig.motor_a()`, `to_dict()`, `from_dict(d)`, `digest() -> str` (sıralı JSON'un SHA256'sının ilk 16'sı). `ReferenceScorer(rec, lig, box, weights=P.M5, torsion="mmff")`, `GridScorer(..., torsion="mmff")`, `torsion.build_table(lig, source="mmff")`. `dock(case, seed, n_runs, *, polish_evals, workers, cfg, cache_dir, score_cfg=None)`: `score_cfg` None ise motor A; `polish_evals` argümanı `score_cfg.polish_evals` ile çelişirse `ValueError`.
- Izgara önbellek anahtarı torsiyon kaynağını içerir (torsiyon ızgarada değilse anahtar değişmez; uygulayıcı `GridScorer` önbellek anahtarını okuyup karar verir ve testte gösterir).

- [ ] Adım 1: Testler: `test_motor_a_fingerprint` (`tools/kite_fingerprint.py`'nin K3 dondurmasındaki GA ve dock parmak izleri `score_cfg=None` ve `ScoreConfig.motor_a()` ile aynı), `test_scoreconfig_roundtrip`, `test_scoreconfig_rejects_unknown` (bilinmeyen alan ya da değer `ValueError`).
- [ ] Adım 2: RED. Adım 3: Uygula (yalnız parametre geçirme; yeni davranış Görev 3 ve 4'te). Adım 4: GREEN ve tüm testler. Adım 5: Commit.

### Görev 3: Tripos 5.2 torsiyon terimi

**Dosyalar:** Oluştur `src/kitedock/tripos.py`, `src/kitedock/data/tripos52_torsions.json`, `tests/test_tripos.py`. Değiştir `src/kitedock/torsion.py` (`source="tripos"` dalı).

**Arayüzler:**
- Üretir: `tripos.sybyl_types(mol) -> list[str]` (Tablo I adları: `C.1 C.2 C.3 C.ar N.1 N.2 N.3 N.4 N.am N.ar N.pl3 O.2 O.3 S.2 S.3 S.O S.O2 P.3 H F Cl Br I`); `tripos.bond_type(mol, j, k) -> str` (`"1" "2" "3" "ar" "am"`); `tripos.torsion_params(ti, tj, tk, tl, btype) -> tuple[float, int, str]` (k, s, eşleşme türü `"exact" | "wild" | "default"`; dörtlü iki yönde de aranır, i-j-k-l ve l-k-j-i); `torsion.build_table(lig, source="tripos")` aynı (n_t, 360) biçiminde, `tors_heavy` False satırları sıfır (Korb denklem 9), her dörtlü katkı verir.
- Tablo V `data/tripos52_torsions.json` içine satır satır yazılır (her satırda sayfa ve satır numarası); OCR değil, PDF sayfa görüntüsünden elle; bağımsız inceleyici satırları PDF'le tek tek karşılaştırır.
- Sybyl tipleme kuralları RDKit hibritleşme, aromatiklik, komşuluk ve formal yükten türetilir; her kural `# SOURCE_GAP: Tablo I yalnız tip adını verir; atama kuralı bizim` ile işaretlenir. Amid N: karbonil C'ye bağlı N (`N.am`); bağ türü `am` C(=O)-N bağı. Tanınmayan durum `KiteError("E_SYBYL_TYPE")`.

- [ ] Adım 1: Testler: `test_tripos_formula` (s = -2, k = 12,5, θ = 0 ve 90° için elle değer: 0 ve 25), `test_tripos_lookup_exact_wild_default` (Tablo V'ten üç örnek: `C.2 C.3 C.3 C.2` tam eşleşme 0,04/3; `* C.ar C.ar *` ar 2,0/-2; iç çift olmayan `S.O2 S.3` için 0,2/3 default), `test_sybyl_small_molecules` (asetamid, anilin, piridin, etanol, metilamonyum, dimetil sülfon için beklenen tipler), `test_sybyl_unknown_raises`, `test_tripos_table_matches_json` (JSON satır sayısı 76: s. 991'de 64, s. 992'de 12; ilk satır `* C.1 C.1 *` 3/0/1, son satır `C.2 C.2 C.3 C.3` 1/0,126/-3), `test_build_table_tripos_dev` (5 `tune` vakasında tablo sonlu, `tors_heavy` False satırlar sıfır).
- [ ] Adım 2: RED. Adım 3: Uygula. Adım 4: GREEN ve tüm testler; `tune` vakalarında `default` eşleşme oranı ve `E_SYBYL_TYPE` sayısı betimleyici olarak STATE'e (bu sayı kapı değil; yüksekse kullanıcıya bildirilir). Adım 5: Bağımsız inceleme (Tablo V transkripsiyonu ve tipleme kuralları). Adım 6: Commit.

### Görev 3b: ETKDG CSD torsiyon seçeneği

**Dosyalar:** Değiştir `src/kitedock/torsion.py` (`source="etkdg"`), test `tests/test_torsion_etkdg.py`.

**Arayüzler:**
- Üretir: `torsion.build_table(lig, source="etkdg")` aynı (n_t, 360) biçiminde; her dönebilen bağ için RDKit'in eşleşen deneysel torsiyon desenleri; eşleşme yoksa satır sıfır ve sayısı kayda geçer (`SOURCE_GAP` değil, kaynakta terim yok demek).
- Kaynak: `literature/riniker2015_etkdg_jcim.pdf`, `literature/wang2020_etkdg_rings_jcim.pdf` (kullanıcı ekler). PDF yoksa görev başlamaz.

- [ ] Adım 1: Testler: `test_etkdg_formula` (bir desende V ve s değerlerinden elle değer), `test_etkdg_table_dev` (5 `tune` vakasında sonlu tablo, eşleşmeyen bağ oranı kayıtta), `test_etkdg_matches_rdkit` (RDKit'in kendi torsiyon enerjisiyle aynı dörtlüde 1e-9).
- [ ] Adım 2: RED. Adım 3: Uygula. Adım 4: GREEN ve tüm testler. Adım 5: Commit.

### Görev 4: Kesin skorla cila ve bütçe kalibrasyonu

**Dosyalar:** Değiştir `src/kitedock/dock.py` (`finish_candidate` cila dalı), `src/kitedock/local.py` (gerekirse yalnız sonlu olmayan değer kaydı), `tools/kite_b.py` (yeni; bu görevde `calibrate-exact` alt komutu). Test `tests/test_exact_polish.py`.

**Arayüzler:**
- Tüketir: `ScoreConfig.polish`, `local.refine_pose(lig, scorer, rotvec, trans, tors, max_evals, tol, restarts)` (kesin `ReferenceScorer` ile).
- Üretir: `finish_candidate(problem, rotvec, trans, tors, polish_evals, polish="grid")` aynı dict anahtarlarıyla; `kite_b.py calibrate-exact --out artifacts --split splits/motorB` (`tune[::4]` vakaları, tohum 20260926, 10 koşu, bütçeler 1000, 2000, 5000, 20000; kural: bütçeye takılan oranı <= 0,20 olan en küçük bütçe; hiçbiri değilse 20000 ve uyarı).

- [ ] Adım 1: Testler: `test_exact_polish_improves_exact` (aynı başlangıçtan kesin cila sonrası kesin skor <= ızgara cilası sonrası kesin skor, 3 `tune` vakasında en az çoğunlukta; kesin eşitsizlik iddiası yok, kayıt), `test_exact_polish_nonfinite`, `test_polish_grid_unchanged` (motor A parmak izi).
- [ ] Adım 2: RED. Adım 3: Uygula. Adım 4: GREEN ve tüm testler; `calibrate-exact` koşusu (kuyruk) ve seçilen bütçe STATE'e; vaka başına süre ortancası da (B2 riski için erken işaret). Adım 5: Commit.

### Görev 4b: Numba ile hızlandırılmış kesin skor (kullanıcı kararı 05.10.2026)

Gerekçe: Görev 4 ölçümü, saf Python `ReferenceScorer` ile bir kesin değerlendirme 5,7 ms; 5000 bütçeli kesin cila vaka başına saatler sürer ve B2 hız kapısını (vaka ortancası <= 15,45 s) geçemez. Kullanıcı Numba ile hızlandırmayı seçti.

**Dosyalar:** Oluştur `src/kitedock/fastexact.py`, `tests/test_fastexact.py`. Değiştir `src/kitedock/fastlocal.py` (kesin kernel ile Nelder-Mead), `src/kitedock/dock.py` (`polish="exact"` hızlı yola), `tools/kite_b.py` (`calibrate-exact` hızlı yolu kullanır).

**Arayüzler:**
- Üretir: `fastexact.ExactFastScorer(rec, lig, box, weights=P.M5, torsion="mmff")`: `.terms(xyz) -> dict` (anahtarlar `ReferenceScorer.terms` ile aynı), `.score(xyz) -> float`, `.n_evals`; Numba `njit(cache=True)` çekirdekleri; PLP ve itici terim ızgarasız, protein atomları için hücre listesi (hücre boyu en büyük kesim mesafesi; kesim değerleri `params.py`'den, yeni sabit yok); H-bağı, metal, çakışma, torsiyon ve c_site `fastscore` çekirdekleriyle aynı mantık. `fastlocal.refine_pose_exact(builder, scorer, rotvec, trans, tors, max_evals, tol, restarts)` `refine_pose_fast` ile aynı dönüş ve aynı NM ayarları.
- Doğruluk sözleşmesi: her terim ve toplam, `ReferenceScorer` ile mutlak 1e-8 içinde (toplama sırası farkı); motor A (ızgara) yolu bit düzeyinde aynı kalır.

- [ ] Adım 1: Testler: `test_fastexact_matches_reference` (5 `tune` vakası, her vakada K3 pozları ve kütüphane dışı rastgele bozulmuş pozlar dahil en az 50 poz, tüm terimler 1e-8; üç torsiyon kaynağıyla), `test_fastexact_outside_box` (kutu dışı atomlar ve c_site), `test_refine_pose_exact_matches_python` (aynı başlangıçtan Python `local.refine_pose` + `ReferenceScorer` ile aynı son skor 1e-8 ve aynı değerlendirme sayısı; kayan nokta farkı NM yolunu ayırırsa bu test yalnız son skorun Python yolundan kötü olmadığını ve farkın kayda geçtiğini doğrular, karar raporda), `test_fastexact_speed` (ölçüm, kapı değil: değerlendirme başına süre kayda geçer), motor A parmak izi testi değişmeden geçer.
- [ ] Adım 2: RED. Adım 3: Uygula. Adım 4: GREEN ve tüm testler.
- [ ] Adım 5: `calibrate-exact` hızlı yolla bir kez (Görev 4'ün kesilen yavaş koşusu `artifacts/20261005T105326Z_calib_exact` kesildi olarak kaydedilir, sonucu kullanılmaz); seçilen bütçe ve vaka başına cila süresi ortancası STATE'e; kaba B2 öngörüsü (20 değil 10 koşu, 4 işçi) betimleyici olarak.
- [ ] Adım 6: Commit.

### Görev 5: Ek terimler (MMFF94 gerilim, AD4 desolvasyon)

**Dosyalar:** Oluştur `src/kitedock/extra_terms.py`, `src/kitedock/data/ad4_desolv_huey2007.json` (Tablo 1, QASP, σ, yarıçaplar; sayfa numaralarıyla), `tests/test_extra_terms.py`.

**Arayüzler:**
- Üretir: `extra_terms.EnergyModel` (`"mmff" | "aimnet2"`; `energy(mol, xyz) -> float` kcal/mol, `relax(mol, xyz, max_steps) -> (xyz, float)`); `extra_terms.reference_energy(lig, model, n_conf=20, seed=20261009) -> float` (`~/kite_wsl/cache/strain/<ligand SHA>_<model>.json` önbelleği); `extra_terms.strain(lig, xyz, model) -> float` (küresel tanım, bölüm "Kaynaktan sabitlenen değerler"; küçültme hatası ya da yakınsamama `KiteError("E_STRAIN")`). AIMNet2 ağırlıkları ilk kullanımda indirilmez: `tools/wsl/setup_aimnet.sh` sonrasında bir kez indirilip SHA256'sı kodda sabitlenir; uyuşmazlık `KiteError("E_AIMNET_WEIGHTS")`. AIMNet2 gradyanı torch autograd ile, küçültme `scipy.optimize.minimize(method="L-BFGS-B")` ile (ASE gerekmez). `extra_terms.Desolvation(rec, lig)` kurucusu ligand ve reseptör PDBQT AD tiplerini ve kısmi yüklerini okur, `.value(xyz) -> float`; tip eşleme: C→C, A→A, N ve NA→N, OA→O, HD→H, S ve SA→S, diğerleri ortalama ASP ve hacimsiz (`SOURCE_GAP`); `extra_terms.compute(names: tuple[str, ...], ctx, xyz) -> dict[str, float]`.

- [ ] Adım 1: Testler: `test_strain_global_nonneg` (iki modelde de küçük moleküllerde gerilim >= -0,1 kcal/mol; negatifse referans araması eksik demektir, kayda geçer), `test_strain_butane_eclipsed` (n-bütan tam örtüşmede gerilim > çapraz konformerde gerilim, iki modelde), `test_aimnet_charged` (asetat ve metilamonyum için sonlu enerji), `test_aimnet_weights_sha`, `test_desolv_pair_formula` (iki atomlu sentetik sistem: C ligand q = 0,1, O protein q = -0,4, r = 3 Å; elle hesaplanan değer), `test_desolv_missing_charge_raises`, `test_desolv_json_matches_source` (Tablo 1 değerleri ve QASP 0,01097, σ 3,5).
- [ ] Adım 2: RED. Adım 3: Uygula. Adım 4: GREEN ve tüm testler. Adım 5: Commit.

### Görev 5b: Elektrostatik (koşullu)

- [ ] Adım 0: `literature/mehler1991_dielectric_proteng.pdf` ve `literature/morris1998_autodock3_jcc.pdf` okunur. ε(r) biçimi ve A, λ, k, ε0 sabitleri ile ağırlık hakemli kaynakta basılı değilse görev atlanır, V6 menüden çıkar, STATE'e yazılır.
- [ ] Adım 1 (yalnız sabitler doğrulanırsa): `extra_terms.Electrostatics(rec, lig)`, `.value(xyz)`: ligand-protein çiftleri üzerinden `332.06363 * q_i q_j / (ε(r) r)` (dönüşüm sabiti kaynaktan doğrulanır; değilse `SOURCE_GAP`), kısmi yükler PDBQT'den. Testler: `test_elec_dielectric_values` (kaynaktaki tablo ya da formülden r = 1, 5, 10 Å için ε), `test_elec_pair`.
- [ ] Adım 2: RED, uygula, GREEN, tüm testler, commit.

### Görev 6: Poz kütüphanesi ve değişken değerlendirici

**Dosyalar:** Oluştur `tools/kite_lib.py`, `tests/test_kite_lib.py`.

**Arayüzler:**
- Tüketir: `evalkit.load_ids("tune")`, K3 çalışması `artifacts/20261004T202817Z_k3` (`runs/<id>/s<seed>/poses.pdbqt`), R05 havuz arşivi (`kite_dev._vina_texts`), `kite_k4.vina_full_model`, `ScoreConfig`, `extra_terms.compute`.
- Üretir: `kite_lib.py build --out artifacts` (kütüphane çalışması: her `tune` vaka-tohumu için 9 KITE ve 5 Vina başlangıç pozunun ligand parametreleri ve kaynağı; K3 ve havuz dosyalarının SHA256'ları); `kite_lib.py eval --lib <çalışma> --config <ScoreConfig json> --name Vk` (her poz için cila sonrası koordinatların RMSD'si, ChemPLP terim sözlüğü, ek terimler, süre; `results/<Vk>.jsonl`); `kite_lib.select(records, weights) -> dict` (birincil: yalnız 9 KITE pozu içinden top-1 başarı oranı; ikincil: 9 + 5 havuzunda top-1; tanı sınıfı ve tohum kırılımları).
- Sıralama puanı: `rank_weights` None ise ChemPLP terimlerinin toplamı (motor A sıralaması); değilse `Σ w_k * term_k` (ChemPLP terimleri ve ek terimler).

- [ ] Adım 1: Testler: `test_lib_refuses_val`, `test_lib_build_two_cases` (2 `tune` vakası, 1 tohum: 14 poz, RMSD'ler K3 ve K4 kayıtlarıyla 1e-6), `test_lib_eval_v0_matches_k3` (V0 ile birincil seçim K3 top-1 ile aynı vaka-tohum başarısını verir; V0'da cila yeniden uygulanmaz, K3 pozları olduğu gibi kullanılır), `test_select_rank_weights`.
- [ ] Adım 2: RED. Adım 3: Uygula. Adım 4: GREEN ve tüm testler. Adım 5: Commit.

### Görev 7: Ağırlık ayarı

**Dosyalar:** Oluştur `tools/kite_fit.py`, `tests/test_kite_fit.py`.

**Arayüzler:**
- Üretir: `kite_fit.fit(records, terms: list[str], base: dict[str, float], lam: float) -> dict[str, float]`; `kite_fit.cv(records, terms, base, seed=20261007, k=5, lams=(0.01, 0.1, 1.0, 10.0)) -> dict` (dış 5 kat vaka düzeyinde; iç 4 katla λ seçimi; kat dışı seçimlerden birincil oran; son ağırlıklar ve kendi uyum oranı).
- Kayıp: her vaka-tohumda RMSD <= 2 Å pozla > 2 Å poz çiftleri üzerinde `log(1 + exp(score_doğru - score_yanlış))` ortalaması (vaka-tohum başına eşit ağırlık). Parametreleme: ChemPLP terimi için `w_k = r_k * w_k^M5`, `r_k >= 0`, ceza `λ Σ (r_k - 1)²`; ek terim için `w_k >= 0`, ceza `λ Σ w_k²` (terimler ayar kümesindeki standart sapmaya bölünerek ölçeklenir, ölçek kayda geçer). Çözücü `scipy.optimize.minimize(method="L-BFGS-B")`, başlangıç M5 ve 0.

- [ ] Adım 1: Testler: `test_fit_recovers_synthetic` (sentetik terimlerden üretilmiş sıralamada doğru ağırlık oranları), `test_fit_nonnegative`, `test_cv_deterministic`, `test_fit_fold_without_pairs`, `test_fit_refuses_val`.
- [ ] Adım 2: RED. Adım 3: Uygula. Adım 4: GREEN ve tüm testler. Adım 5: Commit.

### Görev 8: Menü dondurma, kütüphane koşusu, motor B seçimi

**Dosyalar:** `tools/kite_lib.py` (`freeze`, `run-menu`, `choose` alt komutları), `tests/test_kite_lib.py`.

**Menü (kodlar sabit; V6 Görev 5b'ye, V10 Görev 3b'ye bağlı; bağlı görev atlanırsa değişken çıkar):**

| Kod | torsion | polish | rank_weights | extra_terms |
|---|---|---|---|---|
| V0 | mmff | (K3 pozları, cila yok) | None | () |
| V1 | tripos | grid | None | () |
| V2 | mmff | exact | None | () |
| V3 | tripos | exact | None | () |
| V4 | tripos | exact | M5 + ayarlı strain | (strain_mmff) |
| V5 | tripos | exact | M5 + ayarlı desolv | (desolv) |
| V7 | tripos | exact | M5 + ayarlı strain, desolv (+elec) | (strain_mmff, desolv, +elec) |
| V8 | tripos | exact | ayarlı ChemPLP | () |
| V9 | tripos | exact | ayarlı ChemPLP, strain, desolv (+elec) | (strain_mmff, desolv, +elec) |
| V6 | tripos | exact | M5 + ayarlı elec | (elec) |
| V10 | etkdg | exact | None | () |
| V11 | tripos | exact | V9 gibi, gerilim AIMNet2 | (strain_aimnet2, desolv, +elec) |

- Kütüphanede V1 ve V3'ün torsiyon kaynağı yalnız cila ve sıralamaya girer (GA'ya girmez); bu sınır kayda yazılır, asıl sınav B-tune.
- Seçim kuralı (dondurulur): birincil ölçütte (V4, V5, V7, V8, V9 için kat dışı) en yüksek değişken; eşitlikte daha az müdahale (torsiyon, cila, ağırlık, her ek terim birer sayılır); o da eşitse tablodaki sıra. V0 seçilirse motor B yoktur: dur ve tartış.

- [ ] Adım 1: Test `test_choose_rule` (sentetik sonuçlarla eşitlik kuralları; V0 seçilince `NoImprovement`).
- [ ] Adım 2: RED, uygula, GREEN, tüm testler, commit.
- [ ] Adım 3: `freeze` (menü, seçim kuralı, kütüphane SHA256'sı, araç SHA256'ları, kaynak özeti): dondurma metni kullanıcı onayına.
- [ ] Adım 4: `run-menu` (kuyruk; her değişken bir iş; başarısız değerlendirmeler dahil hepsi kayıtta), `choose` (bir kez). Sonuç ve seçilen yapılandırma STATE'e.

**Döngü kapanışı (06.10.2026, kullanıcı kararı):** Görev 8 sonrasında küme popülasyonu ve Vina hibrit sınamaları yapıldı; döngü rapor ile kapatıldı (`docs/REPORT_ENGINE_B.md`). Görev 9 ila 12 koşulmadı.

### Görev 9: Motor B docking yolu ve kapı araçları

**Dosyalar:** Değiştir `src/kitedock/dock.py` (son sıralama: `rank_weights` ve ek terimlerle `rank` puanı; kümeleme sırası bu puana göre; `run.json`'a `score_config` ve terim sözlüğü), `tools/kite_b.py` (`freeze-tune`, `run-tune`, `analyze-tune`, `speed`, `freeze-val`, `run-val`, `analyze-val`, `selftest`). Test `tests/test_kite_b.py`.

**Arayüzler:**
- Tüketir: Görev 8 seçimi (`ScoreConfig` JSON), `splits/motorB`, K3 çalışması (motor A değerleri), R05 havuzu (Vina değerleri), `kite_dev` yardımcıları (`_identity`, `_lock`, `_boot_ci`, `case_inputs`, `new_study`).
- Üretir: B-tune kuralı `K_B,tune > K_A,tune` (124 x 3); B2 kuralı vaka ortancası <= 15,45 s (`tune`, tohum 20260926, 10 koşu, 4 işçi, soğuk ızgara; K2 ile aynı ölçüm); B3 kuralları G1 `K_B >= V`, G2 `K_B - K_A` vaka eşleşik bootstrap (10000, tohum 20261008) %95 alt sınırı > 0; geçerlilik K3 ile aynı artı `val` listesi SHA256'sı ve `val` erişim kaydı (yalnız `run-val` yazar).
- `run-val` ve `analyze-val` yalnız `analyze-tune` GEÇTİ ve `speed` GEÇTİ kayıtlarıyla çalışır; `val` için `allow_val=True` yalnız burada.

- [ ] Adım 1: Testler: `test_motor_b_rank_order` (sentetik adaylarda kümeleme sırası `rank` puanına göre), `test_b_rules_integer_forms`, `test_b_val_requires_tune_and_speed`, `test_b_tamper` (K4 tamper testi gibi), `test_b_selftest` (2 `tune` vakası x 1 tohum uçtan uca, kapı değil), `test_new_tools_refuse_val` güncellemesi.
- [ ] Adım 2: RED, uygula, GREEN, tüm testler, commit.
- [ ] Adım 3: Bağımsız inceleme (Görev 2 ila 9 kodu ve B dondurma metinleri).

### Görev 10: B-tune ve B2 koşuları

- [ ] Adım 1: B-tune ve B2 dondurma metinleri kullanıcı onayına.
- [ ] Adım 2: `freeze-tune`, `run-tune`, `analyze-tune` (kuyruk; analiz bir kez). KALIRSA dur, STATE, tartış.
- [ ] Adım 3: `speed` (kuyruk). KALIRSA dur, STATE, tartış.
- [ ] Adım 4: STATE ve commit.

### Görev 11: B3 (`val`, tek sefer)

- [ ] Adım 1: B3 dondurma metni kullanıcı onayına (temiz git ağacı; motor B etiketi `motor-B-<tarih>` dondurmadan önce).
- [ ] Adım 2: `freeze-val`, `run-val`, `analyze-val` (kuyruk; analiz bir kez).
- [ ] Adım 3: Sonuç STATE'e ve `docs/REPORT_ENGINE_B.md`'ye; KALIRSA dur ve tartış.

### Görev 12: Test kümesi (yalnız B3 geçerse; ayrıntılı görev listesi B3 sonucundan sonra ayrı onayla yazılır)

- Taslak kural `docs/DESIGN_B.md` bölüm 6: 222 vaka x 3 tohum, motor A ve motor B aynı koşuda, birincil ölçüt motor B ve Vina top-1; bir kez; sonuca göre ayar yok.
