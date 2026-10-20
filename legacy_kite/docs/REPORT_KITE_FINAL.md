# KITE proje kapanış raporu (07.10.2026)

KITE (Kabsch-fitted Island Torsion Evolution), Jones 1997 tipi genetik algoritma ve Korb 2009 ChemPLP skoruna dayanan, sıfırdan yazılmış, açık ve yeniden üretilebilir bir docking motorudur. Proje kullanıcı kararıyla (07.10.2026) kapatıldı. Bu rapor üç aşamayı ve iki dış karşılaştırmayı tek yerde toplar; ayrıntılar `docs/REPORT_ENGINE_A.md`, `docs/REPORT_ENGINE_B.md`, `docs/STATE.md` ve ilgili `artifacts/` klasörlerindedir.

**222 vakalık test kümesi hiç koşulmadı.** Proje kuralı (test yalnız bütün kapılar geçilip motor dondurulduktan sonra açılır) gereği; motor A K1 ve K4'te kaldı, motor B kapıları koşulmadı. `val` kümesi (62) de hiç açılmadı. Aşağıdaki bütün sayılar geliştirme verisinden ve betimleyicidir.

## Ana sonuç

KITE'nin araması doğru pozu sık buluyor, ama skor fonksiyonu onu ilk sıraya koyamıyor. Tune kümesinde (124 vaka x 3 tohum = 372 vaka-tohum): KITE'nin 9 pozunun en iyisi 0,672, KITE ve Vina'nın 14 pozluk birleşik havuzu 0,825; buna karşın KITE top-1 0,446, Vina top-1 0,554. Denenen hiçbir öğrenmesiz müdahale bu açığı kapatmadı. Öğrenilmiş bir yeniden skorlayıcıyla (RMSD-Pred) birleşik havuzdan seçim 0,565'e çıktı: motor A'ya göre anlamlı iyileşme, Vina ile istatistiksel olarak aynı düzey.

## Aşamalar

| Aşama | Ne sınandı | Sonuç | Kaynak |
|---|---|---|---|
| Motor A (dev, 186 vaka) | K0 skor, K1 ızgara, K2 hız, K3 top-1, K4 tamamlayıcılık | K0, K2, K3 (dar payla) geçti; K1 ve K4 kaldı. K3: KITE 276, Vina 328 / 558 vaka-tohum | `REPORT_ENGINE_A.md`, etiket `motor-A-k4` |
| Motor B (tune) | Tripos ve ETKDG torsiyonu, kesin cila, gerilim (MMFF94, AIMNet2), desolvasyon, ağırlık ayarı, küme popülasyonu | Hiçbiri motor A'yı geçmedi (en iyi 0,454) | `REPORT_ENGINE_B.md`, etiket `motor-b-kapanis` |
| Vina hibrit (tune) | KITE pozlarının Vina skoruyla yeniden sıralanması | En iyi R2 0,508; Vina'ya ulaşmadı | `artifacts/20261006T023637Z_vrank` |
| RMSD-Pred (tune) | Öğrenilmiş poz kalitesi modeli (PDBbind v2020, PoseBusters'a göre tarih temiz) | Q2 14 poz 0,565; Q1 yalnız KITE 0,462 | `artifacts/20261006T171409Z_rmsdpred_tune` |

RMSD-Pred ayrıntısı: Q2 eksi Vina +0,011, %95 GA [-0,059, 0,075] (önceden yazılan "Vina'yı geçer" ölçütü sağlanmadı); Q2 eksi motor A +0,118, GA [0,043, 0,194]. Seçimlerin 229/372'si Vina pozu; vaka içi ayırma gücü (AUC) Vina pozlarında 0,88, KITE pozlarında 0,79. Kazancın çoğu Vina pozlarının seçilmesinden geliyor.

## Dış karşılaştırmalar (betimleyici)

- **LIPDock 0.3.0** (Rust, dondurulmuş sürüm ikilisi, SHA256 denetimli), aynı tune vaka-tohumlarında aynı girdi, kutu ve RMSD koduyla: 0,454; Vina'nın anlamlı olarak altında (fark -0,099, GA [-0,185, -0,016]), motor A ile aynı düzey (+0,008, GA [-0,086, 0,102]). Skor fonksiyonu Vina ağırlıklarıyla aynı. Kendi raporundaki PB222 sonucu (121/222) KITE'nin kilitli test kümesiyle aynı vakalar üzerinde ve o küme üzerinde ardışık ayarlanmış bir sürümden; burada yeniden üretilmedi. `artifacts/20261006T034130Z_lipdock_tune`.
- **Yayın değerleri**: PoseBusters makalesinde (Buttenschoen ve ark., Chem Sci 2024; 308 kompleks) Vina %58, Gold %55. Bizim Vina ölçümlerimiz (%55) bu bantta.

## İddia edilenler ve edilmeyenler

- İddia: Jones 1997 GA ve Korb 2009 ChemPLP'nin açık, kaynak etiketli, testli ve yeniden üretilebilir bir uygulaması; bütün koşular dondurulmuş protokollerle ve kayıtlı.
- İddia: geliştirme verisinde KITE'nin darboğazı sıralamadır (örnekleme değil); öğrenmesiz skor müdahaleleri bunu çözmedi; öğrenilmiş bir hakem birleşik havuzda Vina düzeyine çıkardı.
- İddia edilmez: KITE'nin ya da herhangi bir hibritin Vina'dan iyi olduğu; herhangi bir sonucun test kümesine, val kümesine ya da başka veri kümelerine genellenmesi. Tek ayarlama kümesi (124 vaka), betimleyici.

## Sınırlar

- Kaynak boşlukları (`SOURCE_GAP`): Sybyl atom tiplemesi, bazı GA operatör ayrıntıları, reseptör kısmi yükleri (hazırlanmış yapılarda yok).
- RMSD-Pred ağırlıklarında protein ailesi benzerliği denetlenmedi (yalnız tarih bölmesi).
- Koşu ortamı WSL (Ubuntu-24.04) ve bir dizüstü GPU'su; çalıştırıcı bilgisayar uykusu nedeniyle birkaç kez durdu, bütün koşular kaldığı yerden tamamlandı.

## Açık bırakılan yol (yapılmadı)

KITE'nin kendi tuzak pozlarıyla, 2021 öncesi komplekslerle ve PoseBusters'a göre benzerlik süzgeciyle eğitilmiş bir poz kalitesi modeli. Gerekçe: RMSD-Pred'in KITE pozlarındaki ayırma gücü Vina pozlarındakinden düşük (0,79 ve 0,88) ve havuz tavanı (0,825) ile en iyi sonuç (0,565) arasında büyük açık var. Maliyet: binlerce komplekste KITE koşusu ve eğitim; ayrı tasarım gerektirir.

## Yeniden üretim

- Kod: git deposu, dal `motor-b`; etiketler `motor-A-k4`, `motor-b-kapanis`, `kite-kapanis`.
- Ortamlar: `tools/wsl/setup_kite_wsl.sh`, `setup_aimnet.sh`, `setup_rmsdpred.sh` (sabit sürümler; kayıtlar `artifacts/*_env*`).
- Her sınamanın `protocol_freeze.json` (araç SHA256, kaynak özeti, sürümler, girdi SHA256), `results.jsonl` ve tek seferlik `analysis.json` ya da `choice.json` dosyaları ilgili `artifacts/` klasöründe.
