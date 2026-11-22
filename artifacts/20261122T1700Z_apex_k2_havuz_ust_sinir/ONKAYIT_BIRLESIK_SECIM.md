# KITE2 pozlarını Apex havuzuna ekleyip Apex'in kendi kuralıyla seçmek: ön kayıt (22.11.2026)

Bu belge puanlama, seçim ve değerlendirmeden ÖNCE yazıldı ve itildi. Kullanıcı kararı: "Evet, ön kayıtla koş".
Üst sınır analizi `SONUC.md`'dedir (kapsam en çok +5/+7 vaka). Bu çalışma gerçek seçimi sınar.
Kural, eşik, aday ve dev bakış sayacı (1/12) değişmez; yeni docking, GPU ve indirme yok. KITE2 pozları mevcut `kite2_v1` dev kapısı koşusundandır (aday değil). Holdout'a dokunulmaz. KITE3 klasörlerine yazılmaz (salt okunur), çıktı yalnız bu klasöre gider.

## Soru

Apex'in 4 motorlu havuzuna (KITE3 + QVina2 + GNINA + KITE-GA) KITE2'nin `kite2_v1` pozları eklenir ve birinci poz Apex'in kendi kuralıyla seçilirse, birinci poz başarısı (RMSD ≤ 2 Å ve PoseBusters geçerli) Apex'inkine göre değişir mi?

## Veri

- Panel: KITE2 dev 228 vakanın Apex F_Bench kaydı olan 213'ü (aynı vakalar, her tohum için aynı kümede). Apex tarafı tek koşu (arşiv), KITE2 tarafı üç örnekleme tohumu (20261201 / 202 / 203), tohumlar tekrar ölçümüdür, bağımsız örnek değildir. Karar birimi kompleks.
- Apex havuzu ve skorları: `KITE3_PRODUCT/deliveries/apex-truba-dual-fbench-20261120/results/linux/shard-*.tar.gz` (`cases/<id>/poses.sdf`, `run.json`: `ranked_poses[].model_scores`, `cnn_score`; SDF sırası = sıralı poz sırası). Alıcı ve ligand girdileri aynı teslimatın `inputs/shards`.
- KITE2 pozları: `kite2_v1` dev koşusunun `poses.sdf` dosyaları (`~/kite2_wsl/work/*kite2_v1_s<tohum>_run/<VAKA>_<tohum>/poses.sdf`, tohum başına 209 ile 211 vaka); poz başına RMSD ve PB mevcut `poses_eval.jsonl` kaydından (aynı sırayla).

## Yöntem (sonuca bakmadan sabit)

