# BENCH_F_KOMPLEKSLER

BENCH_F karşılaştırmasının (1512 vaka, 3 tohum) ham girdileri, seçilmiş docked ligandları, kompleksleri ve sonuçları. 18.10.2026'da kullanıcı isteğiyle, dondurulmuş sonuç dosyalarından yalnız okunarak üretildi; hiçbir analiz, eşik ya da satır değişmedi. Klasör `artifacts/` dışında, kullanıcı onaylı bir istisnadır (DESIGN_F kayıt 22) ve git'e girmez.

## Klasörler

| Klasör | İçerik |
|---|---|
| `00_HAM_GIRDILER/<PDB>/` | `protein_kristal.pdb` (kristal yapıdan çıkarılan protein), `reseptor_hazirlanmis.pdb` (docking'de kullanılan hazırlanmış reseptör, F2 `repaired.pdb`), `kristal_ligand.sdf` (referans poz, RMSD hedefi), `sorgu_ligand.sdf` (docking girdisi), `boltz_girdi.yaml` (Boltz-2 girdisi) |
| `00_HAM_GIRDILER/<PDB>/docking_girdileri/` | Docking'e giren dosyaların kendisi: `receptor.pdbqt`, `query.pdbqt`, `query.sdf`, `box.json` (kutu merkezi ve boyutu), `prep.json` (hazırlık kaydı). KITE, Vina ve GNINA aynı dosyaları kullandı |
| `05_HAM_CIKTILAR/<PDB>/<tohum>/` | Her yöntemin ham çıktıları, seçim yapılmadan: `KITE_VINA_HAVUZ/` (kite-judge çıktısı: 14 pozluk havuz `ranked_poses.sdf` = KITE 9 + Vina 5, `features.tsv`, `dock_result.json`, `run.json`, `makbuz/`), `GNINA/` (`out.sdf` 9 poz, `gnina.log`, mühür), `GNINA_HAVUZ_PUANLAMA/` (`pool_rescore.tsv`), `BOLTZ2/` (`<PDB>_model_0.cif`, `confidence_<PDB>_model_0.json`, mühür), `KITE_HAM_PDBQT/` ve `VINA_HAM_PDBQT/` (motorların ham PDBQT çıktıları, aşağıdaki nota bakınız). `MANIFEST_HAM.tsv` her dosyanın SHA256 değerini ve kaynak yolunu verir |
| `01_DOCKED_LIGANDLAR/<PDB>/` | `<PDB>_<kol>_<tohum>.sdf`: her kolun seçtiği tek poz. Başlık satırı ve `POZ_URETEN_MOTOR` alanı pozu üreten motoru yazar (KITE, AutoDock Vina, GNINA 1.3.3, Boltz-2). Diğer alanlar: `KOL`, `TOHUM`, `DURUM`, `RMSD_DONDURULMUS`, `SKOR_KOL`, `PB_GECERLI`; havuz pozlarında ayrıca `HAVUZ_SIRASI`, `MOTOR_ICI_SIRA`, `SKOR_H2`, `SKOR_H1_OLASILIK`, `SKOR_CHEMPLP`, `SKOR_VINA` |
| `02_KOMPLEKSLER/<PDB>/` | `<PDB>_<kol>_<tohum>.pdb.gz`: reseptör ile poz birleşik (ligand artık adı `LIG`; zinciri reseptörde kullanılmayan bir harf, dosya başlığındaki REMARK satırında yazılı). PyMOL ve ChimeraX `.pdb.gz` dosyasını doğrudan açar |
| `03_SONUCLAR/` | `tum_gorevler.tsv` (bütün kollar, bütün görevler), dondurulmuş analiz JSON'ları (aşama A, aşama B birincil 1478 ve duyarlılık 1512), Boltz-2 keşif tanıları |
| `04_ANALIZ/` | Figürler (PDF, SVG, PNG 600 dpi), `report.md`, `figure_numbers.json`, `make_figures.py`, toplu `BENCH_F_asamaB_figurler.pdf` |
| `_URETIM/` | Üretim betiği `build_kompleks.py`, makbuz `receipt.json`, hata listesi, log |

Kollar: `h2` (KITE H2), `gnina`, `vina`, `boltz2`. Tohumlar: 20261201, 20261202, 20261203.

## Nasıl üretildi

- KITE H2 bir seçicidir: KITE ve Vina motorlarının ortak havuzundan (KITE 9 + Vina 5 poz) H2 skoruyla bir poz seçer. Bu yüzden `h2` dosyalarının bir kısmında pozu üreten motor AutoDock Vina'dır (4187 görevin 2458'i); `POZ_URETEN_MOTOR` alanı ve `tum_gorevler.tsv` içindeki `poz_ureten_motor` sütunu bunu gösterir.
- H2 ve Vina: KITE havuzundan `f3_rows.py` seçim kuralıyla (H2 en yüksek `h2_score`, Vina motor sırası 1). GNINA: ilk çıktı pozu. Reseptör: docking'de kullanılan hazırlanmış reseptör.
- Boltz-2: model_0 tahmini, cep CA atomları üzerinden Kabsch ile kristal reseptör çerçevesine taşındı (`f3_rows_boltz.py` ile aynı). Kompleksteki protein Boltz-2'nin kendi tahminidir, kristal protein değildir.
- Her `ok` görevin RMSD'si yeniden hesaplanıp dondurulmuş değerle karşılaştırıldı (`_URETIM/receipt.json`, `rmsd_recheck`).
- Boltz-2 çıktısında uzun zincir adları (örneğin `A-2`, biyolojik birimin ikinci kopyası) PDB biçimine sığmadığı için tek harfe eşlendi; eşleme dosya başlığında yazılıdır.
- 7 Boltz-2 görevinde (8UCC üç tohum, 8WCF, 9AX2, 9IM9, 9PRG birer tohum) tahmin edilen ligand SMILES'e göre kimyasal olarak kurulamadı (değerlik hatası); bu görevlerde poz ve kompleks dosyası yoktur, dondurulmuş durumları E_MAPPING'dir.
- Hazırlık hatası, makrosiklik kapsam dışı, Boltz-2 FAILED ve BIG (koşulmadı) görevlerinde poz olmadığı için dosya yoktur; `tum_gorevler.tsv` bu görevleri durum koduyla listeler.

