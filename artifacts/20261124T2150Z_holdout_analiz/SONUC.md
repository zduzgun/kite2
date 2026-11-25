# Nihai küme (holdout) tek seferlik analiz sonucu (24.11.2026)

Motor `kite2_v1`, dondurulmuş protokol (ADR-K2-24, etiket `kite2-v1-final-freeze`). Ön kayıt `ONKAYIT.md`, bütünlük `butunluk.json`, S1 seçim dondurma kaydı `S1_DONDURMA.md`. Hesap dondurulmuş koddur (`kite2.eval.kite2_rows.evaluate`, `tools/pilot_report.summarize`, `kite2.eval.compare`); bu klasördeki betikler yalnız birleştirir, paralelleştirir ve yazar. Ölçüt ve istatistik değişmedi.

## Karar: G_DOGRULUK GEÇTİ

Başarı = durum `ok`, RMSD ≤ 2 Å (ağır atom, reseptör çerçevesi, uydurma yok) ve PoseBusters 0.6.5 "dock" geçerli. Çöken, eşlenemeyen ya da girdisi olmayan görev başarısızdır ve paydada kalır. Vaka değeri üç tohumun ortalamasıdır. 1284 vaka, eşleşik bootstrap 10000 tekrar, tohum 20261004.

| | KITE2 (`kite2_v1`) | Vina | Fark | %95 GA | Alt sınır > 0 |
|---|---:|---:|---:|---|---|
| Başarı oranı | 0,4631 (1784/3852 görev) | 0,4182 | +0,0449 | [0,0179; 0,0717] | evet, geçti |

Üstünlük iddiası yalnız bu ölçüt için ve Vina karşısında serbesttir: KITE2, Vina'dan RMSD ≤ 2 Å ve PB geçerli başarıda eşleşik farkla anlamlı biçimde yüksektir (+4,5 puan). Aşağıdaki sınırlar iddiayla birlikte okunur.

### Görev dökümü (3852 görev)

| Sonuç | Görev |
|---|---:|
| Başarı (≤ 2 Å ve PB geçerli) | 1784 |
| ≤ 2 Å ama PB geçersiz | 52 |
| `ok` ama RMSD > 2 Å | 1624 |
| `E_INPUT_MISSING` (101 vaka x 3) | 303 |
| `E_NO_VALID_SAMPLE` | 77 |
| `E_RES_NUMBERING` (4 vaka x 3) | 12 |

Yalnız RMSD ≤ 2 Å: 1836/3852 (0,4766). Zaman aşımı ve çöken görev 0.

### Tohum başına (tutarlılık)

| Tohum | KITE2 | Vina | Fark |
|---|---:|---:|---:|
| 20261201 | 0,4657 (598 vaka) | 0,4213 (541) | +0,0444 |
| 20261202 | 0,4650 (597) | 0,4229 (543) | +0,0421 |
| 20261203 | 0,4587 (589) | 0,4104 (527) | +0,0483 |

Üç tohumda da aynı yön. Vina holdout oranı 0,41822 rakip satırlarından yeniden üretildi (taban hattı tutarlı).

## Betimleyici dökümler (KARAR VERMEZ, sonuçtan sonra bakıldı, çoklu karşılaştırma düzeltmesi yok)

### Diğer rakipler (aynı 1284 vaka, eşleşik, 10000 tekrar)

