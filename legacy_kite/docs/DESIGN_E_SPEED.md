# DESIGN_E: kite-judge hız çekirdeği (2. aşama)

Durum: kullanıcı onayı 09.10.2026 (sohbette bölüm bölüm: kapsam ve sürümler, A1 ve A2, B, doğrulama ve ölçüm). Önceki aşama: kite-judge 1.0.0 (`docs/DESIGN_D_PACKAGE.md`, `docs/STATE.md` 09.10.2026; R0, R1, R2 geçti).

## 0. Amaç, kararlar ve keşif ölçümleri

Amaç: Kapı T'yi geçen hakem iş akışını hızlandırmak; iki metrik birlikte (kullanıcı kararı): tek ligand duvar süresi ve vaka-tohum başına çekirdek-saniye (tarama verimi). Eşdeğerlik çıtası (kullanıcı kararı): önce birebir (A evresi), sonra önceden dondurulmuş toleranslı kapı (B evresi). Yaklaşım (kullanıcı kararı): A1, A2, B sırayla; her biri ayrı sürüm.

Başlangıç (Kapı T, vaka-tohum başına medyan, tek çekirdek): KITE 65 s, Vina 55 s, öznitelik 33 s; toplam ~150 çekirdek-saniye.

Keşif ölçümleri (salt okunur, kod değişmeden; kuyruk işleri `artifacts/20261009T001824Z_runner/done/032_s2_explore.log` ve `033_s2_batch.log`; betikler `.superpowers/stage2/`):

