# KITE motor B döngüsü kapanış raporu (06.10.2026)

Bu rapor, motor A kapanışından (`docs/REPORT_ENGINE_A.md`) sonra açılan skor ve sıralama döngüsünü (`docs/DESIGN_B.md`, `docs/PLAN4_MOTOR_B.md`) özetler. Döngü kullanıcı kararıyla (06.10.2026) kapatıldı; B-tune, B2 ve B3 kapıları koşulmadı. Bütün sayılar `tune` kümesinden (124 dev vakası x 3 tohum = 372 vaka-tohum); kapı değil, betimleyicidir. `val` (62 vaka) hiç açılmadı; test kümesi (222) kilitli. Komutlar, iş adları ve commit'ler `docs/STATE.md` içindedir; kod `motor-b` dalında.

## Soru ve sonuç

Soru: KITE'nin araması doğru pozu sık buluyor (9 pozun en iyisi 0,672), ama ChemPLP onu ilk sıraya koyamıyor (top-1 0,446; Vina 0,554). Öğrenmesiz, kaynak etiketli ve sızıntısız müdahalelerle sıralama Vina düzeyine çıkarılabilir mi?

Sonuç: Hayır. ChemPLP ailesinin hiçbir varyantı ve GA yakınsaması motor A sıralamasını geçemedi. Vina'nın skor fonksiyonu ve yerel küçültmesiyle hibrit sıralama motor A'yı belirgin biçimde iyileştirdi (0,508), ama Vina'nın kendi top-1'ine ulaşmadı.

## Kurulanlar (hepsi testli, commit'li)

- `tune`/`val` bölmesi (katmanlı, tohum 20261006; `splits/motorB/`) ve `val` kilidi (`E_LOCKED`, başarısızlıkta kapalı).
- `ScoreConfig` (motor A bit düzeyinde aynı; parmak izi testi).
- Tripos 5.2 torsiyon terimi (Clark 1989 Tablo V, 76 satır, bağımsız incelemeyle sayfa görüntüsünden doğrulandı; Sybyl tipleme kuralları `SOURCE_GAP`).
- ETKDG CSD torsiyonları (Riniker 2015 denklem 2; RDKit ETKDGv3).
- Kesin skorla cila ve Numba ile hızlandırılmış kesin ChemPLP (`ExactFastScorer`; ReferenceScorer ile 9e-13 içinde, değerlendirme başına 5,7 ms'den 17 µs'ye).
- Ek terimler: küresel ligand gerilimi (MMFF94 ve AIMNet2; StrainRelief tanımı), AutoDock4 desolvasyonu (Huey 2007 Tablo 1).
- Poz kütüphanesi, değişken değerlendirici, ağırlık ayarı (kat dışı), menü ve seçim araçları; küme popülasyonu ve Vina hibrit sınama araçları.

## Sonuçlar (tune, top-1, 372 vaka-tohum)

| Sınama | Kural | Top-1 |
|---|---|---|
| Menü (`artifacts/20261005T170519Z_menu`) | V0 motor A | 0,446 |
| | V1 Tripos, ızgara cila | 0,403 |
| | V2 MMFF, kesin cila (seçilen) | 0,454 |
| | V3 Tripos, kesin cila | 0,430 |
| | V4, V5, V7 (gerilim, desolvasyon, ayarlı) | 0,430 |
| | V8, V9 (ChemPLP ağırlıkları ayarlı) | 0,433 |
| Küme popülasyonu (`artifacts/20261005T173500Z_pop`) | P0 motor A | 0,446 |
| | P1, P2, P3 (popülasyon) | 0,360 ila 0,411 |
| Vina hibrit (`artifacts/20261006T023637Z_vrank`) | R1 Vina skoru | 0,462 |
| | R2 Vina yerel küçültme + skor | 0,508 |
| | R3 ChemPLP + Vina sırası | 0,487 |
| Karşılaştırma | Vina top-1 | 0,554 |
| | KITE 9 pozun en iyisi | 0,672 |

- Ayarlanan ağırlıklar ek terimleri sıfıra yakın, ChemPLP oranlarını M5'e yakın buldu: doğru pozu ayırt eden bilgi bu terimlerde yok.
- Tripos torsiyonu her iki cila türünde de kötüleştirdi.
- GA koşuları çoğu başarısız vakada yanlış havzada yakınsıyor; popülasyon sıralamayı kötüleştirdi.
- R2 ile Vina: vaka eşleşik fark -0,046, %95 [-0,124; 0,032]. Yalnız R2'nin başarılı olduğu 41, yalnız Vina'nın 58 vaka-tohum; birleşim üst sınırı 0,664; Vina skoruyla basit birleşim 0,500.

## İddia edilenler ve edilmeyenler

- İddia: tune kümesinde, denenen öğrenmesiz ChemPLP varyantları ve GA yakınsaması motor A sıralamasını iyileştirmedi; Vina skoruyla hibrit sıralama iyileştirdi ama Vina'ya ulaşmadı.
- İddia edilmez: herhangi bir değişkenin Vina'dan iyi ya da ona eşdeğer olduğu; sonuçların `val`, test kümesi ya da başka veri kümelerine genellenmesi. Bütün sayılar tek bir 124 vakalık ayarlama kümesinden ve betimleyicidir.

## Sınırlar ve dürüst notlar

- Kapılar (B-tune, B2, B3) koşulmadı; motor B dondurulmadı.
- Menüden üç değişken çıkarıldı: V6 elektrostatik (hazırlanmış reseptörlerde kısmi yük yok), V10 ETKDG (birimsiz ölçek), V11 AIMNet2 gerilimi (ligand başına yaklaşık 85 s; hız kapısını geçemezdi).
- Desolvasyonda reseptör tarafı yalnız ASP ile (yük yok; açık bayrak, `SOURCE_GAP`).
- Küme popülasyonu sınamasında dondurulmuş çapa toleransı (1e-6 Å) yanlış tasarlandı (yuvarlanmamış ile dosyadan yuvarlanmış koordinat karşılaştırması); ayrı denetimle pozların K3 ile aynı olduğu doğrulandı (en büyük fark 0,00029 Å).
- Çalıştırıcı bilgisayar uykusu nedeniyle üç kez durdu; bütün koşular kaldığı yerden tamamlandı, kayıp yok.
- Görev 1 ila 4b bağımsız incelemeden geçti; Görev 5 sonrası kullanıcı kararıyla kontrolcü öz denetimi yapıldı.

## Önerilen sonraki proje (ayrı tasarım gerektirir)

Öğrenilmiş yeniden skorlama, sızıntısız değerlendirmeyle: eğitim verisi belirli bir tarihten önce, değerlendirme o tarihten sonra yayımlanmış yapılarla (zamana göre ayrılmış; PoseBusters çoğunlukla Boltz-2 ve benzeri modellerin eğitim kesiminden önce olduğu için uygun değil). KITE'nin güçlü yanı olan 9 pozluk havuz (doğru poz %67) bu skorlayıcının girdisi olur. Ayrıca KITE ile Vina'nın farklı vakalarda başarılı olması (41 ve 58 vaka-tohum), öğrenilmiş bir hakemin iki havuz arasında seçim yapmasının sınanmaya değer olduğunu gösteriyor.
