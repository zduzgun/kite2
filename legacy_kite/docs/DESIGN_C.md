# DESIGN_C: Havuz hakemi (KITE + Vina havuzundan öğrenilmiş poz seçimi)

Durum: kullanıcı onayı 07.10.2026 (sohbette bölüm bölüm). Önceki döngüler: motor A (`REPORT_ENGINE_A.md`), motor B (`REPORT_ENGINE_B.md`), kapanış (`REPORT_KITE_FINAL.md`). Bu döngü kapanış raporunda "açık bırakılan yol" olarak yazılan işi açar.

## 1. Tez ve hedef

KITE ve Vina farklı vakalarda başarılı oluyor. Tune kümesinde (124 vaka x 3 tohum = 372 vaka-tohum) KITE'nin 9 pozu ile Vina'nın 5 pozundan oluşan 14 pozluk havuzda doğru poz (RMSD <= 2 Å) 0,825 oranında var; Vina tek başına 0,554, KITE motor A 0,446, hazır hakem RMSD-Pred ile havuzdan seçim (Q2) 0,565.

Tez: bu iki motorun kendi tuzak pozlarıyla, sızıntı denetimli veride eğitilmiş bir hakem, havuzdan seçim yaparak Vina'yı ve RMSD-Pred'i geçer. Hedef tune'da 0,65 (GNINA düzeyi). Tavan 0,825 hedef değildir.

"Vina'yı geçer" ifadesi yalnız şu koşulla kullanılır: vaka başına tohum ortalaması farkının (hakem eksi Vina) vakalar üzerinde bootstrap %95 güven aralığının alt sınırı sıfırın üstünde (kite_dev BOOT_N, BOOT_SEED).

Hakemin çıktısı: her poz için P(RMSD <= 2 Å); havuzdan en yüksek olasılıklı poz seçilir (birincil). İkincil değişken: havuz içi sıralama kaybı (LambdaRank). Gerekçe: RMSD-Pred'de ikili sınıflandırma regresyondan iyiydi; bizim Q2 (0,565) de Q3'ten (0,546) iyiydi.

## 2. Kurallar (önceki döngülerle aynı, ek istisna ile)

- `data/`, `baselines/`, `literature/`, `third_party/`, `legacy_reference/` salt okunur; yeni çıktılar `artifacts/<UTC>_<ad>/`. Eğitim verisi ve hazırlanmış vakalar WSL diskinde `~/kite_wsl/judge/` altında tutulur (büyük); SHA listeleri `artifacts/` içine yazılır.
- Test (222) ve val (62) kilitli. Değerlendirme yalnız tune (124). Eğitim verisine hiçbir PoseBusters kimliği girmez.
- Eşikler ve kurallar koşudan önce dondurulur; tune sonucuna göre hiçbir model ayarı değişmez. Hiperparametre seçimi yalnız eğitim verisi içinde çapraz doğrulamayla.
- GOLD/PLANTS kodu ve adı kullanılmaz. Kaynakta olmayan değer `SOURCE_GAP`.
- Paket kurulumu yalnız onayla, sabit sürümle (bölüm 8).
- **İstisna (kullanıcı onayı 07.10.2026):** TÜBİTAK ULAKBİM TRUBA yalnız koşu için kullanılır. Kod ve veri rsync ile kullanıcının kendi TRUBA alanına taşınır, sonuçlar geri alınır. Uzak git deposu yine yok. PDBbind dosyaları yalnız kullanıcının alanında kalır (akademik lisans). Tune, val ve test vakalarının kristal pozları TRUBA'ya gitmez; yalnız eğitim verisi gider.
- Her görev sonunda testler koşulur, yerel commit yapılır, `docs/STATE.md` güncellenir.

## 3. Veri

### 3.1 Kaynak

