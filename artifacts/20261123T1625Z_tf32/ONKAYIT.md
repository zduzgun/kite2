# Difüzyon ağında TF32: iki aşamalı ön kayıt (23.11.2026)

Bu belge hiçbir TF32 koşusu yapılmadan ve hiçbir TF32 sonucu görülmeden yazıldı ve itildi. Kullanıcı kararı: "TF32 ön kayıtla" (23.11.2026), "Sıradaki yön hangisi olsun?" sorusuna yanıt olarak.
Motor `kite2_v1` kalır; bu bir aday ölçümüdür. Aday ve kurallar sonuca bakılarak değiştirilmez. Holdout'a dokunulmaz.

## Soru

Difüzyon ağının fp32 matmul'larını TF32 tensör çekirdeklerinde koşturmak (`torch.set_float32_matmul_precision("high")`, yalnız `driver.predict` süresince) `predict` süresini anlamlı kısaltıyor mu ve dev birinci poz başarısını (≤ 2 Å ve PB) bozmuyor mu?

## Dayanak ve beklenti

- Boltz difüzyon örnekleyicisi fp32 koşuyor (`boltz2.py` ~satır 532, autocast kapalı); KITE2 sürücüsü PyTorch'un varsayılan matmul hassasiyetini ("highest") kullanıyor, yani TF32 kapalı. Gövde bf16 autocast altında zaten tensör çekirdeğinde.
- Mikro ölçüm (23.11.2026, RTX 4070 Laptop, torch 2.14.1+cu130): fp32 11,5 ile 13,7 TFLOPS, TF32 17,1 ile 21,8 (1,25 ile 1,85 kat), bf16 38,8 ile 44,3 (3,2 ile 3,8 kat). GeForce Ada'da TF32 kazancı veri merkezi kartlarından çok daha küçüktür; beklenti `predict` için yaklaşık %5 ile %13 (ölçülmedi). bf16 bu ön kayda dahil değildir (sayısal risk daha büyük; ayrı ön kayıt ister).
- Sayısal sonuç değişir: difüzyon örneklemesi küçük sayısal farklara karşı kaotiktir (çekirdek açık/kapalı farkında 20 vakanın 4'ü başka moda gitmişti, başarı sayısı değişmemişti; tohum farkında Ekim koşuları 111/110/110). Bu yüzden vaka eşdeğerliği değil dev başarısı karşılaştırılır.

## Kollar

- **B' (aşama 1 kontrolü):** `configs/kite2_v1_hizli.json` (`kite2_v1` + `skip_confidence`; 20 dev vakasında `kite2_v1` ve `kite2_v1_n30` ile bayt düzeyinde aynı çıktı, 23.11.2026 hız Kademe 0).
- **T (aday):** `configs/kite2_v1_hizli_tf32.json` = B' + `matmul_precision: "high"`. B' ile fark yalnız TF32; B' çıktısı `kite2_v1` ile aynı olduğundan aşama 2'de T doğrudan kayıtlı `kite2_v1` ile karşılaştırılır.
- **A (aşama 2 tabanı):** kayıtlı `kite2_v1`, n = 10, tohum 20261201, dev 228: 111/228 (`artifacts/20261022T065252Z_dev_gate_kite2_v1/report_s20261201/rows_kite2_v1.tsv`). Yeniden koşulmaz.
- Diğer her şey sabit: n = 10, 30 adım, geri dönüş 1, fiziksel yönlendirme, çekirdekler açık, ChemPLP cilası, aynı koşucu `tools/kite2_run.py`, tohum 20261201, dizüstü (RTX 4070 Laptop 8 GB, WSL2), görev başına ayrı süreç.

## Aşama 1: hız kapısı (kristal ligand, RMSD ve PB okunmaz; yaklaşık 25 dk GPU)

20 dev vakası (`configs/truba_equiv20_ids.txt`), aynı oturumda önce B' sonra T. Karşılaştırma `tf32_asama1.py`.
- **Kapı (ikisi birden):** T'nin `predict` ortancası B'nin ortancasının 0,92 katından küçük ya da eşit VE B'den en az 1,0 s kısa. Uçtan uca süre betimleyicidir (cila adımı TF32'den etkilenmez ve koşudan koşuya 1-2 s oynar).
- **Kapı geçmezse:** aşama 2 koşulmaz, dev bakışı harcanmaz; sonuç "TF32 hız vermedi" olarak yazılır ve iş kapanır.
- Betimleyici (kristalsız): birinci pozun T ve B' arasında bayt düzeyinde aynı olduğu vaka sayısı ve ağır atom RMSD'si (aynı atom sırası ve çerçeve).

## Aşama 2: doğruluk (yalnız kapı geçtiyse; dev 228; yaklaşık 1,7 saat GPU)

