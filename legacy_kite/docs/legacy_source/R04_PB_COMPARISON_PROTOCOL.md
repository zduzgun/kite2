# R04-PB2: PoseBusters V1 eşit koşullu redocking karşılaştırması (protokol, DONDURULMADI taslak)

Durum: taslak (araç tools/posebusters_compare.py hazır, RMSD öz-sınaması 3 olguda geçti, 222 olgunun tamamında RMSD eşlemesi kurulabiliyor). Kullanıcı kararları 02.10.2026: (1) yalnızca ortak hazır vakalardan devam, (2) her motor kendi varsayılan ayarlarıyla. Protokol, ilk docking koşusundan önce dondurulacak; dondurma anı `protocol_freeze.json` içinde komut satırları, sürümler ve hash'lerle kaydedilir. Sonradan değişiklik "sapma" olarak ayrıca yazılır.

## 1. Soru

Kutu verilmiş redocking koşulunda, varsayılan ayarlarla LIPDock 0.2.1, AutoDock Vina 1.2.7, QuickVina 2.1 ve GNINA 1.3 kristal pozu hangi sıklıkta ve ne kadar tutarlı geri buluyor? Bu bir arama ve poz seçimi karşılaştırmasıdır. Skorlar kıyaslanmaz (LIPDock lpi_reference_v1 kalibre değildir, Kd/IC50/serbest enerji değildir). Bağlanma afinitesi iddiası yoktur.

## 2. Vaka kümesi

- Kaynak: PoseBusters Benchmark V1, 428 olgu (Zenodo 8278563, SHA256 495a8f43...21c). V2 (308) ile karıştırılmaz.
- Birincil küme: `prepared_0.2.1` durumundaki 222 olgu (R04-PB1, `artifacts/posebusters/20261002T114125Z_pb1_full/cases.json`, SHA256 1cb65317...561c). Bu olgular LIPDock 0.2.1 ve 0.2.1-m1 tarafından da kabul edilmiştir, yani tüm motorlar için hazırdır. Kimlik listesi: `data/benchmark_bank/posebusters_v1/common_ready_ids.txt` (SHA256 4ff3728a...6cf).
- Dışarıda kalanlar (206): 186 yalnız m1 ile hazır, 3 motor reddi, 17 hazırlık başarısızlığı. Tamamı raporda sayılarıyla yer alır.
- Seçilim yanlılığı: ortak hazır küme, 0.2.1'in desteklemediği metal ve atom tiplerini içeren olguları dışlar (428 olgunun 194'ünde metal var). Sonuçlar "LIPDock 0.2.1 ile hazırlanabilen, ağırlıklı olarak metalsiz kompleksler" için geçerlidir. Bu cümle her özet tabloda yer alır.
- 0.2.1-m1 ile genişletilmiş 408 olguluk küme bu protokolde YOKTUR. İstenirse ayrı bir ek protokol olarak sonradan yazılır.

## 3. Girdiler (tüm motorlar için aynı)

- Reseptör: R04-PB1 `receptor.pdbqt` (ADR-R04-1 bileşen politikası).
- Ligand: R04-PB1 `query.pdbqt` (referans ligandın ağır atom grafından bağımsız ETKDGv3+MMFF konformeri, query tohumu 20260926, kristal koordinat içermez). Tüm motorlar aynı torsiyon ağacını kullanır.
- Kutu: referans ligand ağır atomlarının her yüze +5 A payı (R04-PB1 `box`). Tüm motorlarda aynıdır. Kutu referans pozdan türediği için sonuçlar "kutu verilmiş redocking" sonuçlarıdır, cep bulma iddiası içermez.
- Hiçbir motora kristal ligand koordinatı arama başlangıcı olarak verilmez.

## 4. Motorlar ve ayarlar (varsayılan)

| Motor | Sürüm | Ayar | Not |
|---|---|---|---|
| LIPDock | 0.2.1 (koruma paketi, hash 27/27) | `SearchConfig` varsayılanları, max_evaluations 6000 | LGA/PSO/ILS tek süreç, paylaşılan arşiv |
| AutoDock Vina | 1.2.7 | exhaustiveness 8, num_modes 9, energy_range 3, vina skor | |
| QuickVina | 2.1 | exhaustiveness 8, num_modes 9, energy_range 3 | |
| GNINA | 1.3 | varsayılan: exhaustiveness 8, num_modes 9, `--cnn_scoring rescore`, varsayılan CNN topluluğu | GPU (RTX 4070) |

- Yalnızca yöntem ayarları varsayılandır. Kaynak ayarı olan iş parçacığı sayısı tüm motorlarda aynı değere sabitlenir (--cpu 4, kullanıcı onayı 02.10.2026; exhaustiveness 8 açıkça verilir ve varsayılanla aynıdır) ve kaydedilir, çünkü Vina ailesinde sonuç iş parçacığı sayısına bağlı olabilir ve süre karşılaştırması bunsuz anlamsızdır.
- Bütçeler eşit iş değildir (6000 değerlendirme, exhaustiveness 8 ve CNN rescoring farklı işlerdir). Bu, "her motor varsayılanıyla" tasarımının bilinen bir sonucudur ve her tabloda yazılır. Eşit bütçe karşılaştırması bu protokolün konusu değildir.
- Birincil olmayan kol (kullanıcı onayı 02.10.2026): GNINA `--cnn_scoring none` (`gnina_none`). Varsayılan olmadığı için birincil tabloya girmez; "CNN'in katkısı" ablasyonu olarak etiketli ve ayrı raporlanır (gnina ve vina ile eşleşik karşılaştırma).