PDBbind v2020.R1 (kullanıcı indirdi, 07.10.2026): `DOCKING_ALGORITHM_PROJECT/PDBbind v2020.R1/`.
- `P-L.tar.gz` SHA256 `715e50e697356105f6b6dfaffc6ea4034ebadf574b3c06741757d78320d0016b` (3,34 GB; 19.037 protein-ligand kompleksi; `<id>_protein.pdb`, `<id>_ligand.sdf`, `<id>_ligand.mol2`, `<id>_pocket.pdb`; yapılar v2024 hattıyla yeniden işlenmiş, README).
- `index.tar.gz` SHA256 `6b7a661354190a6f1458c479c2655ad64d0b791693cb5df607aceb8dbc52467b` (`INDEX_general_PL.2020R1.lst`: PDB kodu, çözünürlük, yıl, bağlanma verisi, ligand adı).
- Bütün girişler 2020 ve öncesi: PoseBusters V1 (2021 ve sonrası) ile tarih çakışması yok.

### 3.2 Süzgeç (sırayla; her atılan kayıt nedeniyle `exclusions.jsonl` dosyasına yazılır)

1. PDB kimliği PoseBusters V1'in 428 kimliğinde olanlar (büyük/küçük harf duyarsız).
2. Protein dizisi: PoseBusters dev ve test (408 vaka) proteinlerinin herhangi bir zincirine MMseqs2 `easy-search` ile dizi özdeşliği >= 0,30 ve hizalama kapsaması >= 0,50 olanlar. Diziler `protein.pdb` dosyalarından gemmi ile çıkarılır; 20 kalıntıdan kısa zincirler atlanır.
3. Ligand: PoseBusters dev ve test ligandlarından herhangi birine ECFP4 (Morgan yarıçap 2, 2048 bit) Tanimoto >= 0,70 olanlar.
4. Ligand kapısı (PoseBusters hazırlığıyla aynı mantık): SDF okunabilir, tek parça, atanmamış stereo merkezi yok, ağır atom 6 ile 60 arası, standart amino asit zinciri (peptit) değil; `INDEX` satırında "incomplete ligand structure" ya da "covalent" notu olanlar dışarı.
5. Çözünürlük > 3,0 Å olanlar dışarı (NMR girişleri de bu kuralla dışarı).

Tahmin: 19.037'den 12 ila 15 bin kalır. Süzgeç sonrası 2.000'den az kalırsa dur ve tartış.

### 3.3 Örnekleme

- Pilot: 500 vaka. Tam koşu: süzgeçten geçen hepsi.
- Katmanlı: ağır atom sayısı (6-20, 21-35, 36-60) x dönebilen bağ sayısı (0-4, 5-9, 10+) katmanları; tune kümesinin katman oranlarına yakın; tohum 20261007. Pilot tam koşunun alt kümesidir.

### 3.4 Hazırlık

LIPDock hattı, PoseBusters vakalarıyla birebir aynı adımlarla (`legacy_reference/tools/posebusters_pilot.py::prepare_case` mantığı yeni araca uyarlanır; `legacy_reference` değişmez):
referans ligand okuma ve stereo denetimi; bağımsız sorgu konformeri (ETKDGv3 + MMFF, tohum 20260926); Meeko 0.8.0 ile ligand PDBQT (rigid macrocycles); reseptör bileşen kararları (su atılır, metal ve kofaktör kalır, cep içi bileşenler kalır); PDBFixer ile eksik atomlar; CCD tabanlı reseptör tipleme; kutu = referans ligand sınır kutusu + 5,0 Å dolgu (`PADDING_A`; cep bileşeni eşiği 6,0 Å, kovalent temas 2,0 Å, hepsi PoseBusters hazırlığıyla aynı). Çıktı yapısı `data/prepared_pb1/cases/<id>/` ile aynı (`receptor.pdbqt`, `query.sdf`, `query.pdbqt`, `reference_ligand.sdf`, `result.json`).

Ortam: `~/lipdock_wsl/venv` (PDBFixer 8.6.1, OpenMM, Meeko 0.8.0, gemmi). Hazırlanamayan vakalar nedenleriyle kaydedilir ve düşer; eğitim verisinde payda sorunu yoktur, oran raporlanır.

## 4. Tuzak havuzu ve etiket

