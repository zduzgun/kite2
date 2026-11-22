# Eq. 3 (Matcha seçim kuralı) Apex havuzunda, 213 geliştirme vakası: ön kayıt (22.11.2026)

Bu belge GNINA minimizasyonu çalıştırılmadan ve hiçbir seçim yapılmadan ÖNCE yazıldı ve itildi. Kullanıcı kararı: "Eq. 3'ü sına"; hesaplama ortamı olarak "mn5 veya trubada yapabiliriz" (TRUBA seçildi, gerekçe aşağıda).
Yeni KITE2 kuralı değildir; Matcha yazarlarının katsayılarıyla (ayar yok) bir dış kuralın Apex havuzunda sınanmasıdır. Kural, eşik, aday ve dev bakış sayacı (1/12) değişmez; KITE3 klasörleri salt okunur; holdout vakalarına dokunulmaz.

## Soru ve arka plan

Eq. 3: `s = minimizedAffinity + minimizedRMSD − CNN_VS − 0,5 × CNNaffinity − 5 × CNNscore` (düşük iyi; Matcha, GNINA 1.3.3 `--minimize --cnn_scoring rescore` çıktısı), ardından dört hızlı PoseBusters denetiminden en çoğunu geçenlere öncelik.
Önceki kanıt: Apex'in kayıtlı DEV20 havuzunda (20 vaka, 2.746 poz) Apex'in kendi kuralı 12/20, Eq. 3 ve filtre önceliği 14/20 (kazanç 3kku, 6cje; kayıp yok; işaret testi p = 0,5). KITE3 ekibinin 21.11.2026 notuna göre F_Bench rastgele 20 vakada 15 → 14 (kazanç yok). İki küçük panel, yön tutarsız. Bu çalışma aynı soruyu, Apex'in kendi kuralını (üç CNN ortalaması) taban alarak 213 vakada sınar. DEV20'nin 20 vakası KITE2 dev'iyle kesişmez, yani bu panel DEV20 ipucundan bağımsızdır.

## Veri (salt okunur)

- Apex 4 motorlu havuzu: `KITE3_PRODUCT/deliveries/apex-truba-dual-fbench-20261120/results/linux/shard-*.tar.gz` (213 vaka, 28.447 poz); alıcı: aynı teslimatın `inputs/shards` (`receptor.pdb`).
- KITE2 `kite2_v1` pozları (ikincil analiz): tohum 20261201, `poses.sdf` dosyaları (209 vakada, ≤ 10 poz).
- Panel: KITE2 dev 228'in Apex kaydı olan aynı 213 vaka (geliştirme paneli; bağımsız test değildir).

## Yöntem (sonuca bakmadan sabit)

