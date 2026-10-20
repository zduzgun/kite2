# KITE Plan 8: hız çekirdeği B evresi (Rust KITE çekirdeği, kite-judge 2.0.0) uygulama planı

> **Ajanlar için:** GEREKLİ ALT BECERİ: superpowers:executing-plans (yürütme yöntemi kullanıcı kararıyla; alt ajan yok kuralı sürer). Adımlar `- [ ]` ile izlenir.

**Hedef:** KITE motor A'nın koşu çekirdeğini (GA döngüsü, ızgara skoru, poz kurma, Nelder-Mead cilası) Rust'a taşıyıp vaka-tohum başına çekirdek-saniyeyi azaltmak; sonuç DESIGN_E 3'teki önceden dondurulmuş toleranslı kapıyla (T1, T2, T3) doğrulanır.

**Mimari:** Yeni Rust kasası `rust/kite_core` (PyO3 eklentisi, maturin tekerleği `kite_core`). Python'dan hazır NumPy dizilerini alır: `GridScorer._args`, `nb_args(...)`, GA ayarları. Koşu başına aday listesini döndürür. Koşular tek süreçte Rust iş parçacıklarıyla (rayon) paralel yürür ve ızgarayı paylaşır. Python'da kalan kısım (yeni modül `package/kite_judge/rust_engine.py`) şunları yapar: problem kurulumu (dondurulmuş `DockProblem.from_case`), aday seçimi sonrası kesin skor (`ReferenceScorer`), kümeleme (dondurulmuş `cluster_poses`, `symmetry_maps`) ve `dock()` ile aynı sonuç sözlüğü. `ALGO_FREEZE` kapsamındaki 51 dosya değişmez. Numba yolu başvuru olarak kalır. `kite-judge dock --engine numba|rust`; `reproduce-test` ve `train` her zaman `numba`.

**Teknoloji:** Rust kararlı sürüm (rustup, sabit sürüm, kullanıcı onayıyla), PyO3, rust-numpy, rand_pcg (PCG64), rayon, maturin; tekerlek bookworm tabanlı Docker derleme aşamasında üretilir ve aynı tekerlek WSL ortamına ve imaja kurulur. Python 3.13.15 (mevcut uv yönetimli yorumlayıcı).

**Tasarım belgesi:** `docs/DESIGN_E_SPEED.md` 3 ve 4 (kullanıcı onayı 09.10.2026). Sıra değişikliği: A2 ertelendi (kullanıcı kararı 09.10.2026, `docs/STATE.md`); B, 1.1.0 temelinde yapılır.

## Genel Kısıtlar

- `data/`, `baselines/`, `literature/`, `third_party/`, `legacy_reference/` salt okunur; çıktılar `artifacts/<UTC>_<ad>/`, büyük veri `~/kite_wsl/package/`.
- `package/ALGO_FREEZE.json` kapsamındaki 51 dosya değişmez (`test_algo_files_unchanged`). Rust yolu dondurulmuş modülleri yalnız içe aktarır.
- Test (222) ve val kilitli; 2. aşamada test açılmaz. Ölçüm kümesi tune (124 vaka x 3 tohum). T1 vakaları sıralı tune listesinin ilk 3'ü.
- Kapı eşikleri (DESIGN_E 3) koşudan önce dondurma dosyasına yazılır, sonuca göre değişmez. Kapı kalırsa dur, kayda geç, kullanıcıyla tartış.
- Kurulum ve ağ yalnız kullanıcı onayıyla, sabit sürümle: Rust araç zinciri, maturin, crate'ler (`Cargo.lock` ve `cargo vendor`), Rust Docker taban imajı (digest ile). Uzak git ve kayıt deposu yok.
- Sessiz geri dönüş yok: `--engine rust` istenip `kite_core` yüklenemezse çıkış 4. Rust panik etkisi Python istisnasına çevrilir (vaka çıkışı 3), süreç çökmez.
- `run.json` ve `dock_result.json`: `engine` ("numba" ya da "rust"), `vina_backend` ("binary"), `threads`, `package_version`; rust yolunda ek olarak `kite_core_version`.
- Rastgelelik: koşu r'nin tohumu `SeedSequence(seed).spawn(n_runs)[r].generate_state(4, np.uint32)` ile 128 bit; PCG64 (`rand_pcg::Pcg64`). Sonuç iş parçacığı sayısından bağımsız.
- Komutlar WSL iş kuyruğuyla (`.superpowers/sdd/_scripts/q.sh`); Cowork kabuğunda git yalnız okuma. Takım komutu `PYTHONPATH=src:tools:package $PY -m pytest -q -p no:cacheprovider tests`. Her görev sonunda tam takım, yerel commit, `docs/STATE.md`. Commit iletileri `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` ve `Claude-Session: https://claude.ai/code/session_014BAn8nuHT8HTdcYtLMSHdf` ile biter.
- Küçük örnekten üstünlük iddiası yok; em-dash yok; kaynakta olmayan değer `# SOURCE_GAP:`. Referans koşularında eşzamanlılık Vina zaman aşımı riskini gözetir (A1 dersi): tek çekirdekli Vina koşan işler en çok 12 eşzamanlı.

