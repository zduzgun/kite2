# KITE Plan 5: havuz hakemi (KITE + Vina havuzundan öğrenilmiş poz seçimi) uygulama planı

> **Ajanlar için:** GEREKLİ ALT BECERİ: superpowers:executing-plans (yürütme yöntemi Native, kullanıcı kararı: alt ajan yok). Adımlar `- [ ]` ile izlenir.

**Hedef:** PDBbind v2020.R1'den sızıntı süzgeçli bir eğitim kümesi kurup, KITE motor A ve Vina 1.2.7'nin kendi tuzak pozlarıyla LightGBM hakemi eğitmek ve tune'da (124 vaka x 3 tohum, 14 pozluk havuz) dondurulmuş kapılarla sınamak (Kapı P pilot, Kapı S2 tam veri).

**Mimari:** Altı araç, veri hattı sırasıyla: `kite_judge_data` (süzgeç, örnekleme) -> `kite_judge_prep` (LIPDock hazırlığı, `lipdock_wsl`) -> `kite_judge_pool` (KITE 9 + Vina 5 poz, RMSD etiketi) -> `kite_judge_feat` (poz başına 35 öznitelik; aynı kodla tune havuzu) -> `kite_judge_train` (gruplu 5 kat CV, dondurulmuş model) -> `kite_judge_eval` (tune, kapı). Ortak yardımcılar `kite_judge_common`. Büyük veri `~/kite_wsl/judge/<çalışma>/`, özet ve SHA listeleri `artifacts/<UTC>_judge_<ad>/`. Hepsi freeze/run/analyze düzeninde; analiz tek seferlik.

**Teknoloji:** Python 3.13 (`~/kite_wsl/venv`: NumPy, SciPy, RDKit 2025.9.4, Numba); yeni: `lightgbm` (sabit sürüm, Görev 1) ve MMseqs2 statik ikilisi (sürüm ve SHA256 kayıtlı, Görev 1). Hazırlık `~/lipdock_wsl/venv` (PDBFixer 8.6.1, OpenMM, Meeko 0.8.0, gemmi). Vina 1.2.7 `~/lipdock_wsl/bin/vina` (SHA256 `f31f774f723bba7bbe6e9d1c47577020eea9a8da16424284c043d22593570644`). TRUBA: Slurm betikleri `tools/truba/`.

**Tasarım belgesi:** `docs/DESIGN_C.md` (kullanıcı onayı 07.10.2026). Bu plan onu uygular; yürütücü ikisini birlikte okur. Yürütme yöntemi: Native (kullanıcı kararı 06.10.2026: "alt ajanlara verme").

## Genel Kısıtlar