Kol T, dev 228, tohum 20261201. Değerlendirme `tools/pilot_report.py` (kite2.eval yolu), sonra `tf32_degerlendir.py`.
- **Birincil ölçüt:** T başarısı (≤ 2 Å ve PB, payda 228; çöken, zaman aşımı ve girdisi olmayan görev başarısız) ile A'nın 111'i eşleşik: kazanılan, kaybedilen, net, kesin iki yönlü McNemar.
- **Sınıf:**
  - net ≥ −5 ve PB oranı (durumu `ok` olanlar içinde) A'nın 0,9809'undan en fazla 0,03 düşükse **"kabul (eşdeğer ya da daha iyi)"**. Üstünlük iddiası yazılmaz.
  - net ≥ −5 ama PB oranı 0,03'ten fazla düşmüşse **"PB kaybı, kabul değil"**.
  - net ≤ −6 ve p < 0,05 **"doğruluk kaybı (kanıtlı)"**; net ≤ −6 ve p ≥ 0,05 **"doğruluk kaybı işareti"**.
- **Gerekçe (önceden):** eşik −5, K2 emsali ±6'dan bir vaka içeridedir; tohum gürültüsü bu ölçekte net ±1 mertebesindedir (Ekim: 111/110/110; kuru denemede tohum 2'ye karşı tohum 1 net −1). Bu panelde yaklaşık 25 ile 30 uyuşmayan çift olduğu için bootstrap aralığı geniş çıkar (kuru denemede −5,3 ile +4,4 puan): −5 eşiği pragmatiktir, eşdeğerlik istatistiksel olarak gösterilmez.
- **İkincil (betimleyici):** eşleşik bootstrap GA (10.000, tohum 20261123), katman bazında kazanılan/kaybedilen, hata durumları (çöken, zaman aşımı, OOM benzeri 5'ten fazlaysa "ölçüm kusurlu"), süre ortancası ve aşama ortancaları, G-HIZ (< 30 s) bilgisi.
- **Süre geçerliliği:** yük günlüğünde başka süreç bulaşma oranı; "kirli örnek" bu kez yalnız `python` ve `ps` dışındaki bir sürecin ≥ %25 olduğu örnektir (n=30 sınamasındaki tanım kendi iki `python` sürecini de kirli sayıyordu; bu tanım yeni ön kayıt için düzeltildi, eskisi değiştirilmedi). Oran ≤ %5 ise süre ölçümü geçerli. Koşu sırasında başka iş çalıştırılmaz.

## Yorum kuralı (önceden)

- Benimsenmeye aday: aşama 1 geçti VE aşama 2 "kabul". Benimsemek ayrı kullanıcı kararı ve ADR ister; `kite2_v1` değişmez, TF32 yalnız ayrı yapılandırma (`kite2_v1_hizli_tf32`) olarak kalır. Yeni protokol sayılırsa yeni dondurma gerekir (kullanıcıya sorulur).
- "Doğruluk kaybı" ya da "PB kaybı" çıkarsa TF32 kullanılmaz, iş kapanır.
- n = 30'a aktarım bu ön kayıtla sınanmaz; kabul edilirse ayrı bir ön kayıtla ele alınır. Hiçbir sonuç yeni kapı, ek tohum, holdout ya da motor değişikliği başlatmaz.
- Dev bakış sayacı: aşama 1 bakış sayılmaz (kristal okunmaz); aşama 2 koşulursa 4/12. ADR-K2-10 gereği dev sonuçları iyimserdir.

## Sınırlar (baştan)

Tek tohum, tek koşu, dev paneli; TF32 etkisi `kite2_v1` yapılandırmasında ölçülür (n = 30 için doğrulanmaz). Aşama 2'de T, B' koşusuyla değil Ekim'de alınmış A ile karşılaştırılır; B'nin çıktısı `kite2_v1` ile yalnız 20 vakada bayt düzeyinde aynı gösterildi (kalan 208 vakada aynı olduğu varsayımı, P0 ve Kademe 0 kanıtına dayanır). TF32 bu GPU'da (laptop, güç sınırlı) ölçülür; başka kartlarda kazanç farklıdır.

## Yöntem ve kayıt

Kod: `EngineConfig.matmul_precision` (varsayılan "highest", `config_sha`'ya girmez), `driver.matmul_precision` bağlamı, `tests/engine` 157 geçti. Betikler bu klasörde: `kos_asama1.sh`, `tf32_asama1.py`, `kos_asama2.sh`, `tf32_degerlendir.py` (SHA256 `sha256_onkayit.txt`); betikler tarihsel verilerle kuru denendi (aşama 1: Kademe 0 koşuları, aşama 2: tohum 2 karşı tohum 1), B/T sonucu görülmeden bir ek yazılmadan değiştirilmez. Ham çıktılar `~/kite2_wsl/work/`. Sıra: ön kayıt ve kod itilir, `kos_asama1.sh` koşar, kapı geçerse `kos_asama2.sh`.