1. **Minimizasyon:** Her vakanın havuzunun HER pozu, DEV20 ile aynı komutla (`matcha_apex_rescore.py`'nin komutu): GNINA 1.3.3 (özgün ikili, konteyner), `--no_gpu --cpu 4 --receptor receptor.pdb --ligand <havuz>.sdf --device 0 --cnn_scoring rescore --minimize -o <çıktı>.sdf`. Poz başlığı `<vaka>_<sıra>`, etiketler atılır (DEV20 ile aynı dönüşüm). Tohum, katsayı ya da bayrak değiştirilmez.
2. **Doğrulama kontrolü V1 (kuraldan önce):** DEV20'den iki vaka (3kku ve 5a3q) aynı hat ile işlenir; elde edilen beş özellik (E, d, v, a, c) KITE3'ün kayıtlı `minimized.sdf` değerleriyle karşılaştırılır. Beklenti: poz başına mutlak fark ≤ 1e-3 (aksi halde HPC çıktısı DEV20 ile aynı sayılamaz ve çalışma durdurulur, neden araştırılır).
3. **Filtre sayısı (öncelik):** minimize edilmiş her poz için PoseBusters 0.6.5 `config="dock"` modüllerinden dört hızlı denetim (en uzak mesafe, en yakın mesafe, hacim örtüşmesi, iç sterik çakışma); geçilen sayı 0-4. DEV20 betiğinin `fast_filter_counts` tanımı.
4. **Kurallar (hepsi sabit, parametre yok; eşitlikte arşiv sırası küçük olan):**
   - **E3PB (birincil):** önce filtre sayısı en çok olan, sonra Eq. 3 en düşük olan.
   - E3: yalnız Eq. 3.
   - MC: minimize sonrası yalnız `CNNscore` en yüksek.
   - MA: yalnız `minimizedAffinity` en düşük.
   - Taban R0: Apex'in kendi seçimi (üç CNN ortalaması, arşivdeki birinci poz).
5. **Dondurma:** seçimler (E3PB, E3, MC, MA ve birleşik havuz seçimleri) `secimler.json` dosyasına yazılır, SHA256'sı kaydedilir; kristal ligand, RMSD ve tam PB yalnız bundan SONRA okunur.
6. **Değerlendirme:** KITE2 değerlendiricisi (`kite2.eval`: `mapped_rmsd`, `PBChecker` tam 22 denetim). Seçilen pozun RMSD'si minimize koordinatlarda (DEV20 ile aynı); duyarlılık olarak seçilen pozun minimizasyon öncesi koordinatlarında. Başarı: RMSD ≤ 2 Å ve PB geçerli (tam 22 denetim, seçilen pozda).

## Karar kuralı (önceden)

- **Birincil karşılaştırma:** E3PB, R0'a karşı eşleşik 213 vakada (başarı: ≤ 2 Å ve PB; R0 = 131/213). Kazanılan/kaybedilen vaka, net fark, kesin iki yönlü McNemar p.
- "Eq. 3 Apex'ten iyidir" ancak net kazanç ≥ +6 vaka **ve** p < 0,05 ise yazılır (tek birincil karşılaştırma). Net kayıp ≥ 6 ve p < 0,05 ise "kötüdür". Aksi halde "gösterilmiş fark yok".
- İkincil kurallar (E3, MC, MA) ve birleşik havuz seçimleri betimleyicidir: çoklu karşılaştırma uyarısıyla raporlanır, karar kuralına girmez.
- Pozitif sonuç bile "Eq. 3 Apex seçicisi yapıldı" demek değildir (Matcha lisansı CC BY-NC; KITE3 notu: bağımsız örnekle sınanmadan seçici yapılmaz). Burada elde edilecek sonuç, 213 vakalık geliştirme panelinde tek ayar sınamasıdır.

## Önceden bildirilen ikincil analizler

- **Kapsam:** minimizasyon sonrası havuzda ≤ 2 Å poz olan vaka sayısı (öncesi 189/213) ve yeni kurtarılan/kaybolan vakalar (`minimizedRMSD` yer değiştirmesi).
- **KITE2 birleşimi:** KITE2 pozları (tohum 20261201) aynı hatla minimize edilip Apex havuzuna eklenir, E3PB birleşik havuzdan seçer (DEV20'de Matcha eklenince +1 görülmüştü). Betimleyici.
- **Seçim kaybı anatomisi:** E3PB'nin birinci seçtiği poz yanlışken havuzda doğru poz bulunan vaka sayısı (önceki 51).
- Dört hızlı filtrenin Apex havuzunda geçen oranı.

## Hesaplama ortamı ve kurallar

- **TRUBA** (ADR-K2-4 onaylı ortam), `debug` bölümü, `--constraint=orfoz` (CPU), parçalı iş dizisi, her iş ≤ 3 sa 55 dk (bölüm sınırı 4 sa), yalnız CPU (GPU kullanılmaz). Aynı anda toplam en çok 8 debug işi kuralı (hesapta mevcut bekleyen işler dahil) korunur; TRUBA'dan uyarı gelirse durulur ve kullanıcıya sorulur.
- GNINA 1.3.3: KITE3 ekibinin TRUBA'da hazır tuttuğu özgün ikili ve konteyner (salt okunur kullanım); yeni kurulum, indirme ya da silme yok. MN5 ve yerel makine yedek.
- Girdi aktarımı küçük (yaklaşık 40 MB sıkıştırılmış); çıktı `minimized.sdf` dosyaları geri alınır. Yol, kullanıcı ve ana makine adları git'e girmez (ADR-K2-16).

## Sınırlar (baştan)

- Geliştirme paneli; Apex tek koşu; Apex mod seçimi ve KITE2 dev ayarı geçmişi var. Eq. 3 katsayıları Matcha yazarlarının (ayar yok).
- GNINA minimizasyonu CPU ve konteynerde çalışır; DEV20 ile aynı komut, ama donanım farkından küçük sayısal farklar olabilir (V1 ölçer).
- Dört filtre PoseBusters 0.6.5 modülleriyle yeniden kuruldu; Matcha'nın kendi sayacıyla DEV20'de %94,3 uyum görüldü (Apex pozlarında seçimleri etkilemedi).
- Eq. 3'ün parçası `minimizedRMSD` yer değiştirmedir; rafine edilmemiş başlangıca ceza verir.
- Aynı paneldeki önceki PB'ye duyarlı seçim ve KITE2 birleşimi analizleri de aynı 213 vakada yapıldı; bu çalışma yeni bir hipotez değil, dış bir kuralın sınamasıdır.

Maliyet: TRUBA CPU, yaklaşık 65 çekirdek-saat (DEV20 ölçümünden: vaka başına yaklaşık 1.100 iş parçacığı-saniyesi); yerelde analiz (PB ve RMSD) CPU saatler değil dakikalar.

## Koşudan önce düzeltme notu (22.11.2026, minimizasyon başlamadan)

Yukarıdaki maliyet tahmini ("yaklaşık 65 çekirdek-saat") yanlıştı: DEV20 ölçümündeki 1.386 sn, dört eşzamanlı sürecin vaka sürelerinin TOPLAMIdır (vaka başına yaklaşık 69 sn, dört iş parçacığı). 215 vaka için gerçek tahmin yaklaşık 17 iş parçacığı-saati (dizüstünde dört süreçle yaklaşık bir saat). Önceki mesajlarda yerel tahmini "yaklaşık 4 saat" demiştim; o da yanlıştı. Yöntem, kurallar ve karar kuralı bu düzeltmeden etkilenmez; TRUBA kullanımı kullanıcı önerisiyle sürer (dört parça, her biri 8 çekirdek, tahmini yarım saat civarı).
Hazırlanan girdi: 215 vaka (213 + V1 için 2 DEV20), 28.715 Apex pozu, 1.970 KITE2 pozu; `eq3_hazirla.py`, iş betiği `tools/truba/eq3_min.slurm` (yol ve kullanıcı adı içermez).
