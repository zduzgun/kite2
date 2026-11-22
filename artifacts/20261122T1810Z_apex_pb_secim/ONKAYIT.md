# PB'ye duyarlı seçim: ön kayıt (22.11.2026)

Bu belge PoseBusters hesaplanmadan ve kurallar sınanmadan ÖNCE yazıldı ve itildi. Kullanıcı kararı: "PB'ye duyarlı seçim".
Tanı ve hipotez sınamasıdır; yeni kural benimsenmez, KITE2 ve Apex yapılandırması değişmez. Yeni docking, GPU ve indirme yok; KITE3 klasörleri salt okunur, çıktı yalnız bu klasöre yazılır; holdout vakalarına dokunulmaz; dev bakış sayacı 1/12.

## Soru ve kaynağı

Seçim farkı tanısında (`artifacts/20261122T1803Z_apex_secim_farki/SONUC.md`) 213 vakada şu görüldü: Apex'in birinci pozu 138 vakada ≤ 2 Å, ama bunların 7'sinde PoseBusters geçersiz; başarı (≤ 2 Å ve PB) 131/213. Soru: CNN sırasında **ilk PoseBusters geçerli pozu** seçmek başarıyı artırır mı?

**Önemli uyarı (dürüstlük notu):** bu fikir ilk tanının sonucuna bakıldıktan sonra doğdu; o çalışmanın ön kayıtlı kural kümesinde yoktu. Bu yüzden burada bulunacak her kazanç, aynı 213 vakalık geliştirme panelinde doğmuş bir hipotezdir ve bağımsız doğrulama bu oturumda yapılmayacaktır (KITE2 holdout'u ve diğer F_Bench vakaları nihai değerlendirmeyi kirletmemek için kullanılmaz). Rapor bunu açıkça yazacak.

## Veri (salt okunur)

- Apex 4 motorlu havuzu: `KITE3_PRODUCT/deliveries/apex-truba-dual-fbench-20261120/results/linux/shard-*.tar.gz` (`cases/<id>/poses.sdf`, `run.json`); alıcı `inputs/shards`.
- Poz başına RMSD ve CNN skorları: `artifacts/20261122T1803Z_apex_secim_farki/havuz.json.gz` (zaten hesaplanmış, `mapped_rmsd`).
- Panel: aynı 213 vaka. Değerlendirici: KITE2'nin `kite2.eval` (PBChecker, PoseBusters 0.6.5, `config="dock"`, karar: tüm denetimler geçerli; `mapped_rmsd`).
- PB hesaplanacak pozlar: her vakada CNN sırasının **ilk 10 pozu** (maliyet sınırı; aşağıdaki kurallar bu pencere içinde tanımlıdır).

## Kurallar (önceden sabit, parametre taraması yok)

Hepsi aynı CNN sırasını (üç model ortalaması, eşitlikte `pool_index` küçük) kullanır:

- **P0 (taban, mevcut Apex kuralı):** birinci poz. Başarı: ≤ 2 Å ve PB geçerli.
- **P1:** CNN sırasında ilk PB geçerli poz; ilk 10 pozun hiçbiri PB geçerli değilse birinci poz (P0'a düşer).
- **P2:** ilk 3 poz içinde ilk PB geçerli poz; yoksa birinci poz. (Daha tutucu pencere; P1 ile farkı pencere genişliğinin etkisini gösterir.)

Başarı ölçütü üçünde de aynı: seçilen poz ≤ 2 Å **ve** PB geçerli.

## Karar kuralı (önceden)

- P1 ya da P2 "dev'de görülen iyileşme" diye işaretlenir ancak: P0'a göre net kazanç ≥ 6 vaka **ve** kesin iki yönlü McNemar p < 0,025 (iki kural için Bonferroni: 0,05/2). Aksi halde "dev'de görülen iyileşme yok".
- Bu eşik sağlansa bile sonuç HİPOTEZDİR (yukarıdaki uyarı); "üstünlük" iddiası yazılmaz, kural benimsenmez.

## Önceden bildirilen betimleyiciler (karar kuralına girmez)

- İlk 10 pozda PB geçerli poz bulunmayan vaka sayısı; PB geçerli ilk pozun sırası dağılımı.
- P1'in kaybettiği vakalar: birinci poz doğru ve PB geçerliyken P1 başka poz seçerse (tanım gereği olamaz, çünkü birinci poz PB geçerliyse P1 onu seçer) ya da birinci poz ≤ 2 Å ve PB geçersizken P1'in seçtiği PB geçerli pozun > 2 Å olması.
- PB başarısızlık nedenleri (hangi denetim) seçilen ve atlanan pozlar için, yalnız betimleyici.
- Aynı 213 vakada KITE2 havuzu için P1 benzeri bir kuralın etkisi raporlanmaz (KITE2 `poses.sdf` zaten ChemPLP seçimiyle PB süzgecinden geçmiş adaylar içerir; karşılaştırma yanıltıcı olur).

## Sınırlar (baştan)

- Geliştirme paneli; Apex tek koşu; hipotez bu panelde doğdu, bağımsız doğrulama yok.
- PB penceresi ilk 10 poz; daha derin pencere sınanmaz (maliyet ve çoklu karşılaştırma).
- PB kararı KITE2'nin `PBChecker`'ı ile; Apex arşivindeki `pb` alanıyla uyumu seçim farkı tanısında 213/213 doğrulanmıştı (birinci poz için).

Maliyet: yalnız CPU; yaklaşık 2.130 PB çağrısı, tahmini on dakikalar düzeyinde.