- Vina 1.2.7 ikilisi, iki tune vakasında (5SIS_JSM, 6TW5_9M2; tohum 20260926, R05 ayarı) `--cpu 8` ile `--cpu 1` çıktısı bayt düzeyinde aynı; süre 42,5 s yerine 6,3 s ve 26,7 s yerine 4,3 s. 1.0 belgelerindeki "cpu artırmak pozları değiştirir" ifadesi doğrulanmamış bir varsayımdı ve bu iki vakada yanlış çıktı (A1 kapısı tüm tune'da sınar).
- Öznitelik adımı (14 poz): Vina `score_only` 10,7 ve 12,4 s, `local_only` 11,0 ve 12,1 s (poz başına ~0,8 s, çoğu ızgara hesabı); ChemPLP 0,2 s, uydurma 0,03 s, MMFF gerilimi 0,04 s, desolvasyon 0,02 s, temas < 0,01 s, vaka kurulumu 1,3 s. Öznitelik süresinin ~%95'i 28 ayrı Vina süreci.
- Vina ikilisinin `--batch` kipi `--score_only` ve `--local_only` ile poz başına skor yazmıyor (ızgarayı hesaplayıp duruyor); ikiliyle "tek ızgara" yolu yok.

## 1. Kapsam, sürümler, değişmezler

| Sürüm | Evre | İçerik | Sonuç |
|---|---|---|---|
| 1.1.0 | A1 | Vina docking `--cpu N`; öznitelik Vina çağrıları paralel ön hesap; KITE koşuları paralel (mevcut) | bayt düzeyinde aynı; Vina ikilisi değişmez |
| 1.2.0 | A2 | Öznitelik Vina skorları Vina 1.2.7 kütüphanesiyle, vaka başına tek ızgara | yazdırılan hassasiyette birebir aynı; yeni paket (kullanıcı onayıyla) |
| 2.0.0 | B | KITE koşu çekirdeği Rust'ta (PyO3 eklentisi) | önceden dondurulmuş toleranslı kapı |

- A1 ve A2'de `package/ALGO_FREEZE.json` kapsamındaki 51 dosya değişmez; hızlandırma yalnız `package/kite_judge/fast.py` (ve gereken çağıran yerler) içinde.
- B'de Numba yolu başvuru olarak kalır; motor `--engine numba|rust`; 2.0'da varsayılan `rust`, kapı geçene kadar `numba`.
- Her sürüm ayrı imaj ve yerel git etiketi; R0 ve R1 her sürümde.
- Ölçüm kümesi tune (124 vaka x 3 tohum). Test kümesi 2. aşamada açılmaz (bölüm 4).

## 2. A evresi

### 2.1 A1 (1.1.0)

- `kite-judge dock --threads N` üç işi yönetir: KITE'nin 10 koşusu (`workers=N`, mevcut), Vina docking `--cpu N` (komut `kite_judge_pool.vina_command` ile aynı, yalnız `--cpu` değeri), öznitelik ön hesabı.
- Öznitelik ön hesabı (`fast.py`): 14 pozun Vina girdi dosyaları, dondurulmuş `kite_judge_feat.pose_features`'ın kullandığı adlarla ve içerikle (`{stem}_in.pdbqt`, `REMARK` satırları atılmış) yazılır; 28 çağrı (`score_only`, `local_only`; `local_only` çıktısı `{stem}_out.pdbqt`) N iş parçacığında, dondurulmuş `vina_raw` komutuyla koşar. Ardından dondurulmuş `_row_features` aynen çağrılır; o sürede `kite_judge_feat.vina_raw` önbellekten dönen bir fonksiyonla geçici olarak değiştirilir ve sonra geri konur (bağlam yöneticisi).
- `reproduce-test` ve `train` değişmez (vakalar süreçler arasında paralel, vaka başına tek çekirdek; tarama veriminde en iyisi).
- Beklenen: tek ligand `--threads 16` ile ~15 ile 20 s (bugün ~150 s); çekirdek-saniye değişmez.
- **A1 kapısı** (koşudan önce dondurulur):
  - (a) Vina çekirdek bağımsızlığı: 372 tune vaka-tohumunun hepsinde `--cpu 8` ve `--cpu 16` çıktısı R05 (`--cpu 1`) metniyle bayt düzeyinde aynı.
  - (b) 124 tune vakası, tohum 20260926: 1.1 `--threads 16` ile 1.0 `--threads 1` çıktıları; KITE ve Vina poz dosyaları, 34 öznitelik ve sıralama bayt düzeyinde aynı.
  - (c) R0 ve R1.

### 2.2 A2 (1.2.0)

- Kütüphane: Vina 1.2.7 Python bağlaması. Python 3.13 için hazır tekerlek varsa o, yoksa kaynaktan sabit sürümle derleme; hangisi olduğu plan aşamasında bir yoklamayla belirlenir. Kurulum WSL ortamına ve imaja kullanıcı onayıyla.
- Akış: vaka başına `Vina(sf_name="vina")`, `set_receptor`, `compute_vina_maps` (kutu merkezi ve boyutu, aralık 0,375) bir kez; 14 poz için `score()` ve `optimize()`. Değerler ikilinin yazdırdığı biçimle biçimlendirilir ve aynı ayrıştırıcıdan (`parse_vina_terms`, `kite_k0.parse_vina_stdout`) geçer; `local_only` pozu PDBQT olarak ikilinin yazdığı biçimde. Docking ikiliyle kalır.
- Beklenen: öznitelik ~22 çekirdek-saniyeden ~1 ile 2'ye; toplam ~150'den ~120 çekirdek-saniyeye.
- **A2 kapısı** (dondurulur): 372 tune vaka-tohumunun 5.208 pozunda Vina'dan türeyen 8 öznitelik (`vina_total`, `vina_inter`, `vina_intra`, `vina_tors`, `vina_efe`, `vina_local_total`, `vina_local_drop`, `vina_local_shift`) ikiliden gelen değerlerle tam eşit ve `local_only` çıktı pozları aynı; ayrıca R0 ve R1. Tek uyumsuzluk durdurur; tolerans kabulü ayrı kullanıcı kararıdır ve tune'da yeniden değerlendirme gerektirir.

## 3. B evresi (2.0.0)

- Bugünkü KITE süresi: 10 bağımsız koşu, her biri GA (5 ada x 100 birey, 100.000 işlem) ve 10 adayın cilası (5.000 değerlendirme). GA ve cila payı planın ilk görevinde ölçülür (tahmin GA ~45 s, cila ~20 s).
- Rust'a taşınan: koşu başına iş (GA döngüsü, ızgara skoru ve ChemPLP terimleri, kromozomdan poz kurma, Nelder-Mead cilası). Python'da kalan: problem kurulumu (ızgaralar, önbellek), aday kümeleme, kesin skorla yeniden puanlama, hakemin geri kalanı.
- Arayüz: `rust/kite_core` (PyO3 eklentisi, maturin tekerleği); NumPy dizileri (ızgaralar, ligand topolojisi, torsiyon ağacı, parametreler) alır, aday listesini döndürür.
- Rastgelelik: Rust kendi deterministik üreteci (PCG64); sonuç tohuma bağlı ve iş parçacığı sayısından bağımsız; Numba yörüngesiyle aynı değil. Eşdeğerlik bu yüzden istatistiksel.
- `reproduce-test` her zaman `numba` motorunu kullanır.
- **B kapısı** (üç katman, koşudan önce dondurulur):
  - T1 çekirdek eşdeğerliği: 3 dev vakası, 2.000 rastgele poz; Rust ızgara skoru Numba ile 11 terimin her birinde mutlak fark <= 1e-6; poz kurma koordinat farkı <= 1e-9 Å; tek cila adımı aynı.
  - T2 motor davranışı: tune 124 x 3, yalnız motor A; KITE kendi top-1'i (H0) Numba tune değerinin (0,446) +-0,03 içinde; vaka-tohum başına en iyi kesin skorun eşlemeli farkının medyanı >= -0,5 ChemPLP birimi.
  - T3 hakem düzeyi: tune 124 x 3, tam akış; H2 top-1 >= 0,613 - 0,02; eşlemeli bootstrap %95 GA alt sınırı (Rust eksi Numba) > -0,04 (BOOT_N 10000, BOOT_SEED 20261004); tavan +-0,03 içinde.
- Hız hedefi (kapı değil): KITE vaka-tohum başına çekirdek-saniyesini en az yarıya indirmek; ölçülür ve olduğu gibi raporlanır.
- Kurulum (kullanıcı onayıyla, sabit sürüm): rustup ile Rust araç zinciri, maturin, `Cargo.lock` ile kilitli crate'ler; derleme ağ ister. Rust çekirdeği 3. aşamadaki tek dosyalık uygulamanın temeli olur.
- Sınır: tune bu projede çok kullanıldı; T3 yeni başarı iddiası değil, aşağı düşmeme sınamasıdır. 2.0 için "Vina'yı geçer" iddiası yenilenmez ve 1.x'ten devralınmaz.

### 3b. B2 eşdeğerlik kapısı (kullanıcı onayı 10.10.2026; B kapısı kaldıktan sonra)

- Gerekçe: B kapısı (3) kaldı. Gürültü tanısı (`artifacts/20261010T032219Z_pkg_b_noise/`) ve hat denetimi (`artifacts/20261010T053545Z_pkg_b_pipe/`) Numba başvurusunun (tune eski tohumlar) tohuma özgü iyimser olduğunu ve aynı hatta Rust ile Numba arasında fark görülmediğini gösterdi. B kapısı kalmış sayılır; eşikleri değişmez. B2 yeni ve ayrı bir kapıdır; eşikler bir başvuru oranına bağlanmaz, iki motor aynı koşuda yan yana karşılaştırılır.
- Veri: tune 124 vaka x hiç kullanılmamış 6 tohum (20261101 ile 20261106) = 744 vaka-tohum, her biri iki kolda (Numba ve Rust); test kümesi açılmaz.
- Koşu: paket hattı, `kite-judge dock --engine numba|rust --threads 4`, 6 eşzamanlı, aynı makine ve aynı koşul.
- T1: B kapısındaki çekirdek eşdeğerliği raporu (`artifacts/20261009T182233Z_b_t1/`) aynı eşiklerle.
- E1: H2 top-1 Rust eksi Numba, vaka eşlemeli (vaka başına 6 tohum ortalaması) bootstrap %95 GA alt sınırı > -0,04 (BOOT_N 10000, BOOT_SEED 20261004).
- E2: H0 top-1 için aynı, alt sınır > -0,04.
- E3: tavan için aynı, alt sınır > -0,03.
- E4: vaka-tohum başına en iyi kesin skor farkı d = numba_best - rust_best ortancası >= -0,5 (eksik -sonsuz).
- Kural: hata ve eksik paydada başarısız; geçiş = T1 ve E1 ile E4'ün hepsi; analiz tek seferlik. Geçerse 2.0.0 (Plan 8 Görev 8); geçmezse dur ve tartış.

## 4. Doğrulama, ölçüm, hata davranışı, sürümleme, kapsam dışı

| Sürüm | Kendi kapısı | R0 | R1 |
|---|---|---|---|
| 1.1.0 | A1 (a, b, c) | evet | evet |
| 1.2.0 | A2 | evet | evet |
| 2.0.0 | T1, T2, T3 | evet | evet |

- R2 (Kapı T yeniden üretimi) yalnız `reproduce-test` yolu değişirse; üç sürümde de değişmiyor (dondurulmuş `kite_judge_test`, ikili Vina, `numba`). Test kümesi 2. aşamada açılmaz.
- Hız ölçümü `package/tools/bench.py` (protokol koşudan önce dondurulur; kapı değil): tek ligand duvar süresi (32 çekirdekli PC, `--threads 16`, sıralı tune listesinin ilk 10 vakası, tohum 20260926; ortanca ve en kötü) ve çekirdek-saniye (aynı vakalar, `--threads 1`; ana ve alt süreçlerin kullanıcı ve sistem CPU zamanı); 40 çekirdekli TRUBA düğümü için günlük ligand sayısı türetilir. Rapor `artifacts/<UTC>_pkg_bench_<sürüm>/`, 1.0 ile karşılaştırma tablosu README ve STATE'te.
- Hata davranışı: sessiz geri dönüş yok; Vina kütüphanesi ya da Rust eklentisi yüklenemezse çıkış 4. `run.json` ve `dock_result.json`: `engine`, `vina_backend` (`binary` ya da `library`), `threads`, paket sürümü.
- Sürümleme: `kite-judge 1.1.0`, `1.2.0`, `2.0.0`; yerel git etiketleri `kite-judge-v1.1.0` vb.; imaj arşivleri `~/kite_wsl/package/images/`, SHA256 `artifacts/` altında. Uygulama planları ayrı: `docs/PLAN7_SPEED_A.md` (A1 ve A2), `docs/PLAN8_SPEED_B.md` (B; 1.2 çıktıktan sonra, ölçülmüş sayılarla).
- Durma kuralı: herhangi bir kapı kalırsa dur, kayda geç, kullanıcıyla tartış; eşik değişmez.
- Kapsam dışı: sonucu değiştiren algoritma değişikliği (daha az GA değerlendirmesi, daha düşük exhaustiveness), GPU, yeni öznitelik ya da model, test kümesini yeniden açmak, 3. aşama (tek dosyalık uygulama, Windows'a özgü derleme, grafik arayüz).

## 5. Sınırlar

- A1 duvar süresini kısaltır, çekirdek-saniyeyi değiştirmez; tarama verimini A2 ve B artırır.
- Vina çekirdek bağımsızlığı şu an 2 vakada gözlendi; genelleme A1 kapısının (a) maddesiyle sınanır.
- B sonrası tahmini toplam ~80 ile 90 çekirdek-saniye (Vina'nın kendi araması ~42 çekirdek-saniye); Vina düzeyine inmek sonucu değiştiren algoritma değişikliği ister ve bu tasarımın dışındadır.
