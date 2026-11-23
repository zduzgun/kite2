# TF32 ön kaydı sonucu (23.11.2026): hız kapısı geçti, doğrulukta "doğruluk kaybı işareti"; TF32 benimsenmez

Ön kayıt `ONKAYIT.md` (commit 566069d) hiçbir TF32 koşusu ve sonucu görülmeden itildi; kural ve aday sonuca bakılarak değiştirilmedi. Motor `kite2_v1` kalır. Holdout'a dokunulmadı. Dev bakış sayacı 4/12 (aşama 2).

## Aşama 1: hız kapısı GEÇTİ (kristal okunmadı)

20 dev vakası, aynı oturumda B' (`kite2_v1_hizli`, TF32 yok) sonra T (`kite2_v1_hizli_tf32`), n = 10, tohum 20261201.

| Ortanca (s) | B' | T |
|---|---|---|
| `predict` | 16,98 | **14,08** (oran 0,829; kapı ≤ 0,92 ve ≥ 1,0 s kısa) |
| Uçtan uca | 26,77 | 23,84 (eşleşik ortalama -2,3 s, 16/20 vaka hızlı) |

Birinci poz T ile B' arasında 0/20 vakada bayt düzeyinde aynı; ağır atom RMSD'si ortanca 1,01 Å, en büyük 8,1 Å, 5/20 vakada > 2 Å (difüzyon kaotik).

## Aşama 2: doğruluk (dev 228, tohum 20261201)

| | Başarı (≤ 2 Å ve PB), payda 228 |
|---|---|
| A: kayıtlı `kite2_v1`, n = 10 | 111 (0,487) |
| T: TF32 | 103 (0,452) |
| T kazandı / T kaybetti | 6 / 14 |
| Net fark | **-8 vaka** |
| McNemar (kesin, iki yönlü) | p = 0,115 |

- **Ön kayıtlı sınıf: "doğruluk kaybı işareti"** (net ≤ -6, p ≥ 0,05). "Kabul" için net ≥ -5 gerekiyordu. "Kanıtlı" kayıp için p < 0,05 gerekirdi; sağlanmadı, yani kayıp istatistiksel olarak gösterilmiş değil, ama kabul de edilemez.
- Eşleşik bootstrap (10.000, tohum 20261123): fark -3,51 puan, %95 [-7,46, 0,00]; üst sınır sıfırda.
- PB oranı (`ok` içinde): A 0,9809, T 0,9761 (eşik ≤ 0,03 düşüş: sağlandı).
- Katman (A, T, kazanılan, kaybedilen): similar 24, 23 (1, 2); known_target_new_ligand 39, 37 (4, 6); new_target 48, 43 (1, 6). Yön her katmanda T aleyhine, en çok new_target'ta.
- Kazanılan vakalar: 7H9O, 8AAM, 8BI6, 8S3A, 9ETQ, 9RLY. Kaybedilen: 10QH, 8CRI, 8OXE, 8PXT, 8Q17, 8VIQ, 8Y98, 9AX2, 9FWD, 9GR6, 9I0W, 9P0Q, 9WQ4, 9XWT.
- Tohum gürültüsü bu ölçekte net ±1 mertebesindeydi (Ekim 111/110/110); -8 bunun belirgin dışında, ama tek tohumla p = 0,115.

## Süre (aşama 2, 209 `ok` görev)

Uçtan uca ortanca 25,7 s (A 26,5 s), G-HIZ (< 30 s) sağlandı; yük günlüğünde başka süreç bulaşması 0, süre ölçümü geçerli. Aşama ortancaları: model yükleme 4,0, `predict` 13,8, cila 2,9 s. Çöken, zaman aşımı ya da OOM 0; durum sayıları tabanla aynı (`E_INPUT_MISSING` 15, `E_NO_VALID_SAMPLE` 4). TF32'nin asıl kazancı `predict` (yaklaşık 17,3 -> 13,8 s); uçtan uca kazanç, model yükleme ve cila adımının gürültüsü yüzünden yalnız yaklaşık 0,8 s görünüyor.

## Yorum ve karar

Ön kayıtlı kural: "doğruluk kaybı" ya da "PB kaybı" çıkarsa TF32 kullanılmaz, iş kapanır. TF32 hızı kayda değer artırdı ama dev başarısı 8 vaka düştü; n = 10'da G-HIZ zaten sağlandığı için bu hız kazancına ihtiyaç yok. Yön tutarlı (her katmanda negatif), bu yüzden "gürültü" deyip benimsemek de, "kanıtlandı" deyip kapatmak da doğru olmaz: ön kayıt kuralı uygulanır, TF32 kapalı kalır. bf16 gibi daha agresif hassasiyet düşürmeleri daha büyük sayısal bozulma beklendiğinden bu sonuca bakılarak denenmez; istenirse ayrı ön kayıt ister.

## Sınırlar

Tek tohum, tek koşu, dev paneli (ADR-K2-10); TF32 etkisi yalnız `kite2_v1` yapılandırmasında ölçüldü (n = 30 için doğrulanmadı); aşama 2'de T, Ekim'de alınmış A ile karşılaştırıldı (B' çıktısı `kite2_v1` ile 20 vakada bayt düzeyinde aynı gösterilmişti). Bu GPU'da (laptop) ölçüldü.

## Kayıt

`ONKAYIT.md`, `kos_asama1.sh`, `kos_asama2.sh` (çıkış kodları 0; aşama 1 16:25 ile 16:44 UTC, aşama 2 16:46 ile 18:35 UTC), `asama1_sonuc.json`, `asama2_sonuc.json`, `asama{1,2}_cikti.txt`, `report_t/`, koşu klasörleri (özet satırları). Ham çıktılar `~/kite2_wsl/work/`.
