# KITE Plan 7: hız çekirdeği A evresi (kite-judge 1.1.0 ve 1.2.0) uygulama planı

> **Ajanlar için:** GEREKLİ ALT BECERİ: superpowers:executing-plans (yürütme yöntemi Native, kullanıcı kararı: alt ajan yok). Adımlar `- [ ]` ile izlenir.

**Hedef:** Sonucu bayt düzeyinde değiştirmeden `kite-judge dock` hızını artırmak. 1.1.0'da Vina docking çok çekirdekte koşar ve öznitelik adımındaki 28 Vina çağrısı paralel ön hesaplanır. 1.2.0'da öznitelik Vina skorları Vina 1.2.7 kütüphanesiyle, vaka başına tek ızgaradan hesaplanır. Her sürüm DESIGN_E kapısıyla doğrulanır.

**Mimari:** Yeni modül `package/kite_judge/fast.py` üç parça içerir:
- `vina_dock`: dondurulmuş Vina komutunun aynısı, yalnız `--cpu N`.
- `prefetch_vina`: 14 pozun Vina girdilerini dondurulmuş adlarla yazar ve 28 çağrıyı paralel koşar.
- `cached_vina`: dondurulmuş `kite_judge_feat.vina_raw` fonksiyonunu geçici olarak önbellekten okuyan bir fonksiyonla değiştiren bağlam yöneticisi.

`dock_pipeline` bunları çağırır. Dondurulmuş `_row_features` aynen koşar; `ALGO_FREEZE` kapsamındaki dosyalar değişmez. 1.2'de `prefetch_vina` için ikinci bir arka uç gelir: kütüphane. Önbellek ve dondurulmuş akış aynı kalır.

**Teknoloji:** Python 3.13.15 (iki ortam, kilitli), Vina 1.2.7 ikilisi (değişmez), 1.2'de Vina 1.2.7 Python bağlaması (kullanıcı onayıyla), Docker (WSL), mevcut paket araçları (`build_context.py`, `r1.py`, `selftest`).

**Tasarım belgesi:** `docs/DESIGN_E_SPEED.md` (kullanıcı onayı 09.10.2026). Plan onu uygular; yürütücü ikisini birlikte okur. B evresi ayrı plan (`docs/PLAN8_SPEED_B.md`, 1.2 çıktıktan sonra).

## Genel Kısıtlar