- Vaka başına tek tohum (20260926). KITE: motor A dondurulmuş yapılandırması (`motor-A-k4` ile aynı: 5x100 ada, 100k op, 10 GA koşusu, ızgara cila 5000, kesin sıralama), 9 poz. Vina: 1.2.7 ikilisi (`~/lipdock_wsl/bin/vina`, SHA256 `f31f774f...`, R05 ve K0 ile aynı), `--exhaustiveness 8`, `--num_modes 20`, `--energy_range 5`, ilk 5 poz; `--cpu 1`. Kutu `result.json`'dan. Tune havuzuyla aynı biçim. (Dipnot, Plan 5, 07.10.2026: ilk yazımda `--num_modes 9` yazılmıştı; tune havuzu R05 `--num_modes 20 --energy_range 5` ile üretildiği için eğitim havuzu aynı ayara çekildi; eğitim ve değerlendirme havuzları aynı dağılımda olsun diye.)
- Etiket: her pozun kristale RMSD'si (`evalkit`: graf ve stereo eşlemeli simetri, reseptör çerçevesi, fit yok). İkili etiket `rmsd <= 2.0`.
- Doğru poz içermeyen havuzlar tutulur ve `has_positive=false` ile işaretlenir: sınıflandırıcıda olumsuz örnek olarak kalır, LambdaRank'ta gruptan çıkar.
- Her vaka-havuz `pools.jsonl` satırı: id, kaynak, sıra, koordinatlar (ağır atom, sorgu sırası), RMSD, motor skorları.

## 5. Öznitelikler (2. aşama)

Poz başına, hepsi mevcut KITE araçlarıyla (yeni fizik yok):
- KITE kesin ChemPLP: toplam ve terimler (`plp, hb, hb_ch, hb_cho, met, met_ch, met_coord, met_coord_ch, clash, tors, site`) (`ExactFastScorer`).
- Vina `--score_only`: toplam ve terimler (gauss1, gauss2, repulsion, hydrophobic, hbond; `kite_k0._vina`); `--local_only` sonrası toplam, enerji düşüşü ve pozun kayması (ağır atom RMSD, `_vina_local_pose`).
- Ligand küresel gerilimi (MMFF94, motor B `extra_terms.strain`), AD4 desolvasyon terimi (`extra_terms.Desolvation`).
- Temas: 4 Å içinde reseptör ağır atom sayısı (ligand ağır atomu başına ortalama ve toplam), kutu dışı ağır atom sayısı.
- Havuz bağlamı: kendi motorundaki sıra, havuz içinde skor z-değeri (motor başına), öbür motorun en yakın pozuna RMSD, 2 Å içindeki havuz komşusu sayısı (14 poz içinde), kaynak motor (0/1).
- Ligand: ağır atom, dönebilen bağ, formal yük, halka sayısı.
Öznitelik listesi `feature_names` ile sabit sırada; eksik değer NaN (LightGBM işler). Öznitelik hesabı tune havuzu için de aynı araçla yapılır (kütüphane `artifacts/20261005T...poselib` yeniden kullanılabilir; aynı kodla yeniden hesaplanır ve karşılaştırılır).

## 6. Model

### 6.1 2. aşama (gradyan artırmalı ağaç)

- LightGBM. H1: `binary` amaç, etiket `rmsd <= 2`, seçim havuz içinde argmax olasılık. H2: `lambdarank`, grup = havuz, kazanç etiketi `rmsd <= 1` -> 2, `<= 2` -> 1, aksi 0; seçim en yüksek skor.
- Hiperparametre: küçük ızgara (yaprak sayısı {15, 31, 63}, öğrenme hızı {0,03, 0,1}, ağaç {300, 1000}, özellik alt örnekleme 0,8); 5 katlı çapraz doğrulama, katlar protein kümesine göre (MMseqs2 `easy-cluster`, özdeşlik 0,30) gruplu; ölçüt havuz içi top-1 başarısı. Seçilen ayar dondurulur, son model tüm eğitim verisiyle eğitilir, `model.txt` ve SHA256 kaydedilir.
- Öznitelik önem sırası raporlanır (betimleyici).

### 6.2 3. aşama (grafik ağı; 2. aşama kapısı geçilirse)

