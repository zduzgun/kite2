# KITE Plan 1: ChemPLP skor çekirdeği ve K0/K1 kapıları (uygulama planı)

Özgün sürüm LIPDock klasöründe yazıldı (`docs/legacy_source/R06_PLAN1_SCORE_K0.md`); bu sürüm KITE yollarına uyarlandı, bağımsız değerlendirme modülü (Görev 1A) ve commit adımları eklendi.

> **Ajanlar için:** GEREKLİ ALT BECERİ: görev görev uygulamak için superpowers:subagent-driven-development (önerilen) veya superpowers:executing-plans. Adımlar `- [ ]` onay kutularıyla izlenir.

**Hedef:** KITE'nin ChemPLP (M5) skorunu, ızgaralı hızlı sürümünü ve yerel Nelder-Mead iyileştiricisini yazmak; ardından dev kümesinde K0 (skor kristal pozu tanıyor mu) ve K1 (ızgara eşdeğerliği) kapılarını ölçmek.

**Mimari:** `src/kitedock/` saf Python + Numba paketi; LIPDock paketlerine bağımlılık yok. Ligand modeli query.sdf (tüm atomlar) ve query.pdbqt (torsiyon ağacı) okur; reseptör modeli receptor.pdbqt okur. Aynı API'ye sahip iki skorer vardır: NumPy referans (çift çift, yavaş, doğruluk ölçütü) ve Numba ızgaralı (hızlı). K0/K1 ölçümü `tools/kite_k0.py` ile `baselines/r05_dev_pool` Vina havuzu üzerinde yapılır; vaka okuma, PDBQT ayrıştırma ve graf/stereo eşlemeli RMSD `kitedock.evalkit` modülündedir (Görev 1A).

**Teknoloji:** WSL Ubuntu 24.04, Python 3.13.15, numpy 2.3.5, scipy 1.17.0, rdkit 2025.9.4, gemmi 0.7.5, numba 0.63.1, llvmlite 0.46.0, pytest 9.0.2; Vina 1.2.7 (`~/lipdock_wsl/bin/vina`).

**Spec:** `docs/DESIGN.md` (bölüm 5 ve 7). Kaynak: `literature/korb2009_chemplp_jcim.pdf` denklem 2 ila 18, Tablo 1 ila 4 ve 6; `literature/korb2009_chemplp_SI.pdf`.

**Kapsam dışı (Plan 2):** GA, uydurma noktaları, Kabsch yerleştirme, K2 ila K4, ablasyon C. Plan 2 yalnız K0 geçerse yazılır.

## Genel Kısıtlar

- `AGENTS.md` geçerlidir. `data/`, `baselines/`, `literature/`, `third_party/`, `legacy_reference/` salt okunur.
- Yeni kod yalnız `src/kitedock/`, `tests/`, `tools/kite_k0.py`, `tools/wsl/setup_kite_wsl.sh`; deney çıktıları yalnız yeni `artifacts/<UTC damga>_k0/` altına, üzerine yazma yok. Arşivler `~/kite_wsl/work/`, ızgara ve Numba önbellekleri `~/kite_wsl/cache/` altına açılır.
- Ortam yalnız `~/kite_wsl` (WSL). `~/lipdock_wsl` ortamına paket kurulmaz; oradaki `uv`, Python kurulumu ve `bin/vina` salt okunur kullanılır.
- Her görev git commit ile biter (yerel depo, push yok). Test komutu: `PYTHONPATH=src:tools ~/kite_wsl/venv/bin/python -m pytest tests -q`.
- Hiçbir veri, kod veya sonuç dış servise gönderilmez. Kristal koordinat yalnız K0'daki etiketli "kristal aday" için kullanılır. Test kümesi (`test_ids.txt`) bu planda hiç okunmaz; yalnız evalkit eşdeğerlik testi `baselines/pb2_compare` kayıtlarını kullanır (yeni docking yok).
- Birincil kaynakta olmayan her değer kodda `# SOURCE_GAP:` yorumuyla işaretlenir. Bu planda bilinen SOURCE_GAP'ler: PLP yalnız ağır atom çiftleri; f_tors için MMFF94 tablosu; polihedron için koordinasyon kesimi 2,8 Å ve k<2 durumunda denklem 14'e geri dönüş; ızgara kenarı 2,0 Å pay; K0 Nelder-Mead başlangıç adımları.
- Sayılar float64; Å, derece (iç hesapta radyan); kuaterniyon xyzw.
- Metinlerde em-dash kullanılmaz.

## Review Focus