| Rakip | Rakip oranı | KITE2 eksi rakip | %95 GA | Okuma |
|---|---:|---:|---|---|
| GNINA | 0,5301 | -0,0670 | [-0,0916; -0,0426] | GNINA anlamlı daha iyi |
| `gnina_pool` (GNINA'nın KITE-GA 9 + Vina 5 pozluk havuzu `--score_only` yeniden puanlaması, en yüksek CNNscore) | 0,5496 | -0,0864 | [-0,1103; -0,0623] | KITE2'den anlamlı daha iyi; iki motorlu, KITE2'den farklı bir havuz (düzeltme: ilk sürümde "havuz tavanı" yazılmıştı, yanlıştı; tavan kolu `ceiling` ayrıdır) |
| h2 (öğrenilmiş hakem, KITE ve Vina havuzu, yavaş hat) | 0,4785 | -0,0153 | [-0,0405; +0,0096] | ayırt edilemedi |
| h0 (KITE tek başına) | 0,3263 | +0,1368 | [+0,1111; +0,1623] | KITE2, KITE'in çok üstünde |

`boltz2` kolu için raporda bir eşleşik satır var; geçersizdir (taban hattındaki Boltz-2 satırlarında PB bayrağı yok, oran yapay 0,0 çıkıyor) ve kullanılmaz.

### Katman kırılımı (post hoc; katman başına GA hesaplanmadı)

| Katman | n | KITE2 | Vina | Fark |
|---|---:|---:|---:|---:|
| `known_target_new_ligand` | 500 | 0,4380 | 0,4433 | -0,0053 |
| `new_target` | 543 | 0,4573 | 0,3996 | +0,0577 |
| `similar` | 241 | 0,5284 | 0,4080 | +0,1203 |

Kazanç `known_target_new_ligand` katmanında yoktur (Vina ile aynı düzey). Kazanç yeni hedef ve benzer katmanlarında toplanıyor.

### Girdisi olan vakalarla sınırlı (n = 1183; 101 girdisiz vaka çıkarıldı)

KITE2 0,5027, Vina 0,4539, fark +0,0487, GA [+0,0194; +0,0769]. Girdisiz 101 vakada Vina da 0,0 (iki kol aynı paydada). Birincil sonuç bu çıkarımla değişmez.

## İkincil analizler S1 ve S2 (KARAR VERMEZ)

S1 seçimleri RMSD ve PB okunmadan önce donduruldu (`S1_DONDURMA.md`, SHA256'lar). C0 = kayıt 0 = birincil motor. Kesişim denetimi: C0, birincil satırlarla 3460/3460 görevde birebir aynı (uyuşmayan 0).

| Kural | PB'li başarı | C0'a göre fark [%95 GA] | Vina'ya göre fark [%95 GA] | Kayıt 0'dan farklı seçilen görev |
|---|---:|---|---|---:|
| C0 (birincil) | 0,4631 (1784) | - | +0,0449 [0,0179; 0,0717] | 0 |
| C1 (en yüksek ortalama CNN) | 0,4956 (1909) | +0,0325 [0,0197; 0,0452] | +0,0774 [0,0501; 0,1041] | 2651 |
| C2 (ilk 5 ChemPLP içinde en iyi CNN) | 0,4933 (1900) | +0,0301 [0,0190; 0,0410] | +0,0750 [0,0478; 0,1018] | 2479 |
| C3 (ChemPLP sırası + CNN sırası) | 0,4878 (1879) | +0,0247 [0,0153; 0,0340] | +0,0696 [0,0423; 0,0963] | 1675 |
| S2 (ilk PB geçerli poz) | 0,4634 (1785) | +0,0003 [0,0000; 0,0008] | +0,0452 [0,0179; 0,0722] | 5 |

- Havuz kapsamı (10 pozdan en az biri ≤ 2 Å ve PB geçerli): 0,5584 (2151/3852 görev); yalnız RMSD ≤ 2 Å: 0,5932 (2285). Yani seçimle ulaşılabilecek tavan 0,558; C1 bunun 0,496'sına çıkıyor.
- Üç CNN kuralı da C0'dan anlamlı iyi (GA alt sınırları > 0), yön DEV100 ile uyumlu (DEV100: `kite2_v1` 52, üç CNN 56-57). Bu ikincil bir bulgudur: ön kayıtta karar vermez olarak bildirildi, motoru ya da protokolü değiştirmez. Böyle bir seçimi ürüne almak ayrı bir kullanıcı kararı ve yeni bir doğrulama ister; holdout bu amaçla yeniden kullanılamaz.
- S2 etkisiz: ilk 10 pozda PB geçersiz kayıt 0 yalnız 5 görevde (0,0003 puan).
- C1 ve C2, GNINA tek başına (0,5301) ve `gnina_pool` (0,5496) altında kalır; KITE2 havuzunda CNN seçimi GNINA'yı yakalamıyor.

## H100 süreleri (yalnız betimleyici; G-HIZ DEĞİL)

Girdili 3549 görev: uçtan uca ortanca 17,19 s, p90 18,65 s, en az 6,3, en çok 29,6 s. MN5 H100 üzerinde ölçüldü; dizüstü RTX 4070 değildir. G-HIZ yalnız dizüstünde, adil hız v2 ile ayrı ölçülecek (dev dizüstü ortancası 27,4 s, sınır 30 s).

## Sınırlar ve dürüst notlar

- G_DOGRULUK yalnız KITE2'nin Vina'dan iyi olduğunu söyler. GNINA, KITE2'den anlamlı olarak daha iyidir (+6,7 puan), h2 ile KITE2 ayırt edilemedi. Üstünlük ifadesi GNINA için kurulamaz.
- 101 girdisiz vaka (303 görev) tüm kollarda başarısız sayıldı. Bu KITE2'nin girdi hazırlama kapsamını sınırlar; kapsam kaybı sonucun parçasıdır.
- Katman, girdili alt küme ve diğer rakip dökümleri sonuç görüldükten sonra yapıldı, karar vermez, çoklu düzeltme yoktur.
- `known_target_new_ligand` katmanında Vina'ya göre kazanç görülmedi (-0,5 puan).
- Dondurulmuş `dev100_cnn_puanla.py` çalışma kopyası dondurma özetinden farklıdır (commit 7e502a2; belirlenimcilik döngüsünde değişken adı düzeltmesi, 4 satır; puanlama ve `run_case` aynı). Özgün sürüm `--repeat` döngüsünde `cases` sözlüğünü ezip çökerdi, bu yüzden düzeltilmiş sürüm kullanıldı. Puanlara etkisi yok (belirlenimcilik farkı 0,0). Kanıt `butunluk.json`, `S1_DONDURMA.md`.
- Analiz tek seferdir: kod hatası kaydı yok (`HATA_KAYDI.md` gerekmedi), ölçüt ve girdi değişmedi.

## Dosyalar ve SHA256

| Dosya | SHA256 |
|---|---|
| `birincil/report.json` | 9b8a5adb286b155fff1932d0c4b18d252bf691cb37b48347b4790aa16894d542 |
| `birincil/rows_kite2_v1.tsv` | 27cc0fd7ba10142438c4f3ed675b100fe6092126f260230e0512f89d9c264205 |
| `birincil/vaka_degerleri.tsv` | bf158bf2c957369923a120034be233592d4d3882b44d465e644de9175a7ce748 |
| `birincil/birincil_cikti.txt` | ad5d8e55d2f847a91003776130110028a0a9d58641056fbf217149de14e4b0fb |
| `havuz/havuz_report.json` | c4091a1ef453c627e4f034a702b8178747ef427285e597dbd889033226906892 |
| `havuz/havuz_vaka_degerleri.tsv` | affeb88a7a853eb56ed45d5ab82036c3117d027443b5453f4b28115f5fcd420a |
| `havuz/havuz_cikti.txt` | 777f6697176f4cfef116c286879f751b6b052d83fff9c2fb5230178d81caa274 |

Ham veri (SHA256 doğrulanmış 11531 dosya, 3852 `result.json`) git dışında: `~/kite2_wsl/work/20261123T2336Z_holdout_mn5/`, çalışma dizini `~/kite2_wsl/work/20261124T2150Z_holdout_analiz/`.

## Sıradaki (kullanıcı kararı)

- G-HIZ dizüstü ölçümü (kapı, ayrı, adil hız v2).
- Yayın metnine bu sonucun işlenmesi (ayrı iş; `yayin/` bu işte değiştirilmedi).
- C1/C2/C3 ikincil bulgusunun ürün için değerlendirilmesi (yeni ön kayıt ve yeni doğrulama kümesi gerekir).

## Ek (25.11.2026): post hoc duyarlılık, küme düzeyinde bootstrap

Kapı vaka düzeyinde dondurulmuştu (sonuç değişmez). Duyarlılık olarak aynı fark BENCH_F sıra kümeleri (`cluster_id`) yeniden örneklenerek hesaplandı (`kume_bootstrap.py`, `kume_bootstrap.json`; 830 küme, ortalama 1,55 vaka, en çok 3; 10000 tekrar, tohum 20261004): fark +0,0449, %95 GA [+0,0163; +0,0745]. Vaka düzeyi kontrol satırı dondurulmuş sonuçla uyuşuyor ([0,0179; 0,0717]). Alt sınır küme düzeyinde de sıfırın üstünde. Katman başına GA'lar `katman_ga.json` içindedir (post hoc).
