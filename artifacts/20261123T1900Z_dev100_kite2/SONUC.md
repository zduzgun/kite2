# DEV100 provası: `kite2_v1` ve üç CNN'li GNINA seçimi, KITE3 ve diğer modellerle kıyas (23.11.2026)

Ön kayıt `ONKAYIT.md` (commit 5897a51; Ek 1 ara bakış) koşudan önce itildi. Betimleyici prova: kapı, eşik ve karar kuralı yoktur. Motor `kite2_v1` dondurulmuştur (ADR-K2-24) ve bu sonuca bakılarak değişmez. Holdout'a dokunulmadı.

## Sınırlar (önce)

DEV100, KITE3'ün ayarlarını yaptığı 100 PDBbind EĞİTİM kompleksidir (2023 öncesi, Boltz-2'nin eğitim verisiyle örtüşmesi çok olası; KITE3 raporları da "bağımsız doğrulama değildir" der). KITE2 sonucu BENCH_F'e göre iyimser olabilir; KITE3 sonuçları da bu panelde iyimserdir. Tek tohum (20261201), tek koşu. KITE2 ve KITE3 farklı girdi hazırlığı kullandı. 100 vakanın 13'ünde KITE2 çıktısı yok (10 hazırlanamadı, 2 geçerli örnek çıkmadı, 1 `E_RES_NUMBERING`); BENCH_F kuralıyla başarısız sayılıp paydada kalır.

## Doğruluk (Top1, payda 100)

| Model | Top1 ≤ 2 Å (yalnız RMSD) | Top1 ≤ 2 Å ve PB |
|---|---:|---:|
| KITE3 Vina+QVina2 birleşimi + 3 CNN | 56 | 49 (DEV300 alt kümesinden) |
| KITE2 + C3: ChemPLP sırası + üç CNN sırası | **57** | **56** |
| KITE2 + C1: yalnız üç CNN | 56 | 55 |
| KITE2 + C2: ilk beş ChemPLP içinde CNN | 56 | 55 |
| KITE3 Vina tarzı + 3 CNN | 54 | |
| KITE3 dört üretici tam havuz + 3 CNN | 53 | |
| KITE3 core_branch tek dal + hızlı CNN | 53 | |
| **KITE2 `kite2_v1` (ChemPLP, dondurulmuş birincil)** | **52** | **52** |
| KITE3 A 192×50×3 + hızlı CNN | 50 | |
| AutoDock Vina 1.2.7 + 3 CNN | 40 | |
| QVina2.1 + 3 CNN | 37 | |

KITE2'nin kapsamı (10 örneğin en az biri ≤ 2 Å): 60/100 (PB'li 59). CNN sırasında ilk sıradaki doğru poz 56, ChemPLP sırasında 52; ilk 3 içinde CNN 59, ChemPLP 57. Çalışan 87 vakada: ChemPLP 52/87 (%59,8), üç CNN seçimleri 56 ile 57/87 (%64 ile %66).

## Eşleşik fark (kazanılan / kaybedilen, yalnız RMSD tanımı, KITE2 satırına göre)

| Karşı model (N=100) | `kite2_v1` ChemPLP | C1 (CNN) | C3 (sıra toplamı) |
|---|---|---|---|
| KITE3 Vina+QVina2 (56) | +14 / -18 (p = 0,60) | +14 / -14 (1,00) | +14 / -13 (1,00) |
| KITE3 Vina tarzı (54) | +15 / -17 (0,86) | +15 / -13 (0,85) | +15 / -12 (0,70) |
| KITE3 dört üretici (53) | +15 / -16 (1,00) | +17 / -14 (0,72) | +16 / -12 (0,57) |
| KITE3 core_branch (53) | +14 / -15 (1,00) | +17 / -14 (0,72) | +16 / -12 (0,57) |
| KITE3 A hızlı CNN (50) | +15 / -13 (0,85) | +17 / -11 (0,34) | +17 / -10 (0,25) |
| AutoDock Vina + 3 CNN (40) | +26 / -14 (0,08) | +29 / -13 (0,02) | +29 / -12 (0,012) |
| QVina2.1 + 3 CNN (37) | +29 / -14 (0,03) | +30 / -11 (0,004) | +30 / -10 (0,002) |

