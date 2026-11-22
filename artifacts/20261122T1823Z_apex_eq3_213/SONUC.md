# Eq. 3 (Matcha seçim kuralı) Apex havuzunda, 213 geliştirme vakası: sonuç (22.11.2026)

Ön kayıt: `ONKAYIT.md` (minimizasyon ve seçimden önce yazıldı ve itildi: ff33b38; koşudan önce maliyet düzeltmesi 06eb4f8). Kullanıcı kararı: "Eq. 3'ü sına"; hesaplama ortamı olarak TRUBA önerildi ve kullanıldı.
Yeni KITE2 kuralı değildir; Matcha yazarlarının katsayılarıyla (ayar yok) bir dış kuralın sınamasıdır. Kural, eşik, aday ve dev bakış sayacı (1/12) değişmedi; KITE3 klasörleri salt okunur; holdout'a dokunulmadı.

## Yürütme

- Havuzun HER pozu (213 vakada 28.447 Apex pozu) ve KITE2 `kite2_v1` pozları (tohum 20261201, 209 vakada 1.970 poz), DEV20 ile aynı GNINA 1.3.3 komutuyla (`--no_gpu --cpu 4 --cnn_scoring rescore --minimize`) minimize edildi. Ortam: TRUBA `debug` bölümü, CPU düğümü, 4 iş (iş başına 8 çekirdek), iş dizisi 7040989; her parça 17-18 dakikada bitti; hata yok; girdi ve çıktı poz sayıları her vakada eşit. (Maliyet tahmini ön kayıtta koşudan önce düzeltildi: yaklaşık 17 iş parçacığı-saati.)
- **V1 doğrulama kontrolü geçti:** DEV20'nin iki vakasında (3kku, 5a3q) TRUBA çıktısı KITE3'ün kayıtlı `minimized.sdf` değerleriyle en çok 1,5e-5 fark gösterdi (eşik 1e-3; minimizasyon enerjisi ve yer değiştirme tam eşit); Eq. 3 seçimi iki vakada aynı.
- Seçimler `secimler.json`'a yazıldı, SHA256 `c495234dbec5c8f3788cfb19d724dd1247e6f133515fc6961d4e7213d437eee1` kayda geçti; kristal ve RMSD yalnız bundan sonra okundu. Değerlendirici `kite2.eval` (`mapped_rmsd`, `PBChecker` tam 22 denetim).

## Sonuç: gösterilmiş fark yok

Başarı (≤ 2 Å ve PB), 213 vaka, R0 = Apex'in kendi seçimi 131/213 (%61,5):

| kural | başarı | kazanılan | kaybedilen | net | McNemar p |
|---|---|---|---|---|---|
| **E3PB (birincil): filtre önceliği, sonra Eq. 3** | 133/213 (%62,4) | 16 | 14 | +2 | 0,856 |
| E3: yalnız Eq. 3 | 133/213 | 16 | 14 | +2 | 0,856 |
| MC: minimize sonrası yalnız CNNscore | 123/213 (%57,7) | 7 | 15 | -8 | 0,134 |
| MA: yalnız minimizedAffinity | 101/213 (%47,4) | 14 | 44 | -30 | 0,0001 |

Ön kayıtlı karar kuralı (net ≥ +6 ve p < 0,05 "iyi", net ≤ -6 ve p < 0,05 "kötü"): **gösterilmiş fark yok.**

