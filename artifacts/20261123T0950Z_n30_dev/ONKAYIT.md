# Örnek sayısı 10'dan 30'a: gerçek dev koşusu. Ön kayıt (23.11.2026)

Bu belge koşudan ÖNCE yazıldı ve itildi. Kullanıcı kararı: "Evet, n=30 sına" (23.11.2026), "Gerçek n=30 koşusunu ön kayıtla yapalım mı?" sorusuna yanıt olarak.
Aday ve kural sonuca bakılarak değiştirilmez. Motor `kite2_v1` olarak kalır; bu ölçüm onu değiştirmez (ADR-K2-21). Holdout'a dokunulmaz.

## Soru ve arka plan

Üretim farkı tanısı (`artifacts/20261123T0603Z_uretim_farki/`): dev 213 vakada ham Boltz örneklerinde ≤ 2 Å olan vaka oranı örnek sayısıyla yükseliyor; üç tohumun 30 cilalı pozu tek havuzda ChemPLP ile seçilince birinci poz 111/213 -> 122/213 (McNemar p = 0,043). Bu SONRADAN eklenmiş, ön kayıtsız, çoklu bakışla düzeltilmemiş bir ipucuydu. Tohumları birleştirmek tek çağrıda n = 30 ile aynı olmayabilir.
Soru: kite2_v1'de yalnız `diffusion_samples` 10 -> 30 yapılınca dev birinci poz başarısı (≤ 2 Å ve PB) gerçekten artıyor mu ve bedeli (süre) nedir?

## Kollar

