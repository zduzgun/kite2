# KITE2 pozları Apex havuzunda, Apex'in kendi kuralıyla seçim: sonuç (22.11.2026)

Ön kayıt: `ONKAYIT_BIRLESIK_SECIM.md` (puanlama, seçim ve değerlendirmeden önce yazıldı ve itildi: f234ce8). Kullanıcı kararı: "Evet, ön kayıtla koş".
Yeni docking yok, GPU yok; kural, eşik, aday ve dev bakış sayacı (1/12) değişmedi; holdout'a ve KITE3 klasörlerine yazma yok.
Üst sınır analizi `SONUC.md`'dedir (kapsam en çok +5/+7 vaka).

## Yürütme

1. `puanla.py`: Apex ürün ikilisiyle (`linux-x86_64/kite3 score-reference`) 213 vakada KITE2 pozları (tohum başına 209 ile 211 vaka, ≤ 10 poz) puanlandı; kristal ligand okunmadı. 4 dk 51 sn, CPU.
2. `sec.py`: V1 ve V2 kontrolleri, sonra **dondurulmuş** seçimler `secimler.json` (SHA256 `883153e831769723a22d2734b28509628a2101dbe2da31fdb1616c72d203ea2b`, `secimler_sha256.txt`).
3. `degerlendir.py`: SHA256 doğrulandıktan sonra kristal ligand okundu; tek değerlendirici (`kite2.eval`: `mapped_rmsd`, `PBChecker`).

Panel: KITE2 dev 228 vakanın Apex kaydı olan 213'ü. Başarı: RMSD ≤ 2 Å ve PB geçerli.

## Doğrulama kontrolleri (ön kayıt)

- **V1 ikili uyumu geçti:** 213 Apex birinci pozu yeniden puanlandı; ortalama skor farkı en çok 5,2e-7 (≤ 1e-6), tek tek model skoru farkı en çok 1,4e-6 (float32 yuvarlama düzeyi). Apex birinci poz arşivde 213/213 vakada en yüksek skorlu poz.
- **V2 hidrojen duyarlılığı küçük:** hidrojensiz puanlamada fark ortalama -0,0007, ortanca 0, mutlak 90. yüzdelik 0,0048, en büyük 0,0686; |fark| > 0,02 olan poz 7/213.
- **V3 çerçeve ve değerlendirici uyumu tam:** Apex birinci pozu için KITE2 değerlendiricisinin RMSD'si ile Apex `per-case.csv` `top` değeri arasındaki fark 0,0000 Å (en büyük 0,000 Å); ≤ 2 Å kararı 213/213, PB kararı 213/213 uyuşuyor. Apex birinci poz başarısı üç değerlendirmede de 131/213 (%61,5).
- Ön kayıt boşluğu (değerlendirmeden önce, sonuca bakmadan çözüldü): Apex pozu hidrojenli, KITE2 pozu ağır atomlu; PB için birincil Apex birinci pozu arşivdeki gibi, duyarlılık olarak hidrojensiz değerlendirildi. İkisi de 131/213 verdi, sonuç değişmedi.

## Sonuç: gösterilmiş bir fark yok

Birinci poz başarısı (≤ 2 Å ve PB), eşleşik 213 vaka, Apex birinci poz 131/213:

| KITE2 tohumu | birleşik seçim | kazanılan | kaybedilen | net | McNemar p (iki yönlü kesin) | KITE2 pozu seçilen vaka (doğru) |
|---|---|---|---|---|---|---|
| 20261201 (birincil) | 133/213 (%62,4) | 3 | 1 | +2 | 0,625 | 19 (15) |
| 20261202 | 132/213 (%62,0) | 2 | 1 | +1 | 1,000 | 18 (12) |
| 20261203 | 131/213 (%61,5) | 1 | 1 | 0 | 1,000 | 22 (14) |

