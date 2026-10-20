# KITE2 Plan 1: altyapı, bölme, değerlendirici eşdeğerliği ve Boltz-2 tabanı (uygulama planı)

> **Ajanlar için:** GEREKLİ ALT BECERİ: görev görev uygulamak için superpowers:subagent-driven-development (önerilen) veya superpowers:executing-plans. Adımlar `- [ ]` onay kutularıyla izlenir.

**Hedef:** Kaybolan WSL ortamını yeniden kurmak, KITE2 deposunu açmak, BENCH_F geliştirme/nihai bölmesini dondurmak, eski değerlendiricinin yeni ortamda dondurulmuş RMSD ve PoseBusters değerlerini birebir ürettiğini göstermek (E1, E2), GNINA hızını yeniden ölçmek (E3) ve değiştirilmemiş Boltz-2'yi kurup süre profilini çıkarmak. Plan 2 (fork) bu planın son görevindeki Boltz kaynak notundan yazılır.

**Mimari:** Proje kökü `D:\yandexdisk_kurtarma\PROJE\2026\DOCKING_ALGORITHM_PROJECT\KITE2` (WSL'de `/mnt/d/yandexdisk_kurtarma/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE2`, aşağıda `$PROJECT`). İki ayrı ortam: değerlendirme ortamı `~/kite2_wsl/eval_venv` (Python 3.13.15, BENCH_F F3 ile aynı sürümler, torch yok) ve Boltz ortamı `~/kite2_wsl/boltz_venv` (Python 3.11, boltz 2.2.1). Kod `src/` altında: `legacy_eval/` (eski değerlendirici, birebir kopya), `kite2/eval/` (yeni ince API), `kite2/split.py`; araçlar `tools/`; testler `tests/eval/` (eval_venv) ve `tests/boltz/` (boltz_venv).

**Teknoloji:** WSL2 Ubuntu 24.04; uv 0.12.22; değerlendirme: numpy 2.3.5, scipy 1.17.0, rdkit 2025.9.4, gemmi 0.7.5, PyYAML 6.0.3, pytest 9.0.2, posebusters 0.6.5 ve pandas 2.2.3 (KITE'de saklanan tekerleklerden); Boltz: boltz 2.2.1 (BENCH_F ile aynı), Python 3.11, `--no_kernels`; GNINA 1.3.x (E3, yalnız süre).

**Spec:** `docs/DESIGN.md` (ONAYLANDI 20.10.2026), özellikle bölüm 3, 4, 6 ve 7.

**Kapsam dışı (Plan 2 ve sonrası):** kırpma, inpainting, süzgeç, sıralama, tarama kipi, ayar taraması, motor dondurma, nihai koşu.

## Genel Kısıtlar

- `docs/DESIGN.md` bölüm 3 kuralları geçerlidir; Görev 1'de yazılan `AGENTS.md` bunları taşır.
- Salt okunur: `data/`, `baselines/`, `literature/`, `legacy_kite/`, `third_party/` (Görev 5'ten sonra) ve bütün `../KITE` klasörü. Yeni çıktılar yalnız `artifacts/<UTC damga>_<ad>/`; ağır G/Ç `~/kite2_wsl/work`, önbellek `~/kite2_wsl/cache`.
- Kurulumlar yalnız `~/kite2_wsl` altına ve yalnız bu plandaki sabit sürümlerle; kullanıcı onayı bu planın onayıyla alınır (liste: WSL Ubuntu 24.04, uv 0.12.22, Python 3.13.15 ve 3.11, yukarıdaki paketler, boltz 2.2.1 ve bağımlılıkları, Boltz-2 ağırlıkları, GNINA 1.3.x ikilisi). Ağdan yalnız halka açık paket, ikili ve ağırlık indirilir; hiçbir proje verisi gönderilmez; MSA sunucusu kullanılmaz.
- Test komutu (eval): `cd $PROJECT && PYTHONPATH=src:tools ~/kite2_wsl/eval_venv/bin/python -m pytest tests/eval -q`. Test komutu (boltz): `cd $PROJECT && PYTHONPATH=src:tools ~/kite2_wsl/boltz_venv/bin/python -m pytest tests/boltz -q`.
- Her görev en az bir Türkçe commit ile biter (yerel git, push yok). Her görev sonunda `docs/STATE.md` güncellenir (değişen dosyalar, gerçekten çalıştırılan komutlar ve çıkış kodları, test sayıları, sınırlar, sıradaki iş).
- Bu planda hiçbir KITE2 docking koşusu yoktur; Görev 5'teki Boltz duman ve profil koşuları yalnız `splits/dev_ids.txt` vakalarında yapılır. `splits/holdout_ids.txt`, PoseBusters `test_ids.txt` ve `val_ids.txt` vakalarında Boltz çalıştırılmaz.
- Koşudan önce çalıştırılacak betiğin SHA256'sı makbuza yazılır. Canlı süreç kontrol edilmeden ikinci uzun koşu başlatılmaz; uzun komutlar arka planda.
- Metinlerde em-dash kullanılmaz; açıklamalar Türkçe, tanımlayıcılar İngilizce.

## Review Focus

1. Hidrojen ya da yük gösterimi kristalden farklı, ama kimyası aynı ligand (örneğin fosfat O'ları): `mapped_rmsd` eskisiyle aynı karar vermeli (stereo tanımlayan H'ler kaldırılarak). Test: Görev 2 `test_mapped_rmsd_matches_legacy_on_hydrogen_variant`.
2. Simetrik ligand (benzen halkası ya da karboksilat O'ları yer değiştirmiş): RMSD 0 olmalı, sıra değişimi hata vermemeli. Test: Görev 2 `test_mapped_rmsd_symmetry_swap_is_zero`.
3. Birden fazla katmana yayılan küme ve katman başına yüzde 15 hedefinin tam sayıya denk gelmediği durum: bölme kuralı belirlenimci ve belgedeki "ulaşana ya da ilk kez aşana kadar" kuralına uygun olmalı. Test: Görev 3 `test_split_mixed_stratum_cluster_and_threshold`.
4. 01_DOCKED SDF'inde durumu `ok` olmayan poz (E_MAPPING ve benzeri): E1 bunu RMSD uyuşmazlığı saymamalı, eşleme durumunun aynı kalıp kalmadığını ayrıca saymalı. Test: Görev 4 `test_e1_classifies_non_ok_rows`.
5. Boltz ortamında GPU yokken ya da bellek yetmediğinde duman testi: sessizce CPU'ya düşmemeli; açık hata kodu ve kayıt. Test: Görev 5 `test_profile_refuses_without_cuda`.

---

### Görev 1: WSL, değerlendirme ortamı ve KITE2 deposu

**Dosyalar:**
- Oluştur: `tools/wsl/setup_eval_env.sh`, `tools/verify_manifest.py`, `tests/eval/test_env.py`, `tests/eval/test_verify_manifest.py`, `AGENTS.md`, `README.md`, `.gitignore`, `.gitattributes`, `docs/STATE.md`, `docs/decisions/DECISIONS.md`
- Değiştir: yok (`KAYNAK.md`, `MANIFEST_SHA256.tsv`, `docs/DESIGN.md` olduğu gibi commitlenir)

**Arayüzler:**
- Üretir: `tools/verify_manifest.py` CLI `verify_manifest.py [--root $PROJECT] MANIFEST_SHA256.tsv` (çıkış 0: hepsi aynı; 3: eksik ya da farklı dosya, ilk 20 sapma yazılır); fonksiyon `verify(manifest: Path, root: Path) -> list[str]` (sapma satırları, boş liste = tamam).

- [ ] **Adım 1: Kullanıcı eylemi.** Kullanıcıdan yönetici PowerShell'de `wsl --install -d Ubuntu-24.04` çalıştırması ve gerekirse yeniden başlatması istenir; kullanıcı adı `zekeriya`. Doğrulama: `wsl -e bash -lc "lsb_release -rs; nvidia-smi --query-gpu=name --format=csv,noheader; git --version"` çıktısı `24.04`, `NVIDIA GeForce RTX 4070 Laptop GPU` ve bir git sürümü (git yoksa `sudo apt-get install -y git`, kullanıcı yapar).
- [ ] **Adım 2:** `setup_eval_env.sh` yaz. KITE `tools/wsl/setup_kite_wsl.sh` desenini izler (var olan ortamı yeniden kurmaz, pinleri doğrular), farklar: `ENVROOT=$HOME/kite2_wsl`; uv 0.12.22 resmi kurulum betiğiyle `~/kite2_wsl/uv` altına (`UV_INSTALL_DIR`), sürüm `uv --version` ile denetlenir; Python 3.13.15 `uv python install` ile `~/kite2_wsl/python` altına (`UV_PYTHON_INSTALL_DIR`); paketler `numpy==2.3.5 scipy==1.17.0 rdkit==2025.9.4 gemmi==0.7.5 PyYAML==6.0.3 pytest==9.0.2` (`--only-binary=:all:`); ardından `../KITE/artifacts/20261010T185315Z_installs_f2/pb_whl/` altındaki altı tekerlek SHA256 ile doğrulanıp (`posebusters-0.6.5` 3e0cbca6481079d5ab7d1989a8a8f184dbba27366613c4b515658ea52fb95ea3, `pandas-2.2.3` f3a255b2c19987fbbe62a9dfd6cff7ff2aa9ccab3fc75218fd4b7530f01efa24, `python_dateutil-2.9.0.post0` a8b2bc7bffae282281c8140a97d3aa9c14da0b136dfe83f850eea9a5f7470427, `pytz-2024.2` 31c7c1817eb7fae7ca4b8c7ee50c72f93aa2dd863de768e1ef4245d426aa0725, `six-1.16.0` 8abb2f1d86890a2dfb989f9a77cfcfd3e47c2a354b01111771326f8aa26e0254, `tzdata-2024.2` a48093786cdcde33cad18c2555e8532f34422074448fbc874186f0abd79565cd) `--no-deps` ile kurulur; `~/kite2_wsl/{work,cache}` oluşturulur; ortam kaydı `artifacts/<damga>_eval_env/{freeze.txt,environment.json}`.
- [ ] **Adım 3: Başarısız test yaz** `tests/eval/test_env.py`:
```python
def test_eval_versions():
    import numpy, scipy, rdkit, gemmi, yaml, posebusters, pandas, platform
    assert platform.python_version() == "3.13.15"
    assert (numpy.__version__, scipy.__version__, rdkit.__version__) == ("2.3.5", "1.17.0", "2025.09.4")
    assert (gemmi.__version__, yaml.__version__) == ("0.7.5", "6.0.3")
    assert (posebusters.__version__, pandas.__version__) == ("0.6.5", "2.2.3")
```
- [ ] **Adım 4:** `bash tools/wsl/setup_eval_env.sh` çalıştır, ardından eval test komutu. Beklenen: ortam kurulur; `test_eval_versions` geçer.
- [ ] **Adım 5: Başarısız test yaz** `tests/eval/test_verify_manifest.py`: `tmp_path`'te iki dosya ve doğru manifest ile `verify(...) == []`; bir dosyanın bir baytı değişince dönen listede o dosyanın göreli yolu; bir dosya silinince listede `MISSING <yol>`.
- [ ] **Adım 6:** `verify_manifest.py` yaz (manifest biçimi `MANIFEST_SHA256.tsv` ile aynı: başlık `sha256\tbytes\tpath`, yol `/` ayraçlı göreli). Testleri geçir; ardından gerçek manifest: `~/kite2_wsl/eval_venv/bin/python tools/verify_manifest.py MANIFEST_SHA256.tsv`, beklenen çıkış 0 (32173 dosya).
- [ ] **Adım 7:** Belgeleri yaz:
  - `AGENTS.md`: KITE `legacy_kite/AGENTS.md` yapısı; içerik DESIGN bölüm 3 (devralınan ve değişen kurallar), okuma sırası (`README.md`, `docs/STATE.md`, `docs/DESIGN.md`, yürürlükteki plan, `docs/decisions/DECISIONS.md`), iki ortam ve iki test komutu, kilitli kümeler (`splits/holdout_ids.txt`, PoseBusters test ve val).
  - `README.md`: ad ve açılım, amaç (DESIGN bölüm 1), klasör tablosu, ortam.
  - `.gitignore`: `data/`, `baselines/bench_f/results/*.tsv`, `baselines/bench_f/analysis/`, `literature/`, `third_party/`, `artifacts/`, `__pycache__/`, `.pytest_cache/`, `*(1)*`. `.gitattributes`: `../KITE/.gitattributes` kopyası.
  - `docs/decisions/DECISIONS.md`: ADR-K2-1 (Boltz-2 forku, KITE'nin "sıfırdan" kuralının kaldırılması, MIT lisansı), ADR-K2-2 (BENCH_F yüzde 15/85 bölme ve görülmüşlük kabulü), ADR-K2-3 (başarı ≤ 2 Å ve PB geçerli; G-DOĞRULUK ve G-HIZ), ADR-K2-4 (hesaplama yeri: TRUBA doğruluk için serbest, hız dizüstünde). Her biri DESIGN'daki ilgili bölüme atıfla, 3 ile 6 satır.
  - `docs/STATE.md`: ilk kayıt (çöküş, kopyalanan dosyalar, bu görev).
- [ ] **Adım 8: Commit.** `cd $PROJECT && git init -b main && git add . && git commit -m "Görev 1: KITE2 deposu, değerlendirme ortamı, manifest denetimi ve proje kuralları"`. Beklenen: `git status` temiz; `git ls-files` içinde `data/`, `literature/` yok.

### Görev 2: Değerlendirici (eski kodun birebir taşınması ve ince API)

**Dosyalar:**
- Oluştur: `src/legacy_eval/__init__.py` (boş), `src/legacy_eval/errors.py`, `src/legacy_eval/evalkit.py`, `src/legacy_eval/f3_mapping.py`, `src/kite2/__init__.py`, `src/kite2/eval/__init__.py`, `src/kite2/eval/rmsd.py`, `src/kite2/eval/pb.py`, `src/kite2/eval/baselines.py`, `tests/eval/test_legacy_copy.py`, `tests/eval/test_rmsd.py`, `tests/eval/test_pb.py`, `tests/eval/test_baselines.py`

**Arayüzler:**
- Tüketir: `legacy_kite/src/kitedock/{evalkit.py,errors.py}`, `legacy_kite/tools/bench_f/f3_mapping.py`, `legacy_kite/tools/bench_f/f3_rows.py` (`mapped_rmsd`, `pose_result`, `initialize_worker` satır 291 ile 336, yalnız başvuru).
- Üretir:
  - `kite2.__version__ = "0.1.0"`.
  - `kite2.eval.rmsd.mapped_rmsd(mol: Chem.Mol, reference_sdf: Path | str) -> float`: `f3_rows.mapped_rmsd` ile aynı davranış; eşleme yapılamazsa eski mesajlarla `ValueError`; sonsuz sonuçta `ValueError("E_MAPPING_NONFINITE")`.
  - `kite2.eval.pb.PBChecker()`: kurucuda `posebusters.__version__ != "0.6.5"` ise `RuntimeError("E_PB_VERSION")`; `PoseBusters(config="dock", max_workers=0)`, `energy_ratio` modülüne `num_threads=1`; `valid(mol: Chem.Mol, receptor_pdb: Path | str) -> bool` (`f3_rows.pose_result` içindeki `bust` çağrısı ve `fillna(False).astype(bool).all()` kuralı; tablo bir satır değilse `RuntimeError("E_PB_REPORT_SCHEMA")`).
  - `kite2.eval.baselines.BaselineRow` (dataclass, frozen): `pdb_id: str, arm: str, seed: int, status: str, rmsd: float | None, success_2a: bool, pb_valid: bool, stratum: str, primary_1478: bool, producer: str`.
  - `kite2.eval.baselines.load_rows(tsv: Path) -> dict[tuple[str, str, int], BaselineRow]` (`tum_gorevler.tsv` sütunları: `pdb_id, katman, birincil_1478, kol, poz_ureten_motor, tohum, durum, rmsd_A, basari_2A, pb_gecerli`; `rmsd_A` boşsa `None`); `success_pb(row) -> bool` = `row.status == "ok" and row.success_2a and row.pb_valid`.

- [ ] **Adım 1: Kopyala.** `errors.py` ve `evalkit.py` dosyalarını `legacy_kite/src/kitedock/`'tan bayt olarak aynen; `f3_mapping.py` dosyasını `legacy_kite/tools/bench_f/`'den, yalnız `from kitedock.evalkit import atom_signature, stereo_gate` satırı `from legacy_eval.evalkit import atom_signature, stereo_gate` olarak değişir.
- [ ] **Adım 2: Başarısız test yaz** `tests/eval/test_legacy_copy.py`: `evalkit.py` ve `errors.py` SHA256'ları `legacy_kite` kopyalarıyla eşit; `f3_mapping.py` satırları, tek import satırı dışında eşit (fark tam olarak 1 satır).
- [ ] **Adım 3: Başarısız testler yaz** `tests/eval/test_rmsd.py`; vaka `10GW` (`data/bench_f/inputs/10GW/kristal_ligand.sdf`):
  - `test_mapped_rmsd_self_is_zero`: kristal ligand kendine karşı `< 1e-9`.
  - `test_mapped_rmsd_translation`: bütün atomlar +1,0 Å x yönünde ötelenmiş kopya için `abs(r - 1.0) < 1e-9`.
  - `test_mapped_rmsd_symmetry_swap_is_zero`: `FC(F)(F)c1ccc(Cl)cc1` (RDKit ETKDG tohum 7) referans olarak `tmp_path`'e SDF yazılıp geri okunur; poz, geri okunan molekülde iki F'nin, iki orto C'nin ve iki meta C'nin koordinatları kendi aralarında değiştirilmiş kopyadır; sonuç `< 1e-6`. (Uygulamada düzeltildi: ilk taslaktaki benzoatın iki O'su graf düzeyinde eşdeğer değildir.)
  - `test_mapped_rmsd_matches_legacy_on_hydrogen_variant`: `10GW` kristal ligandına `Chem.AddHs(addCoords=True)` uygulanmış poz için sonuç, `legacy_eval.f3_mapping.mapping_targets_noh` ve `evalkit.Context.rmsd` ile doğrudan hesaplananla bayt olarak aynı float.
  - `test_mapped_rmsd_different_chemistry_raises`: başka bir vakanın kristal ligandı için `ValueError` ve mesaj `"Different chemistry"`.
- [ ] **Adım 4: Başarısız testler yaz** `tests/eval/test_pb.py`: `test_pb_returns_bool`: `10GW` kristal ligandı ve `reseptor_hazirlanmis.pdb` ile `PBChecker().valid(...)` bir `bool` döner (değeri sabitlenmez; PB kararının eskisiyle aynılığı E2'nin işidir); `test_pb_version_guard`: `posebusters.__version__` monkeypatch ile `"0.0.0"` iken `PBChecker()` `RuntimeError("E_PB_VERSION")` atar.
- [ ] **Adım 5: Başarısız testler yaz** `tests/eval/test_baselines.py`: gerçek `baselines/bench_f/results/tum_gorevler.tsv` için `len(rows) == 36288`; 8 kol, her biri 4536; `rows[("10GW","h0",20261201)].rmsd == 1.7605` ve `success_2a is True` ve `pb_valid is True`; vaka sayısı 1512; boş `rmsd_A` olan satırda `rmsd is None`.
- [ ] **Adım 6:** `rmsd.py`, `pb.py`, `baselines.py` yaz (gövdeler `f3_rows.py` satır 291 ile 336'daki mantığın aynısı; `logging.disable(logging.CRITICAL)` ve `RDLogger.DisableLog("rdApp.*")` `PBChecker` kurucusunda). Eval test komutu: hepsi geçer.
- [ ] **Adım 7: Commit.** `git add src tests && git commit -m "Görev 2: eski değerlendiricinin birebir taşınması ve kite2.eval API"`

### Görev 3: BENCH_F geliştirme/nihai bölmesi ve dondurma

**Dosyalar:**
- Oluştur: `src/kite2/split.py`, `tools/make_split.py`, `tests/eval/test_split.py`, `splits/dev_ids.txt`, `splits/holdout_ids.txt`, `splits/split_receipt.json`

**Arayüzler:**
- Üretir:
  - `kite2.split.STRATUM_ORDER = ("similar", "known_target_new_ligand", "new_target")`, `SALT = "KITE2-DEV-20261020:"`, `DEV_FRACTION = 0.15`.
  - `cluster_stratum(member_strata: list[str]) -> str`: `STRATUM_ORDER`'da en önde olan.
  - `make_split(cases: dict[str, tuple[str, str]]) -> tuple[list[str], list[str]]`: girdi `pdb_id -> (cluster_id, stratum)`; çıktı sıralı `(dev_ids, holdout_ids)`. Kural (DESIGN bölüm 4): kümeler `cluster_stratum`'a göre katmanlara; her katmanda hedef `DEV_FRACTION * katmandaki vaka sayısı`; kümeler `sha256((SALT + cluster_id).encode()).hexdigest()` artan sırayla, katmanın dev vaka sayısı hedefe ulaşana ya da ilk kez aşana kadar dev'e eklenir; kalan her şey holdout.
  - `tools/make_split.py`: evren `data/bench_f/inputs/` altındaki klasör adları (1512); `cluster_id` ve `stratum` `data/bench_f/selection/selected.jsonl`'dan (`pdb_id` alanı). Hiçbir sonuç dosyası (`baselines/`) açılmaz.

- [ ] **Adım 1: Başarısız testler yaz** `tests/eval/test_split.py`:
  - `test_split_mixed_stratum_cluster_and_threshold`: 3 katmanda yapay 40 vaka, bir kümenin iki üyesi `similar` ve `new_target`; o kümenin iki vakası aynı tarafta ve küme `similar` sayımına girer; dönen `dev_ids` testte elle hesaplanmış sabit listeye eşittir (hedefin tam sayıya denk gelmediği bir katman ve hedefi bir kümeyle aşan bir katman içerir).
  - `test_split_is_deterministic_and_partition`: aynı girdiyle iki çağrı aynı sonucu verir; `dev ∪ holdout` girdinin tamamı, kesişim boş; hiçbir küme iki tarafa bölünmez.
  - `test_split_order_independent`: girdi sözlüğünün sırası karıştırılınca sonuç aynı.
- [ ] **Adım 2:** `split.py` yaz; testler geçer.
- [ ] **Adım 3:** `make_split.py` yaz ve çalıştır: `PYTHONPATH=src:tools ~/kite2_wsl/eval_venv/bin/python tools/make_split.py --out splits`. Yazılanlar: iki kimlik dosyası (satır başına bir kimlik, sıralı, sonda yeni satır) ve `split_receipt.json` (salt, oran, katman başına vaka ve küme sayıları, `selected.jsonl` SHA256, girdi klasör listesi SHA256, iki kimlik dosyasının SHA256'ı, `selected.jsonl`'da olup evrende olmayan 3 kaydın kimliği ve `legacy_kite/docs/DESIGN_F_BENCHMARK.md` ile `STATE.md`'den bulunan nedeni). Beklenen: dev yaklaşık 227 vaka, holdout yaklaşık 1285; `selected.jsonl` katman alanı ile `tum_gorevler.tsv` `katman` alanı bu araçta karşılaştırılmaz (sonuç dosyası açılmaz); karşılaştırma Görev 4'te yapılır.
- [ ] **Adım 4:** `docs/STATE.md` ve `DECISIONS.md` ADR-K2-2'ye iki kimlik dosyasının SHA256'ını yaz.
- [ ] **Adım 5: Commit.** `git add src/kite2/split.py tools/make_split.py tests/eval/test_split.py splits docs && git commit -m "Görev 3: BENCH_F yüzde 15 geliştirme ve yüzde 85 kilitli nihai bölmesi donduruldu"`

### Görev 4: E1 RMSD ve E2 PoseBusters eşdeğerlik kapıları

**Dosyalar:**
- Oluştur: `tools/e1e2_equivalence.py`, `tests/eval/test_e1e2.py`
- Çıktı: `artifacts/<damga>_e1e2/{protocol_freeze.json, e1_rows.jsonl, e2_rows.jsonl, summary.json}`

**Arayüzler:**
- Tüketir: `mapped_rmsd`, `PBChecker`, `load_rows` (Görev 2).
- Üretir:
  - `classify_e1(frozen_status: str, frozen_rmsd: float | None, new_rmsd: float | None, new_error: str | None) -> str`; değerler: `"match"` (`ok` ve `abs(new - frozen) <= 1e-3`), `"MISMATCH"` (`ok` ve fark büyük), `"MAPPING_LOST"` (`ok` ama yeni hesap hata verdi), `"mapping_failed_same"` (`E_MAPPING` ve yeni hesap da hata), `"MAPPING_GAINED"` (`E_MAPPING` ama yeni hesap sonuç verdi), `"other_status"` (diğer durumlar; yalnız sayılır).
  - CLI `e1e2_equivalence.py freeze --out DIR` ve `run --study DIR --workers N`.
- Girdiler: `../KITE/BENCH_F_KOMPLEKSLER/01_DOCKED_LIGANDLAR/<PDB>/<PDB>_<kol>_<tohum>.sdf`, yalnız kollar `h2`, `vina`, `gnina` (dosya adındaki ikinci alan); SDF alanları `DURUM`, `RMSD_DONDURULMUS`, `PB_GECERLI`; referans `data/bench_f/inputs/<PDB>/kristal_ligand.sdf`; reseptör `data/bench_f/inputs/<PDB>/reseptor_hazirlanmis.pdb`. Mol `removeHs=False` ile okunur.

- [ ] **Adım 1: Başarısız test yaz** `test_e1_classifies_non_ok_rows`: altı sınıfın her biri için bir giriş ve beklenen çıktı; sınır `abs(diff) == 1e-3` için `"match"`.
- [ ] **Adım 2:** `classify_e1` ve CLI'yi yaz; test geçer.
- [ ] **Adım 3: Dondur.** `freeze` alt komutu `protocol_freeze.json` yazar: E1 kuralı (bütün `ok` satırlarda `match`, `MISMATCH` 0, `MAPPING_LOST` 0, `MAPPING_GAINED` 0), E2 kuralı (`ok` satırlardan `(pdb_id, kol, tohum)` sıralı listeden `random.Random(20261020).sample(..., 300)`; 300/300 aynı), betik ve değerlendirici dosyalarının SHA256'ları, eval ortamı freeze çıktısı. Koşudan önce commit: `git add tools/e1e2_equivalence.py tests/eval/test_e1e2.py && git commit -m "Görev 4: E1/E2 aracı ve dondurma"`.
- [ ] **Adım 4: Koş** (arka planda, 16 işçi): `run`. Ek denetim (rapor): her kolun SDF sayısı (beklenen h2 4187, vina 4187, gnina 4188) ve `DURUM` değerlerinin `tum_gorevler.tsv` ile uyumu; `selected.jsonl` katmanı ile `katman` alanı uyumu.
- [ ] **Adım 5: Karar.** `summary.json` E1 ve E2 kararlarını yazar. İkisi de geçerse STATE'e yaz; biri geçmezse dur, sapmaları STATE'e yaz, kullanıcıyla tartış (eşik değiştirilmez).
- [ ] **Adım 6: Commit.** `git add docs && git commit -m "Görev 4: E1 ve E2 sonuçları"` (sonuç dosyaları `artifacts/` altında, git dışı; özet sayılar STATE'te).

### Görev 5: Boltz-2 ortamı, kaynak anlık görüntüsü, duman testi ve süre profili

**Dosyalar:**
- Oluştur: `tools/wsl/setup_boltz_env.sh`, `tools/boltz_profile.py`, `tests/boltz/test_boltz_env.py`, `tests/boltz/test_profile.py`, `third_party/boltz-2.2.1/` (kurulu paketin `boltz/` kaynak ağacı, LICENSE, `SOURCE.json`)
- Çıktı: `artifacts/<damga>_boltz_env/`, `artifacts/<damga>_boltz_profile/`

**Arayüzler:**
- Üretir:
  - `tools/boltz_profile.py`: `make_yaml(case_dir: Path, out: Path) -> Path` (girdi `boltz_girdi.yaml`; her protein girişinin `msa:` değeri `empty` yapılır, başka hiçbir şey değişmez); `require_cuda() -> None` (`torch.cuda.is_available()` değilse `RuntimeError("E_NO_CUDA")`); CLI `boltz_profile.py --ids FILE --n N --setting {default,fast} --out DIR`.
  - Ayarlar: `default` = boltz 2.2.1 CLI varsayılanları ve `--no_kernels`; `fast` = `--recycling_steps 0 --sampling_steps 50 --diffusion_samples 1 --no_kernels`. Her ikisinde `--seed 20261201`, `--override`, çıktı `~/kite2_wsl/work/<damga>_boltz_profile/`.
  - Kayıt satırı (JSONL): `pdb_id, setting, tokens` (YAML'deki protein dizisi uzunlukları toplamı + ligand ağır atom sayısı), `wall_s` (süreç başı ile sonu, `time.perf_counter`), `rc`, `peak_gpu_mib` (`nvidia-smi --query-gpu=memory.used` 1 s aralıklı örneklemenin en büyüğü), `error`.

- [ ] **Adım 1:** `setup_boltz_env.sh` yaz: uv ile Python 3.11 venv `~/kite2_wsl/boltz_venv`, `uv pip install boltz==2.2.1`; ortaya çıkan `torch` ve CUDA sürümleri ve tam freeze kaydı; Boltz-2 ağırlık ve CCD dosyalarının ilk indirmesi `~/kite2_wsl/cache/boltz` altına (`--cache`), dosya SHA256'ları kayda; kurulu `boltz` paketinin kaynak ağacı ve LICENSE `third_party/boltz-2.2.1/` altına kopyalanır, `SOURCE.json` (sürüm, PyPI tekerlek SHA256, kopya dosyalarının SHA256'ları, lisans türü dosyadan okunarak).
- [ ] **Adım 2: Başarısız testler yaz** `tests/boltz/test_boltz_env.py`: `boltz.__version__` ya da `importlib.metadata.version("boltz") == "2.2.1"`; `third_party/boltz-2.2.1/LICENSE` var ve içinde `MIT License`; `torch.cuda.is_available()` (GPU yoksa test `xfail` değil, başarısız).
- [ ] **Adım 3: Başarısız testler yaz** `tests/boltz/test_profile.py`: `make_yaml` çıktısında her `msa` değeri `empty`, diğer bütün anahtarlar ve diziler girdiyle aynı (yaml yükleyip karşılaştırma); `test_profile_refuses_without_cuda`: `torch.cuda.is_available` monkeypatch ile `False` iken `require_cuda()` `RuntimeError("E_NO_CUDA")`.
- [ ] **Adım 4:** Kurulumu ve `boltz_profile.py`'yi yaz; boltz test komutu geçer.
- [ ] **Adım 5: Duman testi.** `splits/dev_ids.txt` ilk 3 kimlik, `default`: üçü de `rc == 0`, her birinde model_0 `.cif` ve güven JSON'u var.
- [ ] **Adım 6: Profil.** Dev listesinden `random.Random(20261020).sample(dev_ids, 10)`; her biri `default` ve `fast` ile bir kez, GPU'da tek işçi, başka iş yokken. Rapor: token sayısına karşı süre ve tepe bellek; iki ayarın ortanca süreleri. Poz kalitesi bu görevde değerlendirilmez.
- [ ] **Adım 7: Commit.** `git add tools tests/boltz docs && git commit -m "Görev 5: Boltz-2 2.2.1 ortamı, kaynak anlık görüntüsü, duman testi ve süre profili"` (`third_party/` git dışı; SHA256'lar `SOURCE.json` ve STATE'te).

### Görev 6: Boltz-2 kaynak notu (Plan 2 girdisi)

**Dosyalar:**
- Oluştur: `docs/BOLTZ_NOTES.md`

**Arayüzler:**
- Tüketir: `third_party/boltz-2.2.1/` (salt okunur), Görev 5 profil sonuçları.
- Üretir: Plan 2'nin dayandığı, dosya ve satır numaralı başvurular.

- [ ] **Adım 1:** Notu yaz; her başlık `third_party/boltz-2.2.1/...:<satır>` başvurularıyla:
  1. Uçtan uca çağrı zinciri: `boltz predict` CLI, YAML ayrıştırma, featurizasyon, tokenizasyon (protein kalıntısı ve ligand atomu başına token), MSA modülü, gövde (pairformer) ve geri dönüş döngüsü, difüzyon örnekleyicisi, güven modülü, çıktı yazımı.
  2. Örnekleyici: gürültü çizelgesi, her adımdaki rastgele dönme ve öteleme artırımı, koordinatların hangi değişkende tutulduğu; protein atomlarını bilinen koordinatlara sabitlemek için müdahale noktası ve artırımla uyum sorunu.
  3. Koşullama: cep kısıtı, kalıp (template) ve `force`/`threshold` seçenekleri, temas kısıtları, fiziksel yönlendirme potansiyelleri; YAML biçimleri ve kodda nerede kullanıldıkları.
  4. Kırpma: eğitimde kullanılan kırpma kodu varsa yeri; çıkarımda kırpılmış zincir kopukluklarının nasıl temsil edileceği (kalıntı indeksleri, `cyclic` vb.).
  5. Metal ve kofaktörlerin CCD koduyla girişi; ligandın SMILES'ten kurulması ve stereo bilgisinin nereye taşındığı (kiralite ters çevirme hatasının olası kaynağı).
  6. Görev 5 profilinden süre dağılımı: hangi aşama ne kadar sürüyor (gerekirse `torch.cuda.Event` ile aşama süresi ölçen tek seferlik, git dışı bir keşif betiği; sonuç sayıları nota).
  7. Plan 2 için öneri: kaldıraç başına (kırpma, inpainting, geri dönüş, adım, örnek sayısı, süzgeç, sıralama) beklenen kazanç ve risk, uygulama sırası.
- [ ] **Adım 2: Commit.** `git add docs/BOLTZ_NOTES.md docs/STATE.md && git commit -m "Görev 6: Boltz-2 2.2.1 kaynak notu (Plan 2 girdisi)"`

### Görev 7: E3 GNINA yeniden zamanlama (yalnız rapor)

**Dosyalar:**
- Oluştur: `tools/e3_gnina_timing.py`, `tests/eval/test_e3.py`, `baselines/fair_timing_v2/` (`../KITE/artifacts/20261019T053000Z_fair_timing_v2/` dosyalarının kopyası, salt okunur; manifest satırları eklenir)
- Çıktı: `artifacts/<damga>_e3_gnina/`

**Arayüzler:**
- Üretir: `gnina_cmd(case_dir: Path, gnina: Path, out_dir: Path, seed: int = 20261201) -> list[str]`; komut `../KITE/artifacts/20261019T053000Z_fair_timing_v2/timing_bench.py` satır 26 ile 35'teki GPU kipiyle aynı (`-r receptor.pdbqt -l query.sdf`, `box.json` `center_A`/`size_A` değerleri `str(v)` ile, `--exhaustiveness 8 --num_modes 9 --seed 20261201 --cpu 1`, `--no_gpu` yok, `-o out.sdf --log gnina.log`); girdiler `data/bench_f/inputs/<PDB>/docking_girdileri/`.

- [ ] **Adım 1:** Kullanıcı onaylı indirme: GNINA 1.3.x resmi GitHub sürüm ikilisi `~/kite2_wsl/bin/` altına; SHA256 kayda ve eski ikiliyle (3340c1f49cd3c7c84d8699182a1c6af13c7fa2a22448d1204640446106f72172) karşılaştırma; farklıysa rapora "farklı derleme" notu. CUDA kitaplıkları ikilinin gerektirdiği kadar, sürümleri kayda.
- [ ] **Adım 2: Başarısız test yaz** `test_e3.py::test_gnina_cmd_matches_legacy`: `10GW` girdi klasörü ile `gnina_cmd` çıktısı, beklenen sabit liste (kutu değerleri `box.json`'dan testte okunur) ile birebir aynı.
- [ ] **Adım 3:** `e3_gnina_timing.py` yaz; vaka listesi `baselines/fair_timing_v2/timing_rows.json` içindeki 60 `pdb_id`; GPU'da tek işçi, sırayla, başka iş yokken; başlangıç yükü ve 30 s aralıklı süreç izlemesi (fair timing v2 gibi).
- [ ] **Adım 4: Koş ve raporla:** ortanca, ortalama, p90 ve hata sayısı; eski değerlerle (GNINA GPU ortanca 25,7 s) yan yana; kapı değildir.
- [ ] **Adım 5: Commit.** `git add tools/e3_gnina_timing.py tests/eval/test_e3.py docs && git commit -m "Görev 7: E3 GNINA yeniden zamanlama raporu"`

## Plan 1 sonrası

Görev 4 (E1, E2) geçti ve Görev 6 notu hazırsa Plan 2 (fork: kırpma, inpainting, süzgeç, sıralama, tarama kipi, ara kapının dondurulması) `docs/BOLTZ_NOTES.md` üzerine yazılır ve kullanıcı onayına sunulur.