## İnceleme Odağı

1. Sonlu olmayan değerler: Numba `_all_terms` NaN ya da sonsuz üretirse `_eval` ve `_feval` bunu sonsuz sayar. Rust aynı davranmalı (geçersiz çocuk atılır, cila noktası sonsuz). Test `test_rust_nonfinite_is_inf` (Görev 3) ve `test_rust_polish_nonfinite` (Görev 5).
2. Tekil uydurma ve az eşleme: `decode` -1 (eşleme < 3) ve -2 (ilk geçiş tekil) kodları Numba ile aynı; ikinci geçişte tekillikte çift ekleme kuralı aynı. Test `test_rust_decode_codes_match` (Görev 4).
3. İş parçacığı sayısı: `threads` 1, 4 ve 10 ile aynı tohumda bayt düzeyinde aynı aday listesi. Test `test_rust_dock_thread_independent` (Görev 5).
4. Eklenti yüklenemezse ya da Rust panik ederse: sessiz `numba` geri dönüşü yok (çıkış 4), panik vaka hatası olarak yazılır (çıkış 3). Testler `test_engine_rust_missing_exit4`, `test_rust_panic_is_case_error` (Görev 6).
5. Başlangıç popülasyonu kurulamazsa (`MAX_INIT_TRIES` aşılır): Numba'daki gibi `E_NO_FIT` koşu hatası, diğer koşular sürer. Test `test_rust_no_fit_is_run_error` (Görev 4).

---

### Görev 1: profil ve ölçeklenme ölçümü (kurulum yok)

**Dosyalar:**
- Oluştur: `package/tools/b_profile.py`, `tests/test_package_b_profile.py`
- Değiştir: `docs/STATE.md`

**Arayüzler:**
- `b_profile.kernel_times(ident, n=2000, seed=20260926) -> dict`: dondurulmuş Numba çekirdeklerini ısıtıp ayrı ayrı zamanlar: `decode_nb`, `_all_terms`, `refine_pose_fast` (aday başına), `ReferenceScorer.score`. Değerlendirme başına mikrosaniye. Rastgele kromozomlar `_random_chrom` kuralıyla, `np.random.default_rng(seed)`.
- `b_profile.scaling(ident, workers=(1, 2, 4, 8, 10)) -> list[dict]`: aynı vaka ve tohumda `kitedock.dock.dock` koşusu; `runs[*].ga_s` ve `polish_s` toplamı ile duvar süresi.
- `b_profile.main`: sıralı tune listesinin ilk 3 vakası; çıktı `artifacts/<UTC>_b_profile/profile.json`.

- [ ] **Adım 1: Test:** `test_profile_summary_shape` (sentetik zamanlamalardan özet alanları: `us_per_eval`, `share`); FAIL, yaz, PASS.
- [ ] **Adım 2: Kuyruk:** `b_profile.py` (yaklaşık 20 dk). Not edilecek: GA ve cila payı (Görev 1 bench'inden: tek işçide vaka başına GA ~50 s, cila ve kesin skor ~17 s), değerlendirme başına süre, kesin skorun cila içindeki payı, işçi sayısıyla koşu başına yavaşlama (1.1.0 bench'inde 10 işçide koşu başına GA ~5 kat yavaş; bu PC 8 P ve 16 E çekirdekli melez bir dizüstü işlemcisi).
- [ ] **Adım 3: Tam takım, STATE, commit:** `Plan 8 Görev 1: KITE profil ve ölçeklenme ölçümü`.

