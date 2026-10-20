# LIPDock geçmişi ve KITE'ye aktarılan dersler

LIPDock (26 Eylül ila 3 Ekim 2026) kendi LGA/PSO/ILS motoru ve `lpi_reference_v1` skoruyla yazılmış özel docking projesiydi. Proje `../LIPDOCK` altında arşivdir; ayrıntılı kayıt oradaki `docs/STATE.md` ve `docs/decisions/DECISIONS.md` içindedir. Bu belge KITE için gerekli özeti verir.

## LIPDock 0.2.1 motoru

Poz: öteleme, kuaterniyon, torsiyonlar. Arama: LGA, PSO ve ILS 192 değerlendirmelik bloklar halinde (1:1:1), popülasyon 12, paylaşılan arşiv 30, 6000 değerlendirme varsayılan. Skor: Vina benzeri terimler (gauss1, gauss2, itme, hidrofobik, H-bağı; yüzey mesafesi, 8 Å kesim) + 0,1 x MMFF iç enerji farkı + kutu duvarı; açısal H-bağı, elektrostatik ve torsiyon entropisi yok. Önceden hesaplanmış ızgara yok: her değerlendirmede komşu ağacı sorgusu. Python; yavaş.

## R04-PB2: PoseBusters V1 eşit koşul karşılaştırması (`baselines/pb2_compare`)

222 ortak hazır vaka, 3 tohum, her motor kendi varsayılanıyla, 4 iş parçacığı, 3330 koşu, 0 hata. Kutu: referans ligand ±5 Å. Top-1 ≤2 Å (vaka başına tohum ortalaması):

| Motor | top-1 | top-5 | ortanca top-1 RMSD (Å) | ortanca süre (s) |
|---|---|---|---|---|
| LIPDock 0.2.1 (6000 değ.) | %27,8 | %36,5 | 4,65 | 33,7 |
| Vina 1.2.7 (exh 8) | %55,1 | %75,5 | 1,66 | 5,4 |
| QuickVina 2.1 (exh 8) | %56,3 | %73,7 | 1,64 | 4,7 |
| GNINA 1.3 (varsayılan, GPU) | %67,1 | %81,7 | 1,24 | 7,2 |
| GNINA `--cnn_scoring none` (ablasyon) | %53,8 | %75,1 | 1,68 | 5,4 |

Sonuçlar: GNINA'nın üstünlüğü aramadan değil CNN yeniden sıralamasından gelir. Ortak hazır küme LIPDock 0.2.1'in desteklemediği metal ve atom tiplerini dışladığı için ağırlıklı olarak metalsizdir. LIPDock'un başarısızlığı arama manzarası ile büyük ve esnek ligandlarda yoğunlaşır.

## R05: Vina çekirdeği üzerine poz seçim katmanı (`baselines/r05_dev_pool`)

Dev kümesi (186, metalce zengin): Vina havuzunda (3 tohum x 20 poz) vakaların yaklaşık %89'unda ≤2 Å poz var, ama Vina top-1 yaklaşık %59 (S0 %59,7; tek tohum exh 24 kontrolü %59,1). SEL (tohum uzlaşısı, küme desteği) ve SEL2 (vinardo, ad4, dkoes skorları, temas özellikleri, lojistik regresyon, çapraz doğrulama) kontrolü anlamlı geçemedi: negatif. CNN referansı %64,5. Sonuç: Vina'nın kaybı çoğunlukla seçimdedir ve klasik skor kombinasyonlarıyla kapanmaz.

## Metal koordinasyonu (dev verisi)

Koordinasyon tanımı: kristal ligandın reseptör metaline 2,8 Å içindeki ağır atomları; poz, bu atomların metale en küçük mesafesi ≤3,3 Å ise doğru. Vina top-1: genel %60,6; metal koordine eden 71 vakada doğru koordinasyon %62; ortanca koordine eden atom-metal mesafesi 3,35 Å; iyi pozların yaklaşık üçte birinde koordinasyon yanlış. LIPDock 0.2.1-m1 genel metal skoruyla yeniden skorlama %57,7 (Vina %62,0): 1 vaka düzeldi, 4 bozuldu, negatif.

## KITE'ye aktarılan dersler

1. Skor önce sınanır (K0), arama sonra yazılır. LIPDock'ta sorun en sonda görüldü.
2. Izgarasız Python değerlendirmesi kabul edilemez yavaştır; reseptör tarafı bir kez ızgaraya alınır, çekirdekler derlenir.
3. Vina'ya benzeyen bir skor, Vina'yı tamamlamaz. Tamamlayıcılık farklı temsil (H-bağı eşlemeli kromozom) ve farklı skor (ChemPLP, açısal H-bağı, metal terimi) gerektirir.
4. Vina'nın kaybı çoğunlukla seçimdedir; yalnız aramayı çeşitlendirmek en fazla yaklaşık %11'lik dilime dokunur. Bu yüzden K0 ve K4 KITE skorunun Vina ile farklı vakalarda doğru olup olmadığını ölçer.
5. Metal koordinasyonunda gerçek ama orta büyüklükte bir boşluk vardır; ChemPLP'nin metal ve polihedron terimleri bu boşluğu hedefler.
6. Değerlendirme altyapısı (graf/stereo eşlemeli RMSD, eşit koşul protokolü, kilitli test kümesi, amend ilkesi) iyi çalıştı ve aynen korunur.
