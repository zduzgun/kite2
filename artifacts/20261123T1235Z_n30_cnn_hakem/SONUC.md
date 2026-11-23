# n=30 havuzunda üç CNN'li GNINA ikinci hakem sınaması: sonuç (23.11.2026)

Ön kayıt `ONKAYIT.md` (commit 83ea646) hiçbir n=30 sonucu görülmeden itildi; betikler itilen sürümle birebir çalıştı (`sha256sum -c` geçti). Motor `kite2_v1` kalır, GNINA gömülmez, yeni docking ve GPU yok. Dev bakış sayacı bu çalışma için 3/12.

## Sonuç: üç kuralın hiçbirinde "kanıt var" yok; ChemPLP seçimi kalır

Başarı = RMSD ≤ 2 Å ve PB, payda 228; karşılaştırma C0'a (motorun kendi ChemPLP seçimi, kayıt 0) göre eşleşik; eşik net ≥ +6 ve p < 0,0167.

| Kural | Başarı | Kazanılan | Kaybedilen | Net | p | Sınıf | Kayıt 0'dan farklı seçilen vaka |
|---|---|---|---|---|---|---|---|
| C0 ChemPLP (motor) | 120 | | | | | kontrol | |
| C1 yalnız üç CNN ortalaması | 118 | 20 | 22 | -2 | 0,878 | fark yok | 180 / 210 |
| C2 ilk beş ChemPLP adayı içinde CNN | 120 | 12 | 12 | 0 | 1,000 | fark yok | 158 / 210 |
| C3 ChemPLP sırası + CNN sırası toplamı | 124 | 11 | 7 | +4 | 0,481 | fark yok | 142 / 210 |

C3 en iyi sayıyı verdi (+4) ama eşiğin (+6) altında ve p = 0,48; hiçbir üstünlük iddiası yazılmaz. Yeni docking olmadığı için sonuç yalnız bu havuzdaki seçim kuralını ölçer.

## Doğrulamalar (kuraldan önce yazılmıştı)

- **V1 belirlenimcilik:** ilk 8 vakanın yeniden puanlanması ile fark 0,0 (eşik ≤ 1e-6). Panelde olmayan vaka 0; poses.sdf'i olmayan 0; puanlanan vaka 210 (213 girdili vakadan P1'de `E_NO_VALID_SAMPLE` veren 3'ü çıkınca), poz sayısı 5.889.
- **V2 C0 çapraz denetimi:** C0'ın yeniden hesaplanan RMSD'si P1 satırlarıyla farkı 0,0000 Å, başarı uyuşmazlığı 0.
- **V3 kayıt sayısı:** her vakada puanlanan poz sayısı poses.sdf kayıt sayısına eşit (betik denetledi).
- Kuru deneme (tarihsel n = 10 havuzu, 3 vaka) hatasız geçti; betik değişmedi.

## Betimleyici

- Kapsam (herhangi bir kayıt ≤ 2 Å, iyileştirmesiz): 160/210 panel vakası. Seçim kaybı (kapsam var, başarı yok): C0 40, C1 42, C2 40, C3 36.
- En iyi doğru kaydın sırası (160 kapsanan vaka): CNN ortanca 1, ilk sırada 122, ilk üçte 139, ilk beşte 147; ChemPLP ortanca 1, ilk sırada 123, ilk üçte 139, ilk beşte 141. İki hakem doğru pozu neredeyse aynı yere koyuyor; CNN yalnız ilk beşte biraz önde (147 karşı 141).
- İyileştirme: kayıt 0'dan farklı seçilen 313 kayıt motorun son adımından geçti; 2'sinde süzgeç bozulduğu için iyileştirilmemiş poz kaldı; 306'sı PB geçerli, 173'ü ≤ 2 Å.
- Kazanılan ve kaybedilen vaka listeleri `degerlendirme.json` içinde.

## Yorum

22.11'deki n = 10 bulgusu (CNN seçimi ChemPLP'den kötü: 102/103/101 karşı 111/110/110) n = 30 havuzunda da geçerli: CNN, ChemPLP'nin yapamadığını yapmıyor; C1 net -2, C2 net 0. Sıra toplamı (C3) +4 veriyor ama bu bir gürültü düzeyi. Seçim kaybı n = 30'da 36 ile 42 vaka arasında (kapsam ölçütü RMSD tabanlı) ve hiçbir hakem bunu kapatmıyor; darboğaz seçimden çok kapsamda (puanlanan 210 vakanın 50'sinde, yani yaklaşık %24'ünde 30 pozdan hiçbiri ≤ 2 Å değil).

Sonraki adım gerekmez: ChemPLP son skor olarak kalır, motor değişikliği, ADR ve lisans/köken denetimi gündemde değil. İsterseniz C3'ü ayrı bir ön kayıtla yeni tohumlarda yeniden sınamak mümkün ama +4 ile gerekçesi zayıf.

## Sınırlar

Dev paneli, tek tohum, tek koşu; fikir S1'in olumsuz sonucuna bakıldıktan sonra doğdu (ön kayıtta yazılıydı). Yalnız örnek başına en iyi ChemPLP adayı kayıtlıydı; CNN daha geniş aday kümesinde seçseydi sonuç değişebilirdi. KITE2 pozları ağır atomlu puanlandı. CNN modelleri ve ürün ikilisi KITE3 teslimatından (lisans ve köken sorusu açık, ölçüm dışında kullanılmadı).

## Kayıt

`cnn_kos.sh` (çıkış kodları: puanla 0, poz değerlendirme 0, rafine 0, `cnn_degerlendir` 0, `n30_degerlendir` 0; 14:41 ile 14:59 UTC), `puanlar.json`, `secimler.json` (SHA256 `9d8040ab97c33bfcf2f12d6e4f415b638e02a80e8bd7549d2cab7b4fb35e4f84`, dondurma `cnn_sec.py` çıktısında), `degerlendirme.json`, `degerlendirme_cikti.txt`, `kuru_deneme.sh`. Ham çıktılar `~/kite2_wsl/work/20261123T1235Z_n30_cnn_hakem/`.