- `data/`, `baselines/`, `literature/`, `third_party/`, `legacy_reference/` salt okunur; çıktılar `artifacts/<UTC>_<ad>/` ve büyük veri `~/kite_wsl/package/`.
- `package/ALGO_FREEZE.json` kapsamındaki 51 dosya değişmez (`test_algo_files_unchanged`).
- Test (222) ve val kilitli; 2. aşamada test açılmaz (DESIGN_E 4). `prepared_from_pb1` yalnız tune.
- Kapı eşikleri DESIGN_E 2.1 ve 2.2'den, koşudan önce dondurma dosyasına yazılır; sonuca göre değişmez. Kapı kalırsa dur, kayda geç, kullanıcıyla tartış.
- Paket kurulumu ve ağ yalnız kullanıcı onayıyla, sabit sürümle (1.2'deki Vina bağlaması ve imaj derlemesi). Uzak git ve kayıt deposu yok.
- Sessiz geri dönüş yok: Vina kütüphanesi yüklenemezse çıkış 4 (DESIGN_E 4). `run.json` ve `dock_result.json` şu alanları yazar: `engine` ("numba"), `vina_backend` ("binary" ya da "library"), `threads`, `package_version`.
- Komutlar WSL iş kuyruğuyla (`.superpowers/sdd/_scripts/q.sh`; etkin çalıştırıcı, `alive` dosyası taze olan son `artifacts/<UTC>_runner/`). Cowork kabuğunda git yalnız okuma. Commit iletileri `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` ve `Claude-Session: https://claude.ai/code/session_014BAn8nuHT8HTdcYtLMSHdf` satırlarıyla biter.
- Takım komutu `PYTHONPATH=src:tools:package $PY -m pytest -q -p no:cacheprovider tests`. Her görev sonunda tam takım, yerel commit ve `docs/STATE.md` (komutlar, çıkış kodları, test sayıları, sınırlar, sıradaki iş). Küçük örnekten üstünlük iddiası yazılmaz; em-dash yok; kaynakta olmayan değer `# SOURCE_GAP:`.
- Tohum 20260926; tune tohumları `kite_judge_common.TUNE_SEEDS`; bootstrap ayarları kullanılmaz (A evresi kapıları eşitlik sınar).

## İnceleme Odağı

1. Ön hesapta tek bir Vina çağrısının hata vermesi: dondurulmuş yolda hata pozun `errors` listesine `vina_score` ya da `vina_local` olarak düşer. Önbellekli yol aynı istisnayı aynı anda yeniden atmalı ve öznitelik vektörü ile `errors` birebir aynı olmalı. Test `test_prefetch_error_same_as_frozen` (Görev 2).
2. `cached_vina` içinden istisna çıkması: `kite_judge_feat.vina_raw` her durumda özgün haline dönmeli. Test `test_cached_vina_restores_on_exception` (Görev 2).
3. Önbellekte olmayan bir anahtar istenmesi: sessizce farklı sonuç vermemeli. Özgün `vina_raw` çağrılır, `n_cache_miss` sayılır ve `dock_result.json`'a yazılır. Beklenen değer 0; test `test_cache_miss_falls_back_and_counts` (Görev 2).
4. `--threads 1`: 1.0 ile birebir aynı yolu vermeli (ön hesap tek işçiyle, Vina `--cpu 1`). Test `test_threads1_equals_frozen_features` (Görev 2, yavaş).
5. Kütüphane biçimlendirmesinde yuvarlama sınırı: ikilinin yazdırdığı değerle kütüphanenin biçimlediği değer son hanede ayrılabilir. A2 kapısı 5.208 pozun hepsini sınar; birim testi `test_library_format_matches_binary_lines` (Görev 6).

---

### Görev 1: hız ölçüm aracı ve 1.0 taban ölçümü

**Dosyalar:**
- Oluştur: `package/tools/bench.py`, `tests/test_package_bench.py`
- Değiştir: `docs/STATE.md`

**Arayüzler (üretilen):**
- `bench.child_cpu_seconds(cmd: list[str], **popen_kw) -> tuple[int, float, float]`: komutu koşar; çıkış kodu, duvar saniyesi ve alt süreç ağacının kullanıcı ve sistem CPU saniyesi toplamı. `resource.getrusage(RUSAGE_CHILDREN)` farkıyla ölçülür; alt süreç ağacının torunları da beklenip toplandığı için kapsanır.
- `bench.freeze(version, code_root) -> Path`: `artifacts/<UTC>_pkg_bench_<version>/protocol_freeze.json`. Alanlar: kimlikler `sorted(load_ids("tune"))[:10]`, tohum 20260926, kipler `wall` (`--threads 16`) ve `cpu` (`--threads 1`), kod kökü ve git etiketi ya da HEAD.
- `bench.run(study)`: ölçüm WSL'de doğal koşar (konteyner içi CPU zamanı ana makinede `RUSAGE_CHILDREN`'a görünmez). Komut `PYTHONPATH=<code_root>/package $PY -m kite_judge dock --runtime <code_root>/package/runtime.wsl.json`; her vaka ve kip `child_cpu_seconds` ile. Satırlar `rows.jsonl`'a yazılır: `id, mode, rc, wall_s, cpu_s`.
- `bench.analyze(study) -> dict`: kip başına ortanca ve en kötü duvar süresi; ortanca çekirdek-saniye; `ligands_per_day_40core = 40 * 86400 / ortanca_cpu_s`. Çıktı `analysis.json`; tek seferlik.
- 1.0 tabanı için kod kökü, `git worktree add ~/kite_wsl/package/wt_1.0.0 kite-judge-v1.0.0` ile açılan ayrı çalışma ağacıdır (asıl çalışma ağacı ve HEAD değişmez). 1.1 ve 1.2 sürüm etiketlerinden aynı biçimde açılır; üç sürüm aynı koşulda ölçülür.

