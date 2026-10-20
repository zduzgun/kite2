# KITE motor A kapanış raporu (05.10.2026)

Bu rapor KITE'nin ilk motor sürümünü (motor A; git etiketi `motor-A-k4`) ve kapı sonuçlarını özetler. Bütün sayılar 186 vakalık geliştirme kümesinden (`data/posebusters_v1/dev_ids.txt`) gelir. 222 vakalık test kümesine dokunulmadı; kilitli kalır. Ayrıntılar ve komutlar `docs/STATE.md` içindedir.

## Ne kuruldu

- Jones 1997 tipi GA: H-bağı eşleme kromozomu, iki geçişli Kabsch yerleştirme, 5 ada x 100 birey, 100.000 genetik operasyon, niş 1 Å. Ligand başına 10 bağımsız koşu (Jones 1997'de 20; K2 hız kapısı nedeniyle sapma).
- Skor: PLANTS ChemPLP M5 (Korb 2009). Arama 0,3 Å ızgarada; her adayın son pozu ızgarada Nelder-Mead ile cilalanır (bütçe 5000), kesin (ızgarasız) skorla sıralanır (ADR-K1-1).
- Bağımsız değerlendirme modülü (`evalkit`): RMSD graf ve stereo eşlemeli, simetri dahil, reseptör çerçevesinde, fitsiz; başarısızlıklar paydada.
- Kapı araçları: her kapı koşudan önce dondurulur (araç SHA256, kaynak özeti, sürümler, girdi dosyaları); analiz bir kez.

## Kapı sonuçları

| Kapı | Soru | Sonuç |
|---|---|---|
| K0 | Skor, Vina havuz pozlarında doğru pozu Vina kadar seçebiliyor mu? | GEÇTİ: KITE 110/186, Vina 112/186; fark -0,011 [%95: -0,081, +0,059]; kristalsiz K0-P de sağlandı (100/186). |
| K1 | Izgara skor kesin skora yeterince yakın mı? | KALDI: Spearman ortancası 0,997 sağlandı, mutlak farkın 95. yüzdeliği 2,86 (eşik 1). Karşılık: son sıralama kesin skorla (ADR-K1-1); kapı kaydı ve eşiği değişmedi. |
| K2 | Hız: vaka ortancası Vina tabanının 3 katını aşmıyor mu? | 20 koşuda KALDI (18,37 s), 10 koşuda GEÇTİ (12,24 s <= 15,45 s). Motor 10 koşuyla donduruldu. |
| K3 | Tek başına top-1 başarısı Vina'dan en çok 10 puan geride mi? | GEÇTİ, dar payla: K = 276, V = 328 (558 vaka-tohum); eşik K >= 273. Fark -0,093 [%95: -0,158, -0,029]. |
| K4 | KITE Vina'yı tamamlıyor mu (yakalama ve uzlaşı)? | KALDI (geçerli): Vina'nın kaçırdığı 230 vaka-tohumun 50'sinde KITE başarılı (0,217; eşik 0,25); uzlaşı C = V = 328 (kazanç 0, %95 [-0,038, 0,038]). |

## Başarısızlıkların kaynağı (tanı, kapı değil)

- K3 tanısı (Vina pozlarını referans alan): 282 başarısız vaka-tohumun 107'si sıralama (KITE'nin 9 pozu arasında doğru poz var, ilk sırada değil), 58'i skor (doğru havzanın en iyi kesin skoru KITE top-1'den kötü), 65'i arama (doğru havza daha iyi skorlu ama bulunamadı; 43'ü 12 ve üstü torsiyonlu ligandlarda), 8'i kayma, 44'ü referanssız.
- K4: iki motorun ilk üçer pozundan oluşan havuzda doğru poz bulunma oranı 0,787 (Vina top-1 0,588). Ne Vina skoru (0,590), ne ChemPLP (0,539), ne de iki sıranın toplamı bu tavana yaklaşabiliyor. Vaka-tohumların %65'inde iki motor da kendi pozlarını öne koyuyor; sıra toplamı kuralı bu durumda fiilen Vina seçimine dönüyor.

## İddia edilenler ve edilmeyenler

- İddia: Jones 1997 GA ve Korb 2009 ChemPLP'nin açık, kaynak etiketli, yeniden üretilebilir bir uygulaması; bütün kapı koşuları dondurulmuş ve doğrulanabilir.
- İddia: bu dev kümesinde KITE top-1 başarısı Vina'nın en çok 10 puan gerisinde (K3), ama Vina'dan anlamlı olarak düşük.
- İddia edilmez: KITE'nin Vina'dan iyi ya da ona eşdeğer olduğu; KITE'nin Vina'yı tamamladığı (K4 tanımıyla desteklenmedi); herhangi bir sonucun test kümesine ya da başka veri kümelerine genellenmesi.
- Sınır: bütün sonuçlar 186 vakalık tek bir dev kümesinden; GA koşu sayısı kaynaktakinin yarısı; aşağıdaki kaynak boşlukları sonuçları etkileyebilir.

## Kaynak boşlukları (SOURCE_GAP; ayrıntı `docs/DESIGN.md` bölüm 5 ve 6)

- Torsiyon terimi f_tors: Tripos parametreleri (Clark ve ark. 1989) klasörde yok; RDKit MMFF94 torsiyonlarından tablo kullanılıyor.
- GA operatör ayrıntıları (Jones 1995a klasörde yok): parça başına tek noktalı çaprazlama, gen başına mutasyon; niş, yerleştirme ve göç ayrıntıları.
- c_site küre yerine kutu; metal polar H eşiği 1,6 Å; uydurma noktası seçimi (kutu içi hedefler, apolar ızgara minimumları); cila yöntemi ve bütçesi kalibrasyonla.

## Sonraki adım

Kullanıcı kararı (05.10.2026): bu sonuç kapatılır ve skor ile sıralama üzerine yeni bir geliştirme döngüsü açılır; yeni döngünün başarı ölçütü KITE'nin tek başına Vina düzeyine ulaşmasıdır. C ablasyonu ve test kümesi askıdadır. Test kümesi, yeni döngünün kapıları geçilip motor dondurulduktan sonra bir kez koşulur.