### Görev 1b (kullanıcı kararı 09.10.2026, Görev 1 bulgusu): Numba önbelleği düzeltmesi, kite-judge 1.1.1

**Gerekçe:** paket her çıktı klasörüne kod kopyaladığı için Numba önbelleği yol değişince ıskalanıyor; her dock bütün çekirdekleri baştan derliyor (~35 s). Algoritma değişmez; sonuç bayt düzeyinde aynı kalmalı.

**Dosyalar:**
- Oluştur: `package/kite_judge/numba_cache.py`, `package/tools/cache_gate.py`, `tests/test_package_numba_cache.py`
- Değiştir: `package/kite_judge/workspace.py` (`Workspace.env`), `package/Dockerfile` (önbellek klasörü kite kullanıcısına ait), `package/kite_judge/__init__.py` (`1.1.1`), README'ler (önbellek birimi, sürüm), NOTICE, `kite-judge.def`, `tests/test_package_gates.py`

**Arayüzler:**
- `numba_cache.StableLocator(numba.core.caching.UserProvidedCacheLocator)`: önbellek alt yolu kaynak dosyanın `KITE_JUDGE_CODE_ROOT`'a göre göreli klasöründen (kök dışında ise Numba'nın özgün davranışı); kaynak damgası dosya içeriğinin SHA256'sı ve boyutu (mtime değil).
- `Workspace.env()`: `NUMBA_CACHE_LOCATOR_CLASSES="kite_judge.numba_cache.StableLocator,UserProvidedCacheLocator"`, `KITE_JUDGE_CODE_ROOT=<root>`.
- `cache_gate.freeze/run/analyze`: 124 tune vakası, tohum 20260926, `kite-judge:1.1.1 dock --threads 16`, sırayla, yeni ve kalıcı önbellek birimiyle; çıktılar A1 kapısındaki 1.1.0 çıktılarıyla (`~/kite_wsl/package/a1/20261009T082630Z_pkg_a1/identity/1.1.0`) `a1_gate.judge_identity` ile karşılaştırılır. Geçme: 124/124 birebir ve R0, R1 geçti. Süre (ilk vaka ve sonrakiler) yalnız ölçüm.

- [ ] **Adım 1: Testler:** `test_locator_same_path_for_two_copies`, `test_locator_stamp_content_based`, `test_workspace_env_sets_locator`, `test_second_copy_hits_cache` (iki ayrı kopyada aynı Numba fonksiyonu; ikinci süreçte `stats.cache_hits >= 1`), `test_cache_gate_analyze` (sentetik). FAIL.
- [ ] **Adım 2: Yaz.** PASS. Tam takım.
- [ ] **Adım 3: Kuyruk:** commit (temiz ağaç), `build_image.sh 1.1.1`, `r0.sh 1.1.1`, `r1_run.sh 1.1.1`, `cache_gate` freeze, run, analyze; geçtiyse bench 1.1.1, etiket `kite-judge-v1.1.1`. Kalırsa dur.
- [ ] **Adım 4: STATE, README tablosu, commit.**

### Görev 2: Rust araç zinciri (kullanıcı onayı) ve kasa iskeleti

**Dosyalar:**
- Oluştur: `rust/kite_core/Cargo.toml`, `rust/kite_core/Cargo.lock`, `rust/kite_core/pyproject.toml`, `rust/kite_core/src/lib.rs`, `rust/kite_core/vendor/` (`cargo vendor` çıktısı), `package/tools/build_kite_core.sh`, `package/envs/kite_core.lock` (tekerlek adı ve SHA256), `tests/test_rust_core.py`
- Değiştir: `docs/STATE.md`, `.gitattributes` (`rust/kite_core/vendor/** -text`)

**Arayüzler:**
- `kite_core.version() -> str` (Cargo sürümü, `"0.1.0"`).
- `build_kite_core.sh`: `rust:<sürüm>-slim-bookworm@<digest>` aşamasında, bağlamdaki uv CPython 3.13.15 ile `maturin build --release --offline` (vendor), çıktı `~/kite_wsl/package/wheels/kite_core-0.1.0-cp313-*.whl`; SHA256 `package/envs/kite_core.lock`'a.