- RMSD-Pred mimarisi (GatedGCN-LSPE, PyG; `rp_venv`), bizim havuzlarla: (a) sıfırdan, (b) yayımlanan "random" ağırlıklarından ince ayar. 2. aşama öznitelikleri ligand düğümlerine ek özellik olarak verilir. Ayrıntı (yığın, dönem, erken durdurma) 2. aşama sonucundan sonra `PLAN`'a yazılır; bu belgede yalnız kapsam.

## 7. Değerlendirme ve kapılar

- Küme: tune, 124 vaka x 3 tohum, 14 pozluk havuzlar (K3 KITE pozları + R05 Vina ilk 5), RMSD-Pred sınamasıyla (`artifacts/20261006T171409Z_rmsdpred_tune`) aynı protokol.
- Kollar: H0 motor A sırası; H1 sınıflandırıcı argmax (birincil); H2 LambdaRank; karşılaştırma: Vina top-1, Q2 (RMSD-Pred, 0,565), tavan (0,825). Eşitlikte havuz sırası.
- Kapı P (pilot, 500 vaka): H1 >= 0,50 ise TRUBA tam koşuya geçilir; altındaysa dur, tartış.
- Kapı S2 (tam veri): H1 >= 0,565 ise 3. aşamaya geçilir; altındaysa dur, tartış.
- Kapı S3: 3. aşama H1'i geçmezse 2. aşama modeli sonuç olarak kalır.
- Her kapı koşudan önce `protocol_freeze.json` ile dondurulur; analiz tek seferlik (`analysis.json`).
- Raporlama: hakem dahil vaka başına süre (hazır havuz üzerinden) raporlanır.

## 8. Altyapı

- Araçlar (`tools/`): `kite_judge_data.py` (süzgeç, örnekleme, hazırlık işi üretimi), `kite_judge_prep.py` (`lipdock_wsl` ile koşan hazırlık; `legacy_reference` mantığının uyarlaması), `kite_judge_pool.py` (KITE + Vina, etiket), `kite_judge_feat.py` (öznitelikler; tune havuzu için de), `kite_judge_train.py` (LightGBM, CV, dondurma), `kite_judge_eval.py` (tune değerlendirme, kapı). Hepsi freeze/run/analyze düzeninde; `refuse_locked` ile; `tests/` altında birim ve tek vaka uçtan uca testleri; `test_kite_split.NEW_ENTRY_POINTS` listesine eklenir.
- Çıktı: büyük veri `~/kite_wsl/judge/<çalışma>/` (hazırlanmış vakalar, pozlar), özetler ve SHA listeleri `artifacts/<UTC>_judge_*/`.
- TRUBA: `tools/truba/` altında `env.sh` (uv ile sabit sürüm kurulum), `prep.sbatch`, `pool.sbatch` (dizi işi, vaka başına bağımsız), `feat.sbatch`, `train.sbatch` (GPU yalnız 3. aşama), `rsync_push.txt` ve `rsync_pull.txt` listeleri. Hesaplama düğümlerinde internet yok varsayılır.
- Yeni paketler (kullanıcı onayı gerekir, sabit sürüm): `kite_wsl`: `lightgbm`; `mmseqs2` statik ikilisi (sürüm ve SHA kaydedilir); dizi çıkarımı gemmi ile (ek paket yok). `rp_venv` 3. aşama için yeterli.
- Disk: hazırlanmış vaka ~1,5 MB, poz ve öznitelikler dahil ~3 MB; 15 bin vaka ~45 GB; WSL diskinde 876 GB boş.

## 9. Sınırlar (baştan yazılı)

- Tek değerlendirme kümesi (124 vaka, 372 vaka-tohum). Sonuçlar betimleyici; test açılmadan genelleme iddiası yok.
- Benzerlik süzgeci aile sızıntısını azaltır, sıfırlamaz; eşikler (0,30 / 0,70) seçimdir, kaynak göstermez.
- Hakem KITE ve Vina havuzuna özgüdür; başka motorlara aktarım iddiası yok.
- Hız kapısı yok; süre yalnız raporlanır.
- Hazırlık hattı LIPDock kodudur (`legacy_reference`); KITE'nin kendi hazırlık kodu yoktur. Bu, önceki döngülerle aynı sınırdır.

## 10. İş sırası

