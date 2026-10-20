# R05-SEL: Vina çekirdeği ve LIPDock poz seçimi katmanı (geliştirme protokolü)

Gerekçe (R04-PB2): Vina'da en az bir pozun 2 Å içinde olma oranı %77.8, top-1 ise %55.1; aradaki fark arama değil seçim kaybıdır. GNINA'nın üstünlüğü de aramadan değil CNN yeniden sıralamasından gelir (GNINA CNN açık/kapalı farkı +13.4 puan). LIPDock 0.2.1 aynen korunur; bu çalışma ayrı bir araştırma hattıdır.

Soru: Kristal bilgisi kullanmadan, bağımsız Vina tohum havuzları arasındaki uzlaşı, eşit hesap gücünde tek bir Vina koşusunun top-1 başarısını artırır mı?

Kümeler: geliştirme = R04-PB1 `prepared_m1_only` 186 olgu (metal veya 0.2.1 dışı tip içeren reseptörler; R04-PB2 test kümesinden ayrık, aynı kaynak ve aynı hazırlık hattı). Test = R04-PB2'nin 222 olgusu; yalnızca seçici ve lambda dondurulduktan sonra bir kez kullanılır. Geliştirme kümesi metalli proteinlerden oluştuğu için dağılım farkı vardır; bu sınır raporda yazılır.

Kollar: `pool` = 3 tohum (20260926-28) x exhaustiveness 8, num_modes 20, energy_range 5, --cpu 4. `ctrl24` = tek tohum, exhaustiveness 24 (havuzla eşit arama işi), çıktı ayarları varsayılan. Vina 1.2.7, R04 girdileri (aynı reseptör, ligand, kutu).

Seçiciler (kristal bilgisi yok): S0 tohum 1 top-1; S1 üç havuzun en iyi Vina skoru; S2 en çok tohumun bulduğu küme (2.0 Å, simetri dahil); S4 küme puanı = en iyi skor - lambda x (destek - 1), lambda {0, 0.25, 0.5, 0.75, 1, 1.5, 2, 3}. Kahin (oracle): havuzdaki en iyi RMSD, yalnız üst sınır olarak.

Ölçüt: top-1 RMSD <= 2 Å (reseptör çerçevesi, fit yok, grafik ve stereo eşlemeli, simetri dahil). Birincil karşılaştırma: seçilen seçici ile ctrl24 arasında olgu düzeyinde eşleşik fark, bootstrap %95 GA. Başarısız koşular geliştirmede kayıtla dışlanır, testte paydada kalır.

Karar kuralı: test aşamasına yalnızca geliştirmede ctrl24'e karşı GA alt sınırı sıfırın üstünde olan seçici ve o seçicinin lambdası taşınır. Hiçbiri geçmezse test yapılmaz, sonuç olumsuz olarak kaydedilir.

Araç: `tools/r05_select.py` (freeze, run, analyze). Çıktılar `artifacts/r05_select/<damga>_r05_<set>/`.

## R05-SEL2 (03.10.2026, tam sonuçlara bakılmadan önce yazıldı)

R05-SEL olumsuz çıktı (tohum uzlaşısı bilgi taşımıyor). SEL2 aynı 558 havuz koşusunu yeniden kullanır, yeni Vina koşusu yoktur. Her poz GNINA `--score_only` ile Vinardo, AD4 ve dkoes fonksiyonlarıyla puanlanır (`--cnn_scoring none`); CNN puanı yalnız tavan referansı olarak ayrıca alınır ve hiçbir aday seçiciye girmez. Havuz PDBQT'leri çok moleküllü SDF'ye çevrilir (ağır atomlar pozdan, H RDKit addCoords).

Adaylar: (i) ranksum4 = Vina, Vinardo, AD4, dkoes sıralarının toplamı en küçük poz (parametresiz); (ii) logreg_cv = 12 özellikli lojistik regresyon (skor farkları ve sıraları, temas/atom, gömülme oranı, polar temas, tohum desteği), olgu bazlı 5 kat çapraz doğrulama, 5 tekrar; birincil rapor ilk tekrarın katlarıdır. Tek fonksiyon seçicileri (yalnız Vinardo, AD4, dkoes) betimleyicidir.

Karar kuralı: ranksum4 ve logreg_cv'den geliştirmede daha yüksek top-1 vereni test adayı olur; ancak yalnızca ctrl24'e karşı eşleşik bootstrap %95 GA alt sınırı sıfırın üstündeyse. Test aşamasında logreg tüm geliştirme verisiyle bir kez eğitilir ve ağırlıklar dondurulur; test kümesi için havuz ve kontrol kolları yeni koşulur. Kod mekanik olarak 6 olguda sınandı; bu 6 olgunun sonuçları yorumlanmadı.
