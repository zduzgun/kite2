# KITE Plan 6: kite-judge tekrar üretim paketi (DESIGN_D 1. aşama) uygulama planı

> **Ajanlar için:** GEREKLİ ALT BECERİ: superpowers:executing-plans (yürütme yöntemi Native, kullanıcı kararı: alt ajan yok). Adımlar `- [ ]` ile izlenir.

**Hedef:** Kapı T'yi geçen hakem iş akışını hiçbir algoritma dosyasını değiştirmeden `kite-judge 1.0.0` konteynerine paketlemek: dört komut (`prepare`, `dock`, `reproduce-test`, `train`), R0, R1 ve R2 doğrulaması, Apache-2.0 yayın dosyaları.

**Mimari:** `package/kite_judge` yalnız standart kütüphaneyle çalışan bir düzenleyicidir. Her komut çıktı klasöründe bir **çalışma alanı** kurar: dondurulmuş kod ağacının kopyası (`<out>/_ws/kite`) ve yapay ev dizini (`<out>/_ws/home`; içinde `kite_wsl/venv`, `lipdock_wsl/venv`, `lipdock_wsl/bin/vina`, `kite_wsl/bin/mmseqs`, `kite_wsl/judge/ccd_cache`). Ağır adımlar bu alanda `HOME`, `PYTHONPATH` ve `KITE_LIPDOCK_ROOT` ayarlı alt süreçlerde koşar. Böylece mevcut araçlardaki `Path.home()` ve `ROOT` göreli sabitler (Vina yolu, `JUDGE_ROOT`, `evalkit.CASES`, K3 dondurması, model yolları) hiçbir algoritma dosyası değişmeden yazılabilir yerlere çözülür. Varlıklar çalışma alanına özgün depo yollarına SHA256 denetimiyle yerleştirilir. Aynı düzenleyici konteyner dışında (WSL) `package/runtime.wsl.json` ile koşar; R1 ikisini karşılaştırır.