## tum_gorevler.tsv sütunları

`pdb_id`, `katman` (similar, known_target_new_ligand, new_target), `birincil_1478` (1 ise P3 birincil kümesinde), `kol`, `poz_ureten_motor`, `tohum`, `durum` (ok veya hata kodu), `rmsd_A`, `basari_2A` (RMSD ≤ 2 Å), `skor` (kolun kendi skoru; Boltz-2 için güven), `pb_gecerli` (dondurulmuş PoseBusters), `ligand_sdf`, `kompleks_pdb_gz`. Keşif sütunları (yalnız Boltz-2, dondurulmuş analizin parçası değil): `kesif_emapping_sinifi`, `kesif_rmsd_stereosuz`, `kesif_pb_pdb`.

Not: Dondurulmuş `pb_gecerli`, Boltz-2 için protein .cif okunamadığından 0'dır; `kesif_pb_pdb` PDB ile yapılan keşif yeniden denetimidir. E_MAPPING görevlerinin pozları vardır, fakat RMSD stereo eşleşmediği için hesaplanmadı; ayrıntı `04_ANALIZ/report.md` bölüm 4.

## Ham PDBQT çıktıları hakkında

KITE ve Vina, TRUBA'da kite-judge 2.0.0 konteyneri içinde koştu. Özgün koşunun ham `poses.pdbqt` dosyaları 11.10.2026 dosya kotası olayında saklanmadığı için KITE/Vina kolu aynı konteyner (SHA256 5dc62aa1...), aynı girdiler (MANIFEST 0ccb04d2...), aynı görev betiği ve aynı tohumlarla TRUBA'da yeniden koşuldu (DESIGN_F kayıt 23 ve 25). 4100 başarılı görevin hepsinde yeniden koşunun `ranked_poses.sdf`, `top1.sdf` ve `features.tsv` dosyaları özgünle bayt olarak aynıdır; bu, aşağıdaki ham dosyaların özgün koşunun ham çıktısıyla aynı hesaplamadan geldiğini dosya düzeyinde gösterir. Ham dosyalar `05_HAM_CIKTILAR/<PDB>/<tohum>/KITE_HAM_PDBQT/` (`poses.pdbqt`, `poses.sdf`, `run.json`) ve `VINA_HAM_PDBQT/` (`poses.pdbqt`, `vina.log`) altındadır; kaynak arşiv ve SHA256 değerleri `MANIFEST_HAM.tsv`'dedir. Toplu paket: `ham_pdbqt_paketi_v2.tar.gz` (SHA256 83096f929fe24c6aec9e7f587a7f796445739f7df650ea19ac71e3a8e06f8747, TRUBA `f2_bundle_rerun`). Not: 21ZF tohum 20261203 özgün koşuda da Vina'nın 900 saniyelik iç zaman sınırı nedeniyle başarısızdır; bu görevde yalnız KITE ham çıktısı vardır. Aynı sınır, yeniden koşuda beş görevde (21ZF 20261201/02, 9L11 20261201/02/03) yavaş düğümlerde aşıldı; görevler hızlı düğümde (orfoz) tamamlandı ve özgünle aynı çıktı. Zaman sınırına yakın görevlerde sonuç düğüm tipine bağlıdır.

Boltz-2 MSA dosyaları (`.a3m`, toplam yaklaşık 4,8 GB) boyut nedeniyle bu klasöre konmadı; `~/kite_wsl/work/20261012T045000Z_boltz_msa/msas` altında manifestle duruyor.
