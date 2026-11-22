# Seçim farkı tanısı: Apex havuzunda doğru poz var ama birinci seçilmiyor (22.11.2026)

Ön kayıt: `ONKAYIT.md` (RMSD'ler hesaplanmadan ve kurallar sınanmadan önce yazıldı ve itildi: 28c113c). Kullanıcı kararı: "Seçim farkını araştır".
Tanı çalışmasıdır; yeni kural benimsenmedi, KITE2 ve Apex yapılandırması değişmedi. GPU, yeni docking ve indirme yok; KITE3 klasörleri salt okunur; holdout'a dokunulmadı; dev bakış sayacı 1/12.

Veri: Apex 4 motorlu havuzu (KITE3 + QVina2 + GNINA + KITE-GA), KITE2 dev 228 vakanın Apex kaydı olan 213'ü, toplam 28.447 poz. Havuzun her pozu KITE2 değerlendiricisiyle (`mapped_rmsd`) kristale göre ölçüldü (`havuz_rmsd.py`, 48 sn). Başarı: RMSD ≤ 2 Å; PB tanı için kullanılmadı.

## Bulgular (araç `analiz.py`, çıktı `analiz_cikti.txt`)

**58 vakalık kaybın bileşimi.** Önceki sayı (havuzda doğru poz 189, birinci poz ≤ 2 Å ve PB 131: fark 58) iki parçadan oluşuyor:
- 51 vaka gerçek seçim kaybı: birinci poz > 2 Å (R0 birinci poz ≤ 2 Å: 138/213, %64,8).
- 7 vaka PB kaybı: birinci poz ≤ 2 Å ama PoseBusters geçersiz (138 eksi 131).
- Havuzda hiç doğru poz olmayan 24 vaka ayrı (kapsam kaybı).

**A1 kayıp anatomisi (51 seçim kaybı):**
- Yanlış seçilen poz çoğunlukla ıskaya yakın: 25 vakada 2 ile 3 Å, 16 vakada 3 ile 5 Å, 10 vakada ≥ 5 Å.
- En iyi doğru pozun CNN sırası düşük: ortanca 4 (1. çeyrek 2, 3. çeyrek 9). Sıra 2 olan 16 vaka, sıra ≤ 3: 24, ≤ 5: 34, ≤ 10: 41, > 10 yalnız 10 vaka.
- Skor farkı (birinci eksi en iyi doğru poz) küçük: ortanca 0,037; 28 vakada < 0,05, 36 vakada < 0,1, yalnız 4 vakada > 0,3. Yani çoğu hata CNN skorunun gürültü düzeyinde: iki poz neredeyse eşit puanlanıyor.
- Havuzda ortalama az doğru poz var: doğru poz sayısı ortanca 7, havuzun ortanca %5,3'ü. Doğruyu bulmak bir iğne arama işi.
- Motor: R0'ın birinci seçtiği poz KITE3 motorundan olduğunda (havuzda doğru poz olan 39 vakada) 16'sı (%41) yanlış; GNINA %24, KITE-GA %24, QVina2 %22. En iyi doğru pozun motoru GNINA 21, KITE3 15, KITE-GA 10, QVina2 5.

**A2 sırayla başarı (CNN sırası, ≤ 2 Å):** k = 1: 138/213 (%64,8); k = 2: 154 (%72,3); k = 3: 162 (%76,1); k = 5: 172 (%80,8); k = 10: 179 (%84,0). Havuzun tavanı 189 (%88,7). İlk üç pozu sunmak başarıyı yaklaşık 11 puan artırır (rapor biçimi, seçim iyileştirmesi değil).

**A3 tek sinyal kuralları (R0'a göre eşleşik, Bonferroni eşiği 0,0083, ön kayıtlı eşik: net ≥ +6 ve p < 0,0083):**

| kural | başarı | kazanılan | kaybedilen | net | p |
|---|---|---|---|---|---|
| R0 üç CNN ortalaması (mevcut) | 138 | | | | |
| R1 `dense_1_3` | 127 | 11 | 22 | -11 | 0,080 |
| R2 `dense_1_3_PT_KD_3` | 135 | 12 | 15 | -3 | 0,701 |
| R3 `crossdock_default2018_KD_4` | 119 | 7 | 26 | -19 | 0,0013 |
| R4 üç modelin en küçüğü | 135 | 4 | 7 | -3 | 0,549 |
| R5 yoğunluk bandı (≥ %90 skor, en çok komşu) | 125 | 17 | 30 | -13 | 0,079 |
| R6 saf yoğunluk | 74 | 15 | 79 | -64 | < 0,0001 |

Hiçbir kural eşiği sağlamadı ve hiçbiri R0'dan iyi değil: **dev'de bu kurallarla görülen iyileşme yok.** Model topluluğu tek modelden iyi (R0 138, en iyi tek model 135). Yoğunluk kuralları kötü: yanlış pozlar da birbirine yakın kümeleniyor (özellikle KITE3 havuzu çok sayıda yakın poz üretiyor).

**A4 katmanlama:** seçim kaybı ligand esnekliğine bağlı değil: burulma ≤ 7 / 8-12 / > 12 üçte birlerinde havuzda doğru poz olan vakaların %29 / %25 / %27'si kaybedildi.

**Ek: KITE2 tarafı (aynı 213 vaka, ≤ 2 Å, PB'siz):** KITE2 havuzunda doğru poz 140 / 138 / 133, KITE2 birinci poz doğru 115 / 114 / 113, seçim kaybı 25 / 24 / 20 (KITE2 havuzunun %15-18'i; Apex'te %27). KITE2'nin ChemPLP seçicisi, havuzu daha küçük (≤ 10 poz) olduğu için oransal olarak daha az kaybediyor.

## Yorum

- Seçim kaybının büyük kısmı kaba hata değil, CNN skorunun ayırt edemediği yakın puanlı pozlar (51 vakanın 28'inde fark < 0,05) ve ıskaya yakın seçimler (25 vakada 2-3 Å). Yani skor işlevi daha iyi bir hakem olmadan (ya da minimizasyonla poz kalitesi sertleştirilmeden) bu kayıp azalmaz; aynı CNN sinyalinden başka bir birleşim bunu çözmedi (R1-R6).
- KITE3 motorunun pozları büyük bir havuz oluşturuyor ve birinci seçildiklerinde %41 yanlış: çok sayıda aday arasından en yüksek gürültülü skoru seçmenin bir etkisi olabilir (varsayım, sınanmadı).
- 7 vakada birinci poz ≤ 2 Å ama PB geçersiz; PB'ye duyarlı bir seçim (ilk PB geçerli poz) bu 7 vakayı geri getirebilir (üst sınır +7 vaka, yaklaşık 3,3 puan). Ön kayıtlı kural kümesinde yoktu; sonuca bakıldıktan sonra fark edildi, bu nedenle yalnız bir aday yön olarak anılır, ayrı ön kayıtla sınanmalıdır.
- Önceden bilinen ve DEV20'de görülen yön (Matcha Eq. 3: GNINA minimizasyonu ve CNN afinite terimleri; Apex 12 -> 14 / 20) bu panelde sınanmadı; maliyeti yaklaşık 4 saat CPU (kompleks başına 69 sn, dizüstü 4 süreç) olur.

## Sınırlar

- Dev paneli (bağımsız test değil), tek Apex koşusu; Apex mod seçimi geçmişi ve KITE2 dev ayarı var. Ön kayıt gereği görülen iyileşme olsaydı hipotez sayılırdı; hiçbiri görülmedi.
- Tanı RMSD temelli (PB'siz); 3 vakada atom sırası tutarsız olduğundan yoğunluk kuralları R0'a düştü.
- Yoğunluk RMSD'si simetri düzeltmesiz.
- Kayıp anatomisi betimleyicileri 51 vakalık küçük bir kümeden.

## Önerilen sonraki adımlar (kullanıcı kararı)

1. **PB'ye duyarlı seçim (ucuz):** her vakada CNN sırasının ilk PB geçerli pozunu seçmek; ön kayıtla, 213 vakada üst sınır +7. Maliyet: üst 10 poz için PB (yaklaşık 2.100 PB çağrısı, dakikalar-onlarca dakika CPU).
2. **Eq. 3 (GNINA minimizasyonu) 213 vakada:** DEV20'deki 12 -> 14/20 ipucunu n = 213'te sınamak; ön kayıt şart, yaklaşık 4 saat CPU, GPU yok; Matcha katsayıları Matcha yazarlarınındır (CC BY-NC, araştırma kullanımı).
3. **İlk üç pozu sunmak (rapor biçimi):** %76 (k = 3), karar kullanıcıda; seçim iyileştirmesi sayılmaz.
4. Bağımsız doğrulama paneli yok: KITE2 holdout'u ve ötekiler nihai değerlendirmeyi kirletmemek için kullanılmaz; yeni kural bulunursa bu bir sınırdır.

Dosyalar: `ONKAYIT.md`, `havuz_rmsd.py` + `havuz_rmsd_log.txt` + `havuz.json.gz`, `analiz.py` + `analiz_cikti.txt` + `analiz.json`.