1. Ortam: `lightgbm`, `mmseqs2` kurulumu (onay); veri arşivlerinin açılması (`~/kite_wsl/judge/pdbbind/`), SHA doğrulaması.
2. Süzgeç ve örnekleme (`kite_judge_data`), pilot 500.
3. Hazırlık (`kite_judge_prep`, lipdock_wsl), pilot.
4. Havuz ve etiket (`kite_judge_pool`), pilot.
5. Öznitelikler (`kite_judge_feat`), pilot ve tune.
6. Eğitim ve değerlendirme (`kite_judge_train`, `kite_judge_eval`), Kapı P.
7. TRUBA betikleri; tam koşu kullanıcı tarafından; sonuçların geri alınması; Kapı S2.
8. 3. aşama planı (ayrı PLAN), Kapı S3.
9. Rapor (`REPORT_JUDGE.md`), STATE.

## 11. Kapı T: test kümesinde onay (kullanıcı kararı 08.10.2026)

Bağlam: Kapı S2 geçildi (tune H1 0,581, H2 0,613). H2 eksi Vina tune'da GA [+0,008; +0,110], ama H2 ikincil kol ve tune bu döngüde çok kez kullanıldı. Kullanıcı, güç hesabı (val 62 vakada ~%35-40, test 222 vakada ~%85) sonrası onay kümesi olarak testi seçti. Bu bölüm koşudan önce yazılır ve değişmez.

- Küme: `data/posebusters_v1/test_ids.txt` (222 kimlik, manifest SHA256 denetimli) x tohum 20260926, 20260927, 20260928 = 666 vaka-tohum. Val açılmaz.
- Kilit: `evalkit.test_gate(<protocol_freeze.json>)` bağlamı; yalnız `kind == "judge_test_gate"` ve `user_approval` alanı dolu bir dondurma dosyasıyla açılır, val'ı açmaz. Testi açan tek araç `tools/kite_judge_test.py`; tek seferlik.
- Havuz (tune protokolüyle aynı): KITE motor A K3 dondurması (10 koşu, 5x100 ada, 100k op, cila 5000), ilk 9 poz; Vina 1.2.7 `--exhaustiveness 8 --num_modes 20 --energy_range 5 --cpu 1 --seed <tohum>`, ilk 5 poz; kutu `result.json`. Hepsi yeni koşu; var olan test pozları (R04-PB2) kullanılmaz.
- Öznitelikler: `kite_judge_feat` (34 öznitelik, aynı kod).
- Modeller: `artifacts/20261008T133348Z_judge_train_full/model_h2.txt` (SHA256 `f157546cb5773f1f2deab28f9843022564cdf6c0a2e37ef43a5e2c6b6df7e1d1`) **birincil**; `model_h1.txt` (SHA256 `c6ef593f3e0833c4775b18c8648e8ee1774addfd4d1ce0025e22f9374c8eace4`) ikincil. Değişmez.
- Kollar: H2 (birincil), H1, H0 (motor A 1. poz), Vina 1. poz, tavan (havuzda en küçük RMSD). Eşitlikte havuz sırası. Hata ya da eksik vaka-tohum bütün seçici kollarda başarısız (paydada).
- Ölçüt: "H2 hakemi testte Vina'yı geçer" yalnız vaka başına tohum ortalaması farkının (H2 eksi Vina) bootstrap %95 GA alt sınırı sıfırın üstündeyse (`kite_dev.BOOT_N` 10000, `BOOT_SEED` 20261004). Sonuç ne olursa olsun bütün kollar ve farklar raporlanır; test sonrası hiçbir model, öznitelik ya da kural değişikliği test sonucu olarak raporlanmaz.
- Betimleyici bağlam (eşlemeli değil, farklı pozlar ve ayarlar): R04-PB2 test sonuçları (`baselines/pb2_compare/analysis_runs.json`): Vina 0,551 (num_modes 9, cpu 4), QVina 0,563, GNINA 1.3 0,671.
- Sınırlar: tek küme (222 vaka); test kümesindeki Vina, QVina ve GNINA sonuçları önceden biliniyordu (LIPDock dönemi); hakem ve kurallar test görülmeden donduruldu.
