# PB'ye duyarlı seçim: sonuç (22.11.2026)

Ön kayıt: `ONKAYIT.md` (PoseBusters hesaplanmadan önce yazıldı ve itildi: a33e528). Kullanıcı kararı: "PB'ye duyarlı seçim".
Tanı çalışmasıdır; yeni kural benimsenmedi, KITE2 ve Apex yapılandırması değişmedi. Yeni docking, GPU ve indirme yok; KITE3 klasörleri salt okunur; holdout'a dokunulmadı; dev bakış sayacı 1/12.

Veri: Apex 4 motorlu havuzu, 213 vaka. Her vakada CNN sırasının ilk 10 pozu için PoseBusters 0.6.5 (`kite2.eval.PBChecker`, `config="dock"`) hesaplandı: 2.130 poz, 5 dk 10 sn CPU, hata 0. RMSD'ler seçim farkı tanısından (`20261122T1803Z_apex_secim_farki/havuz.json.gz`).

## Sonuç: ön kayıtlı eşik sağlanmadı (kazanç var, kayıp yok, ama eşiğin altında)

Başarı: RMSD ≤ 2 Å **ve** PoseBusters geçerli.

| kural | başarı | kazanılan | kaybedilen | net | McNemar p |
|---|---|---|---|---|---|
| P0 birinci poz (mevcut Apex) | 131/213 (%61,5) | | | | |
| P1 ilk 10 pozda ilk PB geçerli poz | 136/213 (%63,8) | 5 | 0 | +5 | 0,0625 |
| P2 ilk 3 pozda ilk PB geçerli poz | 135/213 (%63,4) | 4 | 0 | +4 | 0,1250 |

Ön kayıtlı eşik: net ≥ +6 **ve** p < 0,025. Sağlanmadı, bu yüzden kural gereği: **dev'de görülen iyileşme yok.**

**Ön kaydın eşiğinde bir kusur (açık bildirim).** İki koşul birlikte, hiç kayıp olmayan bir sonuçta ancak 7 kazançla sağlanabilirdi: kayıpsız durumda kesin iki yönlü p = 2 × 0,5^kazanç, yani 6 kazançta p = 0,031 (> 0,025), 7 kazançta p = 0,016. Eşiği yazarken p < 0,025 için gereken kazanç sayısını (7) ayrıca hesaplayıp belirtmedim; "net ≥ 6" ile "p < 0,025" birbiriyle gergin. Sonucu buna göre değiştirmiyorum (eşik koşudan önce yazıldı ve sonuca bakılarak gevşetilmez), ama okuyucunun bilmesi gerekir: elde edilen 5/0, tek yönlü bir ipucudur ve ön kaydın kendisi bu paneli bu etki için yetersiz tasarlamıştır.

## Ne oldu (betimleyiciler)

- Birinci pozu PB geçersiz olan 10 vaka var. Bunların 7'sinde birinci poz ≤ 2 Å idi (yani PB yüzünden kaybedilen 7 vaka).
- P1 bunların **4'ünü** kurtardı (10qh, 8oxe, 8urk, 9jac) ve ek olarak 8jt3'ü kazandı: orada birinci poz 2,0132 Å ile kıl payı ıskalamıştı, 2. sıradaki PB geçerli poz 1,93 Å.
- Kurtarılamayan 3 vaka (8v2k, 8v9p, 9dri): ilk 10 pozun hiçbiri PB geçerli değil. İlk 10'da PB geçerli poz bulunmayan toplam 4 vaka var (8v1x dahil, onun birinci pozu zaten 2,03 Å).
- **Hiç kayıp yok.** P1 ve P2 birinci pozu yalnız o poz PB geçersizken değiştiriyor; değiştirdiği 6 (P2'de 5) vakanın hiçbirinde doğru bir seçimi bozmadı.
- İlk PB geçerli pozun sırası: 203 vakada 1 (yani çoğunlukla hiçbir şey değişmiyor), 5 vakada 2, 1 vakada 4-10 arası.
- Yalnız RMSD'ye bakınca (PB'siz) kurallar neredeyse aynı: P0 138, P1 139, P2 139. Kazanç RMSD'den değil, PB'den geliyor.
- PB düşme nedenleri (ilk 10 pozdaki tüm başarısızlıklar): `minimum_distance_to_protein` 49, `non-aromatic_ring_non-flatness` 40, `internal_energy` 13, `internal_steric_clash` 9. Birinci pozlarda: `minimum_distance_to_protein` 7, `non-aromatic_ring_non-flatness` 4.

