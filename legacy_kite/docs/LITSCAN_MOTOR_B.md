# Motor B literatür taraması (05.10.2026)

Kullanıcı isteği (05.10.2026): 2023 ve sonrasında yayımlanmış, KITE'de kullanılabilecek yöntemlerin taranması (örnek: MMFF94'ten iyisi). Önceden sabitlenen süzgeç: (1) 2023+ ve üst düzey dergiler (Nature ailesi, Science, JACS, Chem Sci, JCTC, JCIM, J Med Chem, J Cheminform); (2) parametre ya da kod açık ve yerelde çalışır, veri dışarı gönderilmez; (3) protein-ligand kompleks yapılarıyla eğitilmemiş (PoseBusters sızıntısı); (4) skor, sıralama ya da gerilim sınıflarına dokunur; (5) süre K2 sınırına sığar.

Yöntem: üç paralel web ve PubMed taraması (gerilim ve kuvvet alanları; skor ve sıralama; torsiyon ve elektrostatik). DOI'ler PubMed, Crossref ya da yayıncı sayfasında doğrulandı; doğrulanamayanlar ayrıca işaretlidir. Makalelerin çoğu yalnız özet ya da açık erişim tam metin düzeyinde okundu; uygulamadan önce birincil kaynak PDF'i `literature/` içine alınır ve yeniden okunur.

## 1. Ana bulgular