1. Tanınmayan kalıntı/atom adları (kofaktör, değiştirilmiş kalıntı, HETATM katkı maddesi) içeren reseptör: tipleme çökmeden element ve bağlı-H kuralına düşmeli. Test: Görev 3 `test_unknown_residue_falls_back_to_element_rules`.
2. Hiç veya tek koordine edici protein atomu olan metal: polihedron kurulamaz, denklem 14'e dönülmeli. Test: Görev 5 `test_metal_with_one_ligand_uses_eq14`.
3. Dönebilen bağı olmayan katı ligand: boş torsiyon ağacıyla kurma, uydurma ve skor çalışmalı. Test: Görev 2 `test_rigid_ligand_roundtrip`.
4. Izgara sınırına yakın veya dışına taşan poz: IndexError yok; iki skorer aynı kurala uyar (ızgara dışı PLP 0, c_site cezası). Test: Görev 6 `test_grid_matches_reference_near_and_outside_edge`.
5. PDBQT'de yük bilgisi olmayan iyonik kalıntılar (Lys, Arg, Asp, Glu, iki H'li His, uç gruplar): yükler kalıntı şablonundan çıkmalı ki f_hb-ch ve f_met-ch doğru çalışsın. Test: Görev 3 `test_receptor_formal_charges`.

---

### Görev 1: WSL ortamı ve paket iskeleti

**Dosyalar:**
- Oluştur: `tools/wsl/setup_kite_wsl.sh`, `src/kitedock/__init__.py`, `src/kitedock/params.py`, `tests/conftest.py`, `tests/test_env.py`, `.gitignore` güncellemesi yok (proje kurulumunda yazıldı)