## Yorum

- Etkinin tavanı yapısal olarak küçük: 213 vakanın yalnız 7'sinde PB, doğru bir birinci pozu düşürüyor. P1 bunun 4'ünü ve bir sınır vakasını geri getiriyor. Yani PB'ye duyarlı seçim ucuz ve kayıpsız görünüyor, ama Apex'in asıl darboğazını (51 vakalık gerçek seçim kaybı) çözmüyor.
- Dört vakada (8v1x, 8v2k, 8v9p, 9dri) en yüksek puanlı 10 pozun hiçbiri PB geçerli değil. Bu küçük bir sayı; CNN skorunun fiziksel geçerliliği hesaba katmadığı bilinen bir özellik, burada yalnız dört vakada belirginleşiyor.
- `non-aromatic_ring_non-flatness` 40 başarısızlıkla ikinci sırada (halka düzlemselliği bozuk). Nedeni bu çalışmada incelenmedi; havuzdaki pozların üretim aşamasıyla ilgili olabilir (varsayım).

## Sınırlar

- **Hipotez aynı panelde doğdu.** Bu fikir, seçim farkı tanısının sonucuna bakıldıktan sonra ortaya çıktı; 213 vakalık geliştirme panelinde sınandı ve bağımsız doğrulaması yok. KITE2 holdout'u ve diğer F_Bench vakaları nihai değerlendirmeyi kirletmemek için kullanılmadı. Bu sonuç bir üstünlük iddiası değildir.
- Ön kaydın karar eşiği kendi içinde gergin (yukarıda açıklandı); bu panelde 5/0 sonucu eşiği geçemezdi.
- PB penceresi ilk 10 poz; daha derin pencere sınanmadı.
- Geliştirme paneli, tek Apex koşusu.

## Sonraki adım için not (kullanıcı kararı)

PB'ye duyarlı seçim kayıpsız ve ucuz göründüğü için gerçek bir sınama istenirse **bağımsız bir panel** gerekir, ve burada dikkatli olmak gerekiyor: Apex'in 1.396 vakalık F_Bench kaydından geriye kalan 1.183 vaka, KITE2'nin dev (228) ve holdout (1.284) bölmelerinin birleşimi olan 1.512 vakalık evrenin parçasıdır; yani büyük çoğunluğu KITE2 holdout'udur. Bu vakalara bakıp kural geliştirmek, KITE2 nihai değerlendirmesini (AGENTS.md: nihai küme yalnız motor dondurulduktan sonra bir kez) dolaylı yoldan kirletir; bu yüzden önermiyorum. Seçenekler:
1. Kuralı bugünkü haliyle (P1, ilk 10 poz) **dondurmak** ve KITE2 nihai değerlendirmesi yapıldığında, o değerlendirmenin içinde önceden bildirilmiş bir ikincil analiz olarak bir kez sınamak.
2. Bu kuraldan bağımsız, KITE2 evreni dışındaki küçük paneller (örneğin DEV20; n = 20, yetersiz) ya da Apex'in başka bir yerde üretilmiş havuzları.
3. Sınamayı hiç yapmamak: etki en çok +5 ila +7 vaka (yaklaşık 2,3-3,3 puan), kayıpsız ve ucuz olduğu için ürün düzeyinde bir PB süzgeci olarak da düşünülebilir (karar kullanıcıda, KITE3 ekibinin alanı).
Her biri ayrı karar ve ayrı ön kayıt ister.

Dosyalar: `ONKAYIT.md`, `pb_ilk10.py` + `pb_ilk10_log.txt` + `pb10.json`, `analiz.py` + `analiz_cikti.txt` + `analiz.json`.