1. **Puanlama:** KITE2'nin her pozu, Apex'in aynı ürün ikilisiyle (`linux-x86_64/kite3 score-reference RECEPTOR.pdb POSES.sdf CASE_ID`) üç GNINA modelinde puanlanır; poz skoru üç modelin ortalaması (Apex `cnn_score` tanımı, model sırası `dense_1_3`, `dense_1_3_PT_KD_3`, `crossdock_default2018_KD_4`). KITE2 pozları ağır atomludur ve olduğu gibi (hidrojen eklenmeden) puanlanır.
2. **Seçim kuralı (ayarsız):** birleşik havuzda (Apex pozları arşiv skoruyla + KITE2 pozları yeni skorla) en yüksek ortalama skor birinci poz. Eşitlikte Apex pozu önce, sonra KITE2 (tohum içi sırasıyla). Ağırlık, eşik, filtre, minimizasyon ya da başka bir terim yok. Üç tohum için üç ayrı birleşik havuz.
3. **Dondurma:** tüm seçimler `secimler.json` dosyasına yazılır ve SHA256'sı kaydedilir; kristal ligand ve RMSD/PB yalnız bundan SONRA okunur.
4. **Değerlendirme:** KITE2'nin değerlendiricisi (`mapped_rmsd`, `PBChecker`) tek ve ortak. KITE2 pozları için mevcut `poses_eval.jsonl` değerleri kullanılır. Apex'in birinci pozu (birleşik seçim Apex pozu seçerse o da zaten Apex'in birinci pozudur) aynı değerlendiriciyle yeniden değerlendirilir. Başarı: RMSD ≤ 2 Å ve PB geçerli.
5. **Doğrulama kontrolleri (kuraldan önce yazıldı, sonucu bu kontrollere göre yorumlanır):**
   - V1 ikili uyumu: 213 Apex birinci pozu aynı ikiliyle yeniden puanlanır; arşiv skorundan sapma ≤ 1e-6 olmalı. Aşılırsa birleşik seçim durdurulur, nedeni araştırılır.
   - V2 hidrojen duyarlılığı: aynı 213 pozun hidrojenleri silinip yeniden puanlanır; fark dağılımı (ortalama, 90. yüzdelik, en büyük) raporlanır. Ön denemede (3 vaka, 18 poz, değerlendirmesiz) fark çoğunlukla 0, en çok 0,023.
   - V3 çerçeve ve değerlendirici uyumu: Apex birinci pozları için KITE2 değerlendiricisinin RMSD'si ile Apex `per-case.csv` `top` değeri karşılaştırılır (ortanca ve en büyük fark, ≤ 2 Å kararının uyuşma sayısı). Çerçeve uyuşmazsa (örn. ortanca fark > 0,5 Å) çalışma durdurulur.

## Birincil analiz ve karar kuralı (yeni eşik değil, rapor biçimi)

- Birincil: tohum 20261201, 213 vaka, birleşik havuz birinci poz başarısı ile Apex birinci poz başarısı eşleşik karşılaştırılır (kazanılan, kaybedilen vaka, net fark, kesin iki yönlü McNemar p).
- "Birleşik seçim Apex'ten iyidir" ancak şu iki koşul birlikte sağlanırsa yazılır: tohum 20261201'de net kazanç > 0 ve p < 0.05; diğer iki tohumda da net kazanç > 0.
- "Birleşik seçim Apex'ten kötüdür": tohum 20261201'de net kayıp ve p < 0.05.
- Aksi halde: "gösterilmiş fark yok" (net sayılar ve aralık ile birlikte).
- Raporlanacak ek betimleyiciler: kaç vakada birleşik seçim bir KITE2 pozu seçti; seçilen KITE2 pozlarından kaçı doğru; Apex birinci pozu yanlışken seçilen KITE2 pozunun doğru olduğu vakalar; kaybedilen vakaların listesi.

## Önceden bildirilen ikincil analizler (karar kuralına girmez)

- S1: yalnız KITE2 havuzunda seçimi ChemPLP yerine aynı CNN ortalamasıyla yapmak (KITE2 birinci poz başarısı ve KITE2'nin kendi seçimiyle fark). Bu, "CNN KITE2 havuzunu daha iyi mi sıralıyor" sorusudur.
- S2: duyarlılık: KITE2 skorlarını +0,02 ve -0,02 kaydırarak birleşik seçimi yeniden yapmak (hidrojensiz puanlama belirsizliği için); sonuç yönü bu kaymayla değişiyorsa ana sonuç "duyarlı" diye işaretlenir.

## Sınırlar (baştan)

- Dev paneli; Apex tarafında F_Bench tabanlı mod seçimi (ilk 300) geçmişi vardır ve KITE2 tarafı dev'de ayarlanmıştır; bağımsız test değildir.
- GNINA CNN'leri ve KITE2 sayıları ayrı eğitim geçmişlerine sahiptir; üstünlük iddiası yazılmaz, fark eşleşik sayılarla verilir (AGENTS.md).
- Apex tarafında tek koşu; KITE2 tohum farkları örnekleme gürültüsünü gösterir.
- Hidrojensiz KITE2 pozlarının CNN skoru Apex pozlarınınkiyle tam aynı ölçekte olmayabilir (V2 bunu ölçer).
- Değerlendirici tek (KITE2); Apex per-case.csv'deki KITE3 grafik RMSD ile küçük farklar olabilir (V3 ölçer).

Maliyet: yalnız CPU, puanlama tahmini on dakikalar ile bir saat arası (213 vaka). GPU yok.