1. **Darboğaz literatürde de sıralama.** Vina'nın PoseBusters'ta doğru pozu %92 örneklediği ama yalnız yaklaşık %55'ini ilk sıraya koyduğu raporlanıyor (Balytskyi ve ark., JCIM 2025, 10.1021/acs.jcim.5c01744). PoseBusters (Buttenschoen ve ark., Chem Sci 2024, 10.1039/d3sc04185a) klasik yöntemlerin fiziksel geçerlilikte sağlam olduğunu, Gold ve Vina top-1'in yaklaşık %55 ile %58 olduğunu gösteriyor. KITE'nin tanısıyla aynı yön.
2. **En büyük yayımlanmış top-1 kazançları sızıntılı.** PDBbind ya da CrossDocked ile eğitilmiş yeniden skorlayıcılar (GNINA 1.3, RMSD-Pred, RTMScore, KarmaDock, DiffDock ailesi, cofolding modelleri) dışarıda kalır; DiffDock için PoseBusters test vakalarının yaklaşık üçte ikisinde yakın komşu eğitim sızıntısı raporlandı (Jain, Cleves, Walters, arXiv 2412.02889, hakemsiz).
3. **Gerilim tanımı düzeltmesi (tasarımı etkiler).** `DESIGN_B` bölüm 4'teki tanım (poz enerjisi eksi aynı pozdan başlayan yerel küçültmenin enerjisi) yüksek enerjili bir torsiyon havzasının dibindeki pozu sıfır gerilimli sayar. Literatürdeki tanım (Gu ve ark. JCIM 2021, 10.1021/acs.jcim.1c00368; Jain ve ark. J Med Chem 2023, 10.1021/acs.jmedchem.2c01744; StrainRelief, JCIM 2025, 10.1021/acs.jcim.5c00586) küresel gerilimdir: hafifçe gevşetilmiş pozun enerjisi eksi serbest ligandın konformer topluluğundaki en düşük enerji. Aynı ligandın pozlarını sıralarken referans sabittir, yani bilgi taşıyan nicelik gevşetilmiş poz enerjisidir.
4. **MMFF94'ten daha doğru enerji modeli var, ama doğrudan karşılaştırma yok.** AIMNet2 (Anstine, Zubatyuk, Isayev, Chem Sci 2025, 10.1039/d4sc08572h; açık erişim; MIT lisansı) yalnız küçük molekül kuantum verisiyle eğitilmiş, yüklü molekülleri ve H C N O F P S Cl Br I elementlerinin hepsini kapsıyor; TorsionNet500 ortalama mutlak hatası 0,32 kcal/mol (GFN2-xTB 0,73; ANI-2x 1,30), Wiggle150'de (JCTC 2025, 10.1021/acs.jctc.5c00015) potansiyeller içinde en sağlam. Ancak 2023 sonrası hiçbir üst düzey çalışma bu modelleri ilaç benzeri konformer enerjilerinde MMFF94 ile doğrudan karşılaştırmıyor; "MMFF94'ten iyi" iddiası dolaylıdır. MACE-OFF (JACS 2025, 10.1021/jacs.4c07099) yalnız yüksüz moleküller ve ticari olmayan lisansla; OMol25 ile eğitilen modeller (UMA vb.) PDB cepleri içerdiği için sızıntı riski taşır; ANI-2x yüksüz ve P, Br, I içermez.
5. **Açık kuvvet alanları.** OpenFF Sage 2.x (JCTC 2023, 10.1021/acs.jctc.3c00039; 2.3, JCTC 2026, 10.1021/acs.jctc.6c00169) parametreleri tamamen açık, ama yayımlanmış ölçütlerde MMFF94'le karşılaştırılmamış; espaloma-0.3 (Chem Sci 2024, 10.1039/d4sc00690a) ve Grappa (Chem Sci 2025, 10.1039/d4sc05465b) ağır kurulum ister. Gerilim için AIMNet2'nin gerisinde.
6. **Torsiyon terimi.** Sybyl atom tiplemesi için hakemli bir algılama algoritması yok (Tripos mol2 belgesi yalnız tip adlarını verir); Tripos yolu `SOURCE_GAP` ile kalır. Açık ve hakemli alternatif: RDKit ETKDG'nin CSD'den türetilmiş torsiyon potansiyelleri (Riniker ve Landrum, JCIM 2015, 10.1021/acs.jcim.5b00654; Wang ve ark., JCIM 2020, 10.1021/acs.jcim.0c00025; BSD lisansı; işlevsel biçim ve dosya yeri doğrulanmadı). Torsion Library 2022 (Penner ve ark., JCIM 2022, 10.1021/acs.jcim.2c00043) histogramları SI'da, lisansı belirsiz. Bilgi tabanlı torsiyonun poz başarısına etkisine dair tek sayı hakemsiz (CCDC blogu: GOLD'da Astex top-1 %63,4'ten %68,8'e); Tosstorff ve Kuhn (JCIM 2025, 10.1021/acs.jcim.5c00893) CSD torsiyon gerilimi ve etkileşim tercihleriyle Vina pozlarını yeniden skorlayarak deneysel pozun bulunmasını "anlamlı olarak" iyileştirdiğini bildiriyor (ücretli; sayılar alınamadı).
7. **Elektrostatik boşluğu kapatılabilir.** AutoDock'un perdelenmiş Coulomb terimi Mehler ve Solmajer'in (Protein Eng 1991, 10.1093/protein/4.8.903) uzaklığa bağlı dielektriğidir; AutoDock3 makalesi (Morris ve ark., J Comput Chem 1998) terimi ve ağırlığını verir. Sabitlerin (A, λ, k, ε0) hakemli kaynakta basılı olup olmadığı doğrulanamadı; AutoDock 3.0.5 kullanıcı kılavuzunda var (hakemsiz). Mehler ve Solmajer 1991 PDF'i alınırsa doğrulanır.
8. **Önerilmeyenler.** MM/GBSA ile yeniden skorlama: DNA ve RNA çalışmalarında top-1 poz seçiminde PLANTS'i geçemedi, maliyetli. DFTB/PM7 yeniden skorlama (J Phys Chem B 2024): dakikalar ile saatler, dış kuantum kodu. PDB'den türetilmiş etkileşim istatistikleri (Tosstorff ve Kuhn 2025'in etkileşim kısmı, GPDOCK): PoseBusters vakaları istatistiğe girmiş olabilir, düşük ama sıfır olmayan sızıntı riski. Halojen bağı için 2023 sonrası tam tanımlı terim bulunamadı (en iyi seçenek VinaXB, J Cheminform 2016).

## 2. `DESIGN_B` için önerilen değişiklikler (kullanıcı onayına)

1. **Gerilim tanımı:** `strain = E(hafif gevşetilmiş poz) - min E(serbest ligandın N gevşetilmiş konformeri)`; N, gevşetme adımı ve konformer üretimi (RDKit ETKDG, tohum sabit) planda sabitlenir. Eski tanım yalnız bozulma denetimi olarak kalabilir ya da çıkarılır.
2. **Enerji modeli seçeneği:** gerilim için MMFF94'ün yanında AIMNet2. `~/kite_wsl` ortamına `aimnet` ve CPU PyTorch kurulumu gerekir (sabit sürüm, kullanıcı onayı); süre B2'de sınanır.
3. **Torsiyon alternatifi:** Tripos'un yanında ETKDG CSD torsiyon potansiyelleri (RDKit içinde; yeni paket yok).
4. **Elektrostatik:** Mehler ve Solmajer 1991 ve Morris 1998 PDF'leri alınır ve sabitler hakemli kaynakta doğrulanırsa V6 menüye geri döner; doğrulanamazsa dışarıda kalır.
5. **Menü (en çok 12):** V0 ila V5, V7 ila V9 (9 değişken) artı V6 (koşullu), V10 = V3'te torsiyon ETKDG, V11 = V9'da gerilim AIMNet2. Seçim kuralı aynı.

## 3. Gereken yeni kaynaklar (önerilen dosya adlarıyla)

- `anstine2025_aimnet2_chemsci.pdf` (açık erişim, 10.1039/d4sc08572h)
- `riniker2015_etkdg_jcim.pdf` (10.1021/acs.jcim.5b00654) ve `wang2020_etkdg_rings_jcim.pdf` (10.1021/acs.jcim.0c00025)
- `gu2021_ligand_strain_jcim.pdf` (açık erişim PMC8501943, 10.1021/acs.jcim.1c00368)
- Koşullu (elektrostatik): `mehler1991_dielectric_proteng.pdf` (10.1093/protein/4.8.903) ve `morris1998_autodock3_jcc.pdf`
- İsteğe bağlı (bağlam): `tosstorff2025_csd_pdb_docking_jcim.pdf` (10.1021/acs.jcim.5c00893)

## 4. Sınırlar

- Tarama bir günlük ve hızlıdır; sistematik derleme değildir. Bazı yayıncı sayfaları erişimi reddetti; o kaynakların sayıları PubMed özetlerinden.
- Yayımlanmış kazançların hiçbiri KITE ile aynı motor ve ölçütte değildir; hepsi `tune` kümesinde sınanacak hipotezlerdir.