- [ ] **Adım 1: Başarısız testler:**
  - `test_child_cpu_seconds_counts_grandchildren`: `sh -c "python -c 'sum(range(3*10**7))'"` için `cpu_s` > 0,3 ve `rc` 0.
  - `test_analyze_medians_and_rate` (sentetik `rows.jsonl`).
  - `test_freeze_ids_are_tune_first10`.
- [ ] **Adım 2: Koş:** FAIL (modül yok).
- [ ] **Adım 3: Yaz:** `bench.py`.
- [ ] **Adım 4: Koş:** PASS.
- [ ] **Adım 5: 1.0 taban ölçümü (kuyruk):** çalışma ağacı `wt_1.0.0`; `bench.freeze("1.0.0", wt)`, `run`, `analyze`. Sonuç STATE'e.
- [ ] **Adım 6: Tam takım, commit:** `Plan 7 Görev 1: hız ölçüm aracı (duvar ve çekirdek-saniye), 1.0 taban ölçümü`.

### Görev 2: A1 kodu (`fast.py`) ve `dock` bağlantısı

**Dosyalar:**
- Oluştur: `package/kite_judge/fast.py`, `tests/test_package_fast.py`
- Değiştir: `package/kite_judge/dock_pipeline.py`, `package/kite_judge/__init__.py` (`__version__ = "1.1.0"`), `package/kite_judge/cli.py` (`dock` yardım metni), `tests/test_package_dock.py` (Vina hata testi `fast.vina_dock` üzerinden), `tests/test_package_workspace.py` (sürüm beklentisi `kite_judge.__version__`'dan okunur)

**Arayüzler:**
- `fast.vina_command(case, seed, out, cpu) -> list[str]`: `kite_judge_pool.vina_command(case, seed, out)` çıktısında yalnız `--cpu` değeri `cpu` olur.
- `fast.vina_dock(case, run_dir, seed, cpu) -> str`: `kite_judge_pool.vina_poses` ile aynı davranış. Aynı çıktı yolu, `vina.log`, zaman aşımı `VINA_TIMEOUT_S` ve hata iletisi biçimi korunur.
- `fast.prefetch_vina(case, entries, work, ident_seed, workers) -> VinaCache`:
  - Her giriş `k` için `work/f"{ident_seed}_{k}_in.pdbqt"` dosyasını, `pose_features` ile aynı içerikle yazar (`REMARK` satırları atılmış, sonda yeni satır).
  - `score_only` ve `local_only` çağrılarını `ThreadPoolExecutor(workers)` ile koşar. `local_only` çıktısı `work/"prefetch"/f"{ident_seed}_{k}_out.pdbqt"`'ye gider.
  - `VinaCache` = sözlük: `(girdi dosya adı, kip) -> ("ok", stdout, çıktı baytları ya da None)` ya da `("err", istisna)`.
  - Dosya adları `_row_features`'ın `pose_features`'a verdiği `stem = f"{ident_seed}_{k}"` ile aynıdır; anahtarlar dondurulmuş yolun üreteceği adlarla birebir eşleşir.
- `fast.cached_vina(cache) -> context manager`: `kite_judge_feat.vina_raw`'ı `lookup(case, ligand, mode, out=None)` ile değiştirir.
  - `("ok", ...)`: `local_only` ise çıktı baytlarını `out`'a yazar; stdout'u döndürür.
  - `("err", e)`: `e`'yi yeniden atar.
  - Anahtar yoksa özgün fonksiyonu çağırır ve `cache.misses`'ı artırır.
  - Çıkışta, istisna olsa da, özgün fonksiyonu geri koyar.
- `dock_pipeline.run_dock`: Vina docking `fast.vina_dock(case, work, seed, cpu=threads)` ile. Öznitelikler `with fast.cached_vina(fast.prefetch_vina(case, entries, tmp, "query", workers=threads)) as cache: poses = F._row_features(cs, entries, tmp, "query")` ile. `result`'a `n_cache_miss`, `engine="numba"`, `vina_backend="binary"` ve `package_version` eklenir.
- CLI `_dock`, `run.json`'a `engine`, `vina_backend` ve `threads` alanlarını yazar.

- [ ] **Adım 1: Başarısız testler:**
  - `test_vina_command_only_cpu_differs`.
  - `test_cached_vina_restores_on_exception`.
  - `test_cache_miss_falls_back_and_counts`: sahte özgün fonksiyon ve boş önbellek; dönüş değeri özgünün dönüşü, `misses == 1`.
  - `test_prefetch_error_same_as_frozen`: monkeypatch ile özgün `vina_raw` belirli bir dosya adında `RuntimeError` atar. Hem dondurulmuş hem önbellekli yolla `_row_features` koşulur (sahte `CaseScorers` yerine gerçek bir tune vakası; yavaş). Öznitelikler NaN dahil aynı, `errors` listeleri aynı olmalı.
  - `test_threads1_equals_frozen_features` (yavaş): bir tune vakası, K3 ve R05 girişleri; `workers=1` ve `workers=8` ile önbellekli yol, önbelleksiz dondurulmuş yolla bayt düzeyinde aynı öznitelik vermeli.
  - `test_vina_dock_cpu8_equals_r05` (yavaş): bir tune vakası, `fast.vina_dock(cpu=8)` metni `kite_dev._vina_texts` R05 metnine eşit.
  - `test_dock_result_has_backend_fields`: `test_package_dock` içindeki tune satırı yeniden üretimi testine `engine`, `vina_backend`, `threads` ve `n_cache_miss == 0` beklentileri eklenir; test `--threads 8` ile koşar ve K3 ile R05 bayt eşitliği beklentisi aynen kalır.
- [ ] **Adım 2: Koş:** FAIL.
- [ ] **Adım 3: Yaz:** `fast.py`; `dock_pipeline` ve `cli` değişiklikleri; sürüm 1.1.0. Mevcut `test_dock_vina_failure_degraded` `fast.vina_dock`'u yamar.
- [ ] **Adım 4: Koş:** PASS (yavaşlar kuyrukta).
- [ ] **Adım 5: Tam takım, commit:** `Plan 7 Görev 2: fast.py (Vina çok çekirdek, paralel öznitelik ön hesabı, önbellekli vina_raw), dock 1.1.0`.

### Görev 3: sürüm parametreli derleme ve R0, R1 araçları; imaj 1.1.0

**Dosyalar:**
- Oluştur: `package/tools/build_image.sh`, `package/tools/r0.sh`, `package/tools/r1_run.sh`
- Değiştir: `package/Dockerfile` (`LABEL` sürümü `ARG KJ_VERSION`'dan), `package/kite-judge.def` (`From: kite-judge-${VERSION}.tar` yorumu ve sürüm etiketi; dosya sürüm başına yeniden yazılır), `package/README.md` ve `package/README.tr.md` (sürüm ve `--threads` açıklaması), `package/NOTICE` (sürüm)

**Arayüzler:**
- `build_image.sh <version>`:
  - `build_context.py` ile bağlamı kurar ve `docker build --build-arg KJ_VERSION=<v> -t kite-judge:<v>` ile derler.
  - Arşivi `docker save` ile `~/kite_wsl/package/images/kite-judge-<v>.tar` olarak kaydeder.
  - `artifacts/<UTC>_kite_judge_image_<v>/` altına `image_id.txt`, `image_tar.sha256`, `build.log` ve `build_manifest.json` yazar.
  - `<v>` `kite_judge.__version__`'a eşit değilse çıkış 2.
- `r0.sh <v>`: Plan 6'daki R0 düzeni (`--network none`; `data`, `baselines`, `artifacts`, `docs`, `legacy_reference` salt okunur). Rapor `artifacts/<UTC>_pkg_r0_<v>/`.
- `r1_run.sh <v>`: Plan 6 Görev 9'daki düzen (`r1.py freeze`, 5 tune vakası, WSL ve konteyner, `--threads 10`, sonra `analyze`). Konteyner imajı `kite-judge:<v>`.

- [ ] **Adım 1:** `tests/test_package_build.py`'ye ekle: `test_version_consistent` (`__version__`, README başlığı, NOTICE ilk satırı ve `kite-judge.def` etiketi aynı sürüm); `test_build_image_rejects_version_mismatch` (betik, yanlış sürümle `bash` altında çıkış 2). FAIL.
- [ ] **Adım 2: Yaz:** betikleri ve belge değişikliklerini. PASS.
- [ ] **Adım 3: Kuyruk:** `build_image.sh 1.1.0`, `r0.sh 1.1.0` (geçmeli), `r1_run.sh 1.1.0` (geçmeli). Kalırsa dur.
- [ ] **Adım 4: Tam takım, commit:** `Plan 7 Görev 3: sürüm parametreli derleme, R0 ve R1 betikleri; imaj 1.1.0 R0 ve R1 geçti`.

### Görev 4: A1 kapısı ve 1.1.0 sürümü

**Dosyalar:**
- Oluştur: `package/tools/a1_gate.py`, `tests/test_package_gates.py`
- Değiştir: `docs/STATE.md`, `package/README.md` (hız tablosu)

**Arayüzler:**
- `a1_gate.freeze() -> Path`: `artifacts/<UTC>_pkg_a1/protocol_freeze.json`. Alanlar: eşikler (DESIGN_E 2.1 a, b, c), tune kimlikleri ve tohumları (372 vaka-tohum), 124 vakalık kimlik listesi, tohum 20260926, iki imajın kimliği (1.0.0 ve 1.1.0).
- `a1_gate.vina_invariance(study, cpus=(8, 16), parallel_cores=32)`:
  - Her vaka-tohum için `fast.vina_command(..., cpu=c)` koşar; çıktıyı `kite_dev._vina_texts` R05 metniyle bayt düzeyinde karşılaştırır.
  - Eşzamanlılık `parallel_cores // c` iş. Satırlar `invariance.jsonl`'a: `id, seed, cpu, equal, wall_s`.
- `a1_gate.identity(study)`:
  - 124 tune vakası `prepared_from_pb1` ile hazırlanır.
  - `kite-judge:1.0.0` ile `dock --threads 1`, 30 konteyner eşzamanlı.
  - `kite-judge:1.1.0` ile `dock --threads 16`, sırayla.
  - `r1.compare` ile karşılaştırılır; `order_equal` ek koşuldur. Satırlar `identity.json`'a.
- `a1_gate.analyze(study) -> dict`: `passed = invariance %100 eşit and identity hepsi eşit (poz dosyaları, öznitelik farkı 0, order_equal)`; R0 ve R1 raporlarının yollarını da ister ve `passed` alanlarını okur. Tek seferlik.

- [ ] **Adım 1: Başarısız testler:**
  - `test_a1_analyze_requires_all` (sentetik: tek eşitsizlik `passed false`).
  - `test_a1_identity_requires_order` (seçim aynı, sıra farklı ise kalır).
  - `test_a1_freeze_lists_372`.
- [ ] **Adım 2: Yaz:** PASS.
- [ ] **Adım 3: Kuyruk:** `freeze`, `vina_invariance`, `identity`, `analyze`. Beklenen süre 1 ile 1,5 saat.
- [ ] **Adım 4:** Geçtiyse `bench` 1.1.0 (Görev 1 protokolü, `kite-judge-v1.1.0` etiketinden çalışma ağacı; etiket bu adımdan önce konur). STATE ve README'ye 1.0 ile 1.1 karşılaştırma tablosu. Commit, ardından etiket `kite-judge-v1.1.0`. Kalırsa dur ve tartış.
- [ ] **Adım 5: Commit:** `Plan 7 Görev 4: A1 kapısı geçti (Vina çekirdek bağımsızlığı 372/372, 124 vakada bayt eşitliği); kite-judge 1.1.0`.

> **Durum (09.10.2026):** Görev 1 ile 4 tamam (1.1.0 notla yayınlandı, A1 kapısı b maddesinde 123/124 ile kaldı; ayrıntı `docs/STATE.md`). Görev 5 yoklaması cp313 tekerleği bulmadı; kullanıcı kararıyla A2 (Görev 5 Adım 3, Görev 6 ve 7) ertelendi, B evresine geçildi.

### Görev 5: Vina kütüphanesi yoklaması ve kurulum onayı

**Dosyalar:**
- Değiştir: `package/envs/kite.lock` (onaydan sonra), `package/envs/inventory.json` (yeni dondurma), `docs/STATE.md`

- [ ] **Adım 1: Yoklama (kuyruk, ağ: yalnız PyPI dizin sorgusu, kurulum yok):** `~/lipdock_wsl/uv/uv pip install --dry-run --python ~/kite_wsl/venv/bin/python --only-binary=:all: vina==1.2.7`. Hazır tekerlek ve bağımlılıkları (sürümleriyle) kaydedilir. Ayrıca Vina 1.2.7 kaynağındaki `Vina::show_score` ve `main` içindeki `score_only` ve `local_only` çıktı biçimleri (format dizgileri) okunur: kaynak `https://github.com/ccsb-scripps/AutoDock-Vina` etiketi v1.2.7, `src/lib/vina.cpp` ve `src/main/main.cpp`. Biçimler `docs/STATE.md`'ye alıntılanmadan, alan ve hassasiyet olarak not edilir.
- [ ] **Adım 2: Karar noktası:**
  - (i) Tekerlek varsa: kullanıcıya kurulum onayı sorulur. Mesaj: paket ve sürüm, bağımlılıklar, kurulacak ortamlar (WSL kite ortamı, imaj), `kite.lock` değişikliği.
  - (ii) Tekerlek yoksa: dur. Kaynaktan derleme seçeneği (gerekli sistem paketleri ve SWIG ya da Boost sürümleri) kullanıcıya sunulur; karar gelmeden Görev 6'ya geçilmez.
- [ ] **Adım 3 (onaydan sonra):** kurulum (`uv pip install`, sabit sürüm), `kite.lock` güncellenir (`requirements-truba.txt` ile eşitlik testi ayrıca güncellenir: TRUBA listesi değişmez, test kilit dosyasının truba listesini kapsamasını ister), envanter yenilenir. Tam takım. Commit: `Plan 7 Görev 5: Vina 1.2.7 Python bağlaması (kullanıcı onayı), kilit ve envanter`.

### Görev 6: A2 kodu (kütüphane arka ucu)

**Dosyalar:**
- Değiştir: `package/kite_judge/fast.py`, `package/kite_judge/dock_pipeline.py` (`vina_backend="library"`, sürüm `1.2.0`), `package/kite_judge/cli.py`, `tests/test_package_fast.py`

**Arayüzler:**
- `fast.LibraryScorer(case)`:
  - Yaratıcıda `vina.Vina(sf_name="vina", cpu=1, verbosity=0)`, `set_receptor(rigid_pdbqt_filename=receptor)` ve `compute_vina_maps(center=box.center_A, box_size=box.size_A, spacing=0.375)`.
  - `score(pdbqt_text) -> str`: ikilinin `--score_only` stdout'undaki enerji satırlarının aynısı. Yalnız ayrıştırıcıların okuduğu satırlar üretilir; biçim dizgileri Görev 5 Adım 1'deki kaynaktan.
  - `local(pdbqt_text, out_path) -> str`: `optimize()` sonrası ikilinin `--local_only` stdout'u ve `write_pose` ile ikilinin yazdığı poz dosyası biçimi.
  - Kütüphane içe aktarılamazsa `PackageError("E_ENV")` (çıkış 4).
- `fast.prefetch_vina(..., backend="binary"|"library")`: `library` kipinde tek bir `LibraryScorer` ile 28 değer sırayla hesaplanır (ızgara bir kez); önbellek biçimi aynı.
- `dock_pipeline`: varsayılan `backend="library"`; `run.json` ve `dock_result.json` `vina_backend` alanı.

- [ ] **Adım 1: Başarısız testler:**
  - `test_library_format_matches_binary_lines` (yavaş): bir tune vakasının 14 pozunda kütüphane stdout'u ve ikili stdout'u ayrıştırıldıktan sonra 8 öznitelik tam eşit; `local_only` poz dosyalarının koordinat satırları aynı.
  - `test_library_missing_raises_e_env` (monkeypatch ile içe aktarma hatası).
  - `test_prefetch_library_cache_shape` (anahtar kümesi ikili kipiyle aynı).
- [ ] **Adım 2: Koş:** FAIL. **Adım 3: Yaz.** **Adım 4: Koş:** PASS.
- [ ] **Adım 5: Tam takım, commit:** `Plan 7 Görev 6: Vina kütüphanesi arka ucu (vaka başına tek ızgara), dock 1.2.0`.

### Görev 7: A2 kapısı, imaj 1.2.0 ve sürüm

**Dosyalar:**
- Oluştur: `package/tools/a2_gate.py`
- Değiştir: `tests/test_package_gates.py`, `docs/STATE.md`, `package/README.md`, `package/README.tr.md`, `package/THIRD_PARTY_LICENSES` (Vina bağlaması bölümü; `third_party_licenses.py` yeniden koşulur)

**Arayüzler:**
- `a2_gate.freeze() -> Path`: `artifacts/<UTC>_pkg_a2/protocol_freeze.json`. Eşik: DESIGN_E 2.2; 372 vaka-tohum; girişler `kite_judge_feat.tune_case_job` ile aynı havuzdan (K3 ilk 9, R05 ilk 5).
- `a2_gate.run(study, workers)`: vaka-tohum başına iki yol. İkili yolda `prefetch_vina(backend="binary")`, kütüphane yolunda `backend="library"`. Her pozda 8 Vina özniteliği (`pose_features` ayrıştırmasıyla) ve `local_only` koordinatları karşılaştırılır. Satırlar `rows.jsonl`'a: `id, seed, n_poses, n_equal, mismatches[:5]`.
- `a2_gate.analyze(study) -> dict`: `passed = toplam poz 5208 and bütün pozlar eşit`. Tek seferlik.

- [ ] **Adım 1: Başarısız testler:**
  - `test_a2_analyze_single_mismatch_fails` (sentetik).
  - `test_a2_freeze_counts`.
  
  FAIL, sonra yaz, PASS.
- [ ] **Adım 2: Kuyruk:** `freeze`, `run` (30 işçi), `analyze`. Kalırsa dur ve tartış (tolerans kabulü ayrı karar; DESIGN_E 2.2).
- [ ] **Adım 3 (geçtiyse):** `build_image.sh 1.2.0` (kilit dosyası değiştiği için imaj ağ ister: onay Görev 5'te alınmıştı), `r0.sh 1.2.0`, `r1_run.sh 1.2.0`, `bench` 1.2.0. STATE ve README karşılaştırma tablosu (1.0, 1.1, 1.2). Commit, ardından etiket `kite-judge-v1.2.0`.
- [ ] **Adım 4: Commit:** `Plan 7 Görev 7: A2 kapısı geçti (5208/5208 poz eşit); kite-judge 1.2.0`.
