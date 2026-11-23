# Üretim farkı tanısı: KITE2 örneklerinde doğru poz neden çoğu vakada yok? Sonuç (23.11.2026)

Ön kayıt: `ONKAYIT.md` (analizden önce yazıldı ve itildi: 35edc29). Kullanıcı kararı: "Üretim farkına bak".
Tanı çalışmasıdır; yeni kural ya da aday yok. Yeni docking, GPU ve indirme yok; kayıtlı sonuçlar okundu. Kural, eşik, aday ve dev bakış sayacı (1/12) değişmedi; holdout'a dokunulmadı; KITE3 klasörleri salt okunur.
Panel: KITE2 dev 228'in girdili ve Apex kaydı olan 213 vakası (araç `uretim_farki.py`, çıktı `uretim_farki_cikti.txt`).

## G1 kapsam eğrisi: daha çok örnek kapsamı artırıyor, ama azalan getiriyle

- **Ham Boltz örnekleri (tohum 1)**, rastgele k örnek için beklenen kapsam (≤ 2 Å poz içeren vaka oranı): k = 1: %39,4; 2: %47,7; 3: %52,4; 5: %58,0; 8: %63,1; 10: %65,7. Eğri 10'da hâlâ yükseliyor (son örnek +1,2 puan).
- **Cilalı havuz:** tek tohum (10 poz) 140 / 138 / 133 vaka (%62,4-65,7, ortalama %64,3); iki tohum birleşimi (20 poz) ortalama %71,5; üç tohum birleşimi (30 poz) **%74,6** (159/213).
- 30 poz eksi tek tohum ortalaması: **+10,3 puan** (ön kayıtlı eşik ≥ 5 puan: sağlandı, "daha çok örnek kapsamı artırıyor"). İlk üçlü artış +7,2, ikinci +3,1: getiri azalıyor.
- Dikkat: kapsam, birinci pozun doğruluğu değildir. Önceki tarama (60 vakalık ayar kümesi, `sweep_summary_stage3b`) örnek sayısını 10'dan 15'e çıkarınca birinci poz başarısı artmadı (0,533 karşı 0,450, geniş belirsizlik) ve ortanca tahmin süresi 26,4 sn'den 31,4 sn'ye çıktı. Sonradan eklenen G6 (aşağıda) üç tohumun 30 pozunu ChemPLP ile seçince birinci poz başarısının arttığını gösteriyor.

## G2 kalıcı başarısızlık

- 30 cilalı pozdan hiçbiri ≤ 2 Å olmayan vaka: **54/213 (%25,4)**. En iyi pozun RMSD'si: 2-3 Å yakın ıska **30**, 3-5 Å 19, ≥ 5 Å 3, poz yok 2. Yani kalıcı başarısızlıkların yarıdan fazlası eşiğin hemen dışında.
- Tohum 1'de ham örnek ile cilalı havuz kapsamı birebir aynı (ham ≤ 2 Å olup cilalıda olmayan 0, tersi 0): ChemPLP cilası kapsamı ne artırıyor ne azaltıyor; boşluk Boltz örneklerinin kendisinden geliyor.

## G3 kalıcı başarısızlıkların özellikleri

- Katman: similar 6/39 (%15), known_target_new_ligand 21/81 (%26), new_target 27/93 (%29): yenilik arttıkça başarısızlık artıyor.
- Ligand: ağır atom ortanca 31 (çeyrekler 26-36), diğer vakalarda 27 (21-32); burulma ortanca 9,5 ve 10 (fark yok). Biraz daha büyük ligandlar, esnekliğe bağlı değil.
- Apex havuzu kalıcı başarısızlıkların 37/54'ünü (%69), diğer 159 vakanın 152'sini (%96) kapsıyor: KITE2'nin zorlandığı vakaların çoğu Apex için o kadar zor değil.

## G4 örnek çeşitliliği (10 pozun 2 Å'da kümelenmesi)