**Arayüzler:**
- Üretir: `kitedock.__version__ = "0.1.0"`; `kitedock.params` sabitleri: `PLP` (dict: `"hbond"`,`"metal"`,`"buried"`,`"nonpolar"` -> `(A,B,C,D)`), `REP=(3.2,5.0)`, `PLP_F=20.0`, `M5` (dict, spec'teki 11 ağırlık, anahtar adları `w_plp_hb, w_plp_met, w_plp_bur, w_plp_nonp, w_plp_rep, w_tors, w_hb, w_hb_ch, w_met, w_met_ch, w_hb_cho`), `CLASH_W=50.0`, `W_CLASH=1.0`, `SITE_CONST=50.0`, `GRID_SPACING=0.3`, `GRID_PAD=2.0`. `tests/conftest.py` fixture'ı `dev_ids` (`data/posebusters_v1/dev_ids.txt` ilk 3 kimlik). Görev 1A `case` fixture'ını ekler.

- [ ] **Adım 1:** `setup_kite_wsl.sh` yaz: `setup_lipdock_wsl.sh` desenini izler (var olan ortamı yeniden kurmaz, pinleri doğrular); `ENVROOT=$HOME/kite_wsl`, `UV=$HOME/lipdock_wsl/uv/uv`, `UV_PYTHON_INSTALL_DIR=$HOME/lipdock_wsl/python`, paketler: `numpy==2.3.5 scipy==1.17.0 rdkit==2025.9.4 gemmi==0.7.5 numba==0.63.1 llvmlite==0.46.0 pytest==9.0.2`, `--only-binary=:all:`. `PROJECT` varsayılanı `/mnt/c/Users/Zekeriya/YandexDisk/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE`; ayrıca `~/kite_wsl/work` ve `~/kite_wsl/cache` dizinlerini oluşturur. Ortama `kitedock` kurulmaz; testler `PYTHONPATH=$PROJECT/src:$PROJECT/tools` ile çalışır.
- [ ] **Adım 2:** Başarısız test yaz:
```python
def test_versions_and_constants():
    import kitedock, numba, numpy, rdkit
    from kitedock import params as P
    assert kitedock.__version__ == "0.1.0"
    assert numba.__version__ == "0.63.1" and numpy.__version__ == "2.3.5" and rdkit.__version__ == "2025.09.4"
    assert P.PLP["hbond"] == (2.3, 2.6, 3.1, 3.4) and P.PLP["metal"] == (1.4, 2.2, 2.6, 2.8)
    assert P.PLP["buried"] == (3.4, 3.6, 4.5, 5.5) == P.PLP["nonpolar"]
    assert P.M5 == dict(w_plp_hb=-0.5, w_plp_met=-0.5, w_plp_bur=-0.1, w_plp_nonp=-0.4, w_plp_rep=1.0, w_tors=2.0,
                        w_hb=-3.0, w_hb_ch=2.0, w_met=-6.0, w_met_ch=2.0, w_hb_cho=-3.0)
    assert P.GRID_SPACING == 0.3
```
- [ ] **Adım 3:** Çalıştır: `bash tools/wsl/setup_kite_wsl.sh && PYTHONPATH=src:tools ~/kite_wsl/venv/bin/python -m pytest tests/test_env.py -q`. Beklenen: ortam kurulur, test önce `ModuleNotFoundError: kitedock` ile düşer.
- [ ] **Adım 4:** `__init__.py` ve `params.py` yaz; aynı komutla test geçmeli.
- [ ] **Adım 5:** `git add tools/wsl/setup_kite_wsl.sh src/kitedock tests && git commit -m "Görev 1: WSL ortamı ve paket iskeleti"`

### Görev 1A: Bağımsız değerlendirme modülü (evalkit)

**Dosyalar:** Oluştur `src/kitedock/evalkit.py`, `tests/test_evalkit.py`; `tests/conftest.py`'ye `case` fixture'ı ekle.

**Arayüzler:**
- Başvuru (çalıştırılmaz): `legacy_reference/tools/b_stereo_mapping.py` (`stereo_gate`, `mapping_targets`), `legacy_reference/src/lipdock_studio/comparison.py` (`atom_signature`), `legacy_reference/tools/posebusters_compare.py` (`Context`, `pdbqt_models`, `score_of`).
- Üretir:
  - `ROOT: Path` (proje kökü), `WORK = ~/kite_wsl/work`, `CACHE = ~/kite_wsl/cache`.
  - `load_ids(name: "dev" | "test") -> list[str]`; `"test"` için dosyanın SHA256'sı `MANIFEST_SHA256.json` ile karşılaştırılır.
  - `load_case(ident) -> dict(id, dir, query_sdf, query_pdbqt, receptor, reference, box)`; `box = {"center_A": [3], "size_A": [3]}` (`result.json`).
  - `vina_box_args(case) -> list[str]` (`--center_x ... --size_z`, `repr(float)` biçimi, eski `box_args` ile aynı).
  - `atom_signature(atom)`, `stereo_gate(mol)`, `mapping_targets(query_mol, reference_sdf) -> (K,H,3)`: eski mantığın birebir taşınması (aynı hata mesajları, `maxMatches=4097`, imza süzgeci).
  - `Context(case)`: `mol` (query.sdf, H'ler dahil), `heavy` (artan sdf ağır atom indeksleri), `targets (K,H,3)`, `in_atoms` (query.pdbqt ATOM/HETATM satırları), `heavy_pos` (`REMARK INDEX MAP` ile her ağır atomun pdbqt satır indeksi), `names`, `rmsd(xyz_heavy) -> float` (eşlemeler üzerinde minimum, fit yok).
  - `pdbqt_models(text) -> list[list[str]]`, `pdbqt_atoms(lines)`, `xyz_of(line) -> list[float]`, `score_of(block) -> dict` (`REMARK VINA RESULT`, `minimizedAffinity`, `CNNscore`, `CNNaffinity`).
  - `poses_rmsd(text, ctx) -> list[dict(rank, rmsd_A, score...)]` (atom sayısı/sırası girdiden farklıysa `ValueError`).
  - `extract_archive(archive: Path, dest: Path) -> Path`: idempotent; `dest/.extracted_sha256` arşiv SHA256'sına eşitse yeniden açmaz.

- [ ] **Adım 1:** Başarısız testler:
```python
def test_dev_and_test_ids(): assert len(evalkit.load_ids("dev")) == 186 and len(evalkit.load_ids("test")) == 222
def test_ids_disjoint(): assert not set(evalkit.load_ids("dev")) & set(evalkit.load_ids("test"))
def test_context_shapes(case):  # ctx.targets.shape[1] == len(ctx.heavy) == len(ctx.heavy_pos)
def test_extract_idempotent(tmp_path):  # runs_vina.tar.gz iki kez: ikinci çağrı dosya mtime'larını değiştirmez
def test_rmsd_equivalence_vina_pb2():   # @pytest.mark.slow
    # runs_vina.tar.gz açılır; 222 vaka x 3 tohumun her biri için poses_rmsd(...)[0]["rmsd_A"]
    # baselines/pb2_compare/runs_runs.csv içindeki engine=="vina" satırının top1_rmsd_A değeriyle |fark| <= 1e-6;
    # top5 (ilk 5 pozun minimumu) top5_rmsd_A ile |fark| <= 1e-6; 666/666 satır karşılaştırılmış olmalı
def test_rmsd_equivalence_r05_pool():   # @pytest.mark.slow; r05_pool.tar.gz, her vaka için 3 tohumdaki tüm pozların min RMSD'si,
    # baselines/r05_dev_pool/analysis.json "rows" içindeki "oracle" değeriyle |fark| <= 1e-6 (186 vaka)
```
Not: bu iki eşdeğerlik testi test kümesinde yeni docking yapmaz; yalnız kayıtlı Vina pozlarının RMSD'sini yeniden hesaplar.
- [ ] **Adım 2:** `... -m pytest tests/test_evalkit.py -q`; beklenen FAIL.
- [ ] **Adım 3:** `evalkit.py` yaz.
- [ ] **Adım 4:** `... -m pytest tests/test_evalkit.py -q -m "slow or not slow"`; 6 test geçer.
- [ ] **Adım 5:** `git commit -m "Görev 1A: bağımsız değerlendirme modülü ve LIPDock RMSD eşdeğerliği"`

### Görev 2: Ligand modeli, torsiyon ağacı ve poz uydurma

**Dosyalar:** Oluştur `src/kitedock/ligand.py`, `tests/test_ligand.py`

**Arayüzler:**
- Üretir:
  - `Ligand.from_files(sdf: str, pdbqt: str) -> Ligand`. Alanlar: `mol` (RDKit, tüm H'ler, query.sdf sırası), `xyz0 (N,3)`, `heavy (H,) int` (artan sdf indeksleri, `evalkit.Context.heavy` ile aynı), `rot_bonds: list[(j,k)]` (pdbqt BRANCH kayıtlarından, `REMARK INDEX MAP` ile sdf indeksine çevrilmiş), `moving: list[np.ndarray]` (her bağ için k tarafında dönen atomlar; apolar H'ler bağlı oldukları ağır atomla taşınır), `pdbqt_order: np.ndarray` (pdbqt atom sırası -> sdf indeksi), `root: np.ndarray` (kök parçanın atomları).
  - `Ligand.build(rotvec: (3,), trans: (3,), tors: (T,) radyan) -> (N,3)`: önce torsiyon farkları (`xyz0`'a göre), sonra kök merkez etrafında dönme ve öteleme. `tors=0`, `rotvec=0`, `trans=0` iken `xyz0` döner.
  - `Ligand.dihedrals(xyz) -> (T,)` ve `Ligand.fit(target_heavy: (H,3)) -> (rotvec, trans, tors, rmsd)`: torsiyonları hedef dihedrallerden kurar, sonra ağır atomlarda Kabsch.
  - `Ligand.to_pdbqt(xyz, template_text) -> str`: koordinatları query.pdbqt şablonuna yazar.
- Tüketir: `evalkit.Context`, `evalkit.poses_rmsd` (testlerde).

- [ ] **Adım 1:** Başarısız testler (gerçek bir PB1 dev vakası ve iki sentetik SMILES ile):
```python
def test_identity_build(lig): assert np.allclose(lig.build(np.zeros(3), np.zeros(3), np.zeros(len(lig.rot_bonds))), lig.xyz0, atol=1e-10)
def test_bond_lengths_preserved(lig, rng):  # rastgele parametreler, tüm kovalent bağ uzunlukları 1e-8 içinde aynı
def test_fit_roundtrip(lig, rng):  # rastgele (rotvec, trans, tors) -> build -> fit(heavy) -> rmsd < 1e-6
def test_crystal_fit_reports_rmsd(lig_and_ctx):  # fit(ctx.targets[0]) rmsd < 0.5 (geometri farkı); değer döndürülür
def test_rigid_ligand_roundtrip():  # benzen: rot_bonds == [], fit roundtrip rmsd < 1e-6
def test_pdbqt_roundtrip(lig):  # to_pdbqt(xyz0) çıktısı evalkit.poses_rmsd ile okunabilir, atom adları/sırası aynı
```
- [ ] **Adım 2:** `PYTHONPATH=src:tools ~/kite_wsl/venv/bin/python -m pytest tests/test_ligand.py -q`; beklenen: import hatasıyla FAIL.
- [ ] **Adım 3:** `ligand.py` yaz. Sentetik testler için `Ligand.from_mol(mol, rot_bonds=None)` yardımcı kurucusu (RDKit ETKDG tohum 20260926; dönebilen bağ SMARTS `[!$(*#*)&!D1]-&!@[!$(*#*)&!D1]` ile, `Chem.AddHs` sonrası ağır atom derecesine göre; terminal X-H dahil değil).
- [ ] **Adım 4:** Aynı komut; 6 test geçer.

- [ ] **Commit:** `git commit -m "Görev 2: ligand modeli"`

### Görev 3: ChemPLP atom tipleme (ligand ve reseptör)

**Dosyalar:** Oluştur `src/kitedock/typing.py`, `src/kitedock/receptor.py`, `tests/test_typing.py`

**Arayüzler:**
- Üretir:
  - Tip kodları (`typing.py`): `DONOR=0, ACCEPTOR=1, DONACC=2, NONPOLAR=3, METAL=4`.
  - `ligand_types(mol) -> dict(ptype: (N,) int8 [H için -1], charge: (N,) int8, donor_h: (M,2) int [H, ağır atom], cho_h: (K,2) int [CH-donor H, C], acc_nb: list[np.ndarray])`.
  - `Receptor.from_pdbqt(path) -> Receptor`. Alanlar: `xyz (R,3)`, `elem`, `ptype`, `charge`, `donor_h (M,2)`, `cho_h_xyz (K,3)` ve `cho_c (K,)`, `acc_nb`, `metals (Q,)` indeksleri, `metal_elem`. Bağlar mesafeyle (kovalent yarıçap toplamı + 0,45 Å) kurulur; HD hidrojenleri en yakın N/O'ya bağlanır.
- Kurallar (Korb 2009 Tablo 1): donör = en az bir H'li ve erişilebilir ortaklanmamış çifti olmayan N; akseptör = H'siz, 1 veya 2 ağır komşulu O veya N, ester -O- hariç; donör-akseptör = hem verebilen hem alabilen O ve N (hidroksil, su); apolar = diğer ağır atomlar; metal = yalnız protein metal iyonu. Ek tipler: yüklü H (bağlı olduğu atom pozitif yüklü), CH-donor (aromatik halkada akseptör azota komşu karbona bağlı H), yüklü akseptör (negatif formal yük). Nitro grubunda yük atamaları yok sayılır, akseptörler nötr kabul edilir. Reseptörde yükler kalıntı şablonundan: Lys NZ, Arg NE/NH1/NH2, N-uç N, iki H'li His ND1/NE2 pozitif; Asp OD1/OD2, Glu OE1/OE2, C-uç O/OXT negatif. Reseptörde CH-donor yalnız His CE1/CD2 için (komşu halka N'si akseptörse), H 1,08 Å, halka düzleminde açıortay doğrultusunda kurulur.

- [ ] **Adım 1:** Başarısız testler:
```python
@pytest.mark.parametrize("smi,idx,expected", [
  ("CC(=O)OC", 3, NONPOLAR),          # ester -O-
  ("CCO", 2, DONACC),                 # hidroksil
  ("CC(=O)NC", 3, DONOR),             # amid N
  ("CN(C)C", 1, NONPOLAR),            # üçüncül amin N (3 ağır komşu)
  ("c1ccncc1", 3, ACCEPTOR),          # piridin N
  ("CC(=O)[O-]", 3, ACCEPTOR),        # karboksilat O, charge -1
  ("C[N+](=O)[O-]", 3, ACCEPTOR),     # nitro O, yük yok sayılır -> charge 0
])
def test_ligand_types(smi, idx, expected): ...  # mol = Chem.AddHs(Chem.MolFromSmiles(smi)); ağır atom indeksleri SMILES sırasıyla aynı
def test_pyridine_cho_donors():   # piridinde N'ye komşu iki C'nin H'leri cho_h içinde, diğerleri değil
def test_receptor_backbone_and_serine(receptor_case):  # bir dev vakasında: omurga N DONOR, omurga O ACCEPTOR, SER OG DONACC
def test_receptor_formal_charges(receptor_case):  # LYS NZ +1, ASP OD1 -1, GLU OE2 -1, ARG NH1 +1
def test_unknown_residue_falls_back_to_element_rules(tmp_path):  # "XYZ" kalıntılı HETATM O (H'siz, 1 komşu) -> ACCEPTOR, çökme yok
def test_receptor_metals_detected():  # Zn içeren bir dev vakasında metals boş değil, ptype METAL
```
- [ ] **Adım 2:** `... -m pytest tests/test_typing.py -q`; beklenen FAIL.
- [ ] **Adım 3:** `typing.py` ve `receptor.py` yaz.
- [ ] **Adım 4:** Testler geçer; ek kontrol: 186 dev vakasının tümünde `Receptor.from_pdbqt` ve `ligand_types` istisnasız çalışır (betik testi `test_all_dev_cases_type`, `@pytest.mark.slow`).

- [ ] **Commit:** `git commit -m "Görev 3: atom tipleme"`

### Görev 4: Referans skorer: PLP, ligand çakışması, torsiyon, c_site

**Dosyalar:** Oluştur `src/kitedock/terms.py` (saf sayısal fonksiyonlar), `src/kitedock/torsion.py`, `src/kitedock/reference.py`, `tests/test_terms.py`

**Arayüzler:**
- Üretir:
  - `terms.plp(r, A,B,C,D,E,F) -> float`, `terms.rep(r, A,B,C,D) -> float`, `terms.ramp(x, x1, x2) -> float` (Korb denklem 4, 5, 10), `terms.clash(r, rc, w=50.0)` (denklem 7).
  - `torsion.build_table(lig: Ligand) -> (T,360)`: her dönebilen bağ için 1° adımlı MMFF94 torsiyon enerjisi (bağ etrafındaki tüm i-j-k-l dihedralleri; RDKit `MMFFGetMoleculeProperties().GetMMFFTorsionParams`; E = 0,5[V1(1+cosφ) + V2(1−cos2φ) + V3(1+cos3φ)]), indeks = xyz0'a göre fark açısı. `# SOURCE_GAP: Tripos yerine MMFF94`.
  - `ReferenceScorer(rec: Receptor, lig: Ligand, box: dict, weights=P.M5)`; `.terms(xyz) -> dict` (anahtarlar: `plp, hb, hb_ch, hb_cho, met, met_ch, met_coord, met_coord_ch, clash, tors, site`), `.score(xyz) = sum(terms)`. Bu görevde `hb*` ve `met*` 0 döner; Görev 5 doldurur.
  - PLP: ligand ağır atomu x protein ağır atomu, Tablo 2 matrisi (`PAIR[lig_type][prot_type]` -> `"hbond"|"metal"|"buried"|"nonpolar"|"rep"`), E = ilgili ağırlık, F = 20; rep için C = 0,1 w_plp_rep, D = 20 w_plp_rep. Izgara kapsamı (kutu + 2,0 Å) dışındaki ligand atomlarının PLP katkısı 0.
  - Çakışma: aynı rijit parçada olmayan ve en az 3 bağ uzaklıktaki ligand ağır atom çiftleri; Tablo 4 sınıfları (class1: tüm O, N, F, Cl, Br; class2: H taşımayan class1; class3: diğer ağır atomlar; öncelik class1-class1, sonra class2-class3, sonra other); r_clash 1-4 / >1-4: class1-class1 2,50/2,50; class2-class3 2,50/2,75; other 2,75/3,00.
  - c_site: ligand ağır atom merkezi kutu dışındaysa kutuya en kısa mesafenin karesi; herhangi bir ağır atom kutu dışındaysa bir kez +50.

- [ ] **Adım 1:** Başarısız testler (değerler M5 ve Tablo 3'ten):
```python
def test_plp_hbond_values():
    A,B,C,D = P.PLP["hbond"]; E = -0.5
    assert terms.plp(2.0,A,B,C,D,E,20) == pytest.approx(20*0.3/2.3)
    assert terms.plp(2.8,A,B,C,D,E,20) == -0.5
    assert terms.plp(3.25,A,B,C,D,E,20) == pytest.approx(-0.25)
    assert terms.plp(3.5,A,B,C,D,E,20) == 0.0
def test_rep_values():
    assert terms.rep(0.0,3.2,5.0,0.1,20.0) == 20.0
    assert terms.rep(1.6,3.2,5.0,0.1,20.0) == pytest.approx(10.05)
    assert terms.rep(4.1,3.2,5.0,0.1,20.0) == pytest.approx(0.05)
    assert terms.rep(5.1,3.2,5.0,0.1,20.0) == 0.0
def test_ramp(): assert (terms.ramp(0.1,.25,.65), terms.ramp(0.45,.25,.65), terms.ramp(0.7,.25,.65)) == (1.0, pytest.approx(0.5), 0.0)
def test_clash(): assert terms.clash(2.0, 2.5) == pytest.approx(18.0) and terms.clash(2.6, 2.5) == 0.0
def test_butane_torsion_table():  # merkez C-C bağı: 3 yerel minimum, global minimum anti (180±5°)
def test_site_penalty():  # kutu [0,10]^3; tüm atomlar içeride -> 0; merkez x=12 -> 4.0 + 50
def test_reference_plp_two_atoms():  # tek apolar ligand C ve tek apolar protein C, r=4.0 -> -0.4
def test_reference_terms_finite_on_dev_case(ref_case):  # xyz0 kutu merkezine taşınmış: tüm terimler sonlu
```
- [ ] **Adım 2:** `... -m pytest tests/test_terms.py -q`; beklenen FAIL.
- [ ] **Adım 3:** `terms.py`, `torsion.py`, `reference.py` yaz.
- [ ] **Adım 4:** Testler geçer.

- [ ] **Commit:** `git commit -m "Görev 4: PLP, çakışma, torsiyon, c_site"`

### Görev 5: Referans skorer: H-bağı, CH···O ve metal terimleri

**Dosyalar:** Değiştir `src/kitedock/reference.py`; oluştur `src/kitedock/metal.py`, `tests/test_hbond_metal.py`

**Arayüzler:**
- Tüketir: Görev 3 `ligand_types`, `Receptor`; Görev 4 `terms.ramp`, `ReferenceScorer`.
- Üretir: `ReferenceScorer.terms` içinde `hb, hb_ch, hb_cho, met, met_ch, met_coord, met_coord_ch`; `metal.coord_points(rec) -> list[(metal_idx, (3,) xyz)]` ve `metal.mode(rec, metal_idx) -> "eq14" | "poly"`.
- Formüller (Korb denklem 11 ila 17, f = `terms.ramp`):
  - hb: `w_hb · Σ f(|p_r−1,85|, 0,25, 0,65) · f(|p_α−180|, 30, 80) · Π_q f(|q_β−180|, 80, 100)`; p_r = H···A, p_α = ∠D-H-A, q_β = ∠q-A-H, q akseptörün ağır komşuları. Çiftler: ligand donör H ile protein akseptör/donör-akseptör ve protein donör H ile ligand akseptör/donör-akseptör. Her donör H yalnız en iyi (en negatif) akseptörle sayılır.
  - hb_ch: iki taraf yüklüyse (yüklü H ve yüklü akseptör) aynı ifade `w_hb·w_hb_ch` ile; hb'ye değil hb_ch'ye yazılır. Tek tarafı yüklü veya yüksüz çiftler hb'de.
  - hb_cho: CH-donor H ile oksijen akseptör: `w_hb_cho · Σ f(|p_r−2,35|, 0,25, 0,65) · f(|p_α−180|, 50, 100) · Π f(|q_β−180|, 80, 100)`.
  - met (Mg, Ca, ve polihedron kurulamayan metaller): `w_met · Σ f(p_r, 2,6, 3,0) · Π_q f(|q_β−180|, 80, 90)`, q_β = ∠q-A-M; ligand akseptör ve donör-akseptör atomları.
  - met_coord (diğer metaller): metal merkezli, 2,8 Å içindeki protein N/O/S atomları koordine edici (`# SOURCE_GAP`); k ≥ 2 ise tetrahedron ve oktahedron birim köşeleri bu doğrultulara tüm atamalar denenerek Kabsch ile uydurulur, düşük RMSD'li seçilir; boş köşelerde metalden 2,2 Å uzakta nokta; `w_met · Σ f(p_rf, 0,6, 0,8) · Π f(|q_β−180|, 80, 90)`, her noktaya yalnız en iyi akseptör. k < 2 ise o metal eq14 ile skorlanır (`# SOURCE_GAP`).
  - met_ch, met_coord_ch: yüklü akseptörde aynı katkı `w_met_ch` ile çarpılır ve bu anahtarlara yazılır.

- [ ] **Adım 1:** Başarısız testler (sentetik `Receptor`/ligand nesneleri, test yardımcıları `make_receptor(atoms)` ve `make_ligand(smiles, xyz)` conftest'e eklenir):
```python
def test_ideal_hbond():          # A=(0,0,0), q=(-1.4,0,0), H=(1.85,0,0), D=(2.85,0,0), yüksüz -> hb == -3.0
def test_hbond_angle_cutoff():   # aynı, ∠DHA = 100° -> hb == 0.0
def test_charged_pair_goes_to_hb_ch():  # her iki taraf yüklü -> hb == 0, hb_ch == -6.0
def test_one_donor_h_one_bond(): # bir H iki ideal akseptör görürken toplam -3.0, -6.0 değil
def test_cho_bond():             # CH-donor H, O akseptör 2.35 Å, doğrusal -> hb_cho == -3.0
def test_mg_eq14():              # Mg ve ligand O (komşusu 180°): 2.4 Å -> met == -6.0; 2.8 Å -> -3.0
def test_zn_tetrahedral_free_vertex():  # Zn, 3 protein O tetrahedral 2.0 Å; ligand O boş köşede 2.2 Å -> met_coord == -6.0; yüklü O -> met_coord_ch == -12.0
def test_metal_with_one_ligand_uses_eq14():  # Zn, tek koordine edici atom -> metal.mode == "eq14", çökme yok
```
- [ ] **Adım 2:** `... -m pytest tests/test_hbond_metal.py -q`; beklenen FAIL.
- [ ] **Adım 3:** Uygula.
- [ ] **Adım 4:** Testler geçer; Görev 4 testleri de geçmeye devam eder (`-m pytest tests -q -m "not slow"`).

- [ ] **Commit:** `git commit -m "Görev 5: H-bağı ve metal terimleri"`

### Görev 6: Izgaralı Numba skorer

**Dosyalar:** Oluştur `src/kitedock/grid.py`, `src/kitedock/fastscore.py`, `tests/test_grid.py`

**Arayüzler:**
- Tüketir: Görev 3 ila 5 nesneleri ve sabitleri.
- Üretir: `GridScorer(rec, lig, box, weights=P.M5, spacing=0.3, pad=2.0, cache_dir=None)`; `.score(xyz) -> float`, `.terms(xyz) -> dict` (ReferenceScorer ile aynı anahtarlar), `.n_evals: int` (her `score` çağrısında +1). Izgara: ligand PLP sınıfı başına 4 dizi (donör, akseptör, donör-akseptör, apolar), her nokta Tablo 2'ye göre tüm protein ağır atomlarının PLP/rep katkılarının toplamı; trilineer okuma; kapsam dışı nokta 0. Önbellek anahtarı: receptor.pdbqt SHA256 + kutu + ağırlıklar + spacing + pad + `kitedock.__version__`; dosya `cache_dir/<anahtar>.npz`. Açısal terimler: reseptör polar atomları, donör H'leri, CH-donor H'leri, metal ve koordinasyon noktaları 3,0 Å hücreli listede; Numba `@njit(cache=True, fastmath=False)` çekirdekte tam formülle. Çakışma, torsiyon tablosu ve c_site Numba'da.

- [ ] **Adım 1:** Başarısız testler:
```python
def test_grid_equals_reference_on_atoms_at_nodes(case_objs):   # ligand atomları tam ızgara düğümlerine konunca PLP farkı < 1e-9
def test_nonplp_terms_exact(case_objs, rng):     # 50 rastgele poz: hb, hb_ch, hb_cho, met*, clash, tors, site farkı < 1e-9
def test_grid_matches_reference_near_and_outside_edge(case_objs):  # kutu kenarında ve 3 Å dışında pozlar: IndexError yok, toplam fark < 1.0
def test_cache_roundtrip(tmp_path, case_objs):   # ikinci kurulum önbellekten, sonuçlar bit düzeyinde aynı
def test_eval_counter(case_objs):                # 10 çağrı -> n_evals == 10
```
- [ ] **Adım 2:** `... -m pytest tests/test_grid.py -q`; beklenen FAIL.
- [ ] **Adım 3:** Uygula.
- [ ] **Adım 4:** Testler geçer. Ek ölçüm (test değil, nota yazılır): bir dev vakasında `score` çağrısı başına ortanca süre (1000 çağrı) ve ReferenceScorer'a oranı.

- [ ] **Commit:** `git commit -m "Görev 6: ızgaralı skorer"`

### Görev 7: Nelder-Mead yerel iyileştirici

**Dosyalar:** Oluştur `src/kitedock/local.py`, `tests/test_local.py`

**Arayüzler:**
- Tüketir: `Ligand.build`, `GridScorer.score`.
- Üretir: `nelder_mead(f, x0: (n,), step: (n,), tol=1e-4, max_evals=2000) -> (x, fx, n_evals)`; sonlanma: simpleks fonksiyon değerlerinin kesirsel aralığı `2|f_max−f_min|/(|f_max|+|f_min|+1e-10) < tol` (Korb Ek Bilgi `ref-nmstol` 0,0001) veya bütçe. `refine_pose(lig, scorer, rotvec, trans, tors, max_evals=2000) -> dict(rotvec, trans, tors, xyz, score, n_evals)`; parametre vektörü `[trans(3), rotvec(3), tors(T)]`, başlangıç adımları 0,5 Å, 0,1 rad, 10° (`# SOURCE_GAP`).

- [ ] **Adım 1:** Başarısız testler:
```python
def test_nm_quadratic():  # f = Σ (x_i - i)^2, n=6 -> x yakın i (1e-3), n_evals <= 2000
def test_nm_respects_budget():  # max_evals=50 -> n_evals <= 50
def test_refine_never_worsens(case_objs, rng):  # 5 rastgele poz: refined score <= initial score
```
- [ ] **Adım 2:** FAIL doğrula. **Adım 3:** Uygula. **Adım 4:** Testler geçer.

- [ ] **Commit:** `git commit -m "Görev 7: Nelder-Mead iyileştirici"`

### Görev 8: K0/K1 ölçüm aracı ve dev koşusu

**Dosyalar:** Oluştur `tools/kite_k0.py`, `tests/test_k0_tool.py`; çıktı `artifacts/<damga>_k0/`

**Arayüzler:**
- Tüketir: `kitedock.evalkit` (`load_ids("dev")`, `load_case`, `Context`, `pdbqt_models`, `pdbqt_atoms`, `xyz_of`, `score_of`, `vina_box_args`, `extract_archive`), havuz `extract_archive(baselines/r05_dev_pool/r05_pool.tar.gz, WORK/"r05_pool")` sonrası `pool/<id>/s<seed>/poses.pdbqt`, Vina `~/lipdock_wsl/bin/vina` (SHA256 `baselines/pb2_compare/protocol_freeze.json` ile doğrulanır), tüm `kitedock` modülleri.
- Alt komutlar:
  - `freeze --out artifacts`: `protocol_freeze.json` yazar: kimlikler (186), havuz arşivi ve `baselines/r05_dev_pool/protocol_freeze.json` SHA256'ları, `kitedock` kaynak dosyalarının SHA256'ları, M5, NM ayarları, Vina yolu ve SHA256, kapı eşikleri (K0: `vina_rate - 0.10`, `rescue >= 0.10`; K1: `median_spearman >= 0.99`, `p95_abs_err <= 1.0`).
  - `run --study <klasör> [--ids ...]`: vaka başına `cases/<id>.json`; var olan vaka atlanır (devam ettirilebilir). Adaylar: (i) üç tohumun tüm havuz pozları (tohum başına en fazla 20), (ii) kristal aday: `lig.fit(ctx.targets[0])`. KITE tarafı: her aday `refine_pose` (2000 değerlendirme) ile iyileştirilir; kayıt: başlangıç ve son skor, son pozun `ctx.rmsd`, son pozda ReferenceScorer skoru. Vina tarafı: havuz pozlarının dosyadaki skoru ve RMSD'si; kristal aday `to_pdbqt` ile yazılıp `vina --local_only --cpu 1` ile (kutu argümanları `evalkit.vina_box_args`) iyileştirilir, skoru ve RMSD'si okunur. Hata: vaka `status: "error"` ve mesajla yazılır; analizde her iki kol için de başarısız sayılır.
  - `analyze --study <klasör>`: vaka başına `kite_ok` (en düşük KITE son skorlu adayın RMSD ≤ 2,0), `vina_ok` (en düşük Vina skorlu adayın RMSD ≤ 2,0); oranlar; `rescue = |kite_ok ∧ ¬vina_ok| / |¬vina_ok|`; ek betimleyici: kristal adayın her iki skorla sırası. K1: vaka başına ızgara ve referans son skorları arasında Spearman, tüm adaylarda mutlak farkın 95. yüzdeliği. `analysis.json` içinde `K0.pass`, `K1.pass` ve tüm sayılar; ekrana tek özet tablo.
- [ ] **Adım 1:** Başarısız testler:
```python
def test_selftest_three_cases(tmp_path):  # freeze + run 3 dev vakası + analyze: analysis.json'da K0/K1 anahtarları, n_cases == 3
def test_resume_skips_done(tmp_path):     # ikinci run çağrısı yeni hesap yapmaz (dosya mtime aynı)
def test_error_case_counts_as_failure(tmp_path):  # bozuk receptor yolu -> status "error", kite_ok ve vina_ok False
```
- [ ] **Adım 2:** FAIL doğrula. **Adım 3:** Uygula. **Adım 4:** Testler geçer.
- [ ] **Adım 5:** Tam test: `PYTHONPATH=src:tools ~/kite_wsl/venv/bin/python -m pytest tests -q` (slow dahil); tüm testler geçer.
- [ ] **Adım 6:** Dev koşusu (kullanıcı WSL'de çalıştırır): `freeze`, ardından `run` (186 vaka), ardından `analyze`. Beklenen: `analysis.json` üretilir; hata sayısı raporlanır.
- [ ] **Adım 7:** `git commit` (kod ve testler; `artifacts/` git dışında). `docs/STATE.md` en üstüne K0/K1 sonuçları, sayılar, çalışma klasörü ve kapı kararı yazılır. K0 geçmezse Plan 2 yazılmaz; durum kullanıcıyla tartışılır.