KITE3'ün bütün sürümleriyle fark yok (p ≥ 0,25). QVina2 karşısında fark var (ChemPLP için p = 0,03, CNN'li kollar için p ≈ 0,002 ile 0,004); AutoDock Vina karşısında ChemPLP için sınırda (p = 0,08), CNN'li kollar için p ≈ 0,01 ile 0,02 (hepsi çoklu karşılaştırma düzeltmesiz). Üstünlük iddiası yazılmaz.

## Süre

| | Süre / kompleks | Kapsam |
|---|---|---|
| **KITE2 `kite2_v1`** | **27,4 s ortanca** (ortalama 27,8; p90 31,4; 22,4 ile 34,9) | süreç başlangıcından birinci poz yazılana kadar: model yükleme 3,8, `predict` 16,5, cila 2,7 s; RTX 4070 Laptop |
| KITE3 A / core_branch (hızlı CNN) | 2,8 / 3,0 s | hazır girdi; hazırlık ve RMSD hariç |
| KITE3 Vina tarzı + 3 CNN | 3,85 s (ortanca 3,48) | aynı |
| KITE3 Cruise ürünü (10 poz) | 3,03 s | Top1 41/100 (PB'li 25) |
| KITE3 dört üretici tam havuz | 6,97 s (5,81) | 4 süreç × 8 iş parçacığı |
| QVina2.1 + 3 CNN | 14,2 s | 4 kompleks eşzamanlı |
| AutoDock Vina + 3 CNN | 51,6 s | 4 kompleks eşzamanlı |
| MM/GBSA yeniden sıralama | 153,9 s | hazırlık dahil |

KITE2 yaklaşık 7 ile 9 kat yavaş; ama KITE2 süresi tam süreç (Python, model yükleme dahil), KITE3'ünkiler değil. CNN puanlama süresi KITE2'ye eklenirse (üç model, CPU, yaklaşık 0,15 s/poz) 10 poz için yaklaşık 1,5 s tek iş parçacığında.

## Yorum

- Dondurulmuş `kite2_v1` bu panelde KITE3'ün sürümleriyle istatistiksel olarak ayırt edilemez (52 karşı 50 ile 56), AutoDock Vina ve QVina2'den iyi. PB'li tanımda KITE2'nin birinci pozları neredeyse hep PB geçerli (52/52), KITE3 Vina+QVina2'de 56'dan 49'a düşüyor.
- Üç CNN'li seçim KITE2'yi 52'den 56-57'ye çıkarıyor (+4 ile +5). BENCH_F n=30 havuzunda CNN C1/C2/C3 net -2/0/+4 vermişti ve "fark yok" sınıfındaydı; DEV100'de de ChemPLP'ye karşı +4 ile +5 eşik altında kalır (ön kayıt eşiği +6). Yön iki panelde tutarlı ama küçük; nihai kümede önceden bildirilmiş ikincil analiz (S1) olarak sınanacak.
- Bu panelde KITE3'ün önüne geçildiği ya da KITE2'nin KITE3'e eşit olduğu bir üstünlük/genelleme iddiası yazılmaz: eğitim paneli, tek tohum, iyimserlik.

## Kayıt

`kos.sh` (çıkış 0; 18:46 ile 19:32 UTC), `degerlendir.sh` (çıkış 0), `puanlar.json`, `secimler.json` (SHA256 `dd2898b7195c47925d086623478f374ae5bce6daf7e55c4e6660d4334db81be4`), `degerlendirme.json`, `degerlendirme_cikti.txt`, `ara/` (ara bakış), `karsilastirma_modelleri.json`; KITE3 sayıları yardımcı ajan derlemesinden, rapor toplamları vaka dosyalarıyla birebir doğrulandı (kaynak yolları `STATE.md` kaydında). Ham çıktılar `~/kite2_wsl/work/20261123T1900Z_dev100_*`.
