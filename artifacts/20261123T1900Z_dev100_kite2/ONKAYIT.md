# KITE2 `kite2_v1` KITE3 DEV100 panelinde ve üç CNN'li GNINA ile bakış: ön kayıt (23.11.2026)

Bu belge KITE2'nin DEV100 koşusundan ve hiçbir DEV100 sonucundan önce yazılıp itildi. Kullanıcı kararı: "donduralım ve 3lü gnn skore ile bakalım ne çıkıyor? dev 100 de çalıştır önce. diğer çalışmış modeller ile kıyasla" (23.11.2026).
Bu bir PROVA ve betimleyici kıyastır: kapı, eşik ve karar kuralı yok; motor ve protokol bu sonuca bakılarak değiştirilmez. Holdout'a dokunulmaz.

## Panel

- DEV100: KITE3 geliştirme panelinin 100 PDBbind eğitim kompleksi (kimlik listesi `dev100_ids.txt`; kaynak `KITE3_GPU_20261117/artifacts/four_search_ensemble_dev100_v1/PLAN.json`, hepsi "train", iki bölme grubu). KITE2 dev (228), holdout (1284) ve BENCH_F ile kesişim 0 (denetlendi); holdout kimliği koşucuya girmez (`dev100_run.py` reddeder).
- **Önemli sınır:** bunlar eğitim kompleksleridir ve 2023 öncesi yapılardır; Boltz-2'nin eğitim verisiyle örtüşmeleri çok olasıdır. KITE2'nin burada ölçülecek başarısı BENCH_F'e göre iyimser (ezber) olabilir; bağımsız ya da genelleme kanıtı değildir. KITE3 sonuçları da aynı eğitim paneli üzerindedir (KITE3'ün kendi raporlarında "bağımsız doğrulama değildir" uyarısı var). Bu yüzden panel yalnız aynı 100 kompleksle yan yana betimleme içindir.
- KITE2 girdileri KITE2'nin hazırlık hattıyla: 63 kompleks `train_prep`'te hazırdı, 27'si `tools/prep_cases.py` ile hazırlandı (çevrimdışı), 10'u hazırlanamadı (makrosiklus, atanmamış stereo, Yb atom tipi). Hazırlanamayanlar BENCH_F kuralıyla başarısız sayılır ve paydada kalır (payda 100). KITE3 kendi hazırlığını kullandı; girdi farkı karşılaştırmaya girer.

## Koşu

`kite2_v1` (`configs/kite2_v1.json`, n = 10, 30 adım, geri dönüş 1, fiziksel yönlendirme, çekirdekler açık, ChemPLP cilası), tohum 20261201, dizüstü, görev başına ayrı süreç, dondurulmuş koşucu `tools/kite2_run.py` (sarmalayıcı yalnız vaka klasörünü ve izinli kimlik listesini yönlendirir). Başka iş çalıştırılmaz (yük bekleme).

## Ölçütler (hepsi birlikte raporlanır)

- **KITE2 tanımı:** RMSD ≤ 2,0 Å ve PoseBusters geçerli (`kite2.eval`, `mapped_rmsd`, `PBChecker`).
- **KITE3 tanımı:** yalnız RMSD ≤ 2 Å (ağır atom, kimyasal graf, kiralite ve simetri korunur, reseptör çerçevesi, yeniden hizalama yok). Karşılaştırma bu ölçütle de yapılır.
- **Havuz kapsamı:** KITE2'nin `poses.sdf` kayıtlarından en az biri ≤ 2 Å (iyileştirmesiz; KITE3 havuz başarısıyla aynı tanım, ama havuz boyutu farklıdır: KITE2 en çok 10 örnek, KITE3 ortalama yaklaşık 100 aday).

## Seçim kolları (n=30 ikinci hakem sınamasındaki tanımlarla aynı, ayarsız)

Poz skoru = üç GNINA CNN modelinin (`dense_1_3`, `dense_1_3_PT_KD_3`, `crossdock_default2018_KD_4`) ortalaması (`kite3 score-reference`, Apex teslimatının ürün ikilisi, minimizasyon yok). Kayıt 0 = motorun kendi birinci pozu.
- **C0:** motorun ChemPLP seçimi (kayıt 0). **C1:** en yüksek CNN. **C2:** ilk beş ChemPLP adayı içinde en yüksek CNN. **C3:** ChemPLP sırası + CNN sırası toplamı en küçük. Eşitlik kuralları `cnn_sec.py` ile aynı.
- Seçilen kayıt 0 değilse motorun son adımı (çakışma giderme, süzgeç) aynen uygulanır (`cnn_rafine.py` mantığı). Sıra: puanlama ve seçimler dondurulur (SHA256), RMSD ve PB yalnız sonra okunur.
- CNN alıcısı: bu panelde KITE2'nin `reseptor_hazirlanmis.pdb` dosyası (F_Bench çalışmasında Apex'in alıcısı kullanılmıştı; fark küçük olmalı, bu bir sınırdır).

## Karşılaştırma

Aynı 100 kompleksle KITE3'ün önceki DEV100 sonuçları (kompleks başına Top1 bayrakları; kaynaklar ve tanımlar ayrı bir derleme ile, `KITE3_KARSILASTIRMA.md`), eşleşik kazanılan/kaybedilen sayılarıyla. Üstünlük iddiası yazılmaz; kapı yok. Süre (ortanca uçtan uca) ayrıca verilir; KITE3 süreleri CPU/GPU ve kapsam bakımından farklı koşullardadır.

## Dondurma (aynı komutla, nihai kümeden önce)

`kite2_v1` yapılandırması, kod ve bölme dosyaları, kapılar (DESIGN bölüm 6) ve önceden bildirilen ikincil analizler (üç CNN seçimi C1 ve C3, PB'ye duyarlı seçim) `protocol_freeze_final.json` ile ayrıca dondurulur (ADR-K2-24). Nihai küme koşusu bu çalışmadan sonra, kullanıcıya sorularak yapılır; bu ön kayıt onu başlatmaz.

## Sınırlar

Tek tohum, tek koşu; eğitim paneli (Boltz-2 ile örtüşme olası); KITE2 ve KITE3 girdi hazırlıkları farklı; KITE3 tanımı PB içermez; havuz boyutları farklı; dev bakış sayacı bu panel için artmaz (BENCH_F dev değil), ama bu bir geliştirme provasıdır, nihai değerlendirme değildir.

## Ek 1 (23.11.2026, koşu sürerken, nihai DEV100 sonucu görülmeden)

- Kullanıcı isteğiyle koşu sürerken ARA bakış alındı: o ana kadar biten 42 vaka için `ara.sh` (ONKAYIT sırası aynen: puanlama, seçimleri dondurma `ara/secimler.json`, iyileştirme, ancak sonra RMSD ve PB). Çıktılar `ara/` altındadır; nihai değerlendirme koşu bitince `degerlendir.sh` ile tüm vakalar için yeniden yapılır ve bağlayıcı olan odur.
- `dev100_cnn_puanla.py` ilk ara denemesinde bir değişken adı çakışması hatası verdi (tekrar denetimi döngüsünde `cases` sonuç sözlüğünü ezdi, 2 satır); puanlama hesabına dokunmadan düzeltildi. Dondurma dosyasındaki bu betiğin SHA256'sı bu yüzden eskidir; DEV100 betikleri nihai küme protokolünün parçası değildir (nihai kümede ikincil analiz `cnn_*.py` ile yapılır).