- Küme sayısı ortanca 3 (çeyrekler 2-6); vaka x tohum gözlemlerinin %25'inde (155/630) 10 poz tek kümeye çöküyor.
- **Çökmüş örnekler çoğunlukla doğru, dağınık örnekler çoğunlukla yanlış:** tohum içinde ≤ 2 Å poz olan gözlem oranı küme 1-2'de %86, 3-4'te %77, 5-6'da %44, 7-10'da %30. Kalıcı başarısızlıklarda ortanca küme sayısı **6** (yalnız %21'i ≤ 3 küme).
- Ön kayıtlı kuralın birinci kolu ("ortanca küme < 4") tetiklendi, ikinci kolu (başarısızların ≥ %50'si ≤ 3 kümede) tetiklenmedi (%21). **Bunu "çeşitlilik sorunu" diye yorumlamıyorum:** ortancanın düşük olması kolay vakaların tek kümeye çökmesinden geliyor (iyi bir şey), başarısız vakalar ise tersine çeşitli ve yanlış. Yani sorun örneklerin birbirine çok benzemesi değil, çeşitli örneklerin hiçbirinin doğru olmaması. Bu, ön kayıtlı kuralın birinci kolunun kötü seçilmiş olduğunu da gösterir.
- Tohum içinde en az bir isabet olan 411 gözlemde poz başına doğru oran ortanca 0,67 (çeyrekler 0,30-1,00); 54 gözlemde isabet tek (≤ %10): daha çok örneğin yardım edebileceği "az isabetli" vakalar.

## G5 Apex ve KITE2'nin ikisinin de kapsamadığı vakalar

- Apex havuzunda ≤ 2 Å poz olmayan 24, KITE2 üç tohumda olmayan 54; **ikisinde de olmayan 17**; yalnız KITE2'nin kapsadığı 7, yalnız Apex'in kapsadığı 37. Birleşik kapsam **196/213 (%92,0)**.
- 17 vakada KITE2'nin en iyi RMSD'si 2,35 ile 4,93 Å, Apex'in en iyisi 2,06 ile 3,53 Å. Bunların 10'unda Apex'in en iyi pozu 2,27 Å'ın altında (eşiğin hemen dışında); Eq. 3 çalışmasındaki GNINA minimizasyonu bu 17'den 4'ünü (8B5S, 8BI6, 8FRK, 9D9I) kapsama aldı.


## G6 (SONRADAN EKLENDİ, ön kayıtta yok): üç tohumun 30 pozunu ChemPLP ile seçmek (`g6_birlesik_havuz.py`, `g6_cikti.txt`)

Soru: kapsam %64'ten %75'e çıkınca birinci poz başarısı (≤ 2 Å ve PB) artıyor mu? Seçici KITE2'nin kendi ölçütü (havuzdaki en düşük ChemPLP); taban tohum 1'in kendi birinci pozu (111/213). Bu bir betimleyici ek analizdir, sonuç görüldükten sonra ve ön kayıt dışında eklendi; karar kuralına girmez.

| havuz | başarı | kazanılan | kaybedilen | net | McNemar p |
|---|---|---|---|---|---|
| tohum 1 kendi birinci poz (taban, 10 poz) | 111/213 (%52,1) | | | | |
| 20 poz (tohum 1+2) | 115/213 (%54,0) | 10 | 6 | +4 | 0,454 |
| 20 poz (tohum 1+3) | 119/213 (%55,9) | 15 | 7 | +8 | 0,134 |
| 20 poz (tohum 2+3), taban tohum 1 | 116/213 (%54,5) | 19 | 14 | +5 | 0,487 |
| **30 poz (üç tohum)** | **122/213 (%57,3)** | **18** | **7** | **+11** | **0,043** |

- Havuz büyüdükçe birinci poz başarısı artıyor: 10 poz 110-111, 20 poz 115-119, 30 poz 122 (üç tohumun kendi birinci pozu 111 / 110 / 110). 30 pozda kazanç yaklaşık +5 puan.
- Tek tohumda ortalama seçim kaybı 26,7 vaka; 30 pozda 37 vaka (kapsam 159, birinci poz 122). Seçim kaybı mutlak olarak artıyor ama kapsam daha hızlı artıyor.
- Uyarılar: ön kayıtsız, dev paneli, tek karşılaştırma p = 0,043 (çoklu bakışla düzeltilmemiş); üç tohum bağımsız örnek değil (aynı vakalar). Tohum birleştirmek tek çağrıda n = 30 ile aynı olmayabilir (aynı tohumdaki örnekler arası bağımlılık, kümelenme, süre). Bu nedenle kanıt değil, sınanması gereken bir ipucudur.
- Süre: önceki tarama (50 adımlı yapılandırmada n = 10 -> 15) ortanca tahmin süresini 26,4 -> 31,4 sn yaptı (örnek başına yaklaşık +1 sn; paralel örnek sayısı 5). `kite2_v1` 30 adımlıdır (örnek başına maliyet daha az olmalı). n = 30 için kaba tahmin: ortanca toplam süre 26,5 sn'den 40-45 sn civarına çıkar (ölçülmedi, tahmin); tasarım hedefi (ortanca 30 sn altı) aşılır. Hız ve doğruluk takası kullanıcı kararıdır.

## Yorum

- Üç kat örnek (30 poz) kapsamı %64'ten %75'e çıkarıyor (+10 puan; ikinci tohum +7, üçüncü +3, azalan getiri) ve sonradan eklenen G6'ya göre ChemPLP ile seçilen birinci pozu da %52'den %57'ye (+11 vaka, p = 0,043, ön kayıtsız) artırıyor. Yani "daha çok örnek" bu motor için işe yarayan, ama azalan getirili ve süre maliyetli bir yön; doğrudan sınanması gerekir.
- Kalıcı başarısızlıkların yarıdan fazlası 2-3 Å yakın ıska (30/54); iki motorun ikisinin de kaçırdığı 17 vakanın büyük kısmı da eşiğin hemen dışında. Yerel rafinasyon (minimizasyon) kapsam eşiğinde işe yarayabilir ama etkisi küçük görüldü (Apex havuzunda 189 -> 193).
- Başarısızlık örnek çökmesinden değil, çeşitli örneklerin hiçbirinin doğru olmamasından geliyor; zorluk yeni hedeflerde (%29) ve biraz daha büyük ligandlarda yoğun. Bu, modelin eğitim dağılımına yakın olmayan vakalarda doğru bağlanma modunu hiç üretememesiyle tutarlı (varsayım, sınanmadı).
- KITE2 ve Apex birbirini tamamlıyor (birleşik kapsam %92), ama bu kapsamı birinci pozlara çevirmek yine seçim sorununa dönüyor (önceki çalışmalar: birleşik seçim ve Eq. 3 fark göstermedi).

## Sınırlar

- Dev paneli (bağımsız test değil); tek KITE2 yapılandırması; ham örnek verisi yalnız tohum 1.
- Cilalı havuz örnek başına yalnız en iyi ChemPLP adayını tutar (alt sınır).
- Küme sayısı simetri düzeltmesiz RMSD ile (simetrik ligandlarda fazla çıkabilir).
- Önceki n = 15 taraması 60 vakalık ayar kümesinde, geniş belirsizlikle; 30 pozluk birinci poz başarısı doğrudan ölçülmedi.

## Önerilen sonraki adımlar (hepsi ayrı karar ve ön kayıt ister)

1. **Doğrudan n = 20 / 30 sınaması (ön kayıtlı, GPU):** `kite2_v1` yapılandırmasında `diffusion_samples` 20 ve 30 ile dev'de gerçek koşu (tek çağrı), ortanca süre ve birinci poz başarısıyla; G6'daki ipucunu (+5 puan, p = 0,043) ve süre maliyetini (ortanca 40-45 sn tahmini) ölçmek. Yeni bir motor varyantı olacağından ADR, dondurulmuş protokol ve ayrı karar ister (dev bakış sayacı Plan 5 pilotuna ait, yeni bir varyant ayrı kapı gerektirir). TRUBA GPU ya da MN5 ACC kullanılabilir.
2. **Yakın ıska rafinasyonu:** 2-3 Å kalıcı başarısızlıkların (30 vaka) yerel rafinasyonla eşiğe inip inmediğini sınamak (Apex pozlarındaki GNINA minimizasyonu gibi, KITE2 pozları için; TRUBA CPU yeterli).
3. **İlk üç pozu sunmak** ve `kite2_v1` protokolünü dondurmak seçenekleri açık.

Dosyalar: `ONKAYIT.md`, `uretim_farki.py`, `uretim_farki_cikti.txt`, `g6_birlesik_havuz.py`, `g6_cikti.txt`.
