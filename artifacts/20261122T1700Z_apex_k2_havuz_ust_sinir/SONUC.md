# KITE2 pozlarını Apex havuzuna eklemenin üst sınırı (22.11.2026)

Soru (kullanıcı): "kite 2 pozlarını da kite apex havuzuna eklesek ne olur bakalım mı?"
Bu, Plan 5'in durdurulmasından sonra ("Plan 5'i durdur", ADR-K2-20) açılan başka yön araştırmalarından ilkidir.

**Yeni docking yok, GPU yok, yeni skorlama yok.** Yalnız kayıtlı sonuçlar okundu; çıktı bir ÜST SINIRDIR, gerçek kazanç değildir.
Kural, eşik, aday ve dev bakış sayacı (1/12) değişmedi. KITE2 tarafı mevcut `kite2_v1` dev kapısı sonuçlarıdır (zaten görülmüş, aday değil); holdout'a dokunulmadı.

## Girdiler (salt okunur)

- Apex (KITE3 + QVina2 + GNINA + KITE-GA dörtlüsü), F_Bench 1.396 ortak bilinen cep: `KITE3_PRODUCT/deliveries/fbench-full-combos-20261121/per-case.csv` (havuzdaki en iyi RMSD, birinci poz RMSD'si ve PoseBusters).
- KITE2 `kite2_v1`, dev 228 vaka, üç tohum: `artifacts/20261022T122838Z_pool_ceiling_kite2_v1/result/poses_eval.jsonl` (poz başına RMSD ve PB; `i = 0` seçilen birinci poz).
- Başarı: RMSD ≤ 2 Å (simetri düzeltmeli); birinci poz için ayrıca PoseBusters geçerli. İki taraf kendi değerlendiricisiyle ölçüldü (KITE3 grafik RMSD, KITE2 `mapped_rmsd`); sınıra yakın vakalarda karar farklı çıkabilir.
- Ortak vaka: KITE2 dev 228 içinden Apex kaydı olan 213 (15 vaka Apex'te yok). Bunların 44'ü Apex'in mod seçimine katılan ilk 300 kümesinde.

## Sonuç (araç `havuz_ust_sinir.py`, çıktı `havuz_ust_sinir_cikti.txt`)

Apex, ortak 213 vakada:

| ölçü | değer |
|---|---|
| havuzda ≤ 2 Å poz | 189/213 (%88,7) |
| birinci poz (≤ 2 Å ve PB) | 131/213 (%61,5) |
| havuzda doğru poz var ama birinci poz yanlış (seçim kaybı) | 58 |
| havuzda hiç doğru poz yok | 24 |

KITE2 (tohum 20261201 / 202 / 203), aynı 213 vakada:

| ölçü | 201 | 202 | 203 |
|---|---|---|---|
| KITE2 havuzunda ≤ 2 Å poz | 140 (%65,7) | 138 (%64,8) | 133 (%62,4) |
| KITE2 birinci poz (≤ 2 Å ve PB) | 111 (%52,1) | 110 (%51,6) | 110 (%51,6) |
| Apex ve KITE2 birleşik havuz kapsamı | 196 (%92,0) | 194 (%91,1) | 194 (%91,1) |
| kurtarılan vaka (Apex havuzunda doğru poz yok, KITE2'de var) | +7 | +5 | +5 |

- Üç tohumun hepsinde kurtarılan: 4 vaka (8C8J, 8V1X, 9AWY, 9DM6); en az bir tohumda: 7 vaka.
- Yani havuza KITE2 pozları girerse **kapsam en çok 189'dan 194-196'ya (+5 ile +7 vaka, yaklaşık 2,3 ile 3,3 puan)** çıkar. Bu, kapsamın üst sınırıdır; birinci pozun doğru olması için seçicinin o pozu seçmesi gerekir.
- Apex'in asıl kaybı kapsamda değil seçimde: 24 vakada havuzda doğru poz yok (kapsam kaybı), 58 vakada var ama birinci seçilmiyor (seçim kaybı). KITE2 pozları eklenince havuz büyür ve aday sayısı artar; seçici zorlaşabilir, yani birinci poz isabeti düşebilir de.
- "Doğruyu seçen kahinle iki birinci pozdan en iyisi" sayısı (Apex 131'e karşı en fazla 154 ile 160) gerçekçi bir hedef değildir: seçici bilgisiz kabul edilir, KITE2 ile Apex'in hangi vakada haklı olduğu önceden bilinmez. Bu sayıyı kazanç olarak okumayın. Yalnız iki motorun doğru oldukları vakaların farklı olduğunu gösterir (tamamlayıcılık).

## Sınırlar

- Üst sınırdır: Apex'in kendi sırası, Eq. 3 ya da bir ChemPLP/CNN seçici KITE2 pozunu birinci seçmeyebilir. DEV20'de Matcha pozları Apex havuzuna eklenince Eq. 3 ile 14/20'den yalnız 15/20'ye çıktı: Matcha'nın doğru olduğu ve Apex'in yanlış kaldığı dört vakadan birleşik havuzda yalnız biri kurtuldu (`deliveries/eq3-apex-rerank-dev20-20261121/SONUC.md`). Yani kapsam ve gerçek kazanç arasında büyük fark çıkabiliyor.
- İki farklı değerlendirici ve eşik yakını vakalar; sayıların ±birkaç vaka belirsizliği vardır.
- Apex havuz poz dosyaları (üç CNN skorlu) F_Bench 213 vakası için yerelde bulunamadı; gerçek sınama için gerekir (aşağıda).
- KITE2 tarafında üç örnekleme tohumu var (sonuçlar birbirine yakın), Apex tarafında tek koşu. Her iki sayı da geliştirme paneline aittir ve bağımsız test değildir (Apex için F_Bench "mod seçimine katıldığı için bağımsız dış test iddiası taşımaz").

## Gerçek sınama için gerekenler (ayrı karar)

1. Apex havuz SDF'leri ve üç CNN skorları (213 vaka): **bulundu (22.11.2026)**. `KITE3_PRODUCT/deliveries/apex-truba-dual-fbench-20261120/results/linux/shard-<NNNN>.tar.gz` içinde `cases/<id>/poses.sdf` ve `run.json` (vaka-shard eşlemesi `deliveries/fbench-full-combos-20261121/panel.json`, alan `shard`). 213/213 ortak vakada ikisi de var, durum `complete`, havuz boyutu ortanca 132 (en az 50, en çok 170). `run.json` `ranked_poses` her poz için üç modelin skorunu (`model_scores`), ortalamayı (`cnn_score`), `source_engine` ve `engine_rank` değerini taşır; sıralama kuralı `mean-gnina-cnn-pose-score`. Ürün ikilisi aynı klasörde (`linux-x86_64/kite3`).
   - **Teknik engel:** Apex pozları açık hidrojenli (10qh: 40 atom), KITE2 pozları yalnız ağır atomlu (21 atom). KITE2 pozları aynı CNN ile puanlanmadan önce aynı ligand şablonuna (Apex `query.sdf`) hidrojenle taşınmalı; CNN skorunun hidrojen konumuna duyarlılığı ayrıca denetlenmeli (örnek: arşivdeki birkaç Apex pozunun hidrojenlerini sildirip yeniden eklemek ve skor farkına bakmak).
2. KITE2 pozları: WSL iş dizinlerinde duruyor (`~/kite2_wsl/work/*kite2_v1_s*_run/<vaka>/poses.sdf`, tohum başına 209 ile 211 vaka).
3. KITE2 pozlarını `kite3 score` (CPU) ile aynı üç CNN'le puanlamak, sonra Apex'in kendi kuralıyla (değiştirilmeden, ayarsız) birleşik havuzdan birinci pozu seçmek; Apex birinci pozuna karşı eşleşik (McNemar) karşılaştırmak. Ayar ve eşik sonuca bakılarak değiştirilmez.
4. KITE3 ürün klasörüne yazılmaz; çıktı KITE2 `artifacts/` altına gider.

Dosyalar: `havuz_ust_sinir.py`, `havuz_ust_sinir_cikti.txt`.
