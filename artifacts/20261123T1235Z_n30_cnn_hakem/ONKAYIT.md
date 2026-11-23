# n=30 havuzunda üç CNN'li GNINA ikinci hakem sınaması: ön kayıt (23.11.2026)

Bu belge hiçbir n=30 sonucu görülmeden (P1 koşusu 228 vakanın yaklaşık 160'ında, ne birincil ne poz başına RMSD hesaplandı), CNN puanlaması, seçim ve değerlendirmeden ÖNCE yazıldı ve itildi.
Kullanıcı kararı: "Evet, ön kayıtla" (23.11.2026), "n=30 havuzunda CNN ikinci hakem testini ön kayıtla ekleyeyim mi?" sorusuna yanıt olarak.
Motor `kite2_v1` olarak kalır; bu bir ölçümdür, motoru değiştirmez. GNINA karşılaştırıcıdır ve KITE2'ye gömülmez (AGENTS.md); bir kural geçse bile motora bağlamak ayrı ADR, lisans/köken denetimi ve süre ölçümü ister. Holdout'a dokunulmaz, yeni docking ve GPU yok.

## Soru

n=30 koşusunun `poses.sdf` havuzunda son pozu ChemPLP yerine ya da ChemPLP ile birlikte üç GNINA CNN modelinin ortalamasıyla seçmek, birinci poz başarısını (RMSD ≤ 2 Å ve PoseBusters geçerli) artırır mı?

## Dayanak (sonradan değil, mevcut kayıt)

22.11.2026 birleşik seçim çalışmasının S1 ikincil sonucu: n=10 havuzunda (213 vaka, üç tohum) Apex'in üç CNN ortalamasıyla seçim 102/103/101, KITE2'nin ChemPLP seçimi 111/110/110 (CNN daha kötü). n=30 havuzu daha büyük ve daha çok yanlış poz içerir; G6'da kapsam 159/213 iken ChemPLP seçimi 122 verdi (seçim açığı yaklaşık 37 vaka). Bu çalışma, ChemPLP'nin n=30'da yetersiz kalıp kalmadığını ve CNN'in tek başına ya da birleşik işe yarayıp yaramadığını sınar. Fikir S1'in olumsuz sonucuna bakıldıktan sonra doğdu; bu, ön kayıtta açık yazılır.

## Veri

- Havuz: `~/kite2_wsl/work/20261123T0950Z_n30dev_p1_run/<ID>_20261201/poses.sdf` (P1: `kite2_v1_n30`, tohum 20261201). Kayıt 0 motorun kendi birinci pozudur (en iyi ChemPLP adayı, çakışma gidericisi uygulanmış); kayıt 1 ve sonrası diğer örneklerin ChemPLP'ye göre en iyi adayıdır (ChemPLP artan sırada, çakışma gidericisiz). Vaka başına en çok 30 kayıt. Yalnız örnek başına en iyi aday kayıtlıdır; cila ve çevirme adayları arasında CNN seçemez (sınır).
- Panel: P1'de durumu `ok` olan, Apex F_Bench kaydı bulunan vakalar (beklenen 213; geri kalan 15 vaka girdisizdir ve tüm kurallarda başarısız sayılır). Payda 228 (`splits/dev_ids.txt`); çöken, zaman aşımı, `E_NO_VALID_SAMPLE` ve girdisi olmayan görev başarısız ve paydada.
- Puanlama: Apex teslimatının ürün ikilisi (`linux-x86_64/kite3 score-reference RECEPTOR.pdb POSES.sdf CASE_ID`, KITE3 klasörleri salt okunur), alıcı aynı teslimatın `inputs/shards/*/fixtures/<id>/receptor.pdb`. Poz skoru = `dense_1_3`, `dense_1_3_PT_KD_3`, `crossdock_default2018_KD_4` skorlarının ortalaması (Apex `cnn_score` tanımı). Pozlar ağır atomlu ve olduğu gibi puanlanır (22.11 çalışmasıyla aynı). Minimizasyon yok (Eq. 3 yeniden sınanmaz; Apex havuzunda 22.11'de fark göstermedi).

## Kurallar (sonuca bakmadan sabit, ayarsız)

Kayıtlar için `i` = kayıt indeksi (0'dan), `m_i` = ortalama CNN skoru, CNN sırası = (−m_i, i) artan sıralamada 1'den başlayan konum.
- **C0 (kontrol):** kayıt 0, motorun kendi seçimi (P1 birincil sonucu).
- **C1:** en yüksek `m_i` olan kayıt (tüm kayıtlar); eşitlikte küçük `i`.
- **C2:** ilk beş kayıt (`i < 5`; kayıt sayısı beşten azsa hepsi) içinde en yüksek `m_i`; eşitlikte küçük `i`.
- **C3:** (`i` + 1) + CNN sırası toplamı en küçük kayıt; eşitlikte küçük `i`.

Seçilen kayıt 0 değilse motorun son adımı aynen uygulanır (`rerank.chemplp_flip` sonu): `refine.refine_clash`, `filters.repair_pseudo_stereo`, `filters.check` (başarısızsa iyileştirilmemiş poz kalır); sorgu ligandı `read_query(sorgu_ligand.sdf)`, reseptör atomları `refine.receptor_atoms(reseptor_hazirlanmis.pdb)`. Gerekçe: tarihsel denemede iyileştirilmemiş kayıtlar PB'den çok düşüyor (kayıt seçimi 91/228, motor 110/228); iyileştirmesiz karşılaştırma CNN kurallarına haksızlık olurdu.

## Sıra ve dondurma

1. P1 biter, birincil değerlendirme `n30` ön kaydındaki gibi yapılır (yalnız kayıt 0'a bakar; bu çalışmadan bağımsızdır).
2. `cnn_puanla.py` (kristal, RMSD, PB okunmaz) -> `puanlar.json`; belirlenimcilik denetimi V1: ilk 8 vaka ikinci kez puanlanır, fark ≤ 1e-6 olmalı.
3. `cnn_sec.py` -> `secimler.json` ve SHA256 (`secimler_sha256.txt`). Dondurmadan SONRA, ve ancak sonra: `n30_poz_degerlendir.py` (poz başına RMSD, ayrı n=30 ön kaydının ikincil çıktısı), `cnn_rafine.py` (boltz_venv, yalnız CPU, kristal okunmaz), `cnn_degerlendir.py` (eval_venv).
4. Tek değerlendirici `kite2.eval` (`mapped_rmsd`, `PBChecker`), başarı ≤ 2,0 Å ve PB.
5. Doğrulama kontrolleri (kuraldan önce yazıldı): V1 yukarıdaki; V2 C0'ın yeniden hesaplanan RMSD'si ile P1 satırları (`rows_kite2_v1_n30.tsv`) farkı ≤ 1e-3 Å ve başarı uyuşmazlığı 0; uyuşmazsa çalışma durdurulur, neden aranır. V3 puanlanan kayıt sayısı = poses.sdf kayıt sayısı (betik denetler).

## Karar kuralı (kural başına, C0'a göre eşleşik)

Üç aday kural için Bonferroni: α = 0,05 / 3 = 0,0167. Kazanılan ve kaybedilen vaka (C0'a göre), kesin iki yönlü McNemar p.
- **"Kanıt var":** net ≥ +6 vaka ve p < 0,0167.
- **"İşaret var, kanıt yok":** net ≥ +6 ve p ≥ 0,0167.
- **"Fark yok":** |net| < 6.
- **"Kötü yönde işaret":** net ≤ −6 ve p ≥ 0,0167; **"Kötü":** net ≤ −6 ve p < 0,0167.
Hiçbir koşulda "üstündür" yazılmaz; fark eşleşik sayılarla verilir. En az bir kural "kanıt var" çıkarsa sonraki adım kullanıcıya sorulur: lisans/köken denetimi, süre bedeli (30 poz için tek iş parçacığında yaklaşık 4,5 s tahmini, ölçülmedi), bağımsız doğrulama; ChemPLP'ye geri dönüş her zaman seçenektir. Dev sonuçları iyimserdir (ADR-K2-10); asıl iddia yalnız holdout'tan yapılabilir.

## Betimleyici ikincil sonuçlar (karar vermez)

Kural başına başarı ve kayıt 0'dan farklı seçilen vaka sayısı; kapsam (herhangi bir kayıt ≤ 2 Å, iyileştirmesiz) ve kural başına seçim kaybı (kapsam var, başarı yok); en iyi doğru kaydın CNN sırasındaki ve ChemPLP sırasındaki yeri (ortanca, ≤ 1, ≤ 3, ≤ 5); iyileştirme istatistikleri (geri alınan, PB geçerli kalan); kazanılan ve kaybedilen vaka listeleri.

## Sınırlar (baştan)

- Dev paneli, tek tohum, tek koşu; aynı küme hem fikir hem ölçümde (ADR-K2-10). Fikir S1'in olumsuz sonucuna bakıldıktan sonra doğdu; C2 ve C3 değişkenleri yeni ama azdır (üç kural, Bonferroni).
- Yalnız örnek başına en iyi ChemPLP adayı kayıtlıdır; CNN çok daha geniş adaylar içinde seçseydi sonuç değişebilirdi.
- KITE2 pozları ağır atomlu puanlanır; Apex pozlarıyla tam aynı ölçekte olmayabilir (22.11 V2: fark küçük, 90. yüzdelik 0,0048).
- GNINA CNN modelleri ve ürün ikilisi KITE3 teslimatından, lisans ve köken sorusu açıktır; bu çalışma yalnız ölçümdür.
- Dev bakış sayacı bu çalışma için 3/12 sayılır (muhafazakâr; P1 2/12 idi).

## Yöntem ve kayıt

Betikler bu klasörde: `cnn_puanla.py`, `cnn_sec.py`, `cnn_rafine.py`, `cnn_degerlendir.py` (SHA256 `sha256.txt`). Betikler yalnız B verisine dokunmadan, tarihsel `kite2_v1` n=10 havuzunda birkaç vakada kuru denenir; bulunan hatalar bir ek olarak yazılır ve B sonucu görülmeden düzeltilir. Ham çıktılar `~/kite2_wsl/work/20261123T1235Z_n30_cnn_hakem/`, projeye yalnız özetler yazılır. Çalıştırma: P1 bittikten sonra, makine boşken (hız profili ölçümlerinden önce).

Maliyet (ölçülmedi, kaba): yaklaşık 6.400 poz, 22.11 çalışmasında 0,15 s/poz ile on dakikalar; CPU.