- [ ] **Adım 1: Yoklama (ağ yalnız sürüm sorgusu):** en az iki haftalık son kararlı Rust sürümü, Python 3.13 ve numpy 2 destekleyen PyO3 ve rust-numpy sürümleri, maturin sürümü, `rust:<sürüm>-slim-bookworm` digest'i. Liste kullanıcıya sunulur.
- [ ] **Adım 2: Karar noktası (kullanıcı onayı):** kurulumlar (WSL'de `~/kite_wsl/rust` altına rustup; ayrı derleme ortamı `~/kite_wsl/build_venv` içine maturin; Docker taban imajı), crate indirme. Onay yoksa dur.
- [ ] **Adım 3: Test:** `test_kite_core_imports` (`kite_core.version() == "0.1.0"`), `test_kite_core_wheel_sha_matches_lock`. FAIL.
- [ ] **Adım 4: Yaz ve derle:** iskelet, vendor, derleme betiği; tekerlek WSL kite ortamına kurulur (`uv pip install --no-deps`). PASS.
- [ ] **Adım 5: Tam takım, STATE, commit:** `Plan 8 Görev 2: Rust araç zinciri (kullanıcı onayı), kite_core iskeleti ve tekerlek derlemesi`.

### Görev 3: skor çekirdeği ve poz kurucu (T1'in ilk iki maddesi); hız karar noktası

**Dosyalar:**
- Oluştur: `rust/kite_core/src/score.rs`, `rust/kite_core/src/pose.rs`, `tests/test_rust_t1.py`
- Değiştir: `rust/kite_core/src/lib.rs`

**Arayüzler:**
- `kite_core.Scorer(sargs: tuple)`: `GridScorer._args` demetinin 36 dizisini bir kez kopyalar. `terms(xyz: ndarray[N,3]) -> ndarray[11]` (sıra `TERM_KEYS`), `score(xyz) -> float` (11 terimin `np.sum` ile aynı ikili toplamı). İşlem sırası `fastscore._all_terms` ile satır satır aynı.
- `kite_core.build_xyz(pose_arrays: tuple, rotvec, trans, tors) -> ndarray[N,3]` (`fastpose.build_xyz` ile aynı).
- `kite_core.bench_eval(sargs, xyz_batch: ndarray[M,N,3]) -> float` (değerlendirme başına ns; Python döngüsü dışında).

- [ ] **Adım 1: Testler (T1 a ve b, DESIGN_E 3):**
  - `test_rust_terms_match_numba`: 3 tune vakası x 2.000 poz (geçerli kromozomların Numba `decode_nb` pozları ve 0,5 Å gürültülü kopyaları); 11 terimin her birinde `abs(rust - numba) <= 1e-6`.
  - `test_rust_build_xyz_match`: aynı vakalarda 2.000 rastgele (rotvec, trans, tors); koordinat farkı `<= 1e-9` Å.
  - `test_rust_nonfinite_is_inf`: sonsuz koordinatlı pozda `score` sonsuz ya da NaN, Numba ile aynı sınıf.
  FAIL.
- [ ] **Adım 2: Yaz:** PASS.
- [ ] **Adım 3: Ölçüm:** `bench_eval` ile değerlendirme başına süre, Rust ve Numba (aynı pozlar, aynı vakalar); `artifacts/<UTC>_b_kernel_bench/`.
- [ ] **Adım 4: Karar noktası (kullanıcı):** ölçülen hız oranı ve Görev 1 profiliyle tahmini toplam kazanç sunulur. Kullanıcı devam derse Görev 4; demezse B burada kapanır ve kayda geçer.
- [ ] **Adım 5: Tam takım, STATE, commit:** `Plan 8 Görev 3: Rust skor çekirdeği ve poz kurucu (T1 a, b), çekirdek hız ölçümü`.

### Görev 4: kromozom çözme ve GA döngüsü

**Dosyalar:**
- Oluştur: `rust/kite_core/src/decode.rs` (iki geçişli Kabsch; 3x3 SVD Jacobi ile), `rust/kite_core/src/ga.rs`, `tests/test_rust_ga.py`
- Değiştir: `rust/kite_core/src/lib.rs`

**Arayüzler:**
- `kite_core.decode(dargs: tuple, chrom: ndarray[int64]) -> (code: int, xyz: ndarray[N,3], rt: ndarray[4,3])`: `chromosome.decode_nb` kuralları (MIN_PAIRS 3, PAIR_CUTOFF 1,5, RANK_TOL 1e-6, HB_POINT_DIST).
- `kite_core.run_ga(dargs, sargs, ga: dict, seed128: bytes, niche_idx, mut_genes, alpha, gene_class) -> dict`: anahtarlar `GAResult` alanlarıyla aynı (`chroms`, `grid_scores`, `rts`, `niche`, `xyz`, `n_evals`, `n_invalid`, `n_dup`, `n_init_invalid`, `n_migr_dup`, `n_niche_repl`, `best_violations`, `init_best`, `ops_by_kind`); başlangıç kurulamazsa `status = -1`. Operatörler, ada sırası, ekleme kuralı, sayaçlar `ga_core._run` ile aynı; yalnız rastgele akış PCG64.
- `package/kite_judge/rust_engine.py: run_ga_rust(problem: GAProblem, seed_seq, cfg: GAConfig) -> GAResult`.

- [ ] **Adım 1: Testler:**
  - `test_rust_decode_codes_match`: 3 tune vakası x 2.000 rastgele kromozom; kod (-1, -2, kullanılan çift sayısı) Numba ile en az %99,9 aynı; ikisi de geçerliyse koordinat farkı `<= 1e-6` Å (SVD uygulaması farklı; fark ve uyuşmazlık sayısı rapora yazılır).
  - `test_rust_ga_deterministic`: aynı tohum iki kez, aynı sonuç (bayt düzeyinde).
  - `test_rust_ga_counters`: `n_evals = n_init + n_children - n_dup`; `ops_by_kind` toplamı `n_ops`; skorlar sonlu; `grid_scores[i] == Scorer.score(xyz[i])`.
  - `test_rust_no_fit_is_run_error`: çözülemeyen sahte problemde `FitError("E_NO_FIT")`.
  - `test_rust_ga_quality_smoke`: ilk tune vakasında 10 koşunun en iyi ızgara skoru ortancası Numba'nınkinden en çok 1,0 birim kötü (duman sınaması, kapı değil).
  FAIL.
- [ ] **Adım 2: Yaz:** PASS.
- [ ] **Adım 3: Tam takım, STATE, commit:** `Plan 8 Görev 4: Rust kromozom çözme ve GA döngüsü (PCG64)`.

### Görev 5: Nelder-Mead cilası ve Rust dock akışı (T1 c)

**Dosyalar:**
- Oluştur: `rust/kite_core/src/polish.rs`, `rust/kite_core/src/runs.rs`, `tests/test_rust_dock.py`
- Değiştir: `rust/kite_core/src/lib.rs`, `package/kite_judge/rust_engine.py`

**Arayüzler:**
- `kite_core.refine(pose_arrays, sargs, x0: ndarray, max_evals: int) -> dict(x, score, n_evals, hit_budget, restarts)`: `fastlocal.nelder_mead_pose` ile aynı adımlar, katsayılar (`local.ALPHA`, `GAMMA`, `RHO`, `SIGMA`, `NM_TOL`, adımlar), `np_sum` toplama sırası, bütçe sayımı.
- `kite_core.dock_runs(dargs, sargs, pose_arrays, ga: dict, seeds128: list[bytes], polish_evals: int, n_keep: int, niche_rmsd: float, threads: int, ...) -> list[dict]`: koşu başına GA, `select_candidates` kuralı, aday başına cila; koşu sırasıyla döner (iş parçacığından bağımsız). Her aday: `rotvec`, `trans`, `tors`, `xyz`, `grid`, `ga_grid`, `polish_evals`, `hit_budget`, `run`; koşu başına `stats` ve `error`.
- `rust_engine.dock_rust(case, seed, n_runs, *, polish_evals, threads, cfg, cache_dir) -> dict`: `kitedock.dock.dock` ile aynı anahtarlar; kesin skor Python'da `problem.exact.score(xyz)`; kümeleme `cluster_poses`; `engine="rust"`, `kite_core_version`.

- [ ] **Adım 1: Testler:**
  - `test_rust_refine_matches_numba` (T1 c): 3 tune vakası x 50 başlangıç noktası (Numba GA adaylarından); aynı x0'dan tek cila: `n_evals` ve `hit_budget` aynı, skor farkı `<= 1e-6`, x farkı `<= 1e-6`.
  - `test_rust_polish_nonfinite`: sonlu olmayan noktada simpleks Numba ile aynı davranır.
  - `test_rust_dock_thread_independent`: ilk tune vakası, `threads` 1, 4, 10; aday listesi bayt düzeyinde aynı.
  - `test_rust_dock_result_schema`: anahtarlar ve türler `dock()` ile aynı; `write_outputs` hatasız; en çok 9 poz; `engine == "rust"`.
  FAIL.
- [ ] **Adım 2: Yaz:** PASS.
- [ ] **Adım 3: Tam takım, STATE, commit:** `Plan 8 Görev 5: Rust cila ve dock akışı (T1 c), iş parçacığından bağımsız aday listesi`.

### Görev 6: kite-judge bağlantısı (`--engine`)

**Dosyalar:**
- Değiştir: `package/kite_judge/dock_pipeline.py` (`kite_run(..., engine)`), `package/kite_judge/cli.py` (`dock --engine numba|rust`, varsayılan `numba`), `package/kite_judge/errors.py` (gerekirse `E_ENGINE`), `tests/test_package_dock.py`, `tests/test_package_cli.py` (varsa; yoksa `test_package_dock.py` içinde)

**Arayüzler:**
- `dock_pipeline.run_dock(..., engine="numba")`: `engine="rust"` ise `rust_engine.dock_rust`; `kite_core` içe aktarılamazsa `PackageError("E_ENGINE")`, çıkış 4.
- `reproduce-test` ve `train` motor seçeneği almaz; her zaman `numba` (README'de yazılı).

- [ ] **Adım 1: Testler:** `test_engine_rust_missing_exit4` (monkeypatch ile içe aktarma hatası, çıkış 4, numba'ya geçmez); `test_rust_panic_is_case_error` (sahte panik, `dock_result.json` hata, çıkış 3); `test_dock_engine_field` (iki motorda `engine` alanı); `test_reproduce_has_no_engine_flag`. FAIL, yaz, PASS.
- [ ] **Adım 2: Duman:** ilk tune vakası `kite-judge dock --engine rust --threads 10`; çıkış 0, 14 poz, öznitelikler sonlu, süre kaydı.
- [ ] **Adım 3: Tam takım, STATE, commit:** `Plan 8 Görev 6: kite-judge dock --engine numba|rust`.

### Görev 7: B kapısı T2 ve T3 (tune 124 x 3)

**Dosyalar:**
- Oluştur: `package/tools/b_gate.py`
- Değiştir: `tests/test_package_gates.py`, `docs/STATE.md`

**Arayüzler:**
- `b_gate.freeze() -> Path`: `artifacts/<UTC>_pkg_b/protocol_freeze.json`. Eşikler DESIGN_E 3'ten: T2 H0 top-1 `0,446 +- 0,03`; vaka-tohum başına en iyi kesin skor farkı `d = numba_best - rust_best` (kesin skor küçük daha iyi; d < 0 Rust kötü) ortancası `>= -0,5`. T3 H2 top-1 `>= 0,613 - 0,02`; H2 (Rust eksi Numba) vaka eşlemeli bootstrap %95 GA alt sınırı `> -0,04` (BOOT_N 10000, BOOT_SEED 20261004, `kite_dev._boot_ci`); tavan `0,825 +- 0,03`. T1 sonuçları (Görev 3 ve 5 test raporları) dondurmaya yazılır. Numba başvurusu: `artifacts/20261008T133725Z_judge_eval_full/picks.jsonl` (H0, H2, tavan) ve K3 havuzunun `run.json` kesin skorları; analiz başvurunun 0,446, 0,613 ve 0,825'i yeniden verdiğini önce denetler.
- `b_gate.run(study, parallel=12)`: 372 vaka-tohum, `kite-judge dock --engine rust --threads 1` (WSL, `prepared_from_pb1`), satırlar `rows.jsonl` (id, seed, rc, h0, h2, oracle RMSD'leri, rust_best, süre); yarıda kalırsa sürer.
- `b_gate.analyze(study) -> dict`: tek seferlik; `passed = T1 and T2 and T3`; hata ve eksik paydada başarısız.

- [ ] **Adım 1: Testler:** `test_b_analyze_thresholds` (sentetik; her eşiğin iki yanı), `test_b_reference_reproduces` (başvuru dosyasından 0,446, 0,613, 0,825), `test_b_freeze_counts` (372). FAIL, yaz, PASS.
- [ ] **Adım 2: Kuyruk:** freeze, run (tahmin 372 x ~2 dk / 12 ≈ 1 ile 1,5 sa), analyze. Kalırsa dur ve tartış.
- [ ] **Adım 3: STATE, commit:** `Plan 8 Görev 7: B kapısı (T1, T2, T3) <sonuç>`.

### Görev 7b (kullanıcı kararı 10.10.2026): B2 eşdeğerlik kapısı (DESIGN_E 3b)

**Dosyalar:** Oluştur `package/tools/b2_gate.py`, `tests/test_package_b2_gate.py`; değiştir `docs/STATE.md`.

**Arayüzler:** `b2_gate.freeze() -> Path` (`artifacts/<UTC>_pkg_b2/protocol_freeze.json`; tohumlar 20261101 ile 20261106, eşikler DESIGN_E 3b); `b2_gate.run(study, engine)` (`rows_<engine>.jsonl`, yarıda kalırsa sürer); `b2_gate.analyze(study) -> dict` (tek seferlik; `passed = T1 and E1 and E2 and E3 and E4`).

- [ ] **Adım 1: Testler** (sentetik eşik iki yanı, eksik paydada, tek seferlik, dondurma içeriği). FAIL, yaz, PASS.
- [ ] **Adım 2: Kuyruk:** takım ve commit, freeze, run numba, run rust (744 + 744 koşu, tahmin 4 ile 5 sa), analyze. Kalırsa dur ve tartış.
- [ ] **Adım 3: STATE, commit:** `Plan 8 Görev 7b: B2 kapısı <sonuç>`. Görev 8'in "kapı geçtiyse" koşulu B2 için de geçerlidir.

### Görev 8 (kapı geçtiyse): imaj 2.0.0, R0, R1, bench ve sürüm

**Dosyalar:**
- Değiştir: `package/Dockerfile` (Rust derleme aşaması ya da hazır tekerlek kopyası; kurulum `--no-deps`), `package/tools/build_context.py` (tekerlek ve vendor), `package/kite_judge/__init__.py` (`2.0.0`), `package/kite_judge/cli.py` (varsayılan motor `rust`), README'ler, NOTICE, `kite-judge.def`, `package/THIRD_PARTY_LICENSES` (PyO3, rust-numpy, rand_pcg, rayon ve bağımlılıkları; `third_party_licenses.py`), `docs/STATE.md`

- [ ] **Adım 1: Testler:** `test_version_consistent` (2.0.0), `test_default_engine_rust`, `test_third_party_lists_rust_crates`. FAIL, yaz, PASS.
- [ ] **Adım 2: Kuyruk:** `build_image.sh 2.0.0`, `r0.sh 2.0.0`, `r1_run.sh 2.0.0` (R1: WSL ve konteyner aynı motorla, bayt düzeyinde), `bench` 2.0.0 (Görev 1 protokolü, `--engine rust`). R0 ya da R1 kalırsa dur.
- [ ] **Adım 2b (kullanıcı kararı 09.10.2026): araçlar arası hız ölçümü ve tune doğruluk tablosu.** `package/tools/bench_tools.py` (freeze, run, analyze), `tests/test_package_bench_tools.py`. Aynı 10 tune vakası ve tohum: Vina tek başına (`--cpu 1`, `--cpu 16`), LIPDock 0.3.0 (`bin/windows/lipdock.exe`, SHA256 dondurulur; fiziksel sıra ve `--run_gnn_gpu`); kite-judge 1.0, 1.1, 1.1.1, 2.0 kendi bench çalışmalarından. Doğruluk: 372 tune vaka-tohumunda var olan kayıtlardan betimleyici tablo (yeni koşu yok). Test kümesi açılmaz.
- [ ] **Adım 3:** README ve STATE'e 1.0, 1.1, 2.0 karşılaştırma tablosu; "Vina'yı geçer" iddiası 2.0 için yazılmaz (DESIGN_E 3). Commit, etiket `kite-judge-v2.0.0`: `Plan 8 Görev 8: kite-judge 2.0.0 (Rust motoru varsayılan), R0 ve R1 geçti`.