- **A (taban, kayıtlı):** `kite2_v1`, n = 10, tohum 20261201, dev 228 vaka. Sonuç `artifacts/20261022T065252Z_dev_gate_kite2_v1/report_s20261201/rows_kite2_v1.tsv`: 111/228 (0,4868). Yeniden koşulmaz (aşağıdaki P0 tutarlılık yoklaması dışında).
- **B (aday):** `configs/kite2_v1_n30.json`. kite2_v1.json ile tek fark `diffusion_samples` 10 -> 30 (`diff` ile doğrulandı; SHA256 `sha256.txt`'te). Tohum 20261201, aynı 228 vaka, aynı dizüstü (RTX 4070 Laptop 8 GB, WSL2), aynı koşucu `tools/kite2_run.py` (SHA256 b3d44f84..., dondurulmuş dosya), vaka başına ayrı süreç, GPU'da tek işçi.
- Diğer her şey sabit: sampling_steps 30, recycling 1, guidance physical, inpaint, çekirdekler açık, rescore chemplp_flip, kırpma. Hiçbir ayar sonuca bakılarak değişmez.

## P0 tutarlılık yoklaması (B'den önce, 20 vaka)

Taban A Ekim 2026'da koşuldu; o günden beri `src/kite2/engine` dosyaları değişti (öznitelik ve sıralayıcı seçenekleri eklendi; kite2_v1 bunları açmaz). Ayrıca belirlenimcilik hatası daha önce düzeltildi (STATE: aynı tohum, aynı çıktı). Yoklama: `configs/truba_equiv20_ids.txt` (20 dev vakası), `configs/kite2_v1.json` (n = 10), tohum 20261201, güncel HEAD.
- **Tutarlı** sayılır: A satırlarıyla aynı başarı durumu ve ilk poz RMSD farkı ≤ 0,01 Å olan vaka sayısı ≥ 19/20.
- **Tutarlı değilse:** tam kontrol kolu koşulur (kite2_v1, n = 10, tohum 20261201, 228 vaka, yaklaşık 1,7 saat) ve birincil karşılaştırma A yerine ona karşı yapılır. Bu ek koşu aynı ölçümün kontrolüdür; dev bakış sayacı artmaz.

## Birincil sonuç (P1, yalnız bu karar verir)

Başarı = RMSD ≤ 2,0 Å ve PoseBusters geçerli, `kite2.eval` yolu (AGENTS ile aynı); çöken, zaman aşımı, OOM ya da girdisi olmayan görev başarısız ve paydada (payda 228). B'nin başarı sayısı ve A'ya göre eşleşik tablo (B kazanılan, B kaybedilen) ile kesin iki yönlü McNemar.
- **"Kanıt var":** net fark ≥ +6 vaka (B ≥ 117; ADR-K2-15 K2 emsali, eşitlik geçmez) VE McNemar p < 0,05.
- **"İşaret var, kanıt yok":** net ≥ +6 ama p ≥ 0,05. Bu durumda yalnız tohum 2 ve 3 koşuları ayrı bir ön kayıtla önerilir.
- **"Etki yok":** net < +6.
- Dev 228 vakada tek tohumla eşleşik fark GA yarı genişliği yaklaşık ±5 puandır (Plan 4 karşılaştırması): +6 vaka (2,6 puan) tek başına gürültü düzeyinde olabilir; bu yüzden ikinci koşul p < 0,05 de gereklidir.

## İkincil, betimleyici (karar vermez)

- Eşleşik bootstrap GA (10.000 yeniden örnekleme, sabit tohum 20261123) ile fark; katman (similar, known_target_new_ligand, new_target) bazında B ve A.
- B'nin 30 pozunda ≤ 2 Å poz olan vaka sayısı (kapsam), seçim kaybı (kapsam var, birinci poz yanlış); `poses.sdf` her örnek için en iyi ChemPLP adayını tutar (üretim farkı tanısıyla aynı kayıt biçimi).
- n etkisi eğrisi: B'nin 30 pozundan vaka başına rastgele 10 ve 20 poz alt kümesi (200 çekim, sabit tohum), ChemPLP ile seçim. Not: örnekleme rastgele akışı n ile değiştiği için B'nin ilk 10 örneği A'nın 10 örneğiyle aynı değildir; alt küme, aynı dağılımdan n = 10 çağrısının tahminidir.
- Süre: B'nin ortanca uçtan uca süresi, aşama dökümü, A'nın tohum 1 ortancası ile karşılaştırma. DESIGN G-HIZ (ortanca < 30 s) sağlandı mı. Süre ölçümü yalnız yükü (`load_log.json`) ≤ 2 olan koşuda geçerlidir; değilse "kirli" etiketlenir ve G-HIZ kararında kullanılmaz.
- GPU belleği: OOM, zaman aşımı ya da çöken görev sayısı. 5'ten fazlaysa sonuç "ölçüm kusurlu" etiketlenir ve yeniden koşu önerilir.

## Yorum kuralı (önceden)

- Sonuç hangi sınıfta olursa olsun B `kite2_v1`'in yerine geçmez: DESIGN bölüm 6'daki seçim kuralı hız kapısını (ortanca < 30 s) sağlayan ayarlar içinde en yüksek başarıyı seçer. B G-HIZ'ı sağlamazsa (beklenen) en çok "yüksek doğruluk modu adayı" olarak raporlanır; hız ile doğruluk takası kullanıcının kararıdır.
- Yeni kapı, ek tohum, holdout ya da ADR ile motor değişikliği bu ön kayıtla BAŞLAMAZ; sıradaki adım kullanıcıya sorulur.
- Dev bakış sayacı: bu koşu 2/12 olarak sayılır (muhafazakâr; Plan 5 pilot denemeleriyle ilgisiz). ADR-K2-10 gereği dev sonuçları iyimserdir; asıl iddia yalnız holdout'tan yapılabilir.
- Üstünlük iddiası yazılmaz; fark eşleşik sayılarla verilir.

## Sınırlar (baştan)

- Tek tohum, tek koşu; aynı dev kümesi hem seçimde hem ölçümde (ADR-K2-10).
- G6 ipucu sonradan eklenmişti; B bunu bağımsız sınar ama aynı 213/228 vaka üzerindedir (aday bu veriye bakılarak seçildi).
- Dizüstüde başka bir oturumun (KITE3 ürün kıyaslaması) CPU işleri koşuyor olabilir; koşucu başlamadan önce yükün 1,0'ın altında sürekli kalmasını bekler (`kos.sh`), koşu sırasındaki yük `load_log.json`'a yazılır.

## Yöntem ve kayıt

`kos.sh` (SHA256 `sha256.txt`'te) sırayla: canlı süreç ve temiz git denetimi, yük bekleme, P0 (20 vaka), P1 (228 vaka). Değerlendirme: `tools/pilot_report.py` (eval_venv), ardından bu klasördeki `n30_degerlendir.py` (sonuca bakılmadan önce itilir). Ham çıktılar `~/kite2_wsl/work/<damga>_n30dev_p{0,1}_run` altında, projeye yalnız özetler yazılır.

Maliyet (ölçülmedi, kaba): P0 yaklaşık 10 dk, P1 yaklaşık 2,5 ile 3 saat (kite2_v1 ortanca 26,5 s; n = 30 için tahmin 40 ile 45 s). Tutarsızlık çıkarsa kontrol kolu ek 1,7 saat.

## Ek 1 (23.11.2026, koşu başlamadan ve hiçbir B sonucu görülmeden; değerlendirme betikleri yazılırken, tarihsel tohum 2 verisiyle kuru deneme yapıldı)

- **Süre ölçümünün "kirli" tanımı netleştirildi.** Ana metindeki "yük ≤ 2" ölçütü yetersizdi: kendi koşumuzun çok iş parçacıklı ChemPLP adımı 1 dk yükünü zaten 2'nin üstüne çıkarır (Ekim kapısı koşusunda en yüksek yük 5,57; kendi `python` süreci %753'e kadar). Kural: `load_log.json` örneklerinden, en yüksek CPU'lu süreç `python` değilse ve ≥ %25 ise ya da ondan sonra gelen herhangi bir süreç ≥ %25 ise o örnek "kirli"dir; kirli örnek oranı ≤ %5 ise süre ölçümü geçerli, değilse "kirli" etiketlenir ve G-HIZ kararında kullanılmaz (başarı sonucu etkilenmez). Not: `ps` %CPU değeri süreç ömrü ortalamasıdır, kısa patlamaları eksik gösterebilir.
- **n etkisi eğrisi iki ölçütle verilir:** seçilen pozun yalnız RMSD ≤ 2 Å olması ve RMSD ≤ 2 Å ile PB. Gerekçe: `poses.sdf`'te cilalı kayıtlar çakışma gidericisizdir, PB geçerliliği motorun son adımına (i = 0 kaydı, çakışma gidericili) bağlıdır; tarihsel denemede yalnız-kayıt seçimi 91/228, motorun birinci pozu 110/228 çıktı. Birincil karar yine yalnız motorun birinci pozudur (≤ 2 Å ve PB), eğri betimleyicidir.
- Değerlendirme betikleri (`n30_poz_degerlendir.py`, `n30_degerlendir.py`) bu ekle birlikte itilir; B sonucu görülmeden sonra değiştirilmezler.