- Eq. 3, Apex'in birinci pozunu 213 vakanın **116'sında** değiştirdi; değişikliklerde 16 vaka kazanıldı, 14 vaka kaybedildi. Yani iki kural çok farklı seçiyor ama aynı sayıda doğru buluyor; net +2, gürültü düzeyinde.
- Dört hızlı filtre önceliği sonucu değiştirmedi (E3PB ile E3 aynı 16/14); DEV20'deki gözlemle uyumlu.
- İkincil kurallar (çoklu karşılaştırma uyarısıyla): yalnız minimize CNNscore -8 (anlamlı değil), yalnız minimize afinite -30 ve p = 0,0001 (üç ikincil kural için Bonferroni 0,0167'yi geçer): Vina tipi afinite tek başına çok kötü seçici.
- Önceki küçük panellerle birlikte: DEV20 12/20 → 14/20 (+2/20), KITE3 notundaki F_Bench rastgele 20 vaka 15 → 14 (-1/20), bu çalışma 131 → 133 (+2/213). Üç panel birlikte "gerçek bir iyileşme yok" ile tutarlı; DEV20'deki iki kazanç şans eseri olabilir (n = 20).

## Betimleyiciler

- **Havuz kapsamı** (≤ 2 Å poz olan vaka): minimizasyon öncesi 189/213, sonrası 193/213. Yeni kapsanan 5 vaka (8b5s, 8bi6, 8frk, 9awy, 9d9i), kaybolan 1 (9shr): minimizasyon kapsamı biraz artırıyor.
- Yalnız RMSD ≤ 2 Å (PB'siz, minimize koordinatlar): E3PB 136, E3 137, MC 130, MA 107; R0 138. Seçilen E3PB pozunun minimizasyon ÖNCESİ koordinatlarında 135/213 (PB'siz): fark minimizasyonun kendisinden değil, seçim kuralından geliyor.
- E3PB birinci pozu başarısızken (≤ 2 Å ve PB değil) minimize havuzda doğru poz bulunan vaka: 60 (R0'da 58: 51 seçim + 7 PB kaybı). Eq. 3 seçim kaybını azaltmıyor.
- İki kuralın birleşimi: R0'ın doğru, E3PB'nin yanlış olduğu 14 vaka ve tersi 16 vaka var; ikisinden birini doğru seçen bir kahin 131'i yaklaşık 147/213'e çıkarırdı. Hangi vakada hangisinin haklı olduğu önceden bilinmediği için bu bir kazanç değildir; yalnız iki kuralın hatalarının büyük ölçüde farklı vakalarda olduğunu gösterir.
- **KITE2 birleşimi (ikincil):** Apex + KITE2 pozları (tohum 20261201, 209 vaka) E3PB ile birleşik havuzdan seçildi: 134/209; R0'a göre kazanılan 18, kaybedilen 13 (p = 0,47); yalnız Apex'li E3PB'ye göre kazanılan 3, kaybedilen 0 (p = 0,25); KITE2 pozu 18 vakada seçildi. KITE2 pozlarını eklemek bu kuralla da anlamlı bir kazanç getirmedi.

## Yorum

- Matcha'nın seçim kuralı Apex havuzunda Apex'in kendi üç CNN ortalamasından daha iyi değil. 213 vakada 131 → 133, p = 0,86. KITE3 ekibinin "Eq. 3 Apex'te tutarlı değil" gözlemi bu daha büyük panelde doğrulandı.
- Apex'in seçim darboğazı (havuzda doğru poz var ama birinci değil) bu kuralla da kapanmıyor; ne CNN'in yeniden ağırlıklandırılması (MC), ne minimizasyon enerjisi (MA), ne yoğunluk (önceki çalışma), ne de Eq. 3 bunu çözdü. Havuzdaki doğru pozları ayıracak daha güçlü bir sinyal ya da farklı bir bilgi kaynağı gerekir.
- Bu sonuç Apex tarafına dönük bir olumsuz bulgudur; Matcha lisansı (CC BY-NC) nedeniyle zaten Apex'e gömülmezdi.

## Sınırlar

- Geliştirme paneli (bağımsız test değil); Apex tek koşu; Eq. 3 katsayıları Matcha yazarlarının, bu çalışmada ayar yapılmadı (bu yüzden birincil sınama tek ve tutarlıdır).
- GNINA CPU konteyneri DEV20 ile aynı sonucu verdi (V1); ancak GPU ya da farklı sürüm farklı sayılar verebilir.
- Dört hızlı filtre PoseBusters 0.6.5 modülleriyle yeniden kuruldu (DEV20'de Matcha'nın kendi sayacıyla %94,3 uyumlu); sonucu etkilemedi (E3PB = E3).
- KITE2 birleşimi tek tohum (20261201) ve 209 vaka.

Dosyalar: `ONKAYIT.md`, `eq3_hazirla.py`, `eq3_sec.py` + `eq3_sec_cikti.txt` + `v1.json` + `secimler.json` + `secimler_sha256.txt`, `eq3_degerlendir.py` + `eq3_degerlendir_cikti.txt` + `eq3_degerlendirme.json` + `eq3_ev.json`; iş betiği `tools/truba/eq3_min.slurm`.