## 5. Tohumlar ve tekrar

Her olgu x motor için 3 tohum: 20260926, 20260927, 20260928. Motor tohumu desteklemiyorsa bu açıkça yazılır ve o motorun tohum-arası yayılımı raporlanmaz. LIPDock'un tohum-arası top-1 skor yayılımı (şu an HSP90'da medyan 1.44) ayrıca kaydedilir.

## 6. Ölçütler

RMSD: reseptör çerçevesinde, ligand fit edilmeden, referans SDF ile grafik ve stereo eşlemeli, simetri dahil (mevcut `tools/b_stereo_mapping.py` eşleme mantığı; ölçüm kodu koşudan önce dondurulur ve birim testle denetlenir).

- Birincil: top-1 RMSD <= 2 A oranı (olgu başına 3 tohumun ortalaması, sonra olgular üzerinden ortalama).
- İkincil: top-5 <= 2 A, olgu başına tohum-arası top-1 tutarlılığı (3 tohumdan kaçında <= 2 A), medyan top-1 RMSD, tohum-arası top-1 skor yayılımı, olgu başına süre.
- Top-1, motorun kendi çıktı sırasına göre ilk poz alınır (Vina ve QVina: Vina skoru; GNINA: kendi varsayılan sıralaması; LIPDock: reference skor). Top-5 ilk beş poz.
- Poz çıkmayan, zaman aşımına uğrayan veya çöken koşular başarısız sayılır ve paydada kalır; sessizce atılmaz. Zaman aşımı olgu başına 900 s.
- Fiziksel geçerlilik (PoseBusters PB-valid) ikincil, isteğe bağlı: `posebusters` paketi sabit sürümle yerelde çalışır, hiçbir veri dışarı gönderilmez.

## 7. İstatistik

Birim olgudur (222), tohumlar olgu içinde ortalanır. Motor çiftleri eşleşiktir: top-1 başarı farkı için olgular üzerinden bootstrap güven aralığı (10000 yeniden örnekleme, sabit tohum) ve McNemar sınaması. Çoklu karşılaştırma sayısı baştan 6 motor çiftidir. Aralığı sıfırı içeren farklarda üstünlük iddiası yazılmaz. Alt kümeler (ligand büyüklüğü, dönebilen bağ sayısı) yalnızca betimleyicidir.

## 8. Veri sızıntısı ve geçerlilik sınırları

- PoseBusters V1, 2021 ve sonrası kompleksler içerir; GNINA CNN eğitim kaynakları (CrossDocked2020 v1.3, ReDocked2020, PDBbind General v2016) bu tarihten öncedir. Tarih sızıntısı yoktur. Protein dizi ve ligand benzerliği kontrol edilmemiştir; GNINA için benzer proteinlerin eğitimde bulunması mümkündür. Bu sınır raporda yazılır.
- B bankası (100 kompleks) bu karşılaştırmaya girmez; B geliştirme verisidir (2020-09-21 ve öncesi, GNINA eğitim dönemiyle örtüşür).
- Bu 222 olgu LIPDock algoritma geliştirmesinde AYARLAMA için kullanılmaz. Geliştirme B bankası ve ayrı bir geliştirme alt kümesiyle yapılır; PoseBusters sonuçlarına bakılarak hiperparametre seçilmez. Aksi halde bu küme nihai test olmaktan çıkar.
- Platform: tüm koşular WSL2 (Ubuntu 24.04, Python 3.13.15). Windows sonuçları aynı koşu sayılmaz.
- GNINA GPU, diğerleri CPU üzerinde çalıştığı için süre karşılaştırması etiketli yapılır; "hızlıdır" türü genel iddia yazılmaz.

## 9. Çalıştırma ve kayıt

- Önce kalibrasyon: 3 olgu x 1 tohum ile her motorun komut satırı ve süre tahmini doğrulanır; bu çıktılar analiz kümesine girmez ve tasarımı değiştirmek için kullanılmaz (varsayılanlar zaten sabit).
- Koşu motor başına sıralıdır (iş parçacığı çakışması yok), her motor ayrı süreçte, olgu başına zaman aşımıyla. Çıktılar yeni `artifacts/posebusters/<damga>_pb2_compare/` klasörüne yazılır, üzerine yazma yok.
- Her koşu için kayıt: komut satırı, sürüm, ikili SHA256, tohum, süre, çıkış kodu, ham poz dosyası. Analiz yalnızca ham pozlardan yeniden üretilebilir olmalıdır.
- Çökme ve zaman aşımı yeniden koşturma nedeni değildir (başarısızlık sayılır). Yalnızca araç hatası (ör. kayıt yazma çökmesi) ADR-R04-2 ilkesiyle yeniden koşturulur.

## 10. Başarı ölçütü ve karar kuralı

Bu karşılaştırma bir üstünlük sınavı değil bir referans ölçümüdür. Çıktı: her motor için top-1 oranı, güven aralığı, tohum tutarlılığı ve süre. Sonuca göre ana soru "LIPDock'un arama kısmı mı, poz seçimi mi darboğaz?" olur; yeni algoritma çalışması (bütçe yönlendirmeli havza araması) bu sonuca bakılarak, ayrı araştırma sürümünde ve yalnızca geliştirme verisiyle başlatılır.
