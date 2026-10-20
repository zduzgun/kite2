# KITE Plan 2: GA araması, cila ve kesin yeniden skorlama; K2 ve K3 kapıları (uygulama planı)

> **Ajanlar için:** GEREKLİ ALT BECERİ: superpowers:executing-plans (Plan 1'deki gibi Native) veya superpowers:subagent-driven-development. Adımlar `- [ ]` onay kutularıyla izlenir.

**Hedef:** Jones 1997 tipi H-bağı eşlemeli GA ile kendi aramasını yapan KITE motorunu yazmak (Numba çekirdekli), son pozları ızgarada kısa Nelder-Mead ile cilalayıp kesin ChemPLP ile sıralamak; dev kümesinde K2 (hız) ve K3 (tek başına başarı) kapılarını ölçmek.

**Mimari:** Plan 1 skor çekirdeğinin üzerine: `site` (uydurma noktaları), `chromosome` (kodlama ve iki geçişli Kabsch çözümü, Python referans + Numba), `fastpose` (Numba poz kurma), `ga_core` (Numba ada modeli GA), `dock` (orkestrasyon, cila, kesin skor, kümeleme, çıktı). Bağımsız GA koşuları süreç havuzunda paralel; her koşu tek süreçte ve belirlenimci. Kapı ölçümleri `tools/kite_dev.py` ile.

**Teknoloji:** Plan 1 ortamı (`~/kite_wsl`, Python 3.13.15, numpy 2.3.5, scipy 1.17.0, rdkit 2025.9.4, numba 0.63.1, pytest 9.0.2); yeni paket yok.

**Spec:** `docs/DESIGN.md` bölüm 4, 6, 7; `docs/decisions/DECISIONS.md` (ADR-K1-1, ADR-K0-1); kaynak `literature/jones1997_gold_jmb.pdf` s. 740 ila 744.

**Kapsam dışı (Plan 3):** K4 tamamlayıcılık, uzlaşı kuralı, ablasyon kolu C, test kümesi koşusu, studio.

## Genel Kısıtlar

- `AGENTS.md` ve Plan 1 genel kısıtları aynen geçerli (salt okunur klasörler, çıktılar yalnız `artifacts/<UTC damga>_<ad>/`, test kümesi okunmaz, kristal koordinat arama başlangıcı olamaz, `# SOURCE_GAP:` işaretleri, em-dash yok, Cowork kabuğunda git yalnız `GIT_OPTIONAL_LOCKS=0` ile).
- Jones 1997 değerleri (değiştirilmez): 5 ada x 100 birey; 100.000 genetik operasyon; çaprazlama ve mutasyon eşit olasılık, göç %5; doğrusal normalize uygunluk, seçim basıncı 1,1; niş: ligand donör ve akseptör atomları RMS < 1,0 Å; torsiyon baytı 256 değer, adım 1,40625°, ikili kod (Gray yok); donör H sanal noktası bağ doğrultusunda donörden 2,9 Å; akseptör noktası atom merkezi; iki geçişli Kabsch, ikinci geçişte < 1,5 Å çiftler, üçten azsa en yakın üç çift; ligand başına 20 bağımsız koşu (K2 bütçe kuralıyla 10 veya 5).
- Uygunluk ızgaralı ChemPLP M5 (küçültülür); poz seçimi, sıralama ve raporlanan skor kesin `ReferenceScorer` (ADR-K1-1).
- Torsiyon geni girdi konformerine (xyz0) göre fark açısıdır: `delta = -pi + b * 2pi/256`; mutlak dihedral tanımı kullanılmaz (inceleme bulgusu: iki ayrı dihedral tanımı). Terminal OH/NH dönmeleri de gen taşır. Amid C-N bağları girdideki gibi dönebilir (kullanıcı kararı 04.10.2026).
- Belirlenimcilik: koşu `k` tohumu `numpy.random.SeedSequence(seed).spawn(n_runs)[k]`; sonuç işçi sayısından bağımsız.
- Dev kapı ölçümleri tohumlar 20260926, 20260927, 20260928; K2 yalnız 20260926.

## Plan 2 sapmaları ve SOURCE_GAP'ler (koda ve DESIGN'a yazılır, onay gerektirir)

1. Paralellik: DESIGN "adalar senkron dönemlerde paralel" diyordu. Planda adalar tek süreçte sırayla (operasyon `k`, ada `k mod 5`), bağımsız GA koşuları süreç havuzunda paralel. Gerekçe: belirlenimcilik ve iş parçacığı bağımsızlığı kendiliğinden sağlanır, Numba GIL sorunu yok; 4 işçi Vina `--cpu 4` ile eşit.
2. Boşluk tespiti (Jones: flood-fill) yok: protein hedefleri kutu (`result.json`) içinde olanlardır (donör için sanal nokta, akseptör için atom).
3. Metal hedefleri: yalnız polihedron metallerinin boş köşeleri (`metal.coord_points`, 2,2 Å, Korb; Jones Tablo 10 mesafeleri Zn 2,05, Mg 2,09 Å ve çift dişli orta noktalar kullanılmaz); Mg/Ca (denklem 14) eşleme hedefi değildir.
4. Hidrofobik uzantı (d), eşlenebilir polar özellik sayısı (akseptör + donör H) < 5 ise (Jones 1997 s. 744 eşiği; kullanıcı kararı 04.10.2026): protein noktaları apolar ligand tipi PLP ızgarasının kutu içindeki 26 komşulu yerel minimumları, değer < 0, aralarında en az 1,0 Å, en iyi 64 tanesi; ligand tarafı apolar ağır atomlar.
5. Jones 1995a (operatör ayrıntısı) klasörde yok: parça başına tek noktalı çaprazlama (torsiyon bit dizisi, (b), (c), (d) ayrı ayrı), iki çocuk; mutasyon tek gen (torsiyon baytında tek bit, eşleme geninde boş dahil rastgele değer); başlangıçta eşleme geni 0,5 olasılıkla boş; farklı (sınıf, hedef) eşleme sayısı < 3 ise rastgele, kullanılmayan hedefle onarım; uygulanabilirlik: ulaşılabilir farklı hedef ≥ 3, yoksa `E_NO_FIT`.
6. Yerleştirme: çocuk, nişinde birden çok birey varsa nişin en kötüsünün, yoksa adanın en kötüsünün yerine koşulsuz geçer (Jones 1997 metni). Göç: seçilen birey halka komşusu adaya aynı kuralla eklenir.
7. Seçim: doğrusal sıralama ağırlığı `w_r = (2 - s) + 2 (s - 1) (n - 1 - r) / (n - 1)` (r=0 en iyi, s=1,1); rulet.
9. Tekil uydurma (inceleme 04.10.2026): H tekil değerlerinde s2 ≤ 1e-6·s1 ise tekil; ilk geçiş tekilse birey geçersiz (-2), ikinci geçiş kümesi tekilse ilk geçiş kalıntı sırasıyla çift eklenir. Aday poz parametreleri Numba çözücünün R, t çıktısından alınır.
8. Aday pozlar: her GA koşusundan nişleri farklı en iyi 10 birey; her biri ızgarada cilalanır (bütçe Görev 6'da kurala göre seçilir), kesin skorlanır; tüm koşular üzerinde simetri duyarlı 1,0 Å açgözlü kümeleme, kesin skora göre en çok 9 poz.

## Review Focus

1. Polar özelliği 3'ten az ligand (ör. yalnız hidrokarbon iskeleti): (d) eşlemesi devreye girmeli; hiç polar özelliği yoksa da çözülmeli. Test: Görev 3 `test_decode_hydrophobic_only_ligand`.
2. Bir eşleme sınıfında hedef yok (kutu içinde protein donör H yok): o dizi yalnız boş değer taşır, onarım diğer sınıflardan doldurur, çökme yok; hiçbir sınıfta 3 çift kurulamıyorsa açık hata kodu `E_NO_FIT`. Test: Görev 3 `test_empty_target_class_and_no_fit_error`.
3. Dönebilen bağı olmayan katı ligand: boş torsiyon dizisi, çaprazlama ve mutasyon yalnız eşlemelerde. Test: Görev 4 `test_rigid_ligand_ga_runs`.
4. Dejenere Kabsch (üç eşdoğrusal veya çakışık nokta): NaN yok, sonlu dönme. Test: Görev 3 `test_kabsch_degenerate_points_finite`.
5. Kabsch sonrası kutu dışına taşan poz: c_site cezası alır, cila ve kesin skor sonlu kalır. Test: Görev 5 `test_out_of_box_candidate_scored_finite`.

---

### Görev 1: Numba poz kurucu

**Dosyalar:** Oluştur `src/kitedock/fastpose.py`, `tests/test_fastpose.py`.

**Arayüzler:**
- Tüketir: `Ligand` (`xyz0`, `center`, `rot_bonds`, `moving`, `_order`).
- Üretir: `class PoseBuilder(lig)`; `.build(rotvec, trans, tors) -> ndarray (N,3)`; `.arrays` (Numba çekirdeğine geçen sıralı CSR dizileri: `order`, `bond_j`, `bond_k`, `mv_ptr`, `mv_idx`, `xyz0`, `center`); modül düzeyi `@njit build_xyz(xyz0, center, order, bond_j, bond_k, mv_ptr, mv_idx, rotvec, trans, tors, out)`.

- [ ] Adım 1: Testler: `test_build_matches_ligand` (3 dev vakası, 50 rastgele parametre, `abs < 1e-10`), `test_rigid_ligand_build`, `test_zero_params_identity` (`build(0,0,0) == xyz0`), `test_rotvec_near_pi_finite`.
- [ ] Adım 2: RED: `PYTHONPATH=src:tools ~/kite_wsl/venv/bin/python -m pytest tests/test_fastpose.py -q` (ModuleNotFoundError).
- [ ] Adım 3: Uygula: torsiyonlar `_order` sırasıyla Rodrigues döndürme; katı dönme Rodrigues matrisi (açı < 1e-12 ise birim); `Ligand.build` ile aynı merkez kuralı.
- [ ] Adım 4: GREEN aynı komut; tüm testler; `tools/kite_time_score.py`'ye kurma süresi satırı (ölçüm notu, kapı değil).
- [ ] Adım 5: `git commit -m "Plan 2 Görev 1: Numba poz kurucu"`

### Görev 2: Uydurma noktaları (site)

**Dosyalar:** Oluştur `src/kitedock/site.py`, `tests/test_site.py`.

**Arayüzler:**
- Tüketir: `Receptor` (`xyz`, `donor_h`, `ptype`, `metals`), `metal.coord_points`, `typing.ligand_types`, `GridScorer` (apolar PLP ızgarası ve geometrisi), kutu.
- Üretir: `HB_POINT_DIST = 2.9`; `ProteinSites(rec, box, scorer)` alanları `don_pts (Nd,3)` (donör H sanal noktaları ve metal köşeleri, ligand akseptörlerinin hedefi), `don_kind` (0 H, 1 metal), `acc_pts (Na,3)` (protein akseptör atomları, ligand donör H hedefi), `hyd_pts (Nh,3)`; `LigandSites(lig)` alanları `acc_idx`, `don_h (Nh,2)` (H, donör), `apolar_idx`, `use_hyd: bool` (`len(acc_idx) + len(don_h) < 3`); `ligand_points(ls, xyz) -> (acc (k,3), don_virtual (m,3), apolar (p,3))`.

- [ ] Adım 1: Testler: `test_donor_virtual_point_2p9` (sentetik N-H, nokta N'den 2,9 Å, H doğrultusunda), `test_targets_outside_box_excluded`, `test_metal_vertices_are_acceptor_targets` (Plan 1 Zn tetrahedral sentetik), `test_hydrophobic_points_are_grid_minima` (sentetik karbon kümesi; her nokta 26 komşudan küçük, değer < 0, sayı ≤ 64), `test_ligand_sites_and_use_hyd` (`CCO` için use_hyd True, `OCC(=O)N` için False), `test_all_dev_cases_sites` (slow; her vakada en az bir hedef sınıfı boş değil).
- [ ] Adım 2: RED. Adım 3: Uygula (SOURCE_GAP yorumları: sapma 2, 3, 4). Adım 4: GREEN + tüm testler. Adım 5: commit.

### Görev 3: Kromozom ve iki geçişli Kabsch çözümü

**Dosyalar:** Oluştur `src/kitedock/chromosome.py`, `tests/test_chromosome.py`.

**Arayüzler:**
- Tüketir: Görev 1 `PoseBuilder`, Görev 2 `ProteinSites`, `LigandSites`.
- Üretir: `TORS_STEP = 2*pi/256`; `ChromSpec(ls, ps)` alanları `n_tors, n_acc, n_don, n_hyd` ve alfabe boyları (`len(don_pts)`, `len(acc_pts)`, `len(hyd_pts)`; boş = -1); kromozom tek `int64` dizisi `[tors baytları | acc->don_pts | donH->acc_pts | apolar->hyd_pts]`; `random_chromosome(spec, rng) -> ndarray`; `repair(spec, chrom, rng) -> ndarray`; `decode_ref(spec, builder, ls, ps, chrom) -> (rotvec, trans, tors, xyz, n_pairs_used)` (Python referans); `@njit decode_nb(...)` aynı sonuç; `class FitError(Exception)` kodu `E_NO_FIT`.

- [ ] Adım 1: Testler:
  - `test_byte_to_delta`: `delta(0) == -pi`, `delta(128) == 0`, `delta(255) == -pi + 255*TORS_STEP`.
  - `test_decode_recovers_known_transform`: dev ligandı bilinen R, t ile yerleştir, sentetik protein hedeflerini ligand noktalarından türet, doğru eşleme ile çözülen pozun RMSD'si < 1e-6.
  - `test_second_pass_drops_far_pair`: 4 doğru çift + 1 yanlış çift (5 Å kaydırılmış); ikinci geçiş yanlışı atar, sonuç yine < 1e-6.
  - `test_second_pass_three_closest`: tüm çiftler > 1,5 Å iken en yakın 3 çift kullanılır (`n_pairs_used == 3`).
  - `test_repair_ensures_three`, `test_decode_hydrophobic_only_ligand`, `test_empty_target_class_and_no_fit_error`, `test_kabsch_degenerate_points_finite`.
  - `test_decode_nb_matches_ref` (3 dev vakası, 200 rastgele kromozom, `abs < 1e-9`).
- [ ] Adım 2: RED. Adım 3: Uygula; Kabsch `chirality` düzeltmeli SVD; ikinci geçiş çiftleri ilk geçiş dönüşümünden sonraki mesafeye göre. Adım 4: GREEN + tüm testler. Adım 5: commit.
- [ ] Adım 6: Bağımsız inceleme (Görev 1 ila 3; Jones 1997 s. 740 ile karşılaştırma).

### Görev 4: Numba GA çekirdeği (ada modeli)

**Dosyalar:** Oluştur `src/kitedock/ga_core.py`, `tests/test_ga_core.py`.

**Arayüzler:**
- Tüketir: Görev 3 `decode_nb`, `ChromSpec`; `fastscore._all_terms` ve `GridScorer._args`.
- Üretir: `GAConfig` (dataclass: `n_islands=5, pop=100, n_ops=100_000, p_cross=0.475, p_mut=0.475, p_migr=0.05, sel_pressure=1.1, niche_rmsd=1.0, n_keep=10`); `rank_weights(n, s) -> ndarray`; `run_ga(problem, seed_seq, cfg) -> GAResult` (`chroms (K,L)`, `grid_scores (K,)`, `xyz (K,N,3)`, `n_evals`, `n_ops`, `ops_by_kind`); `problem` = Görev 5'in `DockProblem` alanları (builder dizileri, site dizileri, skor argümanları).

- [ ] Adım 1: Testler:
  - `test_rank_weights`: toplam n, en iyi/ortalama = 1,1, en kötü 0,9, doğrusal.
  - `test_ga_deterministic` (aynı tohum aynı sonuç; farklı tohum farklı).
  - `test_budget_counts`: `n_ops == cfg.n_ops`; `n_evals == pop*islands + çocuk sayısı`; operatör oranları %47,5/47,5/5 içinde (3 sigma).
  - `test_niche_replacement_rule` (çekirdekteki `insert` fonksiyonu doğrudan: nişte 2 birey varsa nişin en kötüsü, yoksa adanın en kötüsü).
  - `test_best_never_lost` (her adanın en iyisi monoton iyileşir; sayaç dizisinden).
  - `test_rigid_ligand_ga_runs`, `test_ga_improves_over_random` (dev vakası, 5000 operasyon: en iyi skor rastgele 500 bireyin en iyisinden düşük).
- [ ] Adım 2: RED. Adım 3: Uygula (sapma 1, 5, 6, 7; RNG: her GA koşusunun başında njit içinde `np.random.seed(int(seed_seq.generate_state(1)[0]))`; çekirdekteki tüm rastgelelik Numba `np.random` akışından; bir süreçte koşular sırayla yürüdüğü için sonuç süreç atamasından bağımsız). Adım 4: GREEN + tüm testler. Adım 5: commit.

### Görev 5: Docking boru hattı ve çıktı

**Dosyalar:** Oluştur `src/kitedock/dock.py`, `tools/kite_dock.py`, `tests/test_dock.py`; Değiştir `src/kitedock/fastscore.py` (önbellek geçici dosyası `<key>.<pid>.tmp.npz`; bozuk dosyada yeniden kurma).

**Arayüzler:**
- Tüketir: Görev 1 ila 4; `local.refine_pose`; `ReferenceScorer`; `evalkit` (eşleme hedefleri yalnız simetri için sorgu molekülünden).
- Üretir: `DockProblem.from_case(case) -> DockProblem`; `dock(case, seed, n_runs=20, polish_evals, workers=4, cfg=GAConfig()) -> dict(poses=[{xyz, exact, grid, run, rank}], timing, n_evals, errors, formal_charged)`; `write_outputs(result, lig, query_pdbqt_text, outdir)` -> `poses.pdbqt` (query.pdbqt sırası, en çok 9 model), `poses.sdf`, `run.json`; CLI `kite_dock.py --case ID --seed S --out DIR [--runs N] [--workers W]` (yalnız dev kimlikleri; test kimliği reddedilir).

- [ ] Adım 1: Testler:
  - `test_dock_deterministic_and_worker_independent` (küçük ayar: 2 koşu, 3000 operasyon; workers 1 ve 2 aynı `poses.pdbqt` baytları).
  - `test_ranking_by_exact_score` (çıktı kesin skora göre artan; `grid` alanı ayrı).
  - `test_symmetric_clustering_1A` (simetrik ligandda eşdeğer iki poz tek kümede).
  - `test_outputs_readable_by_evalkit` (`evalkit.poses_rmsd` ≤ 9 model okur, atom sırası query ile aynı).
  - `test_out_of_box_candidate_scored_finite`, `test_refuses_test_ids`, `test_grid_cache_parallel_build` (iki süreç aynı anahtarı kurar, bozuk dosya yeniden kurulur).
- [ ] Adım 2: RED. Adım 3: Uygula: ana süreç ızgarayı önbelleğe ısıtır, sonra `ProcessPoolExecutor(spawn)`; aday seçimi, cila (`refine_pose`, bütçe `polish_evals`), kesin skor, kümeleme (`Chem.Mol.GetSubstructMatches(mol, mol, uniquify=False)` eşlemeleri üzerinden ağır atom RMSD), en çok 9 poz. Adım 4: GREEN + tüm testler. Adım 5: commit.
- [ ] Adım 6: Bağımsız inceleme (Görev 4 ve 5).

### Görev 6: Cila bütçesi kalibrasyonu ve K2 (hız)

**Dosyalar:** Oluştur `tools/kite_dev.py` (alt komutlar `calibrate`, `k2`; Görev 7'de `freeze`, `run`, `analyze` eklenir), `tests/test_kite_dev.py`.

**Kurallar (koşudan önce `artifacts/<damga>_calib/` ve `artifacts/<damga>_k2/` dondurma dosyalarına yazılır):**
- Kalibrasyon: kalibrasyon alt kümesi `dev[::6]` (31 vaka), tohum 20260926, 20 koşu; cila bütçesi adayları 1000, 2000, 5000, 20000; seçim: bütçeye takılan cila oranı ≤ %20 olan en küçük değer; hiçbiri değilse 20000 ve kullanıcıya bildirilir. RMSD hesaplanmaz ve kaydedilmez.
- K2: 186 dev vakası, tohum 20260926, 4 işçi, vakalar sırayla, makinede başka koşu yok; vaka süresi = `dock` duvar saati (ızgara kurulumu dahil). Vina tabanı: R05 havuzu `run.json` `wall_seconds`, vaka başına 3 tohum ortancası, vakalar üzerinde ortanca = 5,15 s (`exhaustiveness` 8, `--cpu 4`; havuz `num_modes` 20). Geçme: KITE vaka ortancası ≤ 3 x Vina (15,45 s). Bütçe kuralı: 20 koşu kalırsa 10, o da kalırsa 5 koşu ile yeniden ölçülür; geçen en büyük değer K3'e girer; 5 de kalırsa K2 KALDI, dur. RMSD hesaplanmaz.

- [ ] Adım 1: Testler: `test_vina_baseline_median` (arşivden 5,15 ± 0,005), `test_calibration_rule` (sentetik oranlarla seçim), `test_k2_rule_order` (20 → 10 → 5 sırası, sentetik süreler), `test_k2_records_no_rmsd`.
- [ ] Adım 2: RED. Adım 3: Uygula. Adım 4: GREEN + tüm testler; commit.
- [ ] Adım 5: Kullanıcı: `calibrate`, ardından `k2` koşuları; sonuçlar STATE'e; K2 kalırsa dur ve tartış.

### Görev 7: K3 (tek başına başarı) dondurma, koşu, analiz

**Dosyalar:** Değiştir `tools/kite_dev.py` (`freeze`, `run`, `analyze`), `tests/test_kite_dev.py`.

**Kurallar (dondurma dosyasına):**
- 186 dev vakası x 3 tohum; koşu sayısı ve cila bütçesi Görev 6'dan; diğer her şey Genel Kısıtlar.
- Başarı: top-1 (kesin skor sıralamasının ilk pozu) RMSD ≤ 2 Å; evalkit (fitsiz, graf/stereo eşlemeli, simetri dahil); hata ve eksik paydada.
- Vina tabanı: R05 havuzunun üç tohumunun 1. modelleri; tohum ortalaması (S0 için çapa: R05 `analysis.json` ile 1e-6).
- K3 geçme: `KITE_oran >= Vina_oran - 0,10`, tamsayı biçim `10*K >= 10*V - 3*n` (K, V üç tohum toplam başarı, n = 186).
- Geçerlilik (SONUÇSUZ): vaka-tohum hatası > %5, eksik, araç doğrulanamaz, çapa uyuşmazlığı.
- Önceden kayıtlı betimleyiciler (kapı değil; top-5 kullanıcı isteğiyle 04.10.2026 eklendi): top-5 oranı (kesin skor sırasındaki ilk 5 pozdan biri ≤ 2 Å) ve Vina top-5 (her tohum dosyasının ilk 5 modeli; havuz `num_modes` 20 ve `energy_range` 5 ile üretildiği için Vina varsayılanında 5'ten az model çıkacak vakalarda Vina lehine olabilir, raporda belirtilir), ikisinin tohum ortalaması ve eşleşik bootstrap farkı; tohum başına top-1 oranları; en iyi-9 oranı; vaka eşleşik bootstrap (10000, tohum 20261004) KITE - Vina; Vina'nın kaçırdığı vakalarda KITE başarısı (K4 öncesi bilgi, kapı değil); süre dağılımı; `formal_charged` ligand sayısı; ızgara ve kesin skor ilk seçim uyumu.

- [ ] Adım 1: Testler: `test_k3_integer_form` (sınırlar), `test_k3_analyze_synthetic` (sentetik vaka JSON'ları; hata paydada; top-1, top-5 ve en iyi-9 sayımları; 5'ten az pozlu vakada top-5 bulunan pozlarla), `test_k3_tamper` (kaynak, sürüm, girdi değişince `dondurma` hatası), `test_k3_selftest_two_cases` (küçük ayarla 2 dev vakası uçtan uca).
- [ ] Adım 2: RED. Adım 3: Uygula. Adım 4: GREEN + tüm testler; commit.
- [ ] Adım 5: Bağımsız inceleme (Görev 6 ve 7, dondurma metni).
- [ ] Adım 6: Dondurma metni kullanıcı onayına; `freeze`, `run --parallel-cases P` (K3'te süre ölçülmez, vakalar paralel olabilir), `analyze`. Sonuç STATE'e; kalırsa dur ve tartış.
