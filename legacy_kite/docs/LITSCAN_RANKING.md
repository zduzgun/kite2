# Poz seçimi ve sıralama literatür taraması (06.10.2026)

Kullanıcı isteği (06.10.2026): son yıllarda yayımlanmış ve KITE'ye yarayabilecek algoritmaların taranması. Önceki tarama (`docs/LITSCAN_MOTOR_B.md`, 05.10.2026) skor terimlerini (gerilim, kuvvet alanı, torsiyon, elektrostatik) kapsadı ve motor B'de sınandı; hiçbiri tune kümesinde sinyal vermedi. Bu tarama, o tarihten sonra elde edilen tanıya göre odaklandı: tune kümesinde KITE havuzunda doğru poz %82,5 oranında var, top-1 0,446; Vina 0,554; LIPDock 0,454. Darboğaz örnekleme değil, sıralama.

Süzgeç: (1) 2023 ve sonrası, üst düzey dergi (JCIM, JCTC, Chem Sci, J Cheminform, Nat Commun, Nat Mach Intell); hakemsiz ön baskılar ayrıca işaretlidir; (2) KITE'ye yerelde uygulanabilir; (3) PoseBusters'a sızıntı denetimi.

Yöntem: web araması, PubMed taraması (iki dergi süzgeçli sorgu, 2023-2026) ve birincil sayfa okuması. Okunamayan sayfalar: arXiv 2308.05777v3 (istek sınırı), PMC OpenBPMD (doğrulama sayfası). RMSD-Pred tam metni PubMed aracıyla alındı, ilgili bölümleri okundu.

## 1. Zaman bölmesi gerçeği (karar için önemli)

PoseBusters Benchmark seti yalnız 2021 ve sonrasında yayımlanan kompleksleri içerir ve bu yüzden PDBbind General v2020'de yoktur (Buttenschoen ve ark., Chem Sci 2024, 10.1039/d3sc04185a, RSC sayfasında doğrulandı). Dolayısıyla yalnız PDBbind v2020 ya da daha eski verilerle eğitilmiş bir poz skorlayıcı, PoseBusters'a göre tarih bakımından temizdir. Aile ve ligand benzerliği sızıntısı ayrı bir sorundur ve benzerlik süzgeçli bölmelerle (CleanSplit) denetlenir. Boltz-2 (eğitim kesimi 2023-06-01) bu ölçüte uymaz; GNINA (CrossDocked2020) tarih bakımından uyar.

## 2. Ana bulgular

1. **Öğrenilmiş poz kalitesi sınıflandırıcısı, zayıf sıralayan motorlarda en büyük kazancı veriyor.** RMSD-Pred (Sim ve Lee, JCIM 2026, 10.1021/acs.jcim.5c02591): PDBbind v2020 üzerinde yalnız kendi docking motorunun (AutoDock-GPU) yeniden yerleştirme tuzak pozlarıyla eğitilmiş (18.431 kompleks, 162.081 doğruya yakın, 888.007 tuzak poz); benzerlik süzgeçli CleanSplit sürümü de var. PoseBusters 308'de yeniden sıralama: Vina pozları %66,2'den %72,9'a; AutoDock-GPU pozları %37,7'den %70,9'a (CleanSplit sınıflandırma modeli). Yani doğru pozu örnekleyip yanlış sıralayan bir motorda (KITE'nin durumu) kazanç çok büyük. Kod ve lisans durumu doğrulanmadı.
2. **Poz topluluğunu tek grafik olarak skorlamak.** DockBox2 (Thaingtamtanha, Preto, Gentile, Chem Sci 2025, 10.1039/d4sc07875f): üç motorun (AutoDock, Vina, DOCK6) pozları düğüm, RMSD'ler kenar; düğüm öznitelikleri motor skorları, yeniden skorlar ve Vina terimleri. PDBbind v2016 ile eğitilmiş; 2021 sonrası Runs N' Poses kümesinde top-1 yaklaşık %55-60, GNINA yaklaşık %45-50 (şekilden okunan yaklaşık değerler). CC BY-NC lisanslı kod. KITE'nin kütüphane yapısı (KITE ve Vina pozları birlikte) bu tasarıma doğrudan uyar.
3. **Fizik tabanlı yol: kuvvet alanı ve örtük çözücü.** Attracting Cavities 2.0 (Röhrig ve ark., JCIM 2023, 10.1021/acs.jcim.3c00054): CHARMM kuvvet alanı ve FACTS örtük çözücü, rastgele başlangıç konformerinden yeniden yerleştirmede PDBbind Core 2016'da %73,3 (GOLD %63,9, Vina %58,0). Maliyetli (ligand başına dakikalar ile saatler), yalnız SwissDock web sunucusunda; KITE'ye yerel karşılığı OpenMM ile kuvvet alanı ve GB çözücüyle en iyi k pozun inceltilmesi ve yeniden skorlanması olur. Önceki taramadaki MM/GBSA olumsuzluğu DNA ligandlarındandı; protein için bu çalışma daha olumlu bir kanıt.
4. **Su.** Glide WS (Friesner ve ark., JCTC 2025, 10.1021/acs.jctc.5c01316): açık su yapısı içeren skorla yeniden yerleştirme %85'ten %92'ye (2,5 Å; ticari). DOCK6'da 3D-RISM ile reseptör çözünmesi +%1,8 ± 2,4 (Tan ve ark., JCIM 2025, 10.1021/acs.jcim.4c01623). Fragman yeniden yerleştirmede su eklemenin genel olumlu etkisi (Almena Rodriguez ve ark., JCIM 2025, 10.1021/acs.jcim.5c02352). Etki gerçek ama hedefe bağlı ve uygulaması ağır.
5. **Yerel iyileştirici.** Vina_CLS (Gaskin ve ark., JCTC 2026, 10.1021/acs.jctc.6c01110): eğri çizgi araması ile yerel küçültme daha sağlam ve daha az değerlendirmeyle yakınsıyor; yeniden yerleştirme doğruluğu artıyor (sayılar özetten alınamadı). KITE'de cila adımına aday, ama darboğaz değil.
6. **Konsensüs tek başına yetmez.** DockM8 (Lacour ve ark., J Cheminform 2026, 10.1186/s13321-026-01287-2): 17 poz seçim ve 5 konsensüs yönteminin hiçbiri her hedefte üstün değil. KITE'nin kural tabanlı denemeleriyle (küme nüfusu P1-P3, Vina sıra toplamı R3) uyumlu.
7. **Değerlendirme kümeleri.** PoseBench (Morehead ve ark., Nat Mach Intell 2025, 10.1038/s42256-025-01160-1): öğrenilmiş yöntemlerin başarısı PDB eğitim verisine benzerlikle güçlü ilişkili. Runs N' Poses (Škrinjar ve ark., bioRxiv, hakemsiz): 2021-09-30 sonrası 2.600 sistem, benzerlik dilimli; cofolding modelleri düşük benzerlikte %10-15, yüksek benzerlikte %60-75. PLINDER (Durairaj ve ark., ICML çalıştayı 2024): açık, benzerlik ve tarih bölmeli eğitim ve değerlendirme kaynağı. PDBbind CleanSplit (Graber ve ark., Nat Mach Intell 2025, 10.1038/s42256-025-01124-5): CASF ile yapısal ve kimyasal benzerliği süzülmüş eğitim kümesi; açık.