- `data/`, `baselines/`, `literature/`, `third_party/`, `legacy_reference/` salt okunur; yeni çıktılar yalnız `artifacts/<UTC damga>_<ad>/` ve (büyük veri) `~/kite_wsl/judge/`.
- Test (222) ve val (62) kilitli: hiçbir yeni araç bu kimlikleri docking, skor veya değerlendirmeye almaz (`refuse_locked`; `test_kite_split.NEW_ENTRY_POINTS`). Tek istisna, tasarım 3.2'nin sızıntı süzgeci: PoseBusters dev ve test (408) vakalarının protein dizileri ve ligand yapıları yalnız dışlama kümesi kurmak için okunur; hiçbir skor, poz veya RMSD üretilmez (Görev 2).
- Kapı eşikleri `protocol_freeze.json` ile koşudan önce dondurulur (Kapı P: H1 >= 0,50; Kapı S2: H1 >= 0,565); tune sonucuna göre hiçbir model ayarı değişmez. Hiperparametre yalnız eğitim verisi içinde CV ile.
- Kristal koordinat arama başlangıcı olamaz. RMSD `evalkit` (graf/stereo eşlemeli, reseptör çerçevesi, fit yok); hata veren vaka-tohum paydada başarısız.
- Kaynakta olmayan değer `# SOURCE_GAP:`; GOLD/PLANTS kodu ve adı yok; em-dash yok.
- Paket kurulumu yalnız kullanıcı onayıyla, sabit sürümle, `tools/wsl/setup_judge.sh` ile. Veri ve kod dış servise gitmez; uzak git yok. TRUBA istisnası: yalnız koşu, rsync ile kullanıcının alanı; tune/val/test kristal pozları TRUBA'ya gitmez (Görev 7 rsync listesi bunu test eder).
- Komutlar WSL iş kuyruğuyla (`q.sh`; etkin çalıştırıcı `alive` dosyası taze olan son `artifacts/<UTC>_runner/`); Cowork kabuğunda git yalnız `GIT_OPTIONAL_LOCKS=0` ile ve yalnız okuma. Commit iletileri `Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>` ve `Claude-Session: https://claude.ai/code/session_014BAn8nuHT8HTdcYtLMSHdf` satırlarıyla biter.
- Her görev sonunda: tüm testler kuyrukta (`pytest -q`), yerel commit, `docs/STATE.md` (komutlar, çıkış kodları, test sayıları, sınırlar, sıradaki iş). Küçük örnekten üstünlük iddiası yazılmaz.
- Tohumlar: havuz 20260926; örnekleme 20261007; CV kat ataması 20261010; LightGBM `seed` 20261011; bootstrap `kite_dev.BOOT_N` 10000, `BOOT_SEED` 20261004.
- Tasarımdan tek sapma (bu planla kayda geçer, DESIGN_C 4'e dipnot olarak işlenir): Vina havuzu `--exhaustiveness 8 --num_modes 20 --energy_range 5`, ilk 5 poz. Gerekçe: tune havuzu (R05, `baselines/r05_dev_pool/protocol_freeze.json`) bu ayarla üretildi; eğitim havuzu değerlendirme havuzuyla aynı dağılımda olmalı. DESIGN_C'deki `--num_modes 9` ifadesi R05 ile uyuşmuyordu.

## Kaynaktan sabitlenen değerler

- Hazırlık sabitleri `legacy_reference/tools/posebusters_pilot.py`: `PADDING_A = 5.0`, `POCKET_KEEP_A = 6.0`, `COVALENT_A = 2.0`, `CASE_TIMEOUT_S = 900`, sorgu tohumları `(20260926, 20260927, 20260928)`; kutu = referans ağır atom sınır kutusu +- `PADDING_A`, `center_A`, `size_A`.
- Motor A dondurması `artifacts/20261004T202817Z_k3/protocol_freeze.json`: `n_runs 10`, `polish_evals 5000`, `cfg {n_islands 5, pop 100, n_ops 100000, n_keep 10, niche_rmsd 1.0, p_cross 0.475, p_mut 0.475, p_migr 0.05, sel_pressure 1.1}`, `success_A 2.0`, `timeout_s 900`.
- ChemPLP terim anahtarları `kitedock.reference.TERM_KEYS = (plp, hb, hb_ch, hb_cho, met, met_ch, met_coord, met_coord_ch, clash, tors, site)`.
- Vina `--score_only` terimleri `kite_k0.parse_vina_stdout` ile (gauss1, gauss2, repulsion, hydrophobic, hbond, toplam).
- Tune havuzu: K3 `artifacts/20261004T202817Z_k3/runs/<id>/s<seed>/poses.pdbqt` (ilk 9) + R05 `kite_dev._vina_texts(ids, seeds)` (ilk 5); `kite_rmsdpred.case_job` ile aynı havuz.
- PDBbind arşiv SHA256'ları DESIGN_C 3.1'deki gibi; `index/INDEX_general_PL.2020R1.lst` satır biçimi: `pdb_kodu çözünürlük yıl -logKd/Ki bağlanma_verisi // referans (ligand_adı)`; `#` ile başlayan satırlar başlık. Notlar (ör. `incomplete ligand structure`, `covalent`) satır sonundaki parantez ve yorum alanında; süzgeç satırın tamamında küçük harfe çevrilmiş alt dize arar.

## İnceleme Odağı

1. Bir PoseBusters kimliğinin PDBbind kimliğiyle büyük/küçük harf farkıyla çakışıp süzgeçten kaçması: karşılaştırma `lower()` ile, test `test_filter_excludes_pb_id_case_insensitive` (Görev 2).
2. MMseqs2 hiç çıktı üretmezse (boş m8) bunun "benzerlik yok" sayılması: boş sonuç ancak `mmseqs` çıkış kodu 0 ve sorgu FASTA'sı boş değilse kabul; aksi `E_MMSEQS`; test `test_mmseqs_nonzero_exit_raises` (Görev 2).
3. Hazırlık çocuğunun 900 s zaman aşımı ya da çökmesi: vaka `status=failed`, nedeniyle kayıt, hat durmaz; test `test_prep_child_timeout_recorded` (Görev 3).
4. Vina çıktısında 5'ten az poz ya da KITE'de 9'dan az poz: havuz kısa kalır, `n_kite`/`n_vina` kaydedilir, öznitelik ve eğitim kısa havuzu işler (z-değeri tek pozda 0); test `test_pool_short_vina_recorded` (Görev 4) ve `test_feat_single_pose_z_zero` (Görev 5).
5. Tune değerlendirmesinde öznitelik hesabı hata veren vaka-tohumun sessizce düşmesi: hata paydada başarısız sayılır (H1 için seçim yok = başarısız), `n_error` raporlanır; test `test_eval_error_counts_as_failure` (Görev 6).

---

### Görev 1: ortam, veri açma, ortak yardımcılar

**Dosyalar:**
- Oluştur: `tools/wsl/setup_judge.sh`, `tools/kite_judge_common.py`, `tests/test_kite_judge_common.py`
- Değiştir: `docs/STATE.md`

**Arayüzler (üretilen):**
- `kite_judge_common.JUDGE_ROOT = Path.home() / "kite_wsl" / "judge"`; `PDBBIND = JUDGE_ROOT / "pdbbind"`; `PDBBIND_SRC = ROOT.parent / "PDBbind v2020.R1"`; `PL_SHA = "715e50e6..."` (tam), `INDEX_SHA = "6b7a6613..."` (tam).
- `POOL_SEED = 20260926`, `SAMPLE_SEED = 20261007`, `FOLD_SEED = 20261010`, `LGB_SEED = 20261011`, `N_KITE = 9`, `N_VINA = 5`, `SUCCESS_A = 2.0`, `TUNE_SEEDS = (20260926, 20260927, 20260928)`.
- `load_judge_case(cases_dir: Path, ident: str) -> dict` (`evalkit.load_case` ile aynı anahtarlar: id, dir, query_sdf, query_pdbqt, receptor, reference, box; `result.json`'daki `status` `prepared_` ile başlamıyorsa `KiteError("E_NOT_PREPARED")`).
- `read_jsonl(path) -> list[dict]`, `write_jsonl(path, rows)` (üstüne yazmaz: var olan dosya `FileExistsError`), `sha_list(root: Path, out: Path) -> int` (göreli yol ve SHA256 satırları, sayısı).
- `new_study(name) -> Path` (`kite_dev.new_study` ile aynı mantık, `artifacts/<UTC>_judge_<ad>/`, ama `kite_dev` içe aktarılmaz: modül yalnız stdlib kullanır, `hashlib` ile SHA; `lipdock_wsl` ortamında da içe aktarılabilmeli); `judge_dir(study: Path) -> Path` = `JUDGE_ROOT / study.name` (oluşturur).
- `extract_pdbbind() -> dict` (SHA doğrular, `PDBBIND/P-L/` ve `PDBBIND/index/` yoksa açar, `PDBBIND/extract.json` yazar: sha'lar, klasör sayısı 19037, zaman).

- [ ] **Adım 1: Kullanıcıdan kurulum onayı** (mesaj: `lightgbm` sabit sürüm `~/kite_wsl/venv`'e; MMseqs2 statik Linux ikilisi `~/kite_wsl/bin/mmseqs`; sürümler ve SHA256 `setup_judge.sh` içine yazılır). Onay gelmeden Adım 4 koşulmaz.
- [ ] **Adım 2: `tests/test_kite_judge_common.py` başarısız testleri yaz:** `test_constants` (yukarıdaki değerler), `test_write_jsonl_refuses_overwrite`, `test_load_judge_case_not_prepared_raises` (tmp klasörde `result.json` `status: failed` -> `E_NOT_PREPARED`), `test_load_judge_case_keys` (`status: prepared_0.2.1` -> anahtar kümesi `evalkit.load_case` ile aynı).
- [ ] **Adım 3: Koş:** `PYTHONPATH=src:tools $PY -m pytest tests/test_kite_judge_common.py -q` -> ModuleNotFoundError ile FAIL.
- [ ] **Adım 4: `tools/wsl/setup_judge.sh` yaz:** `set -euo pipefail`; `~/kite_wsl/venv/bin/pip install "lightgbm==<sürüm>"` (sürüm: `pip index versions lightgbm` ile bulunan en yeni kararlı sürüm, onay mesajında bildirilen); MMseqs2: GitHub sürüm arşivi `mmseqs-linux-avx2.tar.gz` (sürüm etiketi sabit), indirme sonrası `sha256sum -c` (SHA betikte sabit; ilk indirmede hesaplanıp betiğe yazılır ve STATE'e kaydedilir), `~/kite_wsl/bin/mmseqs`'e kopya; sonunda `mmseqs version` ve `python -c "import lightgbm; print(lightgbm.__version__)"`. Kuyrukta koş: `bash tools/wsl/setup_judge.sh` -> çıkış 0.
- [ ] **Adım 5: `tools/kite_judge_common.py` yaz** (arayüzler yukarıda); `extract_pdbbind` `tarfile` ile `PDBBIND` altına açar (`filter="data"`), önce SHA256 (`hashlib`) doğrular, eşleşmezse `KiteError("E_SHA")`.
- [ ] **Adım 6: Koş:** testler PASS. Kuyrukta: `$PY -c "import kite_judge_common as C; print(C.extract_pdbbind())"` -> `n_complexes 19037`.
- [ ] **Adım 7: Tüm testler:** `PYTHONPATH=src:tools $PY -m pytest -q` -> PASS (sayı STATE'e).
- [ ] **Adım 8: Commit:** `git add tools/wsl/setup_judge.sh tools/kite_judge_common.py tests/test_kite_judge_common.py docs/STATE.md docs/PLAN5_JUDGE.md docs/DESIGN_C.md` (DESIGN_C 4 dipnotu); ileti `Plan 5 Görev 1: hakem ortamı (lightgbm, mmseqs2), PDBbind açma, ortak yardımcılar`.

### Görev 2: süzgeç ve örnekleme (`kite_judge_data`)

**Dosyalar:**
- Oluştur: `tools/kite_judge_data.py`, `tests/test_kite_judge_data.py`

**Arayüzler:**
- Tüketir: Görev 1 sabitleri; `evalkit.load_ids("dev")`, `evalkit.load_ids("test")`, `evalkit.CASES` (yalnız `reference_ligand.sdf`, `protein.pdb` okumak için; `legacy` zip yerine hazırlanmış klasör); `rdkit.Chem.rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)`; `gemmi`.
- Üretir: `parse_index(path) -> dict[id, dict(resolution: float|None, year: int, note: str)]` (satır sonu alanı küçük harf); `pdbbind_ids() -> list[str]` (`P-L/*/<id>/` klasörleri, sıralı); `chains_fasta(pdb_path, min_len=20) -> list[tuple[name, seq]]` (gemmi, polimer zincirler, tek harf dizisi); `write_fasta(items, path)`; `mmseqs_search(query_fa, target_fa, work, min_id=0.30, cov=0.50) -> set[str]` (`mmseqs easy-search q t out.m8 tmp --min-seq-id 0.30 -c 0.50 --cov-mode 0 --threads N`; dönen küme: en az bir eşleşmesi olan sorgu kimlikleri; sorgu adı `<id>_<zincir>` biçiminde, kompleks kimliği `_` öncesi); `mmseqs_cluster(fa, work, min_id=0.30, cov=0.50) -> dict[str, str]` (`easy-cluster`, `_cluster.tsv`: üye -> temsilci); `complex_groups(chain_cluster: dict) -> dict[id, int]` (bir zinciri aynı kümede olan kompleksler aynı grup; birleşik bileşen); `ligand_gate(sdf_path) -> tuple[bool, str]` (tasarım 3.2 madde 4: okunabilir, tek parça, atanmamış stereo yok, 6 <= ağır atom <= 60, peptit değil: 3'ten çok standart amino asit kalıntısı içeren SMARTS eşleşmesi `[NX3][CX4H]([*])C(=O)[NX3]` sayısı >= 3 ise peptit); `pb_fingerprints() -> list` (408 referans ligand ECFP4); `tanimoto_max(fp, fps) -> float`; `filter_all(study) -> list[dict]` (sıra 1..5, her atılan kayıt `exclusions.jsonl`'e `id, step, reason`); `strata(heavy, rotb) -> str` (`"h{6-20|21-35|36-60}_r{0-4|5-9|10+}"`); `tune_strata_fractions() -> dict[str, float]` (124 tune vakasının `query.sdf`'lerinden); `sample(kept: list[dict], n: int, seed: int) -> list[str]` (katman payı tune oranıyla orantılı, `round`, kalan en büyük artığa; katmanda yeterli vaka yoksa eksiği öbür katmanlardan sırayla; `random.Random(seed)`); `freeze(name, n_pilot=500)`, `run(study)`, `analyze(study)`; çıktılar: `judge_dir(study)/kept.jsonl` (id, resolution, year, heavy, rotb, stratum, group), `exclusions.jsonl`, `pilot_ids.txt` (500), `full_ids.txt`, `study/summary.json` (adım başına sayım, katman tablosu, grup sayısı).

- [ ] **Adım 1: Başarısız testler:** `test_parse_index_note_lowercase` (örnek satırla), `test_filter_excludes_pb_id_case_insensitive` (`"7NLL_RBV"` ve PDBbind `"7nll"` -> adım 1), `test_mmseqs_nonzero_exit_raises` (monkeypatch `subprocess.run` çıkış 1 -> `KiteError` kodu `E_MMSEQS`), `test_mmseqs_empty_m8_ok` (çıkış 0, boş dosya -> boş küme), `test_complex_groups_union` (A zincirleri {c1}, B {c1, c2}, C {c2} -> aynı grup; D {c3} ayrı), `test_ligand_gate_peptide_rejected` (tetrapeptit SMILES -> False), `test_ligand_gate_heavy_bounds` (5 ağır atom False, 6 True, 60 True, 61 False), `test_strata_labels`, `test_sample_proportional_and_deterministic` (aynı tohum aynı liste; katman payları tune oranına +-1), `test_sample_is_subset_of_kept`, `test_exclusion_rows_have_step`.
- [ ] **Adım 2: Koş:** `pytest tests/test_kite_judge_data.py -q` -> FAIL (modül yok).
- [ ] **Adım 3: `tools/kite_judge_data.py` yaz.** `main(argv)`: `freeze --name data --n-pilot 500`, `run --study`, `analyze --study`. `run` sırası: `extract_pdbbind` (varsa atlar), `parse_index`, PB kimlik kümesi (`dev`+`test`, `lower()`), PB zincir FASTA'sı (408 `protein.pdb`), PDBbind zincir FASTA'sı (19037 `*_protein.pdb`, gemmi), `mmseqs_search`, PB parmak izleri, adım 3-5, `kept.jsonl`; sonra `mmseqs_cluster` yalnız kalanlar üzerinde, `complex_groups`; `sample(kept, n_pilot, SAMPLE_SEED)` -> `pilot_ids.txt`; `full_ids.txt` = kalanların hepsi. Kalan < 2000 ise `summary.json` yazılır ve `KiteError("E_TOO_FEW")` ile durur.
- [ ] **Adım 4: Koş:** birim testler PASS.
- [ ] **Adım 5: Kuyrukta:** `$PY tools/kite_judge_data.py freeze --name data` ve `run --study <yol>` (MMseqs2 `--threads 24`; beklenen süre dakikalar) ve `analyze`. `summary.json`'daki sayımlar STATE'e: adım başına atılan, kalan, katman tablosu (tune oranı ile yan yana), grup sayısı, pilot 500'ün katman dağılımı.
- [ ] **Adım 6: Tüm testler, commit:** `Plan 5 Görev 2: PDBbind süzgeç (PB kimlik, MMseqs2 0,30/0,50, ECFP4 0,70, ligand kapısı, çözünürlük) ve katmanlı örnekleme (pilot 500)`.

### Görev 3: hazırlık (`kite_judge_prep`, lipdock_wsl)

**Dosyalar:**
- Oluştur: `tools/kite_judge_prep.py`, `tests/test_kite_judge_prep.py`

**Arayüzler:**
- Tüketir: `legacy_reference/tools/posebusters_pilot.py::prepare_case` mantığı (kopyalanıp uyarlanır; `legacy_reference` değişmez); `legacy_reference/tools` ve LIPDock paket yolları `sys.path`'e (`posebusters_pilot.py` üst satırlarındaki ile aynı; yürütücü oradan kopyalar); `~/lipdock_wsl/venv/bin/python`.
- Üretir: `prepare_judge_case(src_dir: Path, ident: str, folder: Path) -> dict` (`prepare_case` ile aynı sonuç sözlüğü; girdi `src_dir/<id>_protein.pdb` ve `<id>_ligand.sdf` zip yerine klasörden kopyalanır; `ccd_cache` `JUDGE_ROOT/ccd_cache`; durumlar `prepared_0.2.1`, `prepared_m1_only`, `engine_rejected`, `failed`); `run(study, ids_file, workers)` (vaka başına çocuk süreç `one --study --id`, `CASE_TIMEOUT_S = 900`, `OMP_NUM_THREADS=1`, `concurrent.futures.ProcessPoolExecutor` yerine `subprocess` + `ThreadPoolExecutor(workers)`; çıktılar `judge_dir(study)/cases/<id>/`, `logs/<id>.log`, `cases.jsonl` satır satır eklenir, yeniden başlatmada bitenler atlanır); `analyze(study)` (durum sayımı, aşama başına hata nedenleri ilk 20, süre dağılımı, `sha_list(cases)`); `main(argv)`: `freeze --name prep --data <data çalışması> --ids pilot|full`, `run --study --workers N`, `analyze --study`. Freeze `legacy` dosyasının SHA256'sını ve `lipdock_wsl` sürümlerini (`pip freeze` seçili) kaydeder.
- Çalışma `lipdock_wsl` yorumlayıcısıyla: kuyruk komutu `~/lipdock_wsl/venv/bin/python -B tools/kite_judge_prep.py ...` (`kite_judge_common` yalnız stdlib kullanır, bu ortamda da içe aktarılır; `evalkit` içe aktarılmaz).

- [ ] **Adım 1: Başarısız testler:** `test_prep_child_timeout_recorded` (monkeypatch `subprocess.run` -> `TimeoutExpired`; `cases.jsonl` satırı `status failed, stage process, reason timeout 900 s`), `test_prep_resume_skips_done` (var olan satır yeniden koşulmaz), `test_prepare_judge_case_box_padding` (lipdock ortamı yoksa `pytest.skip`; küçük sentetik ligand+protein ile `size_A = sınır kutusu + 10`), `test_common_imports_without_kite` (`kite_judge_common` `kitedock` olmadan içe aktarılır: `sys.modules` içinde `kitedock` yok).
- [ ] **Adım 2: Koş:** FAIL.
- [ ] **Adım 3: `tools/kite_judge_prep.py` yaz** (uyarlama: `z.read(...)` yerine `shutil.copyfile`; diğer adımlar birebir; aynı sabitler; `prepare_case`'in kullandığı dış modüller aynı adla).
- [ ] **Adım 4: Koş:** PASS (skip'ler kuyrukta lipdock ortamıyla ayrıca: `~/lipdock_wsl/venv/bin/python -m pytest tests/test_kite_judge_prep.py -q`).
- [ ] **Adım 5: Kuyrukta pilot:** `freeze --data <data> --ids pilot`, `run --workers 8`, `analyze`. Beklenen: vaka başına ~10-60 s; `prepared_*` oranı STATE'e (başarısızlık nedenleri de).
- [ ] **Adım 6: Tüm testler, commit:** `Plan 5 Görev 3: PDBbind vakaları için LIPDock hazırlık aracı (PoseBusters hattıyla aynı adımlar), pilot 500`.

### Görev 4: havuz ve etiket (`kite_judge_pool`)

**Dosyalar:**
- Oluştur: `tools/kite_judge_pool.py`, `tests/test_kite_judge_pool.py`
- Değiştir: `tests/test_kite_split.py:195-198` (`NEW_ENTRY_POINTS` += `("kite_judge_pool.case_job", _judge_pool)`)

**Arayüzler:**
- Tüketir: `kitedock.dock.dock(case, seed, n_runs, *, polish_evals, workers=1, cfg=GAConfig(**fz_cfg), cache_dir)`, `kitedock.dock.write_outputs(res, lig, query_pdbqt_text, outdir)`, `kitedock.ga.GAConfig`; `evalkit.Context`, `evalkit.poses_rmsd`, `evalkit.pdbqt_models`, `evalkit.vina_box_args`, `evalkit.refuse_locked`; `kite_k0.VINA`, `kite_k0.VINA_TIMEOUT_S`, `kite_k0.parse_vina_stdout`, `kite_k0.vina_total`; Görev 1 `load_judge_case`, `POOL_SEED`.
- Üretir: `K3_FREEZE = ROOT / "artifacts/20261004T202817Z_k3/protocol_freeze.json"`; `kite_poses(case, study, seed) -> str` (PDBQT metni; `dock(..., n_runs=fz["n_runs"], polish_evals=fz["polish_evals"], workers=1, cfg=GAConfig(**fz["cfg"]), cache_dir=judge_dir/grid_cache)` + `write_outputs` -> `runs/<id>/kite/poses.pdbqt`); `vina_poses(case, study, seed) -> str` (`vina --receptor --ligand query.pdbqt --exhaustiveness 8 --num_modes 20 --energy_range 5 --cpu 1 --seed <seed> <kutu> --out runs/<id>/vina/poses.pdbqt`); `pool_row(ident, ctx, kite_text, vina_text) -> dict` (`id, seed, has_positive, n_kite, n_vina, poses: [dict(src, rank, rmsd, score, xyz)]`; `score` KITE için `run.json` `poses[k]["exact"]`, Vina için `vina_total`; `xyz` ağır atom sorgu sırası, 4 ondalık); `case_job(ident, study) -> dict` (`refuse_locked(ident)` ilk satır; hata -> `status error`, `error` metni; süreler `kite_wall_s`, `vina_wall_s`); `freeze(name, prep_study, ids)`, `run(study, workers)` (`ProcessPoolExecutor`, `OMP/OPENBLAS/NUMBA_NUM_THREADS=1`; `pools.jsonl` satır satır, yeniden başlatmada bitenler atlanır), `analyze(study)` (`has_positive` oranı, KITE top-1 ve Vina top-1 başarı oranı eğitim verisinde (betimleyici), poz sayısı dağılımı, hata sayısı, süre, `sha_list(runs)`).

- [ ] **Adım 1: Başarısız testler:** `test_case_job_refuses_locked` (`test_kite_split` düzeni), `test_pool_row_labels` (sentetik ctx monkeypatch: `poses_rmsd` -> [1.2, 3.0] ve [0.8, 2.5, 4.0]; `has_positive True`, `rmsd` listesi, `src` sırası kite sonra vina), `test_pool_short_vina_recorded` (Vina metninde 3 model -> `n_vina 3`, satır yazılır), `test_pool_no_positive_flag` (hepsi > 2 -> `has_positive False`), `test_vina_command_args` (komut listesi: `--exhaustiveness 8 --num_modes 20 --energy_range 5 --cpu 1 --seed 20260926`), `test_kite_config_from_k3_freeze` (`GAConfig(**fz["cfg"])` alanları K3 ile aynı; `n_runs 10`, `polish_evals 5000`).
- [ ] **Adım 2: Koş:** FAIL.
- [ ] **Adım 3: `tools/kite_judge_pool.py` yaz.**
- [ ] **Adım 4: Koş:** PASS; `tests/test_kite_split.py -q` PASS (yeni giriş noktası).
- [ ] **Adım 5: Kuyrukta tek vaka uçtan uca:** `$PY tools/kite_judge_pool.py freeze --name pool_smoke --prep <prep> --ids <ilk 2 hazır vaka>`, `run --workers 2` -> `pools.jsonl` 2 satır, `poses.pdbqt` dosyaları var.
- [ ] **Adım 6: Kuyrukta pilot:** `freeze --name pool --prep <prep> --ids pilot`, `run --workers 24` (vaka başına KITE ~5-15 dk tek çekirdek; 500 vaka / 24 işçi ~ 3-5 saat), `analyze`. Sonuç STATE'e.
- [ ] **Adım 7: Tüm testler, commit:** `Plan 5 Görev 4: eğitim havuzu (KITE motor A 9 + Vina 5 poz, evalkit RMSD etiketi), pilot 500`.

### Görev 5: öznitelikler (`kite_judge_feat`; eğitim ve tune havuzları)

**Dosyalar:**
- Oluştur: `tools/kite_judge_feat.py`, `tests/test_kite_judge_feat.py`
- Değiştir: `tests/test_kite_split.py` (`NEW_ENTRY_POINTS` += `("kite_judge_feat.tune_case_job", _judge_feat)`)

**Arayüzler:**
- Tüketir: `kitedock.dock.DockProblem.from_case(case, cache_dir, torsion="mmff")` -> `.lig, .rec, .exact_fast.terms(xyz)` (TERM_KEYS) ve `.exact_fast.score(xyz)`; `kite_lib.model_params(lig, ctx, blk)` -> `(rv, tr, to, xyz, fit, hdev)` (tam xyz); `kite_k0._vina(case, ligand_pdbqt, "score_only")`, `kite_k0._vina_local_pose(case, ctx, lines, work, stem)`; `extra_terms.Context.from_case(case, lig, cache_dir)`, `extra_terms.compute(("strain_mmff", "desolv"), ectx, xyz)`; `evalkit.pdbqt_models`, `evalkit.pdbqt_atoms`, `evalkit.xyz_of`; `scipy.spatial.cKDTree`; Görev 4 `pools.jsonl` (eğitim) ve K3 + `kite_dev._vina_texts` (tune, `kite_rmsdpred.case_job` ile aynı havuz kuruluşu).
- Üretir: `FEATURE_NAMES` (sabit sıra, 35):
  `chemplp_total, chemplp_plp, chemplp_hb, chemplp_hb_ch, chemplp_hb_cho, chemplp_met, chemplp_met_ch, chemplp_met_coord, chemplp_met_coord_ch, chemplp_clash, chemplp_tors, chemplp_site, vina_total, vina_gauss1, vina_gauss2, vina_repulsion, vina_hydrophobic, vina_hbond, vina_local_total, vina_local_drop, vina_local_shift, strain_mmff, desolv, contacts_total, contacts_per_atom, out_of_box, own_rank, own_z, rmsd_other_nearest, neighbors_2A, src_vina, lig_heavy, lig_rotb, lig_charge, lig_rings`.
  `pose_features(prob, ctx, ectx, case, blk, work, stem) -> dict` (poz başına, havuz bağlamı hariç; hesaplanamayan terim `NaN` ve `errors` listesine ad); `pool_context(poses: list[dict]) -> list[dict]` (`own_rank` motor içi sıra, `own_z` motor içi skor z-değeri (tek poz veya sıfır sapma -> 0), `rmsd_other_nearest` öbür motorun pozlarına ağır atom RMSD'si en küçüğü (simetri eşlemesiz, sorgu sırası; öbür motor yoksa NaN), `neighbors_2A` havuzda 2 Å içindeki poz sayısı (kendisi hariç), `src_vina` 0/1); `contacts(rec_xyz_heavy, lig_heavy_xyz, box) -> (total, per_atom, out_of_box)` (4,0 Å; kutu dışı = merkez +- boyut/2 dışına çıkan ağır atom); `ligand_descriptors(mol) -> dict` (RDKit `CalcNumRotatableBonds`, `GetFormalCharge` toplamı, `CalcNumRings`); `case_job(ident, study, pool_row) -> dict` (eğitim: `id, seed, has_positive, poses: [dict(src, rank, rmsd, features: list[float] (FEATURE_NAMES sırası), errors)]`); `tune_case_job(ident, seeds, study, vina_texts=None) -> list[dict]` (`refuse_locked`; K3 ilk 9 + R05 ilk 5; aynı satır biçimi, tohum başına satır); `freeze(name, pool_study | None, tune: bool)`, `run(study, workers)`, `analyze(study)` (`NaN` oranı öznitelik başına, hata sayısı, süre; tune için ek: havuz başarı tavanı 0,825 ve KITE/Vina top-1 ile tutarlılık denetimi `artifacts/20261006T171409Z_rmsdpred_tune/analysis.json` değerleriyle, eşit olmalı); çıktı `judge_dir(study)/features.jsonl` ve `study/feature_names.json`.

- [ ] **Adım 1: Başarısız testler:** `test_feature_names_fixed` (35 ad, sıra), `test_feat_single_pose_z_zero` (tek Vina pozu -> `own_z 0.0`, `rmsd_other_nearest NaN` KITE yoksa), `test_pool_context_neighbors` (üç poz: iki tanesi 0,5 Å, biri 6 Å -> `neighbors_2A` [1,1,0]), `test_contacts_out_of_box` (kutu dışı iki atom -> 2), `test_pose_features_term_error_nan` (monkeypatch `extra_terms.compute` hata -> `strain_mmff NaN`, `errors` içinde `strain_mmff`), `test_tune_case_job_refuses_locked`, `test_features_length_matches_names`.
- [ ] **Adım 2: Koş:** FAIL.
- [ ] **Adım 3: `tools/kite_judge_feat.py` yaz.** Vina `--score_only` ve `--local_only` için poz PDBQT metni geçici dosyaya (`REMARK` satırları atılmış; `_vina_local_pose` ile aynı). `vina_local_drop = vina_total - vina_local_total`, `vina_local_shift` küçültülmüş pozun girdi poza ağır atom RMSD'si (fit yok, sorgu sırası).
- [ ] **Adım 4: Koş:** PASS; `test_kite_split` PASS.
- [ ] **Adım 5: Kuyrukta tune:** `freeze --name feat_tune --tune`, `run --workers 24`, `analyze` (372 vaka-tohum; tavan 0,825 ve Vina 0,554 tutarlılığı STATE'e).
- [ ] **Adım 6: Kuyrukta pilot:** `freeze --name feat_pilot --pool <pool>`, `run --workers 24`, `analyze`.
- [ ] **Adım 7: Tüm testler, commit:** `Plan 5 Görev 5: poz öznitelikleri (ChemPLP, Vina, gerilim, desolvasyon, temas, havuz bağlamı), tune ve pilot`.

### Görev 6: eğitim ve tune değerlendirmesi (`kite_judge_train`, `kite_judge_eval`), Kapı P

**Dosyalar:**
- Oluştur: `tools/kite_judge_train.py`, `tools/kite_judge_eval.py`, `tests/test_kite_judge_train.py`, `tests/test_kite_judge_eval.py`
- Değiştir: `tests/test_kite_split.py` (`NEW_ENTRY_POINTS` += `("kite_judge_eval.case_pick", _judge_eval)`)

**Arayüzler:**
- Tüketir: Görev 5 `features.jsonl` (eğitim ve tune), Görev 2 `kept.jsonl` (`group`); `lightgbm`; `kite_dev._boot_ci(diff, n_boot, seed)`, `BOOT_N`, `BOOT_SEED`, `kite_rmsdpred` tune analizi (`Q2 0.565`, Vina `0.554`, tavan `0.825`; `analysis.json`'dan okunur, elle yazılmaz).
- Üretir (`kite_judge_train`): `GRID = dict(num_leaves=(15, 31, 63), learning_rate=(0.03, 0.1), n_estimators=(300, 1000), feature_fraction=(0.8,))`; `load_matrix(features_jsonl, kept_jsonl) -> dict(X: ndarray (n, 35), y_rmsd, y_bin (rmsd <= 2), gain (rmsd <= 1 -> 2, <= 2 -> 1, else 0), group_id: ndarray (havuz), cluster: ndarray (protein grubu), has_positive)`; `folds(cluster, k=5, seed=FOLD_SEED) -> ndarray` (grup bazlı: gruplar karıştırılıp sırayla k kata, aynı grup tek katta); `cv_top1(X, y_bin, gain, group_id, cluster, params, objective) -> float` (kat dışı havuz içi argmax başarı; `lambdarank` için `has_positive=False` havuzlar eğitimden çıkar, değerlendirmede başarısız sayılır); `select(mat) -> dict` (ızgara x {binary, lambdarank}; ölçüt CV top-1; eşitlikte daha az yaprak, sonra daha az ağaç); `fit_final(mat, params, objective) -> lightgbm.Booster` (`seed=LGB_SEED`, `num_threads` sabit); `freeze(name, feat_study, data_study)`, `run(study)` (CV tablosu `cv.json`, seçilen ayar, `model_h1.txt`, `model_h2.txt`, SHA256'lar, öznitelik önem sırası `importance.json`), `analyze(study)`.
- Üretir (`kite_judge_eval`): `predict(booster, X) -> ndarray`; `case_pick(ident, rows, h1, h2) -> dict` (`refuse_locked`; tohum başına: `h0` motor A 1. poz RMSD, `h1` argmax P, `h2` argmax sıralama skoru, `vina` Vina 1. poz, `oracle` havuz en küçük; başarı `<= 2.0`; öznitelik hatalı veya havuzu boş vaka-tohum: `h1/h2` seçim yok = başarısız, `n_error` sayılır); `summarize(rows) -> dict` (kol başına oran, 372 paydada; vaka başına tohum ortalaması; `h1 - vina` ve `h1 - q2` farkları için `_boot_ci`); `freeze(name, train_study, feat_tune_study, gate: "P" | "S2")` (eşik `P 0.50`, `S2 0.565`, `protocol_freeze.json`), `run(study)`, `analyze(study)` (tek seferlik `analysis.json`: kol oranları, GA, `gate_passed: bool`, süre: havuz başına öznitelik + tahmin süresi).

- [ ] **Adım 1: Başarısız testler (train):** `test_folds_group_disjoint` (aynı küme iki katta yok; 5 kat), `test_gain_labels` (rmsd [0.5, 1.5, 3.0] -> [2, 1, 0]), `test_lambdarank_drops_no_positive_pools`, `test_select_tie_prefers_fewer_leaves` (monkeypatch `cv_top1` sabit), `test_fit_final_deterministic` (aynı tohum aynı tahmin, 30 satırlık sentetik veri), `test_grid_values`.
- [ ] **Adım 2: Başarısız testler (eval):** `test_case_pick_refuses_locked`, `test_case_pick_argmax` (sentetik P listesi -> doğru poz), `test_eval_error_counts_as_failure` (satır `errors` dolu ve öznitelikler NaN -> `h1` başarısız, `n_error 1`), `test_gate_thresholds` (`P 0.50`, `S2 0.565`), `test_summarize_paired_ci_uses_kite_dev` (monkeypatch `_boot_ci` çağrı argümanları `BOOT_N`, `BOOT_SEED`), `test_analyze_once` (ikinci çağrı `RuntimeError`).
- [ ] **Adım 3: Koş:** FAIL.
- [ ] **Adım 4: İki aracı yaz.**
- [ ] **Adım 5: Koş:** PASS; `test_kite_split` PASS.
- [ ] **Adım 6: Kuyrukta eğitim (pilot):** `kite_judge_train.py freeze --name train_pilot --feat <feat_pilot> --data <data>`, `run`, `analyze`. CV tablosu STATE'e.
- [ ] **Adım 7: Kuyrukta Kapı P:** `kite_judge_eval.py freeze --name eval_pilot --train <train_pilot> --feat-tune <feat_tune> --gate P`, `run`, `analyze`. Sonuç ne olursa olsun STATE'e; H1 < 0,50 ise dur ve kullanıcıyla tartış (Görev 7'ye geçilmez).
- [ ] **Adım 8: Tüm testler, commit:** `Plan 5 Görev 6: LightGBM hakem (gruplu 5 kat CV), tune değerlendirmesi, Kapı P (pilot)`.

### Görev 7: TRUBA betikleri ve tam koşu

**Dosyalar:**
- Oluştur: `tools/truba/env.sh`, `tools/truba/prep.sbatch`, `tools/truba/pool.sbatch`, `tools/truba/feat.sbatch`, `tools/truba/train.sbatch`, `tools/truba/rsync_push.txt`, `tools/truba/rsync_pull.txt`, `tools/truba/README.md`, `tests/test_truba_lists.py`

**Arayüzler:**
- Tüketir: Görev 2-6 araçlarının `freeze/run/analyze` komutları; `full_ids.txt`.
- Üretir: `env.sh` (`uv` ile `~/kite_truba/venv`: `requirements-truba.txt` sabit sürümler = `~/kite_wsl/venv` `pip freeze` seçili satırları + `lightgbm`; `lipdock_truba/venv` için `~/lipdock_wsl` sürümleri; Vina 1.2.7 ikilisi rsync ile taşınır, SHA kontrol; hesaplama düğümünde internet yok: kurulum giriş düğümünde); `prep.sbatch` ve `pool.sbatch` dizi işi (`--array=0-N%M`, vaka listesi `full_ids.txt`'ten `SLURM_ARRAY_TASK_ID` ile dilim, `--cpus-per-task=1`, `--time` prep 00:30, pool 01:00; çıktı `judge_dir`'a vaka başına; `run --ids <dilim>` ile bitenler atlanır); `feat.sbatch` (dizi, 01:00); `train.sbatch` (tek düğüm, 8 çekirdek, 04:00; GPU yok); `rsync_push.txt` (`src/`, `tools/`, `tests/`, `data/prepared_pb1/`'in yalnız `dev` kimlikli vakaları, `artifacts/<data>/`, `~/kite_wsl/judge/pdbbind/`); `rsync_pull.txt` (`~/kite_wsl/judge/<çalışma>/` ve `artifacts/<çalışma>/`); `README.md` (adım adım: push, env, sbatch sırası, pull, yerel `analyze`).

- [ ] **Adım 1: Başarısız test:** `test_push_list_excludes_locked` (`rsync_push.txt` satırları `data/prepared_pb1/cases/<id>` içeriyorsa `id` yalnız `dev` kimliği; `test_ids.txt` ve `val` kimlikleri yok; `baselines/r05_dev_pool` yok, `artifacts/20261004T202817Z_k3` yok), `test_sbatch_single_thread_env` (her sbatch `OMP_NUM_THREADS=1` içerir), `test_sbatch_array_uses_full_ids`.
- [ ] **Adım 2: Koş:** FAIL. **Adım 3:** dosyaları yaz. **Adım 4:** PASS.
- [ ] **Adım 5: Kullanıcı koşusu:** kullanıcı rsync ve sbatch'leri koşar; dönen `~/kite_wsl/judge/<pool_full>/pools.jsonl` ve `<feat_full>/features.jsonl` yerelde `analyze` ile özetlenir; `kite_judge_train` tam veriyle kuyrukta (`train_full`), `kite_judge_eval --gate S2` (`eval_full`). Sonuç STATE'e; H1 < 0,565 ise dur ve tartış.
- [ ] **Adım 6: Tüm testler, commit:** `Plan 5 Görev 7: TRUBA Slurm betikleri ve rsync listeleri; tam veri eğitimi ve Kapı S2`.

### Görev 8: 3. aşama planı (yalnız Kapı S2 geçilirse)

- [ ] `docs/PLAN6_JUDGE_GNN.md`: RMSD-Pred mimarisiyle (GatedGCN-LSPE, `rp_venv`) (a) sıfırdan, (b) yayımlanan "random" ağırlıklarından ince ayar; 2. aşama öznitelikleri ligand düğümlerine ek; yığın, dönem, erken durdurma, GPU (`train.sbatch` GPU bölümü) bu planda yazılır; Kapı S3: H1 (GNN) > H1 (LightGBM) bootstrap GA alt sınırı > 0. Kullanıcı onayı sonrası yürütülür.

### Görev 9: rapor

**Dosyalar:**
- Oluştur: `docs/REPORT_JUDGE.md`; Değiştir: `docs/STATE.md`

- [ ] **Adım 1:** Rapor bölümleri: özet (kol tablosu: H0, H1, H2, Vina, Q2, tavan; GA'lar), veri (süzgeç sayımları, katman tablosu, hazırlık oranı, `has_positive` oranı, PDBbind SHA'lar), model (seçilen ayar, CV tablosu, öznitelik önemi ilk 10), değerlendirme protokolü ve kapılar (geçti/geçmedi, dürüst), süre, sınırlar (DESIGN_C 9 aynen + koşuda görülenler), yeniden üretim komutları (çalışma klasörleri ve SHA'lar). "Vina'yı geçer" yalnız GA alt sınırı > 0 ise yazılır.
- [ ] **Adım 2:** Proje belgesine kopya (`KITE/REPORT_JUDGE.md`, `project_write`).
- [ ] **Adım 3:** Tüm testler, commit `Plan 5 Görev 9: REPORT_JUDGE.md`, etiket `judge-kapanis`.
