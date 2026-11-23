# n=30 dev sınaması sonucu (23.11.2026)

Ön kayıt `ONKAYIT.md` (commit 318aa16, Ek 1 5e9d890) koşudan ve hiçbir B sonucu görülmeden önce itildi; kural ve aday sonuca bakılarak değiştirilmedi. Motor `kite2_v1` kalır (ADR-K2-21). Holdout'a dokunulmadı.

## Birincil sonuç: ön kayıtlı sınıf "işaret var, kanıt yok"

| | Başarı (≤ 2 Å ve PB), payda 228 |
|---|---|
| A: `kite2_v1`, n = 10, Ekim koşusu, tohum 20261201 | 111 (0,487) |
| B: `kite2_v1_n30`, n = 30, aynı tohum ve panel | 120 (0,526) |
| B kazandı / B kaybetti | 18 / 9 |
| Net fark | +9 vaka |
| McNemar (kesin, iki yönlü) | p = 0,122 |

Kural: net ≥ +6 VE p < 0,05 "kanıt var"; net ≥ +6 ama p ≥ 0,05 "işaret var, kanıt yok"; net < +6 "etki yok". Net +9 eşiği geçti, p geçmedi. Üstünlük iddiası yazılmaz.

- Eşleşik bootstrap (10.000, tohum 20261123): fark +3,95 puan, %95 [-0,44, +8,33]; aralık sıfırı içeriyor.
- Katman (kazanılan / kaybedilen, B ve A): similar 27 / 24 (3 / 0, p = 0,250); known_target_new_ligand 42 / 39 (8 / 5, p = 0,581); new_target 51 / 48 (7 / 4, p = 0,549). Hiçbir katmanda tek başına anlamlı fark yok; yön her yerde B lehine.

## Doğrulama

- **P0 tutarlılık yoklaması:** 20 vakanın 20'sinde başarı durumu ve ilk poz RMSD farkı ≤ 0,01 Å Ekim satırlarıyla aynı (kural ≥ 19/20). Motor dosyaları Ekim'den beri değişmiş olsa da kite2_v1 çıktısı bit düzeyinde tutarlı; kontrol kolu koşmadı, A kayıtlı satırlar olarak kullanıldı.
- **Başarısız görevler:** B'de `E_INPUT_MISSING` 15 ve `E_NO_VALID_SAMPLE` 3 (A'da 15 ve 4); zaman aşımı, OOM ve çökme 0. Çöken benzeri görev 3 (≤ 5): ölçüm kusurlu değil.

## Kapsam ve n etkisi (betimleyici)

- B'nin `poses.sdf` kayıtlarında ≤ 2 Å ve PB poz içeren vaka 150/228 (yalnız ≤ 2 Å: 160/228, çakışma gidericisiz kayıtlar); motorun birinci pozu 120/228. Kapsam var ama birinci poz yanlış: 30 vaka (seçim kaybı).
- Rastgele alt küme eğrisi (200 çekim, kayıtlar iyileştirmesiz): yalnız ≤ 2 Å için 10 kayıtta 106,6, 20 kayıtta 112,5, 30 kayıtta 115,0 (sd 0,0); getiri azalıyor (+5,9, sonra +2,5). ≤ 2 Å ve PB için 89,0 / 95,9 / 99,0; iyileştirmesiz kayıtlar PB'den düştüğü için bu eğri motorun gerçek başarısını yansıtmaz (motorun birinci pozu 120).
- Not: örnekleme rastgele akışı n ile değiştiği için B'nin ilk 10 örneği A'nın 10 örneğiyle aynı değildir; +9 farkın bir kısmı örnekleme gürültüsü olabilir (bootstrap aralığı bunu gösteriyor).

## Süre ve G-HIZ

| | B (n = 30) | A (n = 10, tohum 1) |
|---|---|---|
| Uçtan uca ortanca | 50,9 s (çeyrekler 47,2 ve 54,1) | 26,5 s (25,1 ve 28,0) |
| Aşama ortancaları | model yükleme 4,4; `predict` 36,3; cila 6,7; kurma 0,8; öznitelik 0,5 | |

- **G-HIZ (ortanca < 30 s): sağlanmadı** ve ön kayıtlı seçim kuralına göre B `kite2_v1`'in yerine geçemez; en çok "yüksek doğruluk modu adayı"dır. Hız ile doğruluk takası kullanıcının kararıdır.
- **Süre ölçümünün geçerliliği:** ön kayıtlı "kirli örnek" tanımına göre 363 yük örneğinin 36'sı (%9,9) kirli; eşik %5 olduğu için süre ölçümü resmî olarak "KİRLİ" etiketli ve G-HIZ kararında kullanılmaz. Ayrıntı: kirli örneklerin 33'ü koşunun kendi iki `python` süreci (tanımın "ondan sonra gelen süreç ≥ %25" maddesi kendi süreç ağacını da yakalıyor, bu tanım kusuru), 3'ü benim durum denetimlerim (`ps`); başka oturumun CPU işi yok. Etiket kural gereği korunur, kural sonradan değiştirilmez. Okuma: ölçüm yabancı süreçle bozulmamış ve en hızlı çeyrek bile 47 s olduğundan, temiz tekrarla da G-HIZ sağlanması beklenmez.
- Koşu sırasında bilgisayar 57 dakika uykuya geçti (16:03 ile 17:00 yerel saat, kayıt: Kernel-Power 42 ve 107). Süreler `perf_counter` ile ölçüldüğünden uyku görev sürelerine girmedi (en uzun görev 66,9 s); `done.json` toplam süresi (15.258 s) uyku dahil duvar saatidir.

## Yorum ve sıradaki adım (kullanıcı kararı; hiçbiri başlatılmadı)

n = 30 dev'de +9 vaka veriyor ama tek tohumla ve dev kümesinde bu, gürültü düzeyinden ayrılamıyor (p = 0,122, aralık sıfırı içeriyor). Önceden bildirilen devam: yalnız tohum 2 ve 3 koşuları, ayrı bir ön kayıtla (her biri yaklaşık 3,3 saat GPU). Diğer seçenekler: hız kaldıraçları (Kademe 0: güven modülünü atlamak ve cilayı çekirdeklere yaymak, kabaca n = 30'u 51 s -> 39 s; 30 s altına yine inmez), `kite2_v1` protokolünü dondurmak, yakın ıska rafinasyonu.

## Sınırlar

Tek tohum, tek koşu, aynı dev kümesi hem seçimde hem ölçümde (ADR-K2-10; dev sonuçları iyimser); aday dev verisine bakılarak seçildi (G6 ipucu sonradan eklenmişti); süre ölçümü etiket gereği kirli. Dev bakış sayacı 2/12 (muhafazakâr).

## Kayıt

`kos.sh` (P0 çıkış 0, P1 çıkış 0, 10:17 ile 14:32 UTC), `report_p0/`, `report_p1/` (`tools/pilot_report.py`, SHA256 `degerlendir_1_sha256.txt`), `poses_eval.jsonl` (`n30_poz_degerlendir.py`, CNN seçimleri dondurulduktan sonra), `n30_sonuc.json` ve `n30_degerlendir_cikti.txt` (`n30_degerlendir.py`). Ham çıktılar `~/kite2_wsl/work/20261123T0950Z_n30dev_p{0,1}_run`.