**Teknoloji:** Python 3.13.15; kite ortamı `package/envs/kite.lock` (14 paket, `tools/truba/requirements-truba.txt` ile aynı); hazırlık ortamı `package/envs/prep.lock` (bugünkü `~/lipdock_wsl/venv`); uv 0.12.22; Docker (WSL içinden Docker Desktop); Apptainer `.def` (TRUBA'da isteğe bağlı derleme); Vina 1.2.7; MMseqs2 18-8cc5c; LightGBM 4.7.0.

**Tasarım belgesi:** `docs/DESIGN_D_PACKAGE.md` (kullanıcı onayı 08.10.2026). Bu plan onu uygular; yürütücü ikisini birlikte okur.

## Genel Kısıtlar

- `data/`, `baselines/`, `literature/`, `third_party/`, `legacy_reference/` salt okunur. Yeni çıktılar yalnız `artifacts/<UTC damga>_<ad>/`, büyük veri `~/kite_wsl/package/`.
- **Algoritma dosyası değişmez:** `src/kitedock/**/*.py`, `src/kitedock/data/*.json`, `tools/kite_*.py` commit 496b3b6'daki içeriklerinde kalır. Koruma `package/ALGO_FREEZE.json` ve `test_algo_files_unchanged` (Görev 1).
- Test (222) kilitli. Yalnız `reproduce-test`, gömülü onay dosyasıyla `evalkit.test_gate` üzerinden açar; val hiçbir yolda açılmaz. R2 bilinen sonucun yeniden üretimidir; sonucuna bakılarak hiçbir kod, model ya da eşik değişmez.
- R1 ve R2 eşikleri DESIGN_D §3'te dondurulmuştur (R1: poz dosyaları aynı, öznitelik en büyük mutlak fark <= 1e-6, seçim 5/5; R2: hazırlık SHA %100, H2 seçim uyumu >= 0,99, kol başına top-1 farkı <= 0,005, "H2 Vina'yı geçer" kararı aynı). Kalırsa dur, kayda geç, kullanıcıyla tartış.
- **İmaj içeriği:** PoseBusters ya da PDBbind kaynaklı hiçbir yapı ya da koordinat imaja girmez (yalnız kimlik listeleri, SHA256'lar, kutu sayıları, RMSD sayıları). Gerekçe: imaj `.sif` olarak TRUBA'ya gidebilir; tune, val ve test kristal pozları TRUBA'ya gitmez. Uçtan uca fikstürler ve R2 yalnız yerelde, salt okunur bağlama (bind mount) ile koşar.
- Kristal koordinat arama başlangıcı olamaz. RMSD `evalkit`; hata veren vaka-tohum paydada başarısız.
- Kaynakta olmayan değer `# SOURCE_GAP:`; GOLD/PLANTS kodu ve adı yok; em-dash yok.
- Paket kurulumu ve ağ isteyen her adım (imaj derlemesi) kullanıcı onayıyla, sabit sürüm ve SHA256 ile. Uzak git ve kayıt deposu (registry) yok; imaj yalnız `docker save` arşivi.
- Komutlar WSL iş kuyruğuyla (`.superpowers/sdd/_scripts/q.sh`; etkin çalıştırıcı `alive` dosyası taze olan son `artifacts/<UTC>_runner/`). Cowork kabuğunda git yalnız okuma, `GIT_OPTIONAL_LOCKS=0`. Commit iletileri şu iki satırla biter: `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` ve `Claude-Session: https://claude.ai/code/session_014BAn8nuHT8HTdcYtLMSHdf`.
- Kuyrukta test komutu: `PYTHONPATH=src:tools:package $PY -m pytest -q` (`$PY` = `~/kite_wsl/venv/bin/python`). Her görev sonunda tüm testler, yerel commit, `docs/STATE.md` (komutlar, çıkış kodları, test sayıları, sınırlar, sıradaki iş). Küçük örnekten üstünlük iddiası yazılmaz.
- Çıkış kodları (tüm alt komutlar): 0 başarılı; 2 kullanım hatası (argparse, eksik ya da çelişen girdi, var olan çıktı klasörü); 3 vaka düzeyi hata (kayda geçti, çıktılar yazıldı); 4 doğrulama hatası (SHA, manifest, R2 kaldı).
- Sabit SHA256'lar: Vina `f31f774f723bba7bbe6e9d1c47577020eea9a8da16424284c043d22593570644`; MMseqs2 ikilisi `b7ef6e0e33df5dd4fa9cf988cbd8b4988c11a3a1255d2c377f13e1bb40c157fb`; `model_h1.txt` `c6ef593f3e0833c4775b18c8648e8ee1774addfd4d1ce0025e22f9374c8eace4`; `model_h2.txt` `f157546cb5773f1f2deab28f9843022564cdf6c0a2e37ef43a5e2c6b6df7e1d1`; PoseBusters zip `495a8f432ee5612c0dfa3cc582829f112bfca3c29dddc2db2c3a8dc7609e721c`; Kapı T `rows.jsonl` `ca02253e0b058fc7c38b5e2999b93a009aaeed98c886a425c9a5853bd68bece5`.

## Tasarımın netleştirilmesi (kullanıcı onayına sunulur)

Tasarımda açık kalan altı nokta bu planla şöyle bağlanır:

1. **İmaj içeriği** yukarıdaki kısıttaki gibidir; DESIGN_D §1'deki "test hazırlık SHA listesi" yalnız SHA ve kutu sayılarıdır.
2. **R0'daki "mevcut KITE takımı":** imajda koşan alt küme, içe aktarma kapanışı kite ortamında kalan test modülleridir. Motor B (torch, aimnet), RMSD-Pred ve LIPDock ikilisi testleri, bağımlılıkları tasarım gereği `kite.lock` dışında olduğu için çıkar. Liste `package/tests_in_image.txt` olarak Görev 8'de dondurulur ve STATE'e yazılır.
3. **Kullanıcı modunda RMSD:** `--box-ligand` ligandla aynı grafa sahipse hazırlık onu `reference_ligand.sdf` olarak yazar ve `dock` RMSD'yi rapor eder. Değilse `evalkit.Context` için `query.sdf` yer tutucu referans olur; RMSD hesaplanır ama hiçbir çıktıya yazılmaz.
4. **R2 seçim uyumu** seçilen pozun kimliğiyle (kaynak motor, motor içi sıra) ölçülür. Referans, Kapı T `rows.jsonl` ve dondurulmuş modellerden bir kez hesaplanıp gömülür (Görev 3).
5. **`prepare` genellemesi** pakette yeni koddur (`prep_user.py`); dondurulmuş `kite_judge_prep.prepare_judge_case` değişmez. `--box-ligand` ligandın kendisi olduğunda bayt düzeyinde aynı çıktı testle şarttır. `reproduce-test` özgün fonksiyonu kullanır.
6. **`train` adımları:** `--steps data,prep,pool,feat,train`. `data` adımı PoseBusters zip'ini (test ligandları dahil) okuduğu için TRUBA'da koşmaz; README TRUBA'da yalnız `pool` ve `feat` adımlarını anlatır.

## İnceleme Odağı

1. Apptainer `$HOME`'u bağladığında araçların kullanıcının gerçek `~/lipdock_wsl` ya da `~/kite_wsl` klasörüne çözülmesi. Test `test_workspace_home_isolated`: alt süreç `kite_k0.VINA`, `kite_judge_prep.LIPDOCK_PY`, `kite_judge_common.JUDGE_ROOT`, `evalkit.CASES` ve `NUMBA_CACHE_DIR` değerlerini yazar; hepsi çalışma alanı ya da önbellek kökü altında olmalı (Görev 4).
2. 2B SDF, atanmamış stereo merkezi, çok molekül ya da çok parça içeren ligand: çökme değil, `status: failed`, okunur neden (`E_STEREO`, `E_INPUT`), çıkış 3. Testler `test_prepare_unassigned_stereo_exit3` ve `test_prepare_multimol_sdf_exit3` (Görev 5).
3. Kutu seçeneği hiç verilmemesi, ikisinin birden verilmesi, sıfır ya da negatif boyut, var olan çıktı klasörü: çıkış 2, hiçbir dosya yazılmaz. Testler Görev 5'te.
4. Vina zaman aşımı ya da hatası: havuz yalnız KITE pozlarıyla sıralanır, `run.json` `degraded: "vina_failed"`, çıkış 3. Hiç poz yoksa çıktı SDF yazılmaz, çıkış 3. Test `test_dock_vina_failure_degraded` (Görev 6).
5. `--threads` değerinin pozları değiştirmesi: `threads 1` ve `threads 4` ile `poses.pdbqt` bayt düzeyinde aynı olmalı (yalnız `run.json` `workers` alanı farklı). Test `test_threads_identical` (Görev 6).

---

### Görev 1: envanter, kilit dosyaları, iskelet, manifest, algoritma koruması

**Dosyalar:**
- Oluştur: `package/kite_judge/__init__.py`, `package/kite_judge/__main__.py`, `package/kite_judge/manifest.py`, `package/envs/kite.lock`, `package/envs/prep.lock`, `package/envs/inventory.json`, `package/tools/algo_freeze.py`, `package/ALGO_FREEZE.json`, `tests/test_package_manifest.py`
- Değiştir: `.gitignore` (`package/build/` ekle), `docs/STATE.md`

**Arayüzler (üretilen):**
- `kite_judge.__version__ = "1.0.0"`; `__main__` `kite_judge.cli.main()` çağırır (cli Görev 4'te).
- `manifest.sha256_file(path) -> str`; `manifest.load(path) -> dict` (`{"files": [{"path", "sha256", ...}]}`); `manifest.verify(entries: list[dict], base: Path) -> list[str]` (eksik ya da SHA'sı uyuşmayan göreli yollar, sıralı); `manifest.write(path, entries)` (yola göre sıralı, var olan dosyayı ezmez: `FileExistsError`).
- `package/envs/inventory.json`: iki ortam için `sys.version`, `sys.executable` (`readlink -f`), `uv --version`, `uv pip freeze` metni.

- [ ] **Adım 1: Başarısız testler** (`tests/test_package_manifest.py`): `test_verify_detects_mismatch_and_missing`, `test_write_sorted_refuses_overwrite`, `test_algo_files_unchanged` (`verify(ALGO_FREEZE["files"], ROOT) == []`), `test_kite_lock_matches_truba_requirements` (yorum dışı satırlar `requirements-truba.txt` ile aynı küme), `test_locks_pinned` (her yorum dışı satır `ad==sürüm`).
- [ ] **Adım 2: Koş:** `pytest tests/test_package_manifest.py -q` -> FAIL (modül yok).
- [ ] **Adım 3: Envanter işi (kuyruk):** iki ortam için `python -VV`, `readlink -f`, `uv --version`, `uv pip freeze --python <py>`; çıktı `artifacts/<UTC>_pkg_inventory/`. `prep.lock` = `~/lipdock_wsl/venv` dondurması, düzenlenebilir (`-e`) ve yerel (`@ file:`) satırlar çıkarılıp `# dışarıda:` yorumuyla yazılır. Git URL'li ya da PyPI dışı bir satır çıkarsa dur ve kullanıcıya sor. `kite.lock` = `requirements-truba.txt` satırları.
- [ ] **Adım 4: Yaz:** `manifest.py`; `algo_freeze.py` (dosya içeriğini `git show 496b3b6:<yol>` ile alır ve SHA'lar; çalışma ağacından okumaz; `ALGO_FREEZE.json` yazar). Kuyrukta bir kez koş.
- [ ] **Adım 5: Koş:** testler PASS; tüm takım PASS (sayı STATE'e).
- [ ] **Adım 6: Commit:** `Plan 6 Görev 1: paket iskeleti, kilit dosyaları, manifest ve algoritma dondurma koruması`.

### Görev 2: LIPDock hazırlık kodunu vendor etme

**Dosyalar:**
- Oluştur: `package/tools/trace_vendor.py`, `package/kite_judge/prep_child.py`, `package/vendor/lipdock_prep/**`, `package/vendor/lipdock_prep/MANIFEST.json`, `tests/test_package_vendor.py`

**Arayüzler:**
- `prep_child.main(argv)` (hazırlık ortamında koşar): `--src DIR --id ID --folder DIR --ccd-cache DIR`; `kite_judge_prep.prepare_judge_case(src, id, folder, ccd_cache)` çağırır, `folder/result.json` yazar (`kite_judge_prep._write_result` ile); çıkış 0 (vaka hatası `result.json` içinde).
- `trace_vendor.py` (hazırlık ortamı): bir dev vakasını zip'ten geçici klasöre açar, `sys.addaudithook` ile `open` olaylarını ve `sys.modules` dosyalarını izleyerek `prepare_judge_case` çalıştırır. `LIPDOCK_ROOT` altında okunan her dosya ile `kite_judge_prep.LIPDOCK_MODULES` birleşimini göreli yolu korunarak `package/vendor/lipdock_prep/` altına bayt bayt kopyalar. `MANIFEST.json` girdileri `{path, sha256, source}`.

- [ ] **Adım 1: Başarısız testler:** `test_vendor_manifest_verifies`; `test_vendor_matches_source` (`LIPDOCK_ROOT` yoksa skip, gerekçeli); `test_vendor_has_lipdock_modules` (`LIPDOCK_MODULES` listesinin hepsi vendor'da); `test_vendor_prep_equivalence` (slow; `~/lipdock_wsl/venv` yoksa skip). Bu son test `KITE_LIPDOCK_ROOT=package/vendor/lipdock_prep` ile `prep_child`'ı iki dev vakasında koşar (`dev_ids.txt`'nin ilk iki kimliği, zip'ten, CCD önbelleği `kite_judge_prep.CCD_SEED`). `receptor.pdbqt`, `query.sdf`, `query.pdbqt` ve `reference_ligand.sdf` SHA256'ları `MANIFEST_SHA256.json` içindeki `data/prepared_pb1/cases/<id>/...` değerlerine eşit olmalı; `result.json` `box` alanı depodaki `result.json` ile birebir aynı olmalı.
- [ ] **Adım 2: Koş:** FAIL.
- [ ] **Adım 3: Yaz:** `prep_child.py`, `trace_vendor.py`. Kuyrukta `trace_vendor` koşar; vendor ağacı ve manifest oluşur.
- [ ] **Adım 4: Koş:** testler PASS. **`test_vendor_prep_equivalence` kalırsa dur:** R2'nin %100 hazırlık eşiği dondurulmuştur. Farkı `superpowers:systematic-debugging` ile bul, kayda geç, kullanıcıyla tartış. Eşik değişmez.
- [ ] **Adım 5: Tüm takım, commit:** `Plan 6 Görev 2: LIPDock hazırlık zinciri vendor (bayt düzeyinde, manifestli), hazırlık eşdeğerliği iki dev vakasında`.

### Görev 3: varlıklar

**Dosyalar:**
- Oluştur: `package/kite_judge/picks.py`, `package/tools/collect_assets.py`, `package/assets/` (aşağıdaki dosyalar ve `MANIFEST.json`), `~/kite_wsl/package/blobs/{vina,mmseqs,ccd_cache.tar}` (git dışı), `tests/test_package_assets.py`

**Arayüzler:**
- `picks.pick_index(scores) -> int` (en büyük skor, eşitlikte havuz sırası; `kite_judge_test.picks` ile aynı kural). `picks.reference_picks(rows: list[dict], boosters: dict) -> list[dict]`: her satır için `id, seed, error` ve `h1`, `h2` kolları için `{src, rank, rmsd}`; `h0`, `vina`, `oracle` için `rmsd`. Hata satırında kollar `None`.
- `assets/MANIFEST.json` girdisi: `{name, sha256, place, source}`. `place`, çalışma alanı kökünden göreli yol, `home:` önekli ev yolu ya da `null` (yalnız karşılaştırmada kullanılır).

| Varlık | place | kaynak |
|---|---|---|
| `model_h1.txt`, `model_h2.txt` | `artifacts/20261008T133348Z_judge_train_full/model_{h1,h2}.txt` | aynı yol |
| `train_cv.json`, `train_importance.json` | `null` | aynı çalışmadaki `cv.json`, `importance.json` |
| `k3_protocol_freeze.json` | `artifacts/20261004T202817Z_k3/protocol_freeze.json` | aynı yol |
| `pb2_analysis_runs.json` | `baselines/pb2_compare/analysis_runs.json` | aynı yol |
| `test_gate_freeze.json`, `test_analysis.json` | `null` | `artifacts/20261008T140821Z_judge_test_gate/` |
| `test_reference_picks.jsonl` | `null` | `picks.reference_picks` (Kapı T `rows.jsonl`) |
| `prep_reference.json` | `null` | 408 dev ve test kimliği için dört dosyanın SHA'sı (`MANIFEST_SHA256.json`), `box` ve `status` (`result.json`) |
| `test_gate_approval.json` | `null` | `{kind: "judge_test_gate_reproduction", user_approval: "Kapı T yeniden üretimi (DESIGN_D 3 R2); özgün onay: <freeze user_approval metni>", source_freeze_sha256}` |
| `vina` | `home:lipdock_wsl/bin/vina` (mod 755) | `~/lipdock_wsl/bin/vina` |
| `mmseqs` | `home:kite_wsl/bin/mmseqs` (mod 755) | `~/kite_wsl/bin/mmseqs` |
| `ccd_cache.tar` | `home:kite_wsl/judge/ccd_cache` (açılır) | `kite_judge_prep.CCD_SEED` ve `kite_judge_prep.CCD_CACHE` birleşimi |

- [ ] **Adım 1: Başarısız testler:** `test_assets_manifest_verifies`; `test_model_sha_matches_design` (yukarıdaki iki SHA); `test_reference_picks_consistent` (666 satır; `test_reference_picks.jsonl` RMSD'lerinden hesaplanan beş kol top-1 değeri `test_analysis.json` `top1` ile birebir aynı); `test_pick_index_tie_first` (`[0.2, 0.5, 0.5] -> 1`); `test_ccd_tar_deterministic` (küçük klasör iki kez paketlenir, SHA aynı); `test_ccd_union_conflict_raises` (aynı ad, farklı içerik -> `KiteError("E_CCD_CONFLICT")`); `test_assets_no_coordinates` (blob dışındaki hiçbir varlıkta `ATOM  `, `HETATM` ya da `M  END` satırı yok).
- [ ] **Adım 2: Koş:** FAIL.
- [ ] **Adım 3: Yaz:** `picks.py`, `collect_assets.py`. Kuyrukta: `rows.jsonl` SHA'sı yukarıdakine eşit değilse `E_SHA`. Üretilen `reference_picks` RMSD değerleri Kapı T `picks.jsonl` ile aynı değilse dur. Tar: sıralı adlar, mtime 0, uid ve gid 0, mod 644.
- [ ] **Adım 4: Koş:** testler PASS; tüm takım.
- [ ] **Adım 5: Commit:** `Plan 6 Görev 3: gömülü varlıklar (modeller, dondurmalar, referans seçimler, hazırlık SHA listesi) ve blob manifesti`.

### Görev 4: çalışma zamanı, çalışma alanı, run.json, CLI iskeleti

**Dosyalar:**
- Oluştur: `package/kite_judge/runtime.py`, `workspace.py`, `runinfo.py`, `cli.py`, `package/runtime.wsl.json`, `tests/test_package_workspace.py`

**Arayüzler:**
- `Runtime` (dataclass): `code_root, assets_dir, blobs_dir, kite_venv, prep_venv, lipdock_root, cache_root: Path`; `kite_python` ve `prep_python` = `<venv>/bin/python`. `Runtime.load(path=None)` sırası: argüman, `KITE_JUDGE_RUNTIME` ortam değişkeni, `/opt/kite/runtime.json`, `package/runtime.wsl.json`. Göreli yollar json dosyasına göre, `~` genişletilir.
- `CODE_PATHS = ("src", "tools", "package/kite_judge", "MANIFEST_SHA256.json", "data/posebusters_v1/dev_ids.txt", "data/posebusters_v1/test_ids.txt", "data/posebusters_v1/source/posebusters_benchmark_set_ids.txt", "splits/motorB")` (`__pycache__` hariç).
- `Workspace(out, root, home, rt)`; `make_workspace(out: Path, rt: Runtime) -> Workspace`: `out/_ws` varsa `E_EXISTS`. `CODE_PATHS` kopyalanır; `place` alanı dolu varlıklar SHA denetimiyle yerleştirilir (uyuşmazlık `KiteError("E_ASSET")`); ev bağlantıları `kite_wsl/venv -> rt.kite_venv`, `lipdock_wsl/venv -> rt.prep_venv`, `kite_wsl/cache -> rt.cache_root`.
- `Workspace.env() -> dict`: `HOME`, `PYTHONPATH=<root>/src:<root>/tools:<root>/package`, `KITE_LIPDOCK_ROOT=rt.lipdock_root`, `KITE_NUMBA_CACHE_ROOT=rt.cache_root/numba`, `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS` 1, `PATH`.
- `Workspace.run(python, args, *, log, timeout=None) -> int` (cwd `root`).
- `runinfo.write_run_json(out, *, command, argv, rt, inputs: dict[str, Path], seed, exit_code, errors, extra)`: alanlar `package_version, command, argv, started_utc, finished_utc, wall_s, envs` (iki ortamın `uv pip freeze` SHA'sı ve kilitle eşitlik bayrağı), `assets_manifest_sha256, inputs` (yol ve SHA256), `seed, exit_code, errors`.
- `cli.main(argv=None) -> int`: alt komutlar `prepare`, `dock`, `reproduce-test`, `train`. Ortak seçenekler `--out DIR` (var ve boş değilse çıkış 2) ve `--runtime PATH`. Bu görevde gövdeler `NotImplementedError` değil, Görev 5 ila 7'de doldurulan fonksiyonları çağırır; ayrıştırma testleri bu görevde.

- [ ] **Adım 1: Başarısız testler:** `test_runtime_resolution_order`; `test_workspace_layout` (kod yolları, varlık yerleri, bağlantılar); `test_workspace_asset_sha_mismatch_raises`; `test_workspace_home_isolated` (İnceleme Odağı 1); `test_workspace_load_ids_test_ok` (alt süreç `len(evalkit.load_ids("test")) == 222`); `test_run_json_fields`; `test_cli_out_not_empty_exit2`.
- [ ] **Adım 2: Koş:** FAIL.
- [ ] **Adım 3: Yaz** dört modülü ve `runtime.wsl.json` dosyasını (WSL yolları: `~/kite_wsl/venv`, `~/lipdock_wsl/venv`, `~/kite_wsl/package/blobs`, vendor, `~/kite_wsl/package/cache`).
- [ ] **Adım 4: Koş:** PASS; tüm takım.
- [ ] **Adım 5: Commit:** `Plan 6 Görev 4: çalışma alanı (kod kopyası, yapay ev dizini), çalışma zamanı çözümü, run.json, CLI iskeleti`.

### Görev 5: `prepare`

**Dosyalar:**
- Oluştur: `package/kite_judge/prep_user.py`, `tests/test_package_prepare.py`
- Değiştir: `package/kite_judge/cli.py`

**Arayüzler:**
- `prep_user.box_distance(xyz, center, size) -> np.ndarray` (nokta başına `norm(max(|x - c| - s/2, 0))`).
- `prep_user.prepare_user(protein_pdb, ligand_sdf, folder, *, box_ligand=None, center=None, size=None, ccd_cache) -> dict`: `prepare_judge_case` gövdesinin kopyası, şu farklarla:
  - (a) Sorgu grafı ve stereo/parça denetimi `ligand_sdf`'ten. SDF tek kayıt içermeli (`E_INPUT`). Konformer 3B ise `AssignStereochemistryFrom3D`, 2B ise ayrıştırmadan gelen stereo kullanılır; atanmamış merkez varsa `E_STEREO`.
  - (b) Cep kararlarında uzaklık `box_ligand` ağır atomlarına ya da açık kutuya (`box_distance`). Eşik `POCKET_KEEP_A`, kovalent kuralı aynı.
  - (c) Kutu `box_ligand` sınırları ± `PADDING_A` ya da verilen `center` ve `size`.
  - (d) `reference_ligand.sdf` yalnız `box_ligand` ağır atom grafı (kanonik izomerik SMILES) ligandınkine eşitse yazılır.
  
  Sabitler `kite_judge_prep`'ten içe aktarılır, kopyalanmaz. Sonuç alanları `prepare_judge_case` ile aynıdır; ek alanlar `box_mode` (`"ligand"` ya da `"explicit"`), `validated` (`box_mode == "ligand"`) ve `reference_graph_matches`.
- `prep_user.main(argv)` (hazırlık ortamında): `--protein --ligand --folder (--box-ligand | --center X Y Z --size A B C) --ccd-cache`; `result.json` yazar.
- `cli prepare`: çalışma alanı kurar, `prep_user`'ı hazırlık ortamında 900 s zaman aşımıyla koşar, `<out>/prepared/` altında `receptor.pdbqt`, `query.sdf`, `query.pdbqt`, `box.json` (`center_A`, `size_A`), `prep.json` (sonuç), varsa `reference_ligand.sdf`, sonra `<out>/run.json`. `status` `prepared_` ile başlamazsa çıkış 3.

- [ ] **Adım 1: Başarısız testler:**
  - Ayrıştırma (hızlı): `test_prepare_box_required_exit2`, `test_prepare_both_box_options_exit2`, `test_prepare_size_nonpositive_exit2`, `test_prepare_missing_file_exit2`; çıkış 2 ve hiçbir dosya yazılmamış olmalı.
  - Birim: `test_box_distance` (iç nokta 0; bir yüzün 3 Å dışı 3; köşe dışı köşegen uzaklığı).
  - Slow, hazırlık ortamı:
    - `test_prepare_user_equals_judge_on_dev`: iki dev vakası, `ligand = box_ligand = referans`. Dört dosyanın SHA'sı `prep_reference.json` ile aynı, `validated true`, `reference_graph_matches true`.
    - `test_prepare_unassigned_stereo_exit3`: stereo bilgisi silinmiş 2B SDF, `E_STEREO`.
    - `test_prepare_multimol_sdf_exit3`.
    - `test_prepare_explicit_box_validated_false`: aynı dev vakası, kutu `box.json`'dan; `validated false`, `reference_ligand.sdf` yok.
- [ ] **Adım 2: Koş:** FAIL.
- [ ] **Adım 3: Yaz** `prep_user.py` ve `cli prepare`.
- [ ] **Adım 4: Koş:** PASS (slow testler kuyrukta); tüm takım.
- [ ] **Adım 5: Commit:** `Plan 6 Görev 5: kite-judge prepare (ligand kutusu doğrulanmış yol, açık kutu doğrulanmamış), dondurulmuş hazırlıkla bayt eşdeğerliği`.

### Görev 6: `dock`

**Dosyalar:**
- Oluştur: `package/kite_judge/dock_pipeline.py`, `package/tools/prepared_from_pb1.py`, `tests/test_package_dock.py`
- Değiştir: `package/kite_judge/cli.py`

**Arayüzler:**
- `dock_pipeline.load_prepared(prepared: Path) -> dict`: `evalkit.load_case` anahtarları ve `has_reference`; `id = "query"`; `reference` dosyası `reference_ligand.sdf`, yoksa `query.sdf`. `prep.json` `status` `prepared_` ile başlamazsa `KiteError("E_NOT_PREPARED")`.
- `dock_pipeline.kite_run(case, run_dir, seed, mcfg, cache_dir, threads) -> (str, dict)`: `kitedock.dock.dock(case, seed, mcfg["n_runs"], polish_evals=mcfg["polish_evals"], workers=threads, cfg=GAConfig(**mcfg["cfg"]), cache_dir=cache_dir)`, ardından `write_outputs`. `kite_judge_pool.kite_poses` ile aynı, tek farkı `workers`. `mcfg = kite_judge_pool.motor_a_config()`.
- `dock_pipeline.build_entries(cs, kite_text, kite_run, vina_text) -> list[dict]`: `kite_judge_test.case_job` ile aynı giriş kuruluşu (önce KITE ilk `N_KITE`, sonra Vina ilk `N_VINA`). Vina metni `kite_judge_pool.vina_poses` ile.
- `dock_pipeline.rank(scores: np.ndarray) -> np.ndarray` = `np.argsort(-scores, kind="stable")`.
- `dock_pipeline.write_outputs_user(out, cs, entries, poses, scores_h2, probs_h1, arm, has_reference)`:
  - `ranked_poses.sdf`: seçilen kol sırasıyla 14 poz. Koordinatlar `kite_lib.model_params(cs.lig, cs.ctx, blk)` tam xyz'sinden; hata verirse yalnız ağır atomlu molekül ve `KITE_JUDGE_NOTE=heavy_atoms_only`. Özellikler: `KITE_JUDGE_RANK`, `KITE_JUDGE_SOURCE`, `KITE_JUDGE_ENGINE_RANK`, `KITE_JUDGE_H2`, `KITE_JUDGE_H1_PROB`, `KITE_JUDGE_CHEMPLP`, `KITE_JUDGE_VINA`, varsa `KITE_JUDGE_RMSD_REF`.
  - `top1.sdf`: ilk kayıt.
  - `features.tsv`: sütunlar `pool_index, src, engine_rank, h2_score, h1_prob`, 34 `FEATURE_NAMES`, `errors`.
- `dock_pipeline.main(argv)` (kite ortamında, çalışma alanında): `--prepared --out --seed 20260926 --threads 1 --arm h2|h1`. Modeller çalışma alanındaki yerlerinden yüklenir, SHA denetimiyle.
- `prepared_from_pb1.py`: `data/prepared_pb1/cases/<id>/` klasörünü `prepared/` biçimine çevirir (dosyalar, `box.json`, `prep.json` = `result.json`). Yalnız dev kimlikleri; test kimliği gelirse `E_LOCKED`.

- [ ] **Adım 1: Başarısız testler:**
  - Hızlı: `test_rank_stable_ties` (`[0.1, 0.3, 0.3, 0.2] -> [1, 2, 3, 0]`); `test_arm_h1_orders_by_h1` (sahte booster); `test_ranked_sdf_properties` (sahte girişler, beklenen özellik adları ve sırası); `test_no_rmsd_without_reference`; `test_dock_vina_failure_degraded` (İnceleme Odağı 4; `vina_poses` monkeypatch ile hata atar); `test_dock_not_prepared_exit3`; `test_prepared_from_pb1_refuses_test_id`.
  - Slow (WSL, yerel veri): `test_threads_identical` (bir tune vakası, `threads 1` ve `4`, `poses.pdbqt` bayt düzeyinde aynı); `test_dock_reproduces_tune_row` (bir tune vakası, tohum 20260926; KITE `poses.pdbqt` K3 `runs/<id>/s20260926/poses.pdbqt` ile, Vina pozları R05 metniyle (`kite_dev._vina_texts`) aynı; 14 öznitelik vektörünün tune öznitelik çalışması `features.jsonl` satırından en büyük mutlak farkı <= 1e-6).
- [ ] **Adım 2: Koş:** FAIL.
- [ ] **Adım 3: Yaz** `dock_pipeline.py`, `prepared_from_pb1.py`, `cli dock` (çalışma alanı, alt süreç, `run.json`, çıkış kodu).
- [ ] **Adım 4: Koş:** PASS. `test_dock_reproduces_tune_row` kalırsa dur ve `superpowers:systematic-debugging` uygula: R1'in anlamı bu eşdeğerliğe dayanır.
- [ ] **Adım 5: Tüm takım, commit:** `Plan 6 Görev 6: kite-judge dock (Kapı T akışı, H2/H1 kolu, sıralı SDF ve öznitelik tablosu), tune satırı eşdeğerliği`.

### Görev 7: `reproduce-test`, `train`, karşılaştırmalar

**Dosyalar:**
- Oluştur: `package/kite_judge/reproduce.py`, `package/kite_judge/train.py`, `package/kite_judge/compare.py`, `tests/test_package_reproduce.py`, `tests/test_package_train.py`
- Değiştir: `package/kite_judge/cli.py`

**Arayüzler:**
- `R2_PICK_AGREE = 0.99`, `R2_TOP1_TOL = 0.005`, `R3_CV_TOL = 0.01` (DESIGN_D §3).
- `reproduce.extract_cases(zip_path, ids, dest) -> None`: önce zip SHA (eşleşmezse `E_SHA`, çıkış 4), sonra `posebusters_benchmark_set/<id>/<id>_{protein.pdb,ligand.sdf}` -> `dest/<id>/`.
- `reproduce.prepare_all(ws, ids, src, workers) -> list[dict]`: `prep_child` hazırlık ortamında, vaka başına 900 s, iş parçacığı havuzu. Hedef `ws.root/data/prepared_pb1/cases/<id>/` (böylece `evalkit.load_case` çözülür); `cases.jsonl`.
- `compare.prep_match(cases_dir, prep_reference, ids) -> dict(n, n_match, mismatches=[{id, file, got, want}], box_mismatches=[...])`.
- `reproduce.run_gate(ws, workers) -> Path`: çalışma alanında sırasıyla `kite_judge_test freeze --name reproduce --user-approval <test_gate_approval.json metni>`, `run --study S --workers N`, `analyze --study S`. Dönen değer çalışma klasörü.
- `compare.picks_match(new_rows, boosters, ref_picks) -> dict` (kol başına `(src, rank)` uyumu, `n`, uyuşmayan ilk 40 vaka-tohum). `picks.reference_picks` yeniden kullanılır.
- `compare.r2_verdict(prep, picks_cmp, new_analysis, ref_analysis) -> dict(passed: bool, checks: dict)`. Denetimler: `prep_all_match`; `h2_pick_agree >= R2_PICK_AGREE`; beş kol için `|top1_new - top1_ref| <= R2_TOP1_TOL`; `h2_beats_vina` aynı.
- `cli reproduce-test --posebusters-zip PB.zip --out DIR [--workers N]`: sırasıyla extract, prepare (yalnız 222 test), `prep_match`, `run_gate`, `picks_match`, `r2_verdict`; `<out>/reproduction.json`, `run.json`. Geçerse çıkış 0, kalırsa 4.
- `train.STEPS = ("data", "prep", "pool", "feat", "train")`. `train.run_train(ws, *, pdbbind, pb_zip, steps, workers, state: Path) -> dict`:
  - Önce `<ws>/../PDBbind v2020.R1` -> `pdbbind` ve `ws.root/data/posebusters_v1/source/posebusters_paper_data.zip` -> `pb_zip` bağlantıları kurulur.
  - `data` adımından önce 186 dev vakası `prepare_all` ile hazırlanır (tune katman oranları `evalkit.CASES` altındaki `query.sdf` dosyalarından okunur).
  - Adımlar mevcut araçların alt komutlarıdır: `kite_judge_data freeze/run/analyze`; `kite_judge_prep freeze --data S --ids full`, `run`, `analyze`; `kite_judge_pool freeze --prep S`, `run`, `analyze`; `kite_judge_feat freeze --name feat_full --pool S`, `run`, `analyze`; `kite_judge_train freeze --name train_full --feat S --data S`, `run`, `analyze`.
  - Her adımın çalışma yolu `state` json dosyasına yazılır; `--resume` ile kalan adımlar koşar.
  - CCD ön getirme adımı yoktur (gömülü önbellek); önbellekte olmayan bileşen o vakayı başarısız yapar ve kayda geçer.
- `compare.r3_report(cv_new, cv_ref, imp_new, imp_ref) -> dict` (seçilen hiperparametreler aynı mı, amaç başına CV top-1 farkı, `within_tol`; kapı değil).
- `cli train --pdbbind DIR --posebusters-zip PB.zip --out DIR [--workers N] [--steps ...] [--resume]`.

- [ ] **Adım 1: Başarısız testler:**
  - `test_zip_sha_mismatch_exit4`
  - `test_prep_match_reports_file` (sentetik)
  - `test_r2_verdict_thresholds`: uyum 0,99 geçer, 0,9899 kalır; fark 0,005 geçer, 0,00501 kalır; hazırlık 221/222 kalır; karar değişirse kalır.
  - `test_picks_match_counts`
  - `test_reproduce_opens_only_test` (`run_gate` freeze argümanı test kapısı; val kimliği listede yok)
  - `test_train_steps_order_and_resume` (araç çağrıları monkeypatch ile kaydedilir; `--steps pool,feat` yalnız ikisini çağırır; `--resume` biten adımı atlar)
  - `test_r3_report`
- [ ] **Adım 2: Koş:** FAIL.
- [ ] **Adım 3: Yaz** üç modülü ve iki CLI alt komutunu.
- [ ] **Adım 4: Koş:** PASS; tüm takım.
- [ ] **Adım 5: Commit:** `Plan 6 Görev 7: reproduce-test ve train düzenleyicileri, R2 karar ve R3 rapor karşılaştırmaları`.

### Görev 8: imaj, lisans ve belgeler, derleme, R0

**Dosyalar:**
- Oluştur: `package/Dockerfile`, `package/kite-judge.def`, `package/runtime.container.json`, `package/bin/kite-judge`, `package/bin/selftest`, `package/tools/build_context.py`, `package/tools/select_image_tests.py`, `package/tests_in_image.txt`, `package/LICENSE`, `package/NOTICE`, `package/THIRD_PARTY_LICENSES`, `package/README.md`, `package/README.tr.md`, `tests/test_package_build.py`

**Arayüzler:**
- `select_image_tests.py`: `tests/test_*.py` dosyalarının AST içe aktarmalarını tarar. `torch`, `aimnet`, `kite_b`, `kite_rmsdpred`, `kite_lipdock`, `kite_lipdock_gnn` ya da bunları içe aktaran araç modüllerine dokunanları dışlar; kalan liste ve her dışlamanın gerekçesi `tests_in_image.txt` dosyasına yazılır. Dosya bu görevde dondurulur; kullanıcıya gösterilir.
- `build_context.py --out ~/kite_wsl/package/build`: `CODE_PATHS`, `tests/` (yalnız liste ve `conftest.py`), vendor, `assets/`, blob'lar, kilitler, `Dockerfile`, `bin/` ve `runtime.container.json` kopyalanır; üç manifest doğrulanır (uyuşmazlık çıkış 4); bağlam manifesti `build_manifest.json` yazılır.
- İmaj düzeni: `/opt/kite/repo` (kod ve testler), `/opt/kite/vendor`, `/opt/kite/assets`, `/opt/kite/blobs`, `/opt/envs/kite`, `/opt/envs/prep`, `/opt/kite/runtime.json`. Kullanıcı `kite` (uid 1000), `ENTRYPOINT ["/opt/kite/bin/kite-judge"]`, `ENV KITE_JUDGE_RUNTIME=/opt/kite/runtime.json`.
- `bin/kite-judge`: `exec /opt/envs/kite/bin/python -m kite_judge "$@"` (`PYTHONPATH=/opt/kite/repo/package`).
- `bin/selftest`: geçici bir çalışma alanı ev dizini kurar; iki ortamın `uv pip freeze` çıktısını kilitlerle, `sys.version` değerini `inventory.json` ile karşılaştırır; üç manifesti doğrular; `pytest` ile `tests_in_image.txt` ve `tests/test_package_*.py` dosyalarını koşar. `data/prepared_pb1` bağlanmamışsa veri isteyen testler gerekçeli skip olur.
- Dockerfile iki aşamalıdır:
  - Taban `python:3.13.15-slim-bookworm@sha256:<digest>` (digest onay adımında `docker pull` ile alınıp Dockerfile'a yazılır).
  - uv 0.12.22 GitHub sürüm arşivinden kurulur; SHA256 Dockerfile'da sabittir (kaynak: sürüm sayfasındaki `.sha256` dosyası).
  - Yorumlayıcı: `inventory.json` WSL ortamlarının uv yönetimli Python kullandığını gösterirse `uv python install 3.13.15`, göstermezse taban imajın Python'u. Ölçüt: imaj yorumlayıcısının `sys.version` dizesi envanterle birebir aynı olmalı. Seçim ve gerekçe STATE'e yazılır.
  - Kurulum `uv pip install --no-deps --only-binary=:all: -r <lock>`, ardından `uv pip check`.
- `kite-judge.def`: `Bootstrap: docker-archive`, `From: kite-judge-1.0.0.tar`, `%environment` içinde `KITE_JUDGE_RUNTIME`; `%runscript` `/opt/kite/bin/kite-judge`.
- Lisans dosyaları:
  - `LICENSE`: Apache-2.0 metni, yerel birincil kaynaktan bayt bayt (`packaging-26.3.dist-info` içindeki `LICENSE.APACHE`; yoksa `# SOURCE_GAP:` ile dur ve sor).
  - `NOTICE`: telif sahibi satırı bu adımda kullanıcıdan alınır (kişi ya da kurum; DESIGN_D §4 TTO notu).
  - `THIRD_PARTY_LICENSES`: DESIGN_D §4 listesi. Her paketin metni kendi `dist-info` klasöründen, MMseqs2 metni sürüm arşivinden; bulunamayan metin `# SOURCE_GAP:` olarak yazılır ve kullanıcıya bildirilir.
- README içeriği (DESIGN_D §4): kurulum (`docker load`, `apptainer build`), dört komut ve örnek, donanım ve süre beklentisi, bilinen sınırlar (GNINA testte 0,671 ile önde; 4 test vakasında Vina 900 s zaman aşımı; açık kutu yolu doğrulanmamış), TRUBA kuralı (`reproduce-test` ve `train --steps data` TRUBA'da koşmaz), lisans.

- [ ] **Adım 1: Başarısız testler** (`tests/test_package_build.py`, hızlı): `test_build_context_manifests_verify`; `test_build_context_has_no_structures` (bağlamda `data/prepared_pb1` ya da `.pdb`, `.sdf`, `.pdbqt` uzantılı dosya yok; vendor içindeki kod dışı veri dosyaları açıkça listelenmişse istisna); `test_tests_in_image_frozen` (liste dosyası ile `select_image_tests` çıktısı aynı); `test_license_texts_present`.
- [ ] **Adım 2: Koş:** FAIL. **Adım 3: Yaz** dosyaları; `select_image_tests` koş, listeyi kullanıcıya göster.
- [ ] **Adım 4: Kullanıcı onayı (kurulum ve ağ):** onay mesajı şunları listeler: Docker Hub'dan taban imaj (etiket ve çekildikten sonraki digest), uv 0.12.22 arşivi, gerekirse Python 3.13.15 standalone, PyPI'den iki kilit dosyasının paketleri, `NOTICE` telif sahibi satırı ve beklenen arşiv boyutu (`artifacts/` YandexDisk ile eşitlenir; boyut onay mesajında belirtilir). Onay gelmeden Adım 5 koşulmaz.
- [ ] **Adım 5: Derleme (kuyruk):** `build_context.py`, `docker build -t kite-judge:1.0.0`. Ardından `docker save` ile `artifacts/<UTC>_kite_judge_image/kite-judge-1.0.0.tar`; aynı klasöre SHA256, imaj kimliği, derleme günlüğü ve `build_manifest.json`.
- [ ] **Adım 6: R0 (kuyruk):** `docker run --rm --network none --entrypoint /opt/kite/bin/selftest -v <KITE>/data/prepared_pb1:/opt/kite/repo/data/prepared_pb1:ro kite-judge:1.0.0` -> çıkış 0. Sonuç ve test sayıları `artifacts/<UTC>_pkg_r0/`. Kalırsa dur.
- [ ] **Adım 7: Tüm takım, commit:** `Plan 6 Görev 8: Docker ve Apptainer tanımları, lisans ve README, imaj 1.0.0 derlemesi, R0 geçti`.

### Görev 9: R1 duman eşdeğerliği

**Dosyalar:**
- Oluştur: `package/tools/r1.py`, `tests/test_package_r1.py`

**Arayüzler:**
- `r1.freeze() -> Path`: `artifacts/<UTC>_pkg_r1/protocol_freeze.json` yazar. Alanlar: kimlikler `sorted(evalkit.load_ids("tune"))[:5]`, tohum 20260926, eşikler (`feature_max_abs 1e-6`, `picks 5/5`, poz dosyaları bayt düzeyinde aynı), imaj SHA256, `ALGO_FREEZE` SHA.
- `r1.compare(out_dir_wsl, out_dir_container, ids) -> dict(passed, per_case=[{id, kite_poses_equal, vina_poses_equal, feature_max_abs, pick_equal}])`.
- `r1.analyze(study)`: `analysis.json` (tek seferlik).

- [ ] **Adım 1: Test:** `test_r1_compare_detects_difference` (sentetik iki klasör). FAIL, sonra yaz, PASS.
- [ ] **Adım 2: Dondur:** `r1.freeze()` (koşudan önce).
- [ ] **Adım 3: Koş (kuyruk):** beş vaka için `prepared_from_pb1`; WSL'de `python -m kite_judge dock --runtime package/runtime.wsl.json`; konteynerde `docker run --network none -v ...` ile aynı komut; ardından `r1.analyze`.
- [ ] **Adım 4:** Geçerse STATE. Kalırsa dur; farkı `superpowers:systematic-debugging` ile bul, kayda geç, kullanıcıyla tartış. Eşik değişmez.
- [ ] **Adım 5: Commit:** `Plan 6 Görev 9: R1 (5 tune vakası, konteyner içi ve dışı)`.

### Görev 10: R2 test yeniden üretimi ve sürüm etiketi

**Dosyalar:**
- Değiştir: `docs/STATE.md`, `docs/DESIGN_D_PACKAGE.md` (yalnız durum satırı), `package/README.md` (yalnız R2 sonuç satırı)

- [ ] **Adım 1: Dondur:** `artifacts/<UTC>_pkg_r2/protocol_freeze.json`. Alanlar: DESIGN_D §3 R2 eşikleri, imaj SHA256, zip SHA256, işçi sayısı (WSL'de `nproc`), komut. Koşu yalnız yerelde; bu adım TRUBA'ya hiçbir dosya göndermez.
- [ ] **Adım 2: Koş (kuyruk):** `docker run --rm --network none -v <zip dizini>:/in:ro -v ~/kite_wsl/package/r2:/out kite-judge:1.0.0 reproduce-test --posebusters-zip /in/posebusters_paper_data.zip --out /out/run --workers <nproc>`. Beklenen süre yaklaşık `666 x 2,5 dk / nproc`. İlerleme runner günlüğünden izlenir.
- [ ] **Adım 3:** `reproduction.json` ve `run.json` dosyaları `artifacts/<UTC>_pkg_r2/` klasörüne kopyalanır. Çıkış 0 ve `passed: true` ise devam. Kalırsa dur: etiket yok; `reproduction.json` içindeki uyuşmazlıklar kayda geçer ve kullanıcıyla tartışılır.
- [ ] **Adım 4 (geçtiyse):** STATE girdisi (komutlar, çıkış kodları, R0, R1 ve R2 sayıları, sınırlar, sıradaki iş: 2. aşama tasarımı). DESIGN_D durum satırı `uygulandı`. Commit, ardından kuyrukta `git tag kite-judge-v1.0.0`.
- [ ] **Adım 5 (isteğe bağlı, ayrı kullanıcı onayıyla):** TRUBA'da `.sif` derlemesi (arşiv test verisi içermez) ve orada `selftest` (veri bağlanmadan; veri testleri gerekçeli skip). R3 için `train --steps pool,feat` yalnız kullanıcı isterse.
