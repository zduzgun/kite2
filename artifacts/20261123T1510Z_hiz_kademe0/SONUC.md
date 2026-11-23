# Hız Kademe 0 sonucu (23.11.2026)

Kullanıcı onayı: "Evet, P1 sonrası" (güven modülünü atlama ve cila paralelliği; önce doğruluğu değiştirmeyen iki değişiklik). Kod commit 9c5c026 (n=30 yapılandırması 0fdacc5), `tests/engine -m "not gpu"` 156 geçti. Motor `kite2_v1` kalır; protokol, kapı ve holdout değişmedi; dev bakış sayacı artmadı (doğruluğu değiştirmeyen ölçüm).

## Ne değişti

- `EngineConfig.skip_confidence` (varsayılan kapalı, `config_sha`'ya girmez; yalnız `rescore=chemplp_flip` ile). `driver.predict(confidence=False)` Boltz `confidence_prediction` bayrağını çağrı süresince kapatır. Son poz tüm adaylar arasında en iyi ChemPLP olduğundan (`rerank.py`) güven sırası seçimi etkilemez; yalnız aday cila sırası (örnek sırası) ve çıktıdaki güven alanları değişir.
- `rerank.polish_all`: adaylar fork havuzunda cilalanır (varsayılan en çok 12 işlem, `KITE2_RESCORE_WORKERS=1` seri). Hata ya da zaman aşımında seri yedek. Seri ile bayt düzeyinde aynı çıktı testle denetlenir.
- `configs/kite2_v1_hizli.json` ve `configs/kite2_v1_n30_hizli.json` (yalnız `skip_confidence`: true eklenmiş).

## Doğrulama: bit düzeyinde aynı birinci poz

Aynı 20 dev vakası (`configs/truba_equiv20_ids.txt`), tohum 20261201, dizüstü, görev başına ayrı süreç, eski kodla alınmış referans koşularıyla (n=10: n=30 sınamasının P0'ı, n=30: P1) karşılaştırma:

| | n=10: A | n=10: B | n=30: A | n=30: B |
|---|---|---|---|---|
| Aynı durum | 20/20 | 20/20 | 20/20 | 20/20 |
| Birinci poz koordinatı bayt düzeyinde aynı | 20/20 | 20/20 | 20/20 | 20/20 |
| Aynı örnek, tür, ChemPLP puanı | 20/20 | 20/20 | 20/20 | 20/20 |
| En büyük koordinat farkı | 0 Å | 0 Å | 0 Å | 0 Å |

A: yalnız paralel cila. B: paralel cila + güven atlama. Yani `kite2_v1` ve `kite2_v1_n30` çıktıları bu 20 vakada değişmedi.

## Süre (aynı 20 vaka, ortanca s)

| | Eski kod | A | B |
|---|---|---|---|
| n=10 uçtan uca | 27,6 | 26,4 | 27,0 |
| n=10 `predict` | 17,3 | 17,3 | 15,8 |
| n=10 cila adımı | 3,0 | 2,4 | 4,5 |
| n=30 uçtan uca | 47,3 | 43,6 | **41,0** |
| n=30 `predict` | 36,3 | 36,3 | 31,6 |
| n=30 cila adımı | 5,9 | 1,9 | 3,0 |

- n=30 eşleşik (aynı vaka, eski koda göre): A ortalama -3,8 s (19/20 vaka hızlı), B ortalama -6,5 s (20/20 vaka hızlı), yani B için yaklaşık %14. n=10'da kazanç küçük ve gürültü düzeyinde (G-HIZ zaten sağlanıyordu).
- Güven atlama `predict`'i n=10'da yaklaşık 1,5 s (%9), n=30'da yaklaşık 4,7 s (%13) kısaltıyor. Paralel cila, ChemPLP hesabını 1 s'nin altına indirdi; cila adımının geri kalanı büyük ölçüde `kite2.score` içe aktarması (yeni süreçte yaklaşık 1,2 s) ve alıcı okuması.
- Açık, küçük: B'de cila adımı aynı kodun A'sından sistematik biçimde 1-2 s uzun çıktı (n=10: +2,1, n=30: +1,1); nedeni bulunamadı (güven atlama cila hesabını etkilemiyor), gürültü ya da çalıştırma sırası olabilir. Tekrar ölçülmedi.
- n=30 için en iyi kol (B) ortanca 41,0 s: G-HIZ (< 30 s) hâlâ sağlanmaz. `kite2_v1_n30` yine "yüksek doğruluk modu adayı" olarak kalır.

## Sınırlar

20 vaka, tek tohum, referans koşular günün farklı saatlerinde alındı (ortam kayması olabilir; yük başlangıçta 0,3 ile 1,5 arasındaydı). Bunlar resmî G-HIZ ölçümleri değil, 228 vakada yeniden ölçülmedi. Bit düzeyi eşitlik yalnız bu 20 vaka için gösterildi; tam dev kümesinde gösterilmedi.

## Sıradaki seçenekler (kullanıcı kararı)

(1) Cila için işlem havuzunu GPU fazından önce başlatıp `kite2.score` içe aktarmasını saklamak (yaklaşık 1,2 s kazanç, kod riski orta). (2) Kademe 1: difüzyon ağı için TF32 ya da bf16 (en büyük kalem, sayısal sonucu değiştirir; ön kayıt ve 228 vakalık dev bakışı ister, sayaç 3/12). (3) `kite2_v1_n30` için tohum 2 ve 3. (4) `kite2_v1` protokolünü dondurmak.

## Kayıt

`20261123T1510Z_hiz_kademe0/` (n=10: `kos.sh`, `run_{a,b}.log`, `karsilastirma.json`) ve `20261123T1545Z_hiz_kademe0/` (n=30). Çıkış kodları 0; koşucu SHA256'ları `sha256.txt`, git başı `git_head.txt`. Karşılaştırma betiği `karsilastir.py`. Ham çıktılar `~/kite2_wsl/work/`.