- Ön kaydın kuralı: "Birleşik seçim Apex'ten iyidir" ancak tohum 20261201'de net kazanç > 0 ve p < 0,05 ve diğer iki tohumda da net kazanç > 0 olursa yazılır. Burada p = 0,625 ve üçüncü tohumda net 0: **iyidir denemez. Kötüdür de denemez** (net kayıp yok). Karar: **gösterilmiş fark yok.**
- Birleşik seçim KITE2 pozunu 18 ile 22 vakada seçti; bu vakaların çoğunda Apex birinci pozu da doğruydu (iki poz da doğru: 12, 10, 13 vaka) ya da ikisi de yanlıştı (3, 5, 7 vaka). Gerçek değişim yalnız birkaç vakada: kazanılan 3/2/1, kaybedilen 1/1/1 (kaybedilen vakalar: 9h0g iki tohumda, 8v6p bir tohumda).
- Üst sınır analizindeki kapsam kazancı (Apex havuzunda doğru poz olmayıp KITE2'de olan +7/+5/+5 vaka) seçimde +3/+2/+1 kazanılan vakaya dönüştü; her tohumda 1 vaka da kaybedildi (net +2/+1/0).

## İkincil analizler (ön kaydın tanımıyla)

- **S1: aynı CNN KITE2 havuzunu daha iyi mi sıralıyor? Hayır, eğilim tersi.** KITE2'nin kendi seçimi (ChemPLP) 111 / 110 / 110 başarı, aynı KITE2 havuzunda üç CNN ortalamasıyla seçim 102 / 103 / 101 (kazanılan 10/13/11, kaybedilen 19/20/20; p = 0,136 / 0,296 / 0,150). Her tohumda ChemPLP seçimi daha iyi; tek tek anlamlı değil ama yön tutarlı. Yani Apex'in CNN kuralı KITE2 pozlarını, KITE2'nin kendi seçicisinden kötü seçiyor.
- **S2: duyarlılık, KITE2 skorlarını ±0,02 kaydırınca:** +0,02 ile net +3 / -1 / -1 (KITE2 pozu seçilen vaka 54 / 66 / 53), -0,02 ile net 0 / 0 / 0 (4 / 8 / 12). Hiçbiri anlamlı değil ve ana sonucun yönü (net +2/+1/0) kayma ile değişiyor: ön kayıt gereği **ana sonuç "duyarlı" diye işaretlenir**. KITE2 pozlarının skoru Apex birinci pozundan yalnız küçük farkla ayrıldığı vakalar çok (kayma 4-12 vakadan 53-66 vakaya çıkarıyor); seçim bu yakın skorlara dayanıyor.

## Yorum

- KITE2 pozlarını Apex havuzuna eklemek, Apex'in kendi seçim kuralıyla birinci poz başarısını gözle görülür değiştirmiyor (131 → 133 / 132 / 131, net +2 / +1 / 0, anlamlı değil). Havuz kapsamı birkaç vaka artsa da, seçim bu pozları güvenle birinci seçemiyor.
- Apex'in asıl kaybı seçimde (havuzda doğru poz var ama birinci değil: 58 vaka); KITE2 pozları bu sorunu çözmüyor, kapsamı yalnız marjinal artırıyor.
- KITE2'nin CNN ile sıralanması ChemPLP seçiminden kötü olduğu için, KITE2 pozlarının Apex'in CNN'iyle yarışması dezavantajlı. Başka bir hakem (örn. KITE2 ChemPLP skoru ile CNN'in birleşimi ya da minimizasyonlu Eq. 3) denenebilir; bu yeni bir sınama olur, ön kayıt ve ayrı bir test verisi ister (aynı 213 vakada ayar yapmak dev'e uydurmak olur).

## Sınırlar

- Dev paneli (bağımsız test değil); Apex tarafında F_Bench tabanlı mod seçimi geçmişi, KITE2 tarafında dev'de ayar geçmişi var.
- Apex tek koşu; KITE2 tarafı üç örnekleme tohumu (tekrar ölçümü, bağımsız örnek değil). 213 vakada ±1-3 vakalık farklar gürültü içindedir.
- KITE2 pozları hidrojensiz puanlandı; V2 küçük bir etki gösterdi ama S2'deki duyarlılık ana sonucun yönünü değiştirdi, bu yüzden sonuç "kesin sıfır" değil "gösterilmiş fark yok".
- Üstünlük iddiası yazılmaz (AGENTS.md); fark eşleşik sayılarla verilir.

Dosyalar: `ONKAYIT_BIRLESIK_SECIM.md`, `puanla.py` + `puanla_log.txt` + `puanlar.json`, `sec.py` + `sec_cikti.txt` + `secimler.json` + `secimler_sha256.txt`, `degerlendir.py` + `degerlendir_cikti.txt` + `degerlendirme.json`.