## 3. Önerilmeyenler

- Cofolding (AF3, Boltz, Chai, Protenix) ile yeniden sıralama: PoseBusters'a tarih bakımından sızıntılı; Runs N' Poses ezber etkisini gösteriyor.
- Aynı hedefin kristal yapılarından türetilen öncüller (Polaris, Sun ve ark., JCIM 2025, 10.1021/acs.jcim.5c01976; KinoML Posit): PoseBusters kuralına aykırı (aynı hedefin kristal bilgisi).
- QUBO ile poz üretimi (JCIM 2026), GPU hızlandırma (Uni-Dock, JCTC 2023; Vina-GPU 2.1): örnekleme ya da hız; darboğazımız değil.
- Kuantum (DFTB/PM7) yeniden skorlama (J Phys Chem B 2024): pahalı, dış kod.

## 4. KITE için öneri (kullanıcıyla tartışılacak)

1. **Birincil aday: öğrenilmiş poz kalitesi modeli, tarih ve benzerlik bölmeli.** Eğitim: yalnız 2021 öncesi kompleksler (PDBbind v2020 ya da PLINDER'in tarih süzgeçli alt kümesi), PoseBusters dev ve test vakalarına benzerlik süzgeci (protein dizisi ve ligand Tanimoto). Tuzak pozlar KITE'nin kendi motorundan ve Vina'dan (kütüphane biçimi). Model önce basit: poz başına ChemPLP terimleri, Vina terimleri, gerilim ve topluluk öznitelikleri üzerinde gradyan artırmalı ağaç ya da lojistik; gerekirse küçük bir grafik ağı. Motor B'deki ağırlık uydurmanın başarısız olması 124 vakalık veriyle sınırlıydı; bu yol veri hacmini binlerce komplekse çıkarır. Değerlendirme yalnız tune kümesinde, test ve val kilitli kalır. Gerekenler: veri indirme (PDBbind lisansı ya da PLINDER), hazırlık hattı, eğitim paketleri (sabit sürüm, onay).
2. **İkincil aday: kuvvet alanı ve örtük çözücüyle en iyi k pozun inceltilmesi.** OpenMM, Amber ff14SB, ligand için OpenFF Sage, GBn2. Eğitim verisi gerektirmez, sızıntısız. Kurulum ağır (openmm, openff-toolkit, yük atama).
3. Su ve yerel iyileştirici şimdilik ertelenir.

## 5. Sınırlar

- Tarama bir oturumluk ve hızlıdır; sistematik derleme değildir. DockBox2 sayıları şekilden okunan yaklaşık değerlerdir. Hiçbir yayımlanmış kazanç KITE ile aynı motor ve ölçütte değildir.
- Yayıncı sayfalarından ikisi istek sınırı ya da doğrulama sayfası nedeniyle okunamadı (bkz. Yöntem).
