# KITE2 durum kaydı

En yeni kayıt en üsttedir.

## 26.10.2026: Revizyon talimatı (KITE_JCIM_Claude_Revizyon_Talimati_2026-10-26) uygulandı; GNINA Vina-14 kontrolü

- Değişiklik raporu: `yayin/1-JCIM/08_revizyon_talimatı/DEGISIKLIK_RAPORU_2026-10-26.md` (R01-R23). Yedekler `*.talimat26_oncesi_yedek.md`; betikler `duzeltme_talimat26_p0.py`, `_sure.py`, `_vina14.py`, `_ozet.py`, `kaynak_ekle_numarala.py` (makale klasöründe).
- GNINA Vina-14 (`artifacts/20261026T103054Z_gnina_vina14/`, README): üretimdeki ikili ve komut, poz SDF'i üretimdeki H kurgusuyla (RDKit H'leri CNN skorunu 0,005-0,02 kaydırıyordu; ilk deneme `~/kite2_wsl/work/.../eski_deneme1/`, kullanılmadı). Kapılar: Vina 1-5 CNN 20823 pozda birebir; Vina 5 seçimi dondurulmuş A3 ile görev görev aynı. Sonuç G_V14 0.544 [0.521, 0.566]; karma havuz eksi G_V14 +0.034 [+0.023, +0.045] (küme [+0.023, +0.044]); Vina 6-14 +0.008. 4187 görev, 14 işçi, ~70 dk; 9BHR 20261201 ilk denemede GNINA segfault, tekrar başarılı.
- Metin: Tablo 3 dondurulmuş Boltz-2 karar dili, Rust/Numba noninferiority, eğitim muhasebesi (19037 → 6591 → 6238 → 6214; LambdaRank 4631), 428/408/222/186, Şekil 1 kronolojisi ve etiketleri, unlearned tanımı, kristal ligand, E/Z, tolerans kuralı, etkileşim testi, bootstrap tohumları (20261004 dondurulmuş, 20261025 sonradan), süre deneyi (WSL2 sanal CPU, rng 20261018), model erişimi; 5 yeni kaynak (35), özet yeniden yazıldı (242 kelime), TOC "any pose (oracle)". PDF 59 ve 19 sayfa; yayin güncel.
- kite-judge: `93589ae` (step5, Şekil 1 ve 3 betikleri) ve `16ae959` (revizyon README'de `\r\r\n` nedeniyle CRLF girmişti, LF'ye normalleştirildi) yerelde, `90be585` üzerinde; üçü de gönderilmedi.
- Zenodo yeni anlık görüntü (kullanıcı onayı): `kite-judge-16ae959.tar.gz` (git archive, autocrlf=false; eskiye göre fark yalnız amaçlanan dosyalar; CRLF listesi eskiyle aynı; .sh sözdizimi temiz). `~/kite2_wsl/work/20261025T162535Z_zenodo_bench_f/` ve artifacts kopyasında `SHA256SUMS.txt`, `README_zenodo.md` (3 geçiş) güncel; eski üç dosya `..._eski_d1d3403/`. Yeni MD5 `~/kite2_wsl/work/zenodo_md5_yeni.txt`. Zenodo taslağında dosyalar kullanıcı tarafından değiştirildi, açıklamadaki commit adı Claude tarafından güncellendi ve taslak kaydedildi; 8 dosyanın MD5'i yerelle aynı, diğer metadata yerinde. Yayın tarihi alanı gönderim günü güncellenecek.
- Ek düzeltmeler (aynı gün): kapak mektubu özetle aynı çerçeveye getirildi; Tablo 3 Part B düzeltilmiş Boltz-2 satırı oranlarla (genel 0.488 [0.464, 0.512], `tablo3_boltz_e11_ga.py`); Tablo 2 dipnotu R04-PB2 koşullarıyla; Şekil 7 dipnotları ve başlığı. kite-judge `094f761` (Şekil 7 betiği) yerelde; PDF 59 / 19 sayfa, yayin güncel.
- Zenodo kod anlık görüntüsü `094f761`'den yeniden üretildi (`artifacts/20261025T162535Z_zenodo_bench_f/anlik_goruntu_094f761.sh`): 16ae959'a göre tek fark `paper/figures/fig7_sure.py`, 356 dosya, CRLF listesi aynı, `sha256sum -c` tamam. Yeni MD5'ler: tar.gz `a9c088ba...`, `SHA256SUMS.txt` `cdc54371...`, `README_zenodo.md` `4fca0ae6...`. Kullanıcı üç dosyayı taslakta değiştirdi; açıklamadaki commit adı `094f761` yapıldı (yalnız `description` değişti), sekiz dosyanın MD5'i yerel dosyalarla aynı. Kayıt hâlâ taslak.
- **v3 son revizyon talimatı (26.10.2026 akşam)**, rapor `yayin/1-JCIM/08_revizyon_talimatı/KITE_v3_revision_report.md`:
  - R2 (`artifacts/20261026T135218Z_pb_vina14/`, PoseBusters 0.6.5 dondurulmuş ayarlar, kapılar 4184/4184): ortak başarı karma havuz 0.553, Vina-14 0.527, fark +0.026 [+0.016, +0.037]; metne, Tablo 3'e, özete, kapak mektubuna işlendi.
  - R1 (`artifacts/20261026T154656Z_ez_denetimi/`, 4 koşu, ilk üçü yöntem hatası nedeniyle saklandı): 83 komplekste 122 tanımlı çift bağ; docking girdileri, 58360 havuz pozu ve bütün docking kolları doğru; Boltz-2 30 ters, 5 bükük, hiçbiri RMSD başarısı değil; E/Z koşullu oranlar ve farklar birebir aynı. Bulgu: dondurulmuş eşleme izomerik SMILES ile E/Z'yi zaten karşılaştırıyordu; Methods'taki aksi cümle ve Şekil 5a/Results'taki "graph" sınıfı (33 = 30 ters + 3 bükük çift bağ) düzeltildi; Limitations 10, SI S3 ve Tablo S6 eklendi.
  - R3-R5 metin (ana 50, SI 15 değiştirme; "unlearned" → "empirical", equal-cap, noninferiority, WSL2 sanal CPU, PoseBusters kapsamı, kristal ligandın dolaylı etkisi, fosfor kuralı, erişim dili). R6: özet 4 cümle (JCIM yönergesi), Discussion beş alt bölüm, `md2docx.py` tablolarda cantSplit/tblHeader, Şekil 1-2-3-5.
  - Belgeler: ana metin 62, SI 22 sayfa; yayin 118 dosya SHA ile aynı. kite-judge yerel `8114473` (step6, step7, şekil betikleri); Zenodo anlık görüntüsü `094f761` bunu içermiyor, karar kullanıcıda. Kullanıcı kararıyla anlık görüntü `8114473`'ten yeniden üretildi (fark tam olarak commit farkı, 365 dosya, CRLF aynı; MD5 tar.gz `304f8304...`, SHA256SUMS `9dfadd27...`, README `a3f41cc6...`); taslakta üç dosyanın değişimi kullanıcıda.
- **Google derin incelemesi düzeltmeleri (26.10.2026 akşam)**, yanıt raporu `yayin/1-JCIM/08_revizyon_talimatı/goggle_deep_review_yanit.md`:
  - İki Vina koşusu kontrolü (`artifacts/20261026T163720Z_iki_vina/`, yeni docking yok): karma havuz − iki Vina koşusu (7 + 7) GNINA +0.015 [+0.003, +0.028], ortak +0.008 [−0.004, +0.021]; 14 + 14: +0.011 [−0.002, +0.023]. Vina'ya daha çok arama süresi verildiğinde kazancın çoğu geri geliyor; özet, Results, Discussion, Tablo 3, Limitations 7, Open Questions ve kapak mektubuna işlendi.
  - Boltz-2 konum (`artifacts/20261026T163404Z_boltz_konum/`): düzeltilmiş başarısızlıkların (modeli olan 1906) 0.212'sinde ligand merkezi kutu dışında; başarıların hepsi içinde. Hazırlanmış alt küme (`artifacts/20261026T165500Z_hazir_altkume/`): SI Tablo S7, sonuçlar değişmiyor.
  - Arka uç ilk kontrolü (09.10.2026, kaldı) makalede açıklandı (Methods, Limitations 3, SI S1). Eğitim özellik tablosu (`~/kite_wsl/.../features.jsonl`) artık yok; yeniden eğitim SHA denetimi yapılamadı.
  - Metin: katman tanımı, kümeleme sırası, referans kopya kuralı, protonasyon, konformer, havuz sırası, LambdaRank paydası, zamanlama eşleşmesi, Boltz kalıntı eşlemesi ve küçük maddeler; `md2docx.py` tablolarda U+2212 eksi ve şekil başlığı aralığı. Belgeler 64 / 25 sayfa; yayin 122 dosya SHA ile aynı. kite-judge yerel `c9768e0`; Zenodo anlık görüntüsü `c9768e0` hazır, taslakta üç dosya değişimi kullanıcıda.
  - Son tutarlılık: Conclusions ve katkı 4 iki Vina koşusu sonucuyla sınırlandı; özet 267'den 222 kelimeye indi (4 cümle; ortak başarı sayıları gövdede). Ana metin 63 sayfa, yayin 122 dosya SHA ile aynı.
  - Zenodo taslağı `c9768e0` anlık görüntüsüyle güncellendi: kullanıcı üç dosyayı değiştirdi, açıklama Claude tarafından güncellendi (yalnız `description`), sekiz MD5 doğrulandı; kayıt hâlâ taslak. PDF sayfaları poppler olmadığı için görüntü olarak incelenmedi. Eski dosyalar `~/kite2_wsl/work/20261025T162535Z_zenodo_bench_f_eski_16ae959/`.
- TRUBA havuz dizileri: shard 0, 1, 2, 4, 5 bitti; 3, 6, 7'nin ikinci tohumu yarım, kuyrukta (4/6 requeue kullanıldı).

## 26.10.2026: Zenodo taslağı, DOI, kite-judge d1d3403 ve bağımsız hakem düzeltmeleri

- Zenodo: kayıt 23657441 taslak, DOI 10.5281/zenodo.23657441 ayrıldı; metadata tarayıcıda dolduruldu, dosyaları kullanıcı yüklüyor. Publish kullanıcıda; önce 8 dosyanın MD5'i yerel değerlerle karşılaştırılacak (`~/kite2_wsl/work/zenodo_md5.txt`).
- kite-judge: `bench_f/revision/step4_nucleic_acid/` eklendi ve GitHub'a gönderildi (d1d3403). Anlık görüntü LF satır sonuyla yeniden üretildi (`kite-judge-d1d3403.tar.gz`); eski CRLF arşivi `~/kite2_wsl/work/20261025T162535Z_zenodo_bench_f_eski_38dddf1/`. DOI commit'i 90be585 yerelde (`scratchpad/kite-judge-push`), Publish sonrası gönderilecek. WSL'deki depo kopyası (f6ae064) geride.
- DOI işlendi: ana metin Veri Erişilebilirliği, kapak mektubu (docx yeniden üretildi), `yayin/1-JCIM/README.md`. Yedek `*.doi_oncesi_yedek.md`.
- Bağımsız hakem ajanı (eski 24.10 ve yeni sürüm): ortalama 5,3 ve 6,9; tahmin major revision. Doğrulanıp düzeltilen 5 madde (yedek `*.hakem5_oncesi_yedek.md`): özetin son cümlesi; doğrulama alt kümesi ifadesi (tanılar bölmeden önce 186 kompleksin tamamında, KITE `docs/DESIGN_B.md:18`); SI Tablo S4'te havuz yeniden puanlaması GPU yerine CPU (`tools/bench_f/f2_arms.py:110`); Tablo S1 notu; "Notes" bölümünde çıkar çatışması beyanı. Özet 249 kelime. PDF 55 ve 19 sayfa.
- Açık (revizyon ölçeği): literatür konumlandırması, +0.042 yorumu, kilitli testte GNINA, cep koşullu Boltz-2 gerekçesi, metin uzunluğu.
- TRUBA: izleyici 09:08'de boş kuyruk bildirdi, ama ssh bağlantısı kapanıyor; durum doğrulanamadı.
- TOC sürüm 8 (kullanıcı onaylı): mesaj "iki motorun pozları birbirini tamamlar, seçim kritik". Boltz-2 ve zaman çizelgesi çıktı. Panel 1 ChimeraX ile yeniden çizildi (6 doğru KITE-GA pozu kalın; 3 KITE-GA ve 5 Vina pozu ince, yarı saydam; B:26-31 şeridi %70 saydam), rozet 6/9 ve 0/5. Panel 2'de Vina'nın birinci pozu çarpılı. Alt şerit 4536 görevin havuz tavanı ve aynı havuzdan birinci seçimleri. Oranlar `toc_ozet_veri.py` ile görev düzeyindeki havuzdan hesaplanıp makaleyle birebir denetlendi. Taslak `artifacts/20261026T090651Z_toc_v8_taslak/`; kurulum `yayin/1-JCIM/06_toc_grafigi/` (sürüm 7 `_v7` adıyla saklı); yayın klasöründe yeniden üretim taslakla piksel düzeyinde aynı. Ana metindeki TOC bağlantısı göreli yola çevrildi (yedek `*.toc_oncesi_yedek.md`), PDF 55 sayfa.

## 25.10.2026: BENCH_F köken denetimi, Zenodo notu ve nükleik asit sınırlılığı

- Klasör: `artifacts/20261025T200956Z_benchf_rcsb_koken/`. İçerik: README, 4 betik, `betik_sha256.txt`, `koken_denetimi.json`, `rcsb_guncel.json`, `nukleik_asit.json`, `nukleik_asit_ga.json`.
- Yerel köken denetimi:
  - 1515 ham `assembly1` ve asimetrik birim dosyasının SHA256 değeri indirme kaydıyla aynı.
  - `protein_kristal.pdb`'deki 7 748 607 atom ham mmCIF'teki atomlarla ≤ 0,001 Å içinde aynı; ligandlar 1512/1512.
  - 8QFE'nin RCSB `assembly1` dosyasında montaj operatörleri 2-6 aynı, beş zincir üst üste. Kompleks `E_PREP_PDBFIXER` ile hazırlanamadı, sonuçlara etkisi yok. Zenodo README'sine not eklendi.
- RCSB güncel karşılaştırması (kullanıcı onayıyla; 3030 dosya, `~/kite2_wsl/work/20261025T200956Z_rcsb_koken/indir/`):
  - 1503 kayıt bayt düzeyinde aynı.
  - 11 kayıtta yalnız yayın bilgisi değişmiş; `atom_site` tablosu aynı.
  - 8JOZ revizyon 3.0'da yalnız bir DNA atomunun adı değişmiş (OP3 yerine OP1); reseptör dışında.
- Nükleik asitler:
  - Reseptör ve Boltz-2 girdisi yalnız protein zincirlerini içeriyor. 34 komplekste DNA ya da RNA var; 29'unda ligandla temasta (≤ 3,73 Å).
  - Docking kollarının başarısı bu grupta 0,19 ile 0,32 daha düşük: KITE-Judge 0,230, diğerlerinde 0,506. Sonradan düzeltilmiş Boltz-2'de belirgin fark yok (0,507 ile 0,487, Stage B).
  - Kullanıcı onayıyla makaleye işlendi: Yöntemlere bir cümle, Sınırlılıklar 5'e bir paragraf, SI S2'ye alt bölüm ve Table S2 Part C. Metin zd-humanizer kontrolünden geçti. Yedekler `*.nukleik_oncesi_yedek.md`.
- Çıktılar: ana metin 55 sayfa, SI 19 sayfa; `yayin/1-JCIM` yenilendi.
- Sıradaki: Zenodo yüklemesi ve DOI; TRUBA havuz dizileri (6842930/6842931) sürüyor, ikinci tohum 26-27.10'da bitecek.

## 25.10.2026: KITE1 JCIM makalesi revizyon adım 3 (anlatı ve büyük yeniden düzenleme)

- Kullanıcı kararları:
  - A anlatısı, başlık "Complementary Docking Pools and Learned Pose Selection on the Time-Split BENCH_F Benchmark";
  - özette kapsam cümlesi;
  - Şekil 3c'ye Vina 14 çubuğu;
  - talimat 14.2-14.6 yeniden düzenlemesi Faz A-E halinde, her faz ayrı onayla.
- Eşit aday sayısı kontrolü, `artifacts/20261025T150000Z_kite1_revizyon_adim3_vina14`:
  - Vina'nın arşivdeki 20 modu dondurulmuş `mapped_rmsd` ile değerlendirildi; 1-5. modlar havuzla 0,012 Å içinde aynı.
  - Karma 14 poz 0,707, Vina ilk 14 0,674; fark +0,033 [+0,023; +0,044].
  - Argon aynı sonucu bağımsız olarak üretti.
- Yöntem bilgileri bir alt ajanla KITE kodundan toplandı; makaleye girenler dosya:satır ile ayrıca doğrulandı. Düzeltilen hata: kutu küp değil, ligand + 5 Å dikdörtgen.
- Faz B'nin tablo numarası betiği yeni cümlelerde 5 atfı ters çevirmişti. Faz E'de PDF kontrolünde bulundu ve düzeltildi; ilk anılma sırası denetlendi.
- Argon görev 01 ve 02 kabul edildi (denetimler `artifacts/20261025T151000Z_kite1_argon02/`). Argon'un bulguları:
  - 17 görevin `symmetrizeConjugatedTerminalGroups` nedeni;
  - özetteki +0,042'nin post hoc etiketi eksikti.
  - İkisi de makaleye işlendi.
- Argon iletişimi Codex köprüsüyle (`bridge.ps1 -Action Antigravity`, açık ConversationId) çalışıyor; betik isteği gönderildi.
- Çıktılar: ana metin 54 sayfa, SI 18 sayfa; `yayin/1-JCIM` ve `SHA256SUMS.tsv` yenilendi; `references.bib` Crossref'ten 30 kaynakla yeniden üretildi.

## 25.10.2026: KITE1 JCIM makalesi revizyon adım 1 ve 2; yeni sohbete devir

- Kullanıcı harici revizyon talimatını (`yayin/1-JCIM/08_revizyon_talimatı/`) onayladı. Onaylar: "onaylıyorum, 1. adımla başla" ve "evet, 2. adıma geç". Bütün analizler kayıtlardan yapıldı (ADDITIONAL_POSTHOC); yeni docking, Boltz-2 ya da eğitim koşusu yok, `../KITE` salt okunur kaldı.
- Adım 1, `artifacts/20261025T190000Z_kite1_revizyon_adim1`:
  - 2×2 düzeltme muhasebesi;
  - havuz kontrolleri (GNINA 14 eksi GNINA Vina 5 = +0,042 [+0,031; +0,052]);
  - kayıp dökümü (havuzda doğru poz yok 0,216; var ama ilk değil 0,206);
  - 976 kümelik bootstrap.
  - Ayrıca makalede yanlış yazılmış permütasyon kuralı düzeltildi: `f3_record24.py` satır 167'ye göre en küçük ligand RMSD'si seçiliyor.
- Adım 2, `artifacts/20261025T210000Z_kite1_revizyon_adim2`: 4434 Boltz-2 görevi arşivden KITE değerlendirici koduyla yeniden değerlendirildi (eval_venv, 16 işçi).
  - E00 ve E11, 4075 görevde kayıtla aynı çıktı; katı E10 1830.
  - Permütasyon duyarlılığı: katı cep Cα kuralında Boltz-2 0,442 ve P3 +0,058 [+0,030; +0,087]; 0,25 Å toleransla 0,487 ve +0,013 [−0,015; +0,042].
  - PoseBusters 3412 görevde tamamlandı; ortak oran Boltz-2 0,391, KITE-Judge 0,477.
  - 691 fosfor görevinin hepsi sözde stereo; kontrol vakaları çalıştırıldı.
  - Metin, Tablo 3, Şekil 5b, SI ve `yayin/1-JCIM` güncellendi.
- Durum özeti ve araç kopyaları `artifacts/20261025T141530Z_kite1_devir_adim3/DEVIR.md` altında. Yeni sohbete devir hazırlandı, sonra kullanıcı kararıyla iptal edildi; çalışma aynı sohbette sürüyor. Sıradaki iş adım 3: başlık ve anlatı (STORY-01), kullanıcı kararıyla.
- Argon iletişimi:
  - "Claude Colab Integration" sohbetinin kimliği `1951ae39-a18c-4e40-93dd-fa7944399e48`.
  - `agy --conversation` masaüstü sohbetine ulaşamadı ("trajectory not found"); computer use Team planda açılmıyor.
  - Kullanıcı istemi elle yapıştıracak. Görev trio-memory düğümü `Task-2026-10-25-kite1-revizyon-argon-01`.
- Bilinen sınır: bootstrap güven aralıkları yeniden hesaplamada Monte Carlo farkı kadar (≤ 0,001) oynuyor. Makalede E11 için önceki değerler korundu.

## 24.10.2026: Plan 4 Görev 2: TRUBA eşdeğerlik kapısı GEÇMEDİ (durduruldu, kullanıcıyla tartışılacak)

- Kuyruk: 6831656 (akya-cuda) ve 6834765 (barbun-cuda) Priority'de bekledi. Tanı: barbun-cuda "mix" düğümlerinde GPU'ların hepsi dolu (GresUsed=gpu:2); akya10'da boş GPU vardı ama görünmeyen yüksek öncelikli işler (PrivateData=jobs). Kullanıcı onayıyla üçüncü kopya `sbatch -p debug -t 01:00:00 -J kite2_equiv20d tools/truba/equiv20.slurm configs/truba_equiv20_ids.txt artifacts/20261024T133858Z_truba_equiv20_debug` (iş 6842131); başlayınca diğer ikisi iptal edildi (hiç koşmadılar). Düğüm akya7, Tesla V100-SXM2-16GB, 10:44 dk, RUN_EXIT=0, 20/20 ok. Paylaşımlı düğümde başka kullanıcıların işleri vardı (yalnız doğruluk koşusu; hız ölçülmedi).
- Resmi TRUBA kuralı (docs.truba.gov.tr kuyruk sayfası): debug "kısa süreli test işleri, maksimum 4 saat". Kullanıcı kararı: debug'a aynı anda en çok 4 GPU işi; uyarı gelirse durulur. barbun-cuda GPU'ları P100 (ortamımızda denenmedi).
- Değerlendirme: görev klasörleri TRUBA `~/kite2_wsl/work/20261024T133858Z_truba_equiv20_debug` altında; dizüstüne `~/kite2_wsl/work/` aynı adla kopyalandı. `PYTHONPATH=src:tools ~/kite2_wsl/eval_venv/bin/python tools/truba_equiv.py --rows ... --tasks ... --ref artifacts/20261022T065252Z_dev_gate_kite2_v1/report_s20261201/rows_kite2_v1.tsv --out ...`.
  - `artifacts/20261024T135130Z_truba_equiv20_eval`: GEÇERSİZ; `--tasks` yanlış klasörü gösterdi (yalnız rows.jsonl), 20/20 E_NO_RESULT. Saklandı.
  - `artifacts/20261024T135158Z_truba_equiv20_eval` (geçerli, çıkış 3): |ΔRMSD| ≤ 0,5 Å 15/20 (ölçüt ≥ 18), başarı sınıfı 19/20 aynı (ölçüt 20/20). Kapı GEÇMEDİ. TRUBA başarı 9/20, referans 8/20.
  - Sapan vakalar: 13XS +0,73, 13YY +1,24, 29AH +0,67 (TRUBA kötü, sınıf aynı); 31GL -6,07 ve 7GEF -6,14 (TRUBA iyi; 7GEF sınıf değişti, TRUBA başarılı). Kalan 15 vakada fark ≤ 0,32 Å.
- Bilinen karışıklık: referans koşu dizüstünde çekirdekler açık (`configs/kite2_v1.json`, use_kernels true), TRUBA çekirdeksiz (`kite2_v1_nokernels.json`; V100'de cuEquivariance yok). Donanım ve çekirdek farkı ayrılmamış. Dizüstünde aynı tohumla koşular belirlenimci (bkz. fiziksel yönlendirme belirlenimcilik düzeltmesi kaydı).
- Ölçüt değiştirilmedi. Kullanıcı: "evet gpu boşta, tanı koşusunu başlat".
- Tanı (dizüstü, çekirdeksiz, aynı 20 vaka ve tohum): `tools/kite2_run.py` (SHA256 b3d44f84...), `configs/kite2_v1_nokernels.json` (e7700bf7...), koşu `artifacts/20261024T135524Z_laptop_nokernels_equiv20`, RUN_EXIT=0, başlangıçta GPU %6. Karşılaştırmalar aynı dondurulmuş `truba_equiv.py` ile:
  - Dizüstü çekirdeksiz - dizüstü çekirdekli (yalnız çekirdek farkı), `artifacts/20261024T140540Z_laptop_nokernels_vs_kernels_eval`: 16/20 ≤ 0,5 Å, sınıf 20/20, başarı 8 ve 8. Sapanlar 10QV +10,58, 13YY +4,93, 29AH +1,00, 31GL -6,06.
  - TRUBA - dizüstü çekirdeksiz (yalnız donanım farkı), `artifacts/20261024T140630Z_truba_vs_laptop_nokernels_eval`: 16/20, sınıf 19/20, başarı 9 ve 8. Sapanlar 10QV -10,60, 13YY -3,69, 13XS +0,90, 7GEF -6,15 (sınıf değişen tek vaka; TRUBA başarılı). 31GL farkı çekirdekten geliyordu (TRUBA 2,342, dizüstü çekirdeksiz 2,346).
- Yorum: aynı makinede yalnız çekirdek anahtarı, TRUBA ile aynı büyüklükte sapma üretiyor (4/20 vaka farklı moda gidiyor, başarı sayısı değişmiyor). Dondurulmuş ölçüt sayısal yeniden üretilebilirliği varsayıyordu; difüzyon örneklemesi küçük sayısal farklara karşı kaotik olduğu için bu ölçüt kurulum hatasını sayısal kaostan ayıramıyor. Uyuşan vakalarda farklar ≤ 0,07 Å (TRUBA - dizüstü çekirdeksiz), yani hazırlık, puanlama ve değerlendirme yolu aynı.
- Kullanıcı kararı: "TRUBA'da üret, ADR yaz" (ADR-K2-13). Kapı kayıtta GEÇMEDİ olarak kalır; TRUBA yalnız eğitim havuzu için.
- Havuz süresi tahmini (TRUBA eşdeğerlik koşusu, model yükleme hariç vaka başına ortalama 23,0 s, ortanca 21,7 s): parça başına yaklaşık 1270 vaka x 2 tohum, yaklaşık 16 sa; toplam yaklaşık 130 GPU-sa. Kullanıcıya üç seçenek sunuldu (debug pilotu sonra akya-cuda önerildi; debug'da 4 saatlik parçalar halinde zincirin kötüye kullanım sayılma riski en yüksek seçenek olduğu söylendi); kullanıcı "Debug'da 4'lü zincir" seçti.
- Aktarım `bash tools/truba/sync_to_truba.sh configs/truba_equiv20_ids.txt`: AKTARIM_TAMAM, TRUBA SYNC.json git_head 2e74bff. Gönderim (`$TROOT/KITE2` içinde, `logs/` açıldı): `sbatch -p debug -C akya-cuda -t 04:00:00 --mem=60G --array=0-7%4 -J kite2_pool tools/truba/pool_array.slurm $TROOT/data/20261022T134919Z_train_prep artifacts/20261024T142636Z_truba_pool`, iş 6842324 (Priority). Her öğe süre dolmadan 10 dk önce yarım tohumu arşivleyip kendini yeniden kuyruğa alır (MAX_REQUEUE 6). TRUBA'dan uyarı gelirse zincir durdurulur.
- 6842324 yaklaşık 2 saat Priority'de kaldı (debug'daki akya1-10'un 3'ü drain, 4'ü dolu; tahmini başlangıç 25.10 02:05). Kullanıcı: "barbun cuda için de debug da şansımızı deneyelim ... farklı klasörde mirror yada devamı şeklinde aynı klasör"; eşzamanlılık için "Toplam 8 (4 akya + 4 barbun)". Claude ayna yerine ortak klasör önerdi: `pool_array.slurm`'a parça kilidi eklendi (commit fb7d468; `OUT/lock_shard<i>` atomik mkdir, ilk başlayan dizi sahip, öteki dizinin aynı öğesi iş yapmadan çıkar; hata/iptalde kilit bırakılır). Hiç öğe koşmamışken 6842324 iptal edildi (eski betik kilitsizdi). Aktarım AKTARIM_TAMAM (SYNC git_head fb7d468). Gönderim, ortak OUT `artifacts/20261024T162710Z_truba_pool`: 6842930 (`-p debug -C akya-cuda -c 10 -t 04:00:00 --mem=60G --array=0-7%4`) ve 6842931 (`-p debug -C barbun-cuda -c 20`, aynı diğer seçenekler). barbun-cuda GPU'ları P100 ve ortamımızda denenmedi; çalışmazsa öğe hata verip kilidi bırakır.

## 24.10.2026: Yerel Boltz-2 ve KITE2 eşleşik süre ölçümü (dev, dizüstü)

- Kullanıcı: "bu gece yapılabilir. agy yürütsün sen denetlersin", "şimdi başlatabilirsin gpu boşta". GPU koşusunu Claude yaptı (ADR-K2-7), analizi Antigravity, denetimi Claude.
- Araç `tools/boltz2_timing.py` (commit 4a2e9ef): `kite2_run.py` ile aynı düzen (vaka başına ayrı süreç, model yükleme dahil, 900 s zaman aşımı, yük izleme), Boltz-2 2.2.1 `boltz predict` varsayılan örnekleme, 1 örnek, çekirdekler açık, tohum 20261201, MSA boş (MSA üretim süresi dahil değil: Boltz-2 için alt sınır). Koşu `artifacts/20261023T185815Z_boltz2_timing` (RTX 4070 Laptop 8 GB).
- Kesinti: 185. vakadan sonra Claude oturumu kapanınca süreç sonlandı (son satır 04:29 UTC); 04:40 UTC'de aynı `--out` ile sürdürüldü (`resume_skipped` 185), yarım vaka baştan koşuldu, kısmi satır yok. `done.json` toplamı ve yük kaydı yalnız ikinci bölümü kapsar; ilk bölümün yalnız başlangıç yükü (0,22) var. Sonuç: 228 satır, ok 192, E_TIMEOUT 21, E_NO_BOLTZ_INPUT 15, E_OOM/E_NO_MODEL 0.
- Sonuç (213 eşleşik vaka, KITE2 satırları `artifacts/20261022T065252Z_dev_gate_kite2_v1/report_s20261201/rows_kite2_v1.tsv`): ortanca KITE2 26,5 s, Boltz-2 en az 50,5 s; vaka başına oran ortancası en az 1,91 kat, eşleşik bootstrap %95 GA [1,82, 2,00] (10000, tohum 20261004); ortanca fark en az +24,1 s [+20,9, +26,5]; 213/213 vakada KITE2 hızlı. Token kümeleri (Boltz-2 tam girdi): < 400 1,6 kat; 400-700 2,6 kat; 700-900 en az 27,7 kat (3/13 zaman aşımı); ≥ 900 en az 32,2 kat (18/18 zaman aşımı). KITE2 kırpılmış cep nedeniyle bütün kümelerde 26-28 s. Toplam süre Boltz-2 en az 10,2 sa, KITE2 1,6 sa.
- Antigravity raporu `artifacts/20261024T061900Z_antigravity_boltz2_hiz/ozet_v2.md` (v1'de üç düzeltme istendi: dondurulmuş tabloda Boltz-2 PB alanı hesaplanmamış, 0 başarı değil; VRAM nedensellik ifadesi; eski profil karşılaştırması betimleyici). Claude ana sayıları bağımsız yeniden hesapladı, aynı.
- Sınırlar: Boltz-2 MSA'sız ve tek örnek (ikisi de Boltz-2 lehine); 21 zaman aşımı 900 s'de sansürlü, ortalama ve oranlar "en az". Tek makine. Doğruluk yan yana (betimleyici, N=228, tohum 20261201): KITE2 0,487, Boltz-2 kayıt 24 + simetri 0,377.
- Testler ve commit: kod değişmedi; yalnız STATE.
- Sıradaki iş: TRUBA eşdeğerlik işi (6831656 akya, 6834765 barbun, kuyrukta); ardından havuz üretimi ve Plan 4 görev 4-6 (öğrenilmiş poz sıralayıcı).

## 23.10.2026: Boltz API (boltz-2.1) dev karşılaştırması (ADR-K2-12)

- Kullanıcı: Boltz API konsolu ($100 akademik kredi), "evet onaylıyorum, dev kümesiyle başla"; "cep kalıplı 5 örnek ve kör 1 örnekle başla". ADR-K2-12 eklendi (betimleyici karşılaştırıcı; ToS §4.3 gereği çıktılar eğitim havuzuna girmez; nihai küme ayrı onay).
- CLI `boltz-api` 0.43.0 (Linux) `~/kite2_wsl/bin/boltz-api/0.43.0/`, arşiv SHA resmi checksums.txt ile eşleşti; XDG yolları `~/kite2_wsl/cache/xdg/`. Claude eklentisi kurulmadı.
- Araçlar: `tools/boltz_api_inputs.py` (dizi + SMILES; kalıp = ligandsız hazırlanmış reseptör, zincir eşleme dizi kimliği + kutu atomları; cep kısıtı kutu kalıntılarından, `max_distance_angstrom` 6,0 `SOURCE_GAP`; 8WR2 ve 9XWT cepsiz), `tools/boltz_api_submit.sh` (ücretsiz tahmin, bütçe sigortası, sabit idempotency anahtarı), `tools/boltz_api_eval.py`. Commit c20a534, aa3c8c8 (homo-multimer simetriye duyarlı zincir eşlemesi; `_sabit` kol dondurulmuş Boltz-2 ile aynı kural), d93798e (ligand bağlantısı mmCIF `_chem_comp_bond`'dan; uzaklıktan bağ tahmini bozuk yerel geometride sahte bağ kurup 30 yapay E_MAPPING üretiyordu, kalan 7'si gerçek stereo uyuşmazlığı).
- Gönderim: `bash tools/boltz_api_submit.sh artifacts/20261023T121500Z_boltz_api_dev ~/kite2_wsl/work/20261023T121500Z_boltz_api_dev 65 6`; 426 görev (213 x 2; 15 vaka E_NO_BOLTZ_INPUT), tahmin toplamı 58,80 USD, 12:06-15:22 UTC, 426/426 rc=0, run.json hepsi succeeded. Gerçek harcama konsoldan doğrulanacak.
- Değerlendirme ve karşılaştırma Antigravity'ye verildi (ADR-K2-7), Claude denetledi. İlk rapor (`artifacts/20261023T152230Z_antigravity_boltz21_karsilastirma`) eski araçla; hata nedeni olarak dev kümesinde olmayan 11 kimlik yazmıştı, geçersiz. Geçerli rapor `artifacts/20261023T161000Z_antigravity_boltz21_karsilastirma/ozet.md`; ana oranlar ve GA'lar Claude tarafından bağımsız yeniden hesaplandı, eşleşti.
- Sonuç (N=228, tohum 20261201, RMSD ≤ 2 Å ve PB): boltz21 cep+kalıp s5 0,526 (havuz 0,614), kör s1 0,496; GNINA 0,526, Vina 0,491, KITE2 v1 0,487. Cep+kalıp ile KITE2, Vina, GNINA farklarının GA'sı sıfırı içeriyor. 2026 dilimi (N=58) dahil hiçbir katmanda üstünlük yok. Boltz-2.1 kör ile dondurulmuş Boltz-2 farkı değerlendirme yolu farkıyla karışık; ikisinin de ok olduğu 141 vakada yalnız ≤ 2 Å +0,099 [+0,036, +0,163], aynı sabit zincir kuralıyla +0,064 [0,000, +0,135].
- Bilinen sınırlar: boltz-2.1 eğitim kesim tarihi bilinmiyor (contact@boltz.bio'ya soruldu); dondurulmuş Boltz-2 kolu sabit zincir eşlemesiyle üretildi (homo-multimerlerde dezavantajlı). Düzeltme: dondurulmuş Boltz-2'nin 67 E_MAPPING'inin uzaklık-bağ yapaylığı olduğu tahmini YANLIŞ çıktı; `tools/boltz2_reeval.py` denemesinde (commit d470b88) bu vakalar SMILES adlı bağlarla da gerçek stereo uyuşmazlığı veriyor (C merkezleri ters; bir kısmında yalnız fosfat P sözde-stereo). Hız karşılaştırması yapılmaz.
- Dondurulmuş Boltz-2'nin yeni yolla keşif değerlendirmesi (kullanıcı: "evet, boltz2'yi yeniden değerlendirme işini agy'ye yaz"): Antigravity `tools/boltz2_reeval.py` ile 3 tohum, `artifacts/20261023T173530Z_antigravity_boltz2_yeni_yol/ozet.md`; Claude bağımsız yeniden hesapla doğruladı. Bağlar 1262/1262 modelde SMILES adlarından kuruldu (uzaklığa düşen yok). Tek zincirli ve hetero vakalarda dondurulmuş RMSD birebir; 18-21 homo-multimer vakası farklı (çoğu 15-47 Å'dan < 2 Å'ya). Tohum 20261201: Boltz-2 yeni yol 0,303 (≤ 2 Å ve PB; dondurulmuş keşif PB 0,254), yalnız ≤ 2 Å 0,377. Aynı yolda boltz21 kör - boltz2: +0,193 [+0,136, +0,250] (PB), +0,167 [+0,110, +0,224] (yalnız ≤ 2 Å).
- Bu farkın ana kaynağı E_MAPPING (Boltz-2 66, Boltz-2.1 kör 4). 36'sı yalnız fosfat/fosfonat P "sözde-stereo" uyuşmazlığı; rezonans eşdeğeri oksijenlerden doğabilir, değerlendirme yapaylığı olabilir (dondurulmuş `mapped_rmsd` değiştirilemez). Bunlar stereosuz RMSD ile başarılı sayılırsa (keşif, kural dışı) yalnız ≤ 2 Å farkı +0,057 [+0,004, +0,110], sabit eşlemede +0,035 [-0,018, +0,088]. Yani Boltz-2.1'in kör üstünlüğünün çoğu P sözde-stereo davranışından geliyor; bunun model kalitesi mi değerlendirme yapaylığı mı olduğu açık değil.
- `_sabit` kol dondurulmuş kolun makbuz numaralandırmasıyla aynı değil (cebe yakın açgözlü zincir seçimi); `boltz_api_eval.py` belgesi düzeltildi.
- Kullanıcı: "boltz2 align edilmemiş hali bu bence align ettikten sonra iyileşiyor baya". KITE DESIGN_F kayıt 24 (kullanıcı kararı; simetri + dört bağlı fosfor sahte stereo) KITE2 Boltz araçlarına `--kayit24` olarak taşındı (`tools/kayit24_rmsd.py`, commit 0605fac; 16 vakada eski kayıt 24 satırlarıyla durum ve RMSD birebir). Koşu `artifacts/20261023T181935Z_boltz_kayit24/` (3 komut rc=0; `karsilastirma.txt`). Tohum 20261201, N=228:
  - ≤ 2 Å ve PB: Boltz-2.1 cep5 0,526, kör1 0,496; Boltz-2 (k24) 0,377 (3 tohum ort. 0,406); KITE2 0,487, Vina 0,491, GNINA 0,526.
  - Yalnız ≤ 2 Å: Boltz-2 (k24) 0,500 (KITE2 0,504, Vina 0,509): hizalama ve kayıt 24 ile Boltz-2 RMSD'de docking kollarıyla ayırt edilemez (b2 - kite2 -0,004 [-0,083, +0,075]). Ama 28 vakada RMSD ≤ 2 Å iken PB geçersiz; PB dahil b2 - kite2 -0,110 [-0,189, -0,031].
  - Boltz-2.1 kör - Boltz-2: PB dahil +0,118 [+0,057, +0,180]; yalnız ≤ 2 Å +0,053 [+0,004, +0,101]; 2026 diliminde (N=58) GA sıfırı içeriyor. Boltz-2.1'in kazancı çoğunlukla PB geçerliliğinde.
  - Docking kollarına kayıt 24 uygulanmadı; KITE'de docking satırlarında fark çıkmamıştı (fosfor etiketi uyuşmazlığı docking pozlarında oluşmuyor).
- Sıradaki: Boltz yanıtı (kesim tarihi).

## 23.10.2026: UHeM Akademik Hazırlık Programı başvuru belgeleri (taslak)

- TRUBA GPU kuyruğu `normal` QOS ile (öncelik katkısı 0) uzun sürünce kullanıcı UHeM Akademik Hazırlık Programı'nı (400.000 çekirdek-saat, ücretsiz) seçti; belirli GPU türü istenmez, yalnız GPU kullanımı belirtilir (kullanıcı: "a100 gpular da var onlar da işimizi görür"); başvuru hesap@uhem.itu.edu.tr'ye e-postayla (portal geçici kapalı).
- `artifacts/20261023T083241Z_uhem_basvuru/`: `KITE2_UHeM_On_Calisma_Raporu.html` ve `.pdf` (2 sayfa; Edge headless ile yerel yazdırma, yeni paket yok), `eposta_ve_portal_metinleri.md` (e-posta, portal özet ve gerekçe, yürütücünün doğrulayacakları). Rapor yalnız özet sayılar içerir (dev kapısı, havuz tavanı, tanı, eğitim kümesi); kod, molekül girdisi ve nihai küme sonucu yok. zd-humanizer mekanik denetimi: rapor ve e-posta 0 sorun.
- Kullanıcı isteğiyle çerçeve "Boltz-2 tabanlı, algoritma düzeyinde farklı, Vina'dan daha doğru ve hızlı kenetleme algoritması" (hedef olarak; ölçülen sonuç Vina ile eşit) ve rapora 4 SVG şekil eklendi (algoritma akışı, başarı oranları, hata tanısı, eğitim kümesi seçimi); renkler dataviz doğrulayıcısından geçti. PDF 3 sayfa.
- UHeM onaylı hesaplama ortamı değil (ADR-K2-4 TRUBA, ADR-K2-9 MN5); hesap açılırsa kullanıcı kararıyla ADR eklenecek. E-postayı kullanıcı gönderir.

## 23.10.2026: Plan 4 Görev 2/3: barbun ikiz eşdeğerlik işi; havuz işi 1 günlük sınır ve kendini yeniden kuyruğa alma

- Eşdeğerlik işi 6831656 (akya-cuda) yaklaşık 14 saattir Priority'de. Kullanıcı: "bir tane de mirror barbun-cuda yamı göndersek. biri başlarsa öbürünü iptal ederiz. tabi ikisi farklı klasöre çıktı üretmeli". Aynı betik, `sbatch -p barbun-cuda -c 20 -J kite2_equiv20b` (barbun 20'nin katı çekirdek istiyor; ilk gönderim bu yüzden reddedildi): iş 6834765, çıktı `$TROOT/KITE2/artifacts/20261023T045535Z_truba_equiv20_barbun` (çalışma klasörü çıktı adından türer, çakışma yok). TRUBA kodu değiştirilmedi (iki iş de aynı ağaçla koşacak). Barbun GPU türü Slurm'de görünmüyor (TRUBA belgesine göre P100, sm_60; TRUBA torch'u sm_60 içeriyor); koşu `.gpu.csv`'ye yazacak. Bellek isteği yok, kuyruk öntanımlısı çekirdek başına 8,5 GB.
- İzleyici (dizüstü, arka plan): iki işi 2 dk'da bir sorgular; biri başlayınca öbürü hâlâ bekliyorsa `scancel`; aynı anda başlarsa akya kalır. Barbun kazanırsa eşdeğerlik barbun'u doğrular ve havuz işi de barbun'a (`-p barbun-cuda -c 20`) gönderilir.
- Kullanıcı: "tamam, eşdeğerlik geçince 1 günlük sınırı ekle". `tools/truba/pool_array.slurm` güncellendi (TRUBA'ya eşdeğerlik bittikten sonra aktarılacak): `-t 1-00:00:00` (boşluk doldurmaya uygun), `--requeue`, `--open-mode=append`. USR1'de (bitişten 10 dk önce) koşucu durdurulur, yarım tohum `.partial` olarak arşivlenir, öğe `scontrol requeue <dizi>_<i>` ile kendini yeniden kuyruğa alır (en çok `MAX_REQUEUE`=6); TERM (iptal) yalnız arşivler. Yeniden başlayan öğe tamamlanan tohumu atlar, yarım arşivi SHA denetimiyle açıp `pool_run.py` satır kaydından sürdürür. Arşivler önce geçici adla yazılıp yerine taşınır; SHA dosyaları göreli adlıdır (dizüstünde de denetlenir).
- Test (WSL, sahte `pool_run`/`scontrol`/`nvidia-smi`, 10 vaka, scratchpad): `bash -n` tamam; USR1 ile kesme 7/10 kayıtla `.partial` ve requeue çağrısı (çıkış 99); ikinci koşu yarımdan sürdü, iki tohum 10/10 eşsiz satır, `.partial` silindi, SHA OK; üçüncü koşu iki tohumu atladı; TERM yarım arşivledi, requeue yok (çıkış 98); /dev/shm temiz. Gerçek GPU koşusu değildir.
- Sıradaki: eşdeğerlik sonucu; geçerse kod aktarımı (HEAD) ve `sbatch --array=0-7 tools/truba/pool_array.slurm` (kazanan bölümde).

## 22.10.2026: Plan 4 Görev 3 motor tarafı: aday öznitelik kaydı ve havuz koşucusu

- Kullanıcı: "evet, görev 3'e başla" (TRUBA eşdeğerlik işi kuyruktayken).
- Yeni `src/kite2/engine/features.py`; `dock --features` (CLI bayrağı, yapılandırma alanı değil: `config_sha` ve `kite2_v1` çıktısı değişmez). Görev klasörüne `features.jsonl` (F2c havuzunun her adayı: ChemPLP 11 terim ve toplam, havuz sırası ve farkı, uydurma RMSD'si, cila bütçesi; tür ve güven sırası; Boltz güven ölçüleri, ptm/protein_iptm/complex_iplddt/pde, sorgu ile diğer belirteçler arası ortalama PAE ve PDE, en düşük ligand pLDDT; PB'ye yakın reseptör uzaklık oranı ve temas sayıları, kutu uzaklığı; havuz ve ham örnek uzlaşısı, kendi ham örneğinden RMSD), aynı sırayla `candidates.sdf` ve `trunk.npy` (sorgu belirteçlerinde gövde `s` ortalaması ve standart sapması, 2 x 384). Değişen: `score/rescore.py` (`polish` terimleri de döndürür), `engine/rerank.py` (`keep_pool`), `engine/dock.py` (`features`), `engine/cli.py`.
- Yeni `tools/pool_run.py`: eğitim vakalarında tek süreçte (model bir kez) `--features` ile havuz üretimi, parça (`--shard i/n`), sürdürme; dev ve nihai küme kimliklerini reddeder.
- Testler: `tests/engine/test_features.py` (terim toplamı = puan; `keep_pool` seçimi değiştirmez; satır alanları; GPU: `--features` açıkken `poses.sdf` bayt eşit, üç çıktı iki koşuda bayt eşit, öznitelik süresi 0,10 s). `tests/engine -m "not gpu"` 76 geçti, `tests/engine -m gpu` 9 geçti (6 dk), `tests/score` 7, `tests/eval` 35 geçti; hepsi çıkış 0.
- Duman: `pool_run.py` 3 PDBbind vakası (10gs, 13gs, 16pk), tohum 20261101, `kite2_v1`, dizüstü: 3/3 ok, aday 40/40/32, görev 17,6-26,4 s; `~/kite2_wsl/work/20261022T153428Z_pool_smoke`.
- `tools/pool_labels.py` (eval_venv): aday başına `mapped_rmsd`; PB yalnız RMSD ≤ 2 Å adaylarda (diğerleri etikette zaten 0); etiket "≤ 2 Å ve PB". `features.write` adayları 3B işaretli yazar (okuyucu uyarısı giderildi).
- Veri kalitesi denetimi (30 rastgele hazırlanmış PDBbind vakası, tohum 20261101, dizüstü; `~/kite2_wsl/work/20261022T153740Z_pool30`): 30/30 ok, görev ortancası 17,4 s (tek süreç). En iyi ChemPLP adayı (çakışma gidericisi öncesi, F2c seçimine yakın) 8/30 = 0,27; havuz tavanı "≤ 2 Å ve PB" 15/30 = 0,50, yalnız ≤ 2 Å 17/30. Dev diliminde seçilen 0,48, tavan 0,56 (Görev 0). PDBbind'de seçim daha zayıf, tavan benzer: sıralayıcı için seçim açığı geniş, etiketler dengesiz değil. 2,0-2,5 Å arasında kalan 6 vaka var (PDBbind ligand dosyalarının bağ derecesi farkı olabilir; ölçülmedi). Hazırlıkta hata belirtisi görülmedi (pozlar cepte, merkez farkı çoğunlukla 1-2 Å).
- TRUBA dosya kotası: eğitim vakalarının açık klasör aktarımı 6.260 vakada "Disk quota exceeded" ile durdu (hesapta 996.944 dosya, scratch ve home ortak; sınır yaklaşık 1 milyon). İlk aktarım denemesi hiç aktarmadan bitmişti (betik stdin'den okunurken ilk `ssh` betiğin kalanını yuttu; `ssh -n` ile düzeltildi). Kullanıcı kararı ("Evet, sil ve arşivli düzene geç"): yarım vaka klasörü (56.341 dosya) ve uv indirme önbelleği (32.270 dosya) TRUBA'da silindi; dosya sayısı 935.342. Kullanıcının diğer klasörlerine dokunulmadı.
- Arşivli düzen: `tools/truba/sync_train_cases.sh` hazırlığı ok 10.161 kimliği sıralayıp 8 parçaya böler (`[i::8]`), parça başına `shard_<i>.tar.gz` (toplam 2,3 GB) ve `shard_<i>.txt`; TRUBA `$TROOT/data/20261022T134919Z_train_prep/`, SHA256SUMS denetimi AKTARIM_TAMAM. `tools/truba/pool_array.slurm`: parça /dev/shm'ye açılır, iki tohum, tohum başına sonuç tek arşiv, süre sonu ya da iptal sinyalinde yarım tohum `.partial` olarak arşivlenir.
- Eşdeğerlik işi 6831656 akya-cuda'da tek bekleyen iş (Priority; düğümlerin 11'i dolu, 2'si kısmen dolu, 3'ü kapalı). Başlayınca yaklaşık 20 x 30 s.
- Sıradaki: eşdeğerlik sonucu; geçerse `sbatch --array=0-7 tools/truba/pool_array.slurm` (önce kod aktarımı, HEAD).

## 22.10.2026: Plan 4 Görev 2: TRUBA ortamı kuruldu, eşdeğerlik işi kuyrukta

- Kullanıcı: "vpn bağladım. trubada kurabilirsin. scratch/study/kite2 içinde olabilir." Kök `/arf/scratch/zduzgun/Studies/kite2` (var olan `Studies` klasörü).
- TRUBA keşfi: GPU bölümleri akya-cuda (4 GPU/düğüm) ve barbun-cuda (2 GPU/düğüm). Deneme işi (debug, akya): Tesla V100-SXM2-16GB, sürücü 565.57.01 (CUDA 12.7), compute 7.0. A100 değil. Giriş düğümünden PyPI ve astral.sh erişimi var.
- Sapmalar (PLAN4 Görev 2 uygulama notu, koşudan önce yazıldı): `torch==2.14.1+cu126` (sm_70 içeriyor); cuEquivariance çekirdekleri yok, TRUBA koşuları `configs/kite2_v1_nokernels.json`. Diğer paketler dizüstü boltz_venv sürümlerine sabit (CUDA'ya özgü satırlar hariç; kurulum betiği pin denetimi geçti).
- Yeni dosyalar: `tools/truba/sync_to_truba.sh` (git HEAD + third_party/boltz-2.2.1 + seçili vaka girdileri, SHA256 denetimli aktarım), `tools/truba/setup_truba_env.sh` (`~/kite2_wsl` -> `$TROOT/kite2_wsl` bağlantısı; kod değişmeden aynı yollar), `tools/truba/equiv20.slurm`, `tools/truba_equiv.py` (dizüstünde değerlendirme ve dondurulmuş ölçüt), `configs/kite2_v1_nokernels.json`, `configs/truba_equiv20_ids.txt`.
- Aktarım: ilk deneme `SYNC.sha256` kendi özetini içerdiği için denetimde FAILED (betik düzeltildi; ilk denemenin hazırlık klasörü `~/kite2_wsl/work/truba_sync.WGNb` silinmedi). İkinci aktarım commit f49b522, 20 vaka, AKTARIM_TAMAM.
- Kurulum (giriş düğümü): çıkış 0. Ağırlıklar BENCH_F SHA256'larıyla OK; hızlı yükleme önbelleği dizüstüyle bayt eşit (state_dict.pt a58bdca2..., hparams.pt bc713f0f...); Boltz taban denetimi tamam. Günlük `$TROOT/setup_truba_env.log`.
- Eşdeğerlik işi 6831656 (akya-cuda, 1 GPU, 10 çekirdek), çıktı `$TROOT/KITE2/artifacts/20261022T151122Z_truba_equiv20`; kuyrukta (Priority).

## 22.10.2026: Plan 4 Görev 1 tamam: PDBbind eğitim kümesi 10.631 seçildi, 10.161 hazırlandı

- PDBbind arşivi SHA256'ları kite-judge `PL_SHA`/`INDEX_SHA` ile doğrulanıp yalnız `*_protein.pdb` ve `*_ligand.sdf` açıldı: `~/kite2_wsl/work/20261022T134514Z_pdbbind_extract` (14 GB).
- `tools/train_set.py` (prep_venv; dizi, parmak izi, INDEX ve peptit kuralları kite-judge `kite_judge_data.py`'den aynen; MMseqs2 18-8cc5c, `easy-search --min-seq-id 0.0 -c 0.5 --cov-mode 0`, sorgu BENCH_F'in 1515 seçim kaydının cep zinciri, hedef adayların bütün zincirleri). Çıktı `artifacts/20261022T134824Z_train_set` (candidates.tsv, train_ids.txt, manifest.tsv, summary.json); çıkış 0.
- Sayılar (19.037 kompleks): eğitimde 10.631; çözünürlük > 2,5 Å ya da NMR 3.750; peptit (n-mer) 1.678; molekül ağırlığı 200-800 dışı 1.653; kovalent 533; sızıntı "benzer" 473; izinsiz element 106; eksik ligand yapısı 98; peptit SMARTS 45; çok parçalı 43; ağır atom > 85 23; SDF okunamadı 4. Eğitimde katmanlar: tanıdık hedef yeni ligand 7.109, yeni hedef 3.522.
- Karar notu (plan belirsizliği): sızıntı katmanı DESIGN_F'teki gibi bağımsız en yüksek değerlerle (en yüksek dizi kimliği ve en yakın ligand ayrı ayrı); aynı çift şartı aranmaz, bu daha çok kompleks çıkarır. BENCH_F tarafında 1512 vaka yerine 1515 seçim kaydı (üst küme) kullanıldı.
- Hazırlık: `artifacts/20261022T134919Z_train_prep` (records.jsonl, ccd.json, betik kopyası), vakalar `~/kite2_wsl/work/20261022T134919Z_train_prep/cases`. CCD: 122 kod (116 indirildi, 6 önbellekte), çıkış 0. `run` 28 işçi, 16:50-17:17 (27 dk), çıkış 0. Sonuç: 10.161 ok, 470 E_PREP (sorgu üretimi makrosiklik kapsam dışı 210, diğer sorgu hataları 44, atanmamış stereo yaklaşık 20; reseptörde tiplenemeyen metal Hg 56, As 42, Yb 31, Li 7, Y 7; iki ayrıştırıcının da reddettiği 12). Hata türleri BENCH_F hazırlığının kapsam sınırlarıyla aynı; başarısızlar eğitime girmez. Görev 1 tamam.
- Not: `artifacts/` `.gitignore` içinde; artifact klasörleri commit'e girmez, bütünlük SHA256 kayıtlarıyla.
- Sıradaki: Görev 2 (TRUBA ortamı ve 20 vakalık eşdeğerlik; VPN gerekir) ve Görev 3'ün motor tarafı (`features.jsonl`, dizüstünde yazılıp test edilebilir).

## 22.10.2026: Plan 4 Görev 1 ara adım: hazırlık hattı yeniden kuruldu, 20 vakalık eşdeğerlik geçti

- Durum tespiti: BENCH_F hazırlığı (kite-judge 2.0.0 `prepare`) eski `~/lipdock_wsl` ortamında koşuyordu; ortam, worktree ve CCD önbelleği WSL kaybında gitti. Kod `../KITE` deposunda `kite-judge-v2.0.0` etiketinde (3ab2daf) duruyor.
- Kullanıcı kararları (22.10.2026): hazırlık ortamı kurulumu ("Evet, kur"; PyPI 114,8 MB) ve RCSB CCD bileşen dosyalarının indirilmesi ("Evet, indir").
- `tools/wsl/setup_prep_env.sh`: `~/kite2_wsl/prep_venv` (Python 3.13.15; KITE `envs/prep.lock`: pdbfixer 1.12.0, OpenMM 8.6.1, meeko 0.8.0, gemmi 0.7.5, rdkit 2025.9.4, scipy 1.17.0, numpy 2.3.5); kod `git archive` ile `~/kite2_wsl/package/kite_judge_2.0.0` (package, src, üç araç; ../KITE'ye yazılmaz). Kayıt `artifacts/20261022T133944Z_prep_env` (ilk koşu, `src` eksikti: `kitedock` içe aktarılamadı) ve `artifacts/20261022T134038Z_prep_env` (düzeltilmiş, 118 dosya). Çıkış 0.
- `tools/prep_cases.py`: `ccd` (önceden indirme, geçici dosya + yeniden adlandırma, SHA256), `run` (vaka başına ayrı süreç `kite_judge.prep_user --box-ligand <ligand>`, 900 s, KITE2 vaka düzeni, sürdürme), `equiv` (dondurulmuş ölçüt, PLAN4 Görev 1).
- Eşdeğerlik: `artifacts/20261022T134304Z_prep_equiv20` (girdili dev vakalarından ilk 20; işçi 10). CCD: 24 kod, 24'ü BENCH_F F1 önbellek SHA256'larıyla eşit. Hazırlık 20/20 ok; `equiv` 20/20 eşit, `passed` true (çıkış 0). Tek fark türü OpenMM tarih satırı; ölçüt koşudan önce PLAN4'e yazıldı.
- Sıradaki: PDBbind aday listesi (çözünürlük, ligand süzgeçleri), MMseqs2/ECFP4 sızıntı tablosu, eğitim kümesi hazırlığı.

## 22.10.2026: Plan 4 onaylandı (ADR-K2-11); kapı (a) tam sayı denetimi eklendi

- Kullanıcı kararı: "evet, plan 4'ü onaylıyorum, tam sayı denetimi de eklensin". `docs/PLAN4_RANKER.md` durumu ONAYLANDI; DESIGN bölüm 5 güncellendi (tek öğrenilmiş bileşen poz sıralayıcısı); ADR-K2-11.
- Yeni `tools/dev_gate_exact.py` (SHA256 43d36b72...ebcfed3): `dev_gate.check`'i aynen çağırır, başarıları tam sayı sayar, Vina sayısını dondurmadaki oranla bayt düzeyinde denetler; karar `pass_exact`. Dondurulmuş dosyalar değişmedi. Test `tests/eval/test_dev_gate_exact.py` (Vina ile birebir aynı başarılar: geçmez; bir fazla: geçer).
- Komutlar: `PYTHONPATH=src:tools ~/kite2_wsl/eval_venv/bin/python -m pytest tests/eval -q` 35 geçti (çıkış 0). `tools/dev_gate_exact.py` kite2_v1 kapı girdileriyle: `kite2_k` 331, `vina_k` 331, `n_tasks` 684, `gate_a_float` true, `gate_a_exact` false, `pass_exact` false (çıkış 3; `artifacts/20261022T065252Z_dev_gate_kite2_v1/gate_exact.json`).
- Sıradaki: Plan 4 Görev 1 (PDBbind eğitim kümesi ve sızıntı süzgeci).

## 22.10.2026: Dev kapısı `kite2_v1` sonucu: (a) beraberlik, geçmedi; havuz tavanı ölçüldü

- Koşu `artifacts/20261022T065252Z_dev_gate_kite2_v1` (betik `dev_gate_v1.sh`: üç tohum `kite2_run`, her tohumda `pilot_report`, sonra `dev_gate.py check`, `diag_frames.py`); bütün çıkış kodları 0. Tohumlar 20261201/02/03 başlangıç yükü 0,56/0,92/0,85.
- `gate.json`: `kite2_dev_rate` 0.4839181286549708, `vina_dev_rate` 0.48391812865497075, `gate_a` true, `median_wall_s` 26.523 (n 213), `gate_b` true, `frozen_files_changed` {}, `pass` true.
- Tam sayı denetimi: KITE2 684 görevde 331 başarı (111 + 110 + 110), oran tam 331/684; dondurulmuş Vina oranı da tam 331/684 (`float(Fraction(331, 684))` dondurmadaki değerle bayt eşit). İki oran eşit; `gate_a` yalnız kayan nokta toplama sırası farkıyla (1 ulp) true. Kural "kesin büyük" olduğu için kapı (a) geçilmedi; kapı geçmedi sayılır. AGENTS.md gereği durulur ve kullanıcıyla konuşulur. Kapı (b) geçti. Not: dondurulmuş `dev_gate.py` değiştirilmedi; sonraki kapıda (Plan 4 Görev 6) yanına tam sayı karşılaştırması eklenmesi önerilecek (kullanıcı kararı).
- Tohum başına "≤ 2 Å ve PB": 0,4868 / 0,4825 / 0,4825; aynı tohumda eksi Vina -0,004 [-0,075, 0,070], -0,009 [-0,083, 0,066], +0,013 [-0,057, 0,088]; eksi GNINA -0,039, -0,018 [-0,092, 0,057], -0,022 [-0,092, 0,053]. Süre ortancası 26,5 / 26,5 / 26,6 s.
- Tanı (tohum 1, `diag_s20261201`, girdili 213): ok_2A 115, yanlış yönelim 48, yanlış konformer 35, yanlış yer 11, E_NO_VALID_SAMPLE 4; Boltz örneklerinde ≤ 2 Å kahin 0,657, güven puanı seçimi 0,423.
- ADR-K2-10 gereği `kite2_v1` nihai kümede koşulmaz; ara sürüm olarak kalır.
- Plan 4 Görev 0 (havuz tavanı; plan onayı beklerken yalnız GPU'suz ölçüm): `artifacts/20261022T122838Z_pool_ceiling_kite2_v1` (betik kopyası `code/pool_ceiling.py`, SHA256 2a8f4469...e0a1; çıkış 0). `poses.sdf`'in bütün kayıtları docking kollarıyla aynı yoldan (`mapped_rmsd`, `PBChecker`). Seçilen (ilk kayıt) 331/684 = 0,484, kapı sayısıyla aynı (denetim). Tavan "≤ 2 Å ve PB" 385/684 = 0,563 (tohumlar 0,561 / 0,566 / 0,561); yalnız ≤ 2 Å tavanı 0,601. Fark 7,9 puan; durma kuralı (5 puandan az) tetiklenmedi. Sınır: `poses.sdf` örnek başına yalnız en iyi ChemPLP adayını tutar; ölçülen tavan alt sınırdır (tohum 1'de ham Boltz örneklerinde ≤ 2 Å kahini 0,657).
- Sıradaki: kullanıcıyla kapı sonucu ve Plan 4 onayı.

## 22.10.2026: Dev kapısı tohum 1 ara bakış; ADR-K2-10; Plan 4 taslağı

- Tohum 20261201 tamam (`artifacts/20261022T065252Z_dev_gate_kite2_v1/report_s20261201`, ana betiğin kendi raporu; kapı değil): 228 vaka, "≤ 2 Å ve PB" 0,4868 (yalnız ≤ 2 Å 0,5044; PB ok içinde 0,98); durum ok 209, E_INPUT_MISSING 15, E_NO_VALID_SAMPLE 4. Aynı tohumda eksi Vina -0,004 [-0,075, 0,070], eksi GNINA -0,039 [-0,118, 0,039]. Süre (girdili 213 vaka): ortanca 26,5 s, p90 29,6 s. Kapı (a) eşiği 0,48392; karar üç tohumla `dev_gate.py check`. Ayrı bekleyici (`interim_s1`, ikinci değerlendirme) gereksiz kaldığı için hiçbir şey yazmadan durduruldu.
- ADR-K2-10 (kullanıcı kararı): kapı geçse de `kite2_v1` nihai kümede koşulmaz; nihai küme öğrenilmiş sıralayıcılı son motorla, aynı dev kapısından sonra bir kez.
- `docs/PLAN4_RANKER.md` taslak (onay bekliyor): PDBbind v2020.R1 ve BENCH_F sızıntı süzgeci, TRUBA A100'de havuz üretimi, iki önceden yazılmış sıralayıcı (L1 ağaç, L2 küçük ağ; scikit-learn 1.6.1 kurulu), dev karşılaştırması ve dondurulmuş dev kapısı. Kurulu olmayan: MMseqs2 (onay gerekir).

## 22.10.2026: stage3c bitti; `kite2_v1` seçildi, Görev 6 (dev kapısı) başladı

- İlk başlatma kapı korumasıyla durdu (`kite2_run` E_MAKINE_MESGUL, yük 2,56; profil koşusundan hemen sonra; hiç vaka koşulmadı). Klasörler `artifacts/20261022T0357*_sweep_s5_*`, nedeni `HATA.txt`. Yeniden koşu yük 1,0 altına düşünce: `artifacts/20261022T035855Z_sweep_s5_n10_s30_k`, `..._042846Z_sweep_s5_n10_s30_r0_k`, `..._045933Z_sweep_s5_n10_s40_r0_k`, `..._061643Z_sweep_s5_n15_s30_r0_k`; özet `artifacts/20261022T065005Z_sweep_summary_stage3c.json`. Her ayarda koşu, rapor, tanı çıkışı 0.

  | Ayar | ≤ 2 Å ve PB | süre ortancası (s) | p90 | predict | eksi Vina [GA] |
  |---|---|---|---|---|---|
  | n10 s30 r1 | **0,517** | **26,9** | 30,5 | 17,7 | 0,000 [-0,150, 0,150] |
  | n10 s30 r0 | 0,450 | 28,5 | 31,4 | 16,4 | -0,067 [-0,200, 0,067] |
  | n10 s40 r0 | 0,467 | 31,4 | 35,5 | 20,6 | -0,050 [-0,183, 0,083] |
  | n15 s30 r0 | 0,483 | 30,3 | 34,4 | 21,7 | -0,033 [-0,167, 0,100] |

  PB (ok içinde) hepsinde 1,00. Geri dönüşüm 0 beklenen hız kazancını vermedi (yükleme ve rescore süreleri koşudan koşuya 0,5-1 s oynuyor; ölçüm gürültüsü). n10 s40 r0 koşusunun izleme günlüğünde tek 2.657 s boşluk var (bilgisayar uykusu; görev süreleri etkilenmedi, en uzun 37,9 s).
- DESIGN kuralıyla seçim: `s5_n10_s30_k` (ortanca < 30 s olanlar içinde en yüksek başarı). `configs/kite2_v1.json` aynı içerik. Not: 60 vakalık ayar kümesinde Vina ile fark 0; dev kapısı (228 vaka, 3 tohum, Vina 0,48392'den kesin büyük) belirsiz.
- Görev 6: `tools/kite2_run.py --ids splits/dev_ids.txt --config configs/kite2_v1.json`, tohumlar 20261201/02/03; `tools/pilot_report.py`; `tools/dev_gate.py check --freeze artifacts/20261021T093610Z_dev_gate/protocol_freeze.json`. Koşuyor.

## 22.10.2026: Hız profili; küçük tarama (stage3c) başladı

- Kullanıcı kararı: "Profil + küçük tarama". Profil betiği (tek süreç, model bir kez yüklenir, Boltz2 üst modülleri ve her adımdaki ağ çağrısı `cuda.synchronize` ile zamanlanır) klasörlerde kopyasıyla: `artifacts/*_speed_profile` (10QH, 9PSQ; değişkeler), `*_speed_profile_det` ve `*_speed_profile_nodet` (belirlenimci kip açık ve kapalı). Dizüstü, eşzamanlı GPU işi yok; çıkış 0.
- Bulgular (n10 s50, 10QH sıcak, `predict_step` 21,9 s): difüzyon ağı 10,9 s, fiziksel yönlendirme ve örnekleyici geri kalanı yaklaşık 7 s (yönlendirme kapalıyken `predict_step` 13,4 s), güven modülü 2,4 s, pairformer 1,8 s. Süreç içi ilk tahmin sıcaktan yaklaşık 5 s yavaş (çoğu `template_module` ilk çağrısı, 2,3-3,7 s); `kite2_run` her görevi ayrı süreçte koştuğu için bu soğuk maliyet kapı süresinin içindedir. Tek parti (`max_parallel_samples` 10) kazanç vermedi (24,0 s). Geri dönüşüm 0: 1-3 s kazanç. 30 adım: 8,7 s kazanç (ağ ve yönlendirme adımla doğrusal). Belirlenimci kipin maliyeti 1-3 s (ölçüm gürültüsü düzeyinde); korunuyor.
- Tahmin (n10 s50 kapı süresi 35,1 s üzerinden): 30 adım yaklaşık 26 s, 30 adım ve geri dönüşüm 0 yaklaşık 25 s, 40 adım ve geri dönüşüm 0 yaklaşık 29 s, 15 örnek 30 adım geri dönüşüm 0 yaklaşık 30 s (sınırda).
- Tarama (stage3c): `configs/sweep/s5_n10_s30_k`, `s5_n10_s30_r0_k`, `s5_n10_s40_r0_k`, `s5_n15_s30_r0_k`; aynı 60 vaka ve tohum. Seçim DESIGN kuralıyla (ortanca < 30 s, en yüksek "≤ 2 Å ve PB").

## 22.10.2026: Plan 3B Görev 5 bitti; hiçbir ayar 30 s altında değil, Görev 6 (dev kapısı) koşulmadı

- Koşu: 4 ayar, 60 vakalık ayar kümesi (`artifacts/20261021T121320Z_tuning_ids/ids.txt`), tohum 20261201, dizüstü, eşzamanlı başka GPU işi yok; her ayarda koşu, rapor ve tanı çıkışı 0. Klasörler `artifacts/20261021T193438Z_sweep_s4_n10_s50_k`, `..._201134Z_sweep_s4_n15_s50_k`, `..._205604Z_sweep_s4_n10_s100_k`, `..._215358Z_sweep_s4_n15_s100_k`.

  | Ayar | ≤ 2 Å ve PB | PB (ok içinde) | süre ortancası (s) | predict | load_model | rescore |
  |---|---|---|---|---|---|---|
  | n10 s50 | **0,533** | 1,00 | 35,1 | 26,4 | 3,1 | 2,2 |
  | n15 s50 | 0,450 | 1,00 | 41,2 | 31,4 | 3,3 | 3,7 |
  | n10 s100 | 0,500 | 1,00 | 55,1 | 42,6 | 4,5 | 4,2 |
  | n15 s100 | 0,517 | 1,00 | 67,8 | 55,1 | 4,7 | 4,7 |

  n10 s50 eksi Vina +0,017 [-0,117, 0,150], eksi GNINA 0,000 [-0,150, 0,150] (60 vaka; üstünlük yok). Ayarlar arası farklar bu örnek boyutunda gürültü düzeyinde.
- DESIGN kuralına göre seçim yok (ortanca < 30 s koşulu sağlanmadı); dev kapısı koşulmadı, kullanıcıyla tartışılacak.
- Süre ayrıştırması (n10 s50, ortanca): predict 26,4 s, sürecin ölçülmeyen kısmı (Python başlangıcı, içe aktarma) 1,7 s, model yükleme 3,1 s, rescore 2,2 s, build+featurize 1,1 s. Dört ayardan kaba doğrusal uyum: predict ≈ 10 s sabit + 0,032 s × örnek × adım (BELİRSİZ: sabit kısmın gövde, geri dönüşüm ya da yönlendirme kurulumu arasında dağılımı profillenmedi). 30 s için predict yaklaşık 21 s altına inmeli.
- Sıradaki iş: kullanıcı kararı (seçenekler: sabit maliyetin profillenmesi ve geri dönüşüm 0, daha az adım, daha az örnek, model yükleme ve cila bütçesi kısaltma).

## 21.10.2026: Plan 3B onaylandı; Görev 1-4 tamam (ChemPLP yeniden sıralama motorda), Görev 5 koşuyor

- Kullanıcı onayı: "evet, onaylıyorum, tüm görevleri tamamla" (`docs/PLAN3B_RESCORE.md`). Antigravity'ye paralelde "yanlış konformer" analizi verildi (ADR-K2-7; çıktı `artifacts/*_antigravity_konformer`, bu kayıt yazılırken klasör yoktu).
- Görev 1 (commit 06d1265, 983cc17): `legacy_kite/src/kitedock` ChemPLP kesin puanı, Nelder-Mead cilası ve tipleme modülleri `src/kite2/score/` altına bayt olarak aynı kopyalandı (`KAYNAK.md`); `__init__.py` yeniden yazıldı (Numba önbelleği `~/kite2_wsl/cache/numba`), `rescore.py` KITE2 uyum katmanı (Boltz ağır atom pozuna torsiyon ağacı uydurma, puan, cila, üç ana eksende 180 derece ters çevirme). `.gitignore` artık yalnız kökteki `/data/` klasörünü dışlıyor (parametre tabloları izleniyor). Testler `tests/score` 7 passed (bayt eşdeğerliği; KITE paketiyle ayrı süreçte sayısal eşdeğerlik; kristal pozu kendi ters çevrilmişlerinden iyi puan, 3 dev vakasında en az 2).
- Görev 2-3 (`tools/rescore_offline.py`, commit bb2270c, 0548a92, 8f3bb83; GPU yok): mevcut tavan deneyi pozları üzerinde önceden yazılmış seçenekler; değerlendirme `pilot_report.py` ile docking kollarıyla aynı yoldan.
  - Klasörler: `artifacts/20261021T172710Z_rescore_offline_s3_phys_pocket_n15` (ilk koşu, R0-F3), `..._173659Z_...` (başarısız: günlük satırında `KeyError`, `HATA.txt`), `..._173735Z_...` (son, R2c ve F2c dahil; tablo bu klasörden), `artifacts/20261021T174641Z_rescore_offline_s3_phys_pocket_n5`.
  - 15 örnek (60 vaka, Vina 0,517):

    | Seçenek | ≤ 2 Å ve PB | ≤ 2 Å | PB (ok içinde) | eksi Vina [GA] |
    |---|---|---|---|---|
    | R0 güven (bugünkü) | 0,467 | 0,467 | 0,95 | -0,050 [-0,217, 0,117] |
    | R1 ChemPLP | 0,433 | 0,433 | 0,98 | |
    | R2 ChemPLP + cila | 0,450 | 0,500 | 0,80 | |
    | R3 R2 + güven sıra ortalaması | 0,417 | 0,483 | 0,73 | |
    | F2 cila + ters çevirme havuzu | 0,483 | 0,533 | 0,82 | |
    | F3 F2 + güven sıra ortalaması | 0,400 | 0,483 | 0,75 | |
    | R2c (R2 + çakışma gidericisi) | 0,500 | 0,500 | 1,00 | -0,017 [-0,183, 0,150] |
    | F2c (F2 + çakışma gidericisi) | **0,533** | 0,533 | 1,00 | +0,017 [-0,133, 0,167] |

    Tavan (55 pozlu vaka): özgün örnekler 35, cilalı 35, ters çevirme havuzu 42. Yeniden sıralama süresi ortanca 2,2 s (en çok 5,8 s).
  - 5 örnek (`artifacts/*_rescore_offline_s3_phys_pocket_n5`): R0 0,400, F2c 0,517 (Vina ile fark 0,000 [-0,150, 0,150]); tavan özgün 28, havuz 36; süre ortanca 1,0 s.
  - Sapma 1 (planda kayıtlı): ilk koşuda cilalı seçimlerin bütün PB hataları `minimum_distance_to_protein` idi (ChemPLP apolar temaslarda protein H atomlarını görmüyor); R2c ve F2c eklendi (Plan 3 Görev 2 çakışma gidericisi son adım olarak; yeni parametre yok). Seçim: F2c (iki örnek sayısında da en yüksek). Seçenekler aynı 60 vakada karşılaştırıldı; iyimserlik payı var, karar 228 vakalık kapıda.
- Görev 4 (commit f86f5a8): `EngineConfig.rescore` (`none` | `chemplp_flip`), `src/kite2/engine/rerank.py` (F2c akışı; çevrimdışı seçimle bire bir aynı, `tests/engine/test_rerank.py`), `inputs.with_prep` (hazırlık dosyaları `receptor.pdbqt` kutu klasöründen, `query.pdbqt` sorgu SDF'inin yanından adla bulunur; `tools/kite2_run.py` dondurulmuş olduğu için CLI argümanı eklenmedi; PDBQT yoksa torsiyon ağacı SDF'ten, `Ligand.from_mol`), `E_RESCORE_INPUT` girdi hatası (çıkış 2).
  - Belirlenimcilik hatası bulundu ve düzeltildi: fiziksel yönlendirme açıkken aynı tohumla iki koşunun pozları farklıydı (yeniden sıralama kapalıyken de; bir örneğin güven puanı 0,5563 ile 0,5551). Kaynak: Boltz potansiyel gradyanlarındaki CUDA `scatter_reduce(sum)` atomik toplaması. Düzeltme: `driver.deterministic` (yönlendirme açıkken örnekleme `torch.use_deterministic_algorithms(True, warn_only=True)`), `CUBLAS_WORKSPACE_CONFIG=:4096:8` sürücü içe aktarılırken. Sonra iki koşu bayt olarak aynı. Önceki fiziksel yönlendirmeli tarama sonuçları (s2_phys_*, s3_*) belirlenimsiz koşuldu; doğruluklarına etkisi küçük gürültü düzeyinde (BELİRSİZ, ölçülmedi).
  - Testler: `tests/engine tests/score tests/boltz -m "not gpu"` 88 passed; `tests/engine -m gpu` 8 passed (335,5 s; yeni `test_rescore_smoke_and_determinism`); `tests/eval` 34 passed.
- Görev 5 (commit 7411de3): `configs/sweep/s4_n{10,15}_s{50,100}_k.json` (cep koşullandırması, fiziksel yönlendirme, `chemplp_flip`, çekirdek açık), 60 vaka, arka planda koşuyor (`TAG=stage3b`; sonuç 22.10.2026 kaydında).

## 21.10.2026: Tavan deneyi (cep koşullandırması, 5 ve 15 örnek)

- Kullanıcı kararı: "Tavan deneyi" (cep koşullandırması açık, örnek sayısı artırılır, en iyi örnek tavanı ölçülür).
- Koşu (commit 1216c51; git dışı `sweep.sh`, artık her ayardan sonra `tools/diag_frames.py` da koşuyor; `CONFIGS='s3_phys_pocket_n5 s3_phys_pocket_n15' TAG=stage1b`): 15:23 ile 17:12 UTC, bütün adımlar çıkış 0. Aynı 60 vaka ve tohum 20261201. Klasörler `artifacts/<damga>_sweep_s3_phys_pocket_n5/`, `..._n15/` (rapor ve `diag/`), özet `artifacts/*_sweep_summary_stage1b.json`.
- Not: 16:5x UTC civarında kullanıcının Antigravity ajanı (ADR-K2-7) CPU'da hafif analiz koştu; n15 süre ölçümü az etkilenmiş olabilir.
- Sonuçlar (60 vaka; Vina 0,517, GNINA 0,533; betimleyici):

  | Ayar | ≤ 2 Å ve PB | PB geçerli (ok içinde) | Süre ortanca | Çıkarım ortanca | Tavan ≤ 2 Å (56 vaka) | Güvenle seçilen ≤ 2 Å (56) |
  |---|---|---|---|---|---|---|
  | s2_phys_none (cep kapalı, 5) | 0,350 | 0,84 | 34,6 s | 27,0 s | 0,429 | 0,411 |
  | s3_phys_pocket_n5 | 0,400 | 0,89 | 33,8 s | 27,3 s | 0,500 | 0,429 |
  | s3_phys_pocket_n15 | 0,467 | 0,95 | 60,0 s | 53,7 s | 0,625 | 0,500 |

  n15 eksi Vina -0,05 [-0,217, 0,117], eksi GNINA -0,067 [-0,20, 0,067] (eşleşik bootstrap; aralık sıfırı içeriyor). Aynı 56 vakada Vina ≤ 2 Å 0,571.
- Hata sınıfları: cep koşullandırması "yanlış yer"i 8'den 2'ye indirdi (n5); n15'te ≤ 2 Å 28, yanlış yönelim 14, yanlış konformer 10, yanlış yer 3.
- Yorum: 15 örnekte tavan (0,625) Vina'nın üstüne çıkıyor; açık artık iki yerde: (1) sıralama (güven puanı 0,50 ile tavan 0,625 arası), (2) süre (60 s, hedef < 30 s). İkisi de ayrı plan gerektirir (KITE2'nin kendi fiziksel puanıyla yeniden sıralama ve yerel yönelim araması; çok örnek için hız: çekirdekler, adım sayısı).
- Sıradaki iş: Antigravity analiz ve literatür notları (`artifacts/20261021T164830Z_antigravity_analiz`, sürüyor) gelince plan taslağı; kullanıcı onayı beklenir.

## 21.10.2026: Plan 3 Görev 4 aşama 1 tamam; tanı: doğruluk tavanı Vina'nın altında, aşama 2'ye geçilmedi

- Koşu (commit 70f836e; betik git dışı `sweep.sh`, `CONFIGS='s2_none_none s2_phys_none s2_none_clash s2_phys_clash' TAG=stage1`): 12:13 ile 14:51 UTC, bütün koşu ve rapor adımları çıkış 0. Vakalar `artifacts/20261021T121320Z_tuning_ids/ids.txt` (60 dev vakası, `random.Random(20261022)`, SHA256 a623509b...); tohum 20261201; ayar r1/s100/n5, çekirdek kapalı. Klasörler `artifacts/<damga>_sweep_<ayar>/`, özet `artifacts/20261021T145110Z_sweep_summary_stage1.json`.
- Sonuçlar (60 vaka; aynı vakalarda Vina 0,517, GNINA 0,533; betimleyici):

  | Ayar | ≤ 2 Å ve PB | ≤ 2 Å | PB geçerli (ok içinde) | Süre ortanca | Çıkarım ortanca |
  |---|---|---|---|---|---|
  | s2_none_none | 0,233 | 0,283 | 0,50 | 26,8 s | 17,0 s |
  | s2_phys_none | 0,350 | 0,383 | 0,84 | 34,6 s | 27,0 s |
  | s2_none_clash | 0,283 | 0,283 | 0,90 | 25,9 s | 18,3 s |
  | s2_phys_clash | 0,350 | 0,367 | 0,93 | 34,9 s | 27,9 s |

  Seçim kuralıyla (ortanca < 30 s) `s2_none_clash`. Fiziksel yönlendirme kiralite retlerini kaldırıyor (60 → 5 örnek) ve en yüksek oranı veriyor ama 30 s'yi aşıyor. s2_phys_none'da bir görev 1894 s sürdü (süreç içi; dış süre ölçümünde görünmüyor, BELİRSİZ, incelenecek).
- Tanı (kullanıcı sorusu: "align ettin mi? yapılar hizalı olmayabilir"). Yeni araç `tools/diag_frames.py` (eval_venv; kristal ligand yalnız değerlendirmede), çıktılar `artifacts/20261021T144858Z_diag_frames_phys_none`, `artifacts/20261021T145204Z_diag_s2_*`, kayıt `artifacts/20261021T145204Z_diag_logs`:
  - Çerçeve sorunu yok: 56 vakanın hepsinde `reseptor_hazirlanmis.pdb` CA atomları `protein_kristal.pdb` ile fitsiz 0,000 Å (en az 157 CA); kristal ligand kutu merkezine ≤ 1,95 Å, reseptöre en yakın 1,9 ile 3,3 Å; motorun çıktı reseptörü girdiyle 0,003 Å.
  - Hata sınıfları (s2_phys_none, 56 vaka): ≤ 2 Å 23; doğru yer (merkez ≤ 4 Å) ve doğru şekil (fitli ≤ 2 Å) ama yanlış yönelim 16; yanlış konformer 8; yanlış yer 8; geçerli örnek yok 1.
  - Sıralama sorun değil: süzgeçten geçen örnekler arasında en iyisini seçen tavan (oracle) ≤ 2 Å 0,429; güven puanıyla seçilen 0,411 (56 vaka). Diğer ölçütler (iptm, ligand_iptm, pLDDT) daha düşük. Aynı 56 vakada Vina ≤ 2 Å 0,571, GNINA 0,589, dondurulmuş Boltz-2 0,357. Örneklerin kristale RMSD aralığı vaka başına ortanca 2,1 Å.
  - Vina ile örtüşme (≤ 2 Å): ikisi de 16, yalnız Vina 16, yalnız KITE2 7.
- Sonuç: 5 örnekle mükemmel sıralama bile Vina'nın altında; aşama 2 (hız ayarları, çekirdekler) doğruluğu artıramaz, Görev 5'in 228 vakalık koşusu (yaklaşık 7 saat) bu ayarlarla ara kapıyı geçemez. Plan 3 Görev 4 aşama 2'ye ve Görev 5'e geçilmedi; doğruluğu artıracak yön kullanıcıyla tartışılacak (protokol: kapı geçilemeyecekse durulur).
- Sıradaki iş: kullanıcı kararı. Adaylar (yalnız dev vakaları): cep koşullandırması (`pocket_condition`, şu an kapalı); daha çok örnek ve örnek çeşitliliği; KITE2'nin kendi fiziksel puanıyla yeniden sıralama ve yerel yönelim araması (Vina ve GNINA gömülemez, AGENTS.md).

## 21.10.2026: Plan 3 başladı; Görev 1-3 tamam (yönlendirme, iyileştirme, çekirdekler)

- Kullanıcı yetkisi: "kalan her şeyi yap. tam yetki veriyorum"; aşamalar arasında beklemeden ilerleme ("bitince diğerine geç ... tam yetki veriyorum"). Ara kapı geçilmezse durulur (donmuş protokol). `docs/PLAN3_TUNING.md` yazıldı.
- Görev 1: `EngineConfig.guidance="physical"` (Boltz `physical_guidance_update` potansiyel kümesi, FK kapalı; `sampler.physical_steering`, `kite_sample(steering_override=...)`).
- Görev 2: `EngineConfig.refine="clash"`: `src/kite2/engine/refine.py` (MMFF94 ya da UFF ligand iç enerjisi + sabit reseptörle çakışma cezası, organik vdW / metal kovalent yarıçap toplamının 0,80'i, W_CLASH 100, W_RESTRAIN 1, L-BFGS en çok 500 yineleme; `SOURCE_GAP`); iyileştirme süzgeci bozarsa poz geri alınır ve kaydedilir. Testler `tests/engine/test_refine.py` (tek taraflı yapay çakışma 0,75 eşiğinin üstüne çıkar, stereo korunur, metal koordinasyonu itilmez). İlk denemede W_CLASH 10 yetersizdi, 100 yapıldı; test geometrisi tek taraflı duvar olarak düzeltildi.
- Görev 3: WSL'de gcc yok ve `sudo` şifre istiyor; `ziglang` 0.15.2 (PyPI, 89,2 MiB) `~/kite2_wsl/bin/zig-0.15.2` altına (`tools/wsl/setup_zigcc.sh`, 381 MB). Zig bağlayıcısı GNU'ya özgü `-l:libcuda.so.1` biçimini tanımadığı için sarmalayıcı bunu tam yola çeviriyor (ilk çekirdek koşusu `artifacts/20261021T115341Z_kernels_check` bu yüzden 10/10 `E_INTERNAL`). `fastload.kernel_env` (`use_kernels=True` iken CUDA 13 kitaplık önyüklemesi ve `CC`). `EngineConfig.use_kernels`.
- Testler: `tests/engine -m "not gpu"` 68 passed; `-m gpu` 7 passed (298,8 s; fiziksel yönlendirme ile iyileştirme ve kiral yönlendirme 9RLY'de çıkış 0; sürücü ile CLI aynı yığında 0,0 Å). Commit 2ff2f2e.
- Çekirdek karşılaştırması (`tools/kernels_check.py`, `artifacts/20261021T120110Z_kernels_check`, pilotun ilk 10 vakası, `pilot_v0_inpaint`): durum 10/10, süzgeç 10/10 aynı; top-1 örnek 8/10 aynı. Aynı örnekli vakalarda top-1 koordinat farkı 0,008 ile 0,45 Å (çoğu ~0,01); 2 vakada (8BJK, 8BR1) yakın puanlar yüzünden farklı top-1 seçildi. Çıkarım ortancası 33,8 s'den 31,1 s'ye (yaklaşık %8). Benimseme taramanın ikinci aşamasında seçenek olarak.
- Sıradaki iş: Plan 3 Görev 4 aşama 1 (60 vakalık ayar alt kümesi, geri dönüş 1, 100 adım, 5 örnek; yönlendirme × iyileştirme).

## 21.10.2026: Pilot yeniden koşusu, fosfat onarımı, Görev 10 C derleyicisi engeli

- Kullanıcı isteği: "evet, pilotu yeniden koş ve nvidia-ml-py indir".
- Görev 10: `nvidia-ml-py` 13.615.71 (PyPI, 58 KB) `tools/wsl/setup_cueq.sh` ile kuruldu (`artifacts/<damga>_cueq_env`); motorda yalnız `use_kernels=True` iken CUDA 13 kitaplıklarını önceden yükleyen `fastload.preload_cu13_libs` (commit c224a04; `tests/engine` 65 passed). İçe aktarma artık geçiyor; `pynvml` WSL'de GPU bilgisini okuyamıyor ("Not Supported"), varsayılan değerleri kullanıyor.
- Yeniden koşu (aynı 40 vaka, yalnız sabitleme, commit c224a04; betik git dışı `g9b_rerun.sh`): 11:00 ile 11:26 UTC, çıkış 0. `artifacts/20261021T110017Z_pilot_v0_rerun` (rapor), `..._pilot_v0_rerun_inpaint` (koşu). "≤ 2 Å ve PB" 0,150 (ilk pilot 0,125); ≤ 2 Å 0,325 (0,275); ≤ 5 Å 0,50. Durumlar: ok 27, `E_NO_VALID_SAMPLE` 6, `E_MAPPING` 4, `E_INPUT_MISSING` 3; `E_NO_POSE` 0 (yazıcı düzeltmesi çalıştı). Kiralite reddi 185 örnekten 48 (ilk pilot 76). Başarılı pozlarda PB geçerli 0,370. Aynı vakalarda Vina 0,30, GNINA 0,40; fark eksi Vina -0,15 [-0,325, 0,025]. Süre ortanca 41,1 s (çıkarım 32,6 s).
- Yeni bulgu ve düzeltme: 4 `E_MAPPING` (8CGA, 8FOV, 8RAY, 9GXB) önceki "sözde merkezi atla" düzeltmesinin yan etkisi. Değerlendirici (dondurulmuş, docking kollarıyla aynı) SDF'i okurken stereoyu 3D'den atar ve fosfat fosforu etiketini kimyanın parçası sayar; etiket dönmüş poz "Different chemistry". Düzeltme (commit 7fc1647): sözde merkezler atlanmaz, onarılır (`filters.repair_pseudo_stereo`: etiketi farklıysa iki eşdeğer uç oksijenin koordinatları yer değiştirir; fiziksel olarak aynı poz); süzgeç yine bütün merkezleri denetler. Testler: `tests/engine` 65 passed, `tests/eval` 34 passed (`test_repaired_phosphate_pose_maps_in_evaluator`: SDF gidiş dönüşünde dönmüş etiket reddedilir, onarılmış poz eşlenir).
- Çevrimdışı etki (git dışı `repair_offline.py`, kopyası ve çıktısı yeniden koşu klasöründe): onarım süzgeçten geçen örnek kümesini değiştirmediği için top-1 aynıdır; 4 vakanın top-1 pozu onarılıp aynı değerlendiriciyle değerlendirildi: 8RAY 0,86 Å PB geçerli (başarılı), 8CGA 3,40 Å, 8FOV 3,22 Å, 9GXB 10,15 Å. Düzeltilmiş motorla beklenen pilot: "≤ 2 Å ve PB" 0,175 (7/40), ≤ 2 Å 0,350 (14/40). Bu bir tahmindir, koşu değildir.
- Görev 10 çekirdek koşusu (`artifacts/20261021T112728Z_kernels_check`): çekirdekli koşuların hepsi `E_INTERNAL`: Triton çekirdek başlatıcısını derlemek için C derleyicisi arıyor ("Failed to find C compiler"); WSL Ubuntu'da `gcc` kurulu değil. Sistem paketi gerektirir (kullanıcı eylemi: `sudo apt-get install -y gcc`). Görev 10 burada bekliyor.
- Sıradaki iş: kullanıcı kararı (gcc; Plan 3 yönü: PoseBusters proteine yakınlık açığı, gerçek merkezlerde kiralite ters çevirmesi, hız).

## 21.10.2026: Plan 2 Görev 10 (isteğe bağlı çekirdekler) kurulum düzeyinde kaldı; ek onay gerekiyor

- Uyumluluk (yalnız PyPI sayfaları): boltz 2.2.1 `cuda` ekstrası cu12 paketlerini ister; boltz_venv torch 2.14.1+cu130 olduğu için CUDA 13 yapıları seçildi: `cuequivariance` 0.13.0, `cuequivariance-torch` 0.13.0, `cuequivariance-ops-cu13` 0.13.0 (42,9 MiB), `cuequivariance-ops-torch-cu13` 0.13.0 cp311 (27,2 MiB), eksik bağımlılık `opt-einsum` 3.4.0.
- Kurulum (kullanıcı onayı "evet, indir ve kur"): `tools/wsl/setup_cueq.sh`, 09:56:12 ile 09:56:53 UTC, başarılı; kayıt `artifacts/20261021T095612Z_cueq_env` (paket listesi, içe aktarma denetimi). `cuequivariance_torch.primitives.triangle` içe aktarılıyor; Boltz taban denetimi geçiyor; boltz_venv 6,3 GB. Test `tests/engine/test_kernels.py` 2 passed (sabit sürümler; `use_kernels=True` model yüklenir).
- Denetim koşusu (`tools/kernels_check.py`, `artifacts/20261021T103449Z_kernels_check`, pilotun ilk 10 vakası): çekirdeksiz koşular normal; çekirdekli koşuların hepsi `E_INTERNAL`: `ImportError: Error importing triangle_multiplicative_update from cuequivariance_ops_torch`. Kök neden (git dışı tanı betikleri): (1) `libcue_ops.so` `libnvrtc.so.13`'ü bulamıyor; torch'un CUDA 13 paketleri kitaplığı `site-packages/nvidia/cu13/lib/` altına koyuyor ve torch onu gerektiğinde yüklüyor. Kitaplık `ctypes` ile önceden yüklenince bu adım geçiyor. (2) Ardından `cuequivariance_ops.triton.cache_manager` `pynvml`'i (paket `nvidia-ml-py`) istiyor; PyPI'da bağımlılık olarak listelenmemiş, kurulu değil. Diğer bulunamayan modüller (onnx, tensorrt, e3nn, graphviz vb.) isteğe bağlı eklenti yolları gibi görünüyor (BELİRSİZ).
- Yan bulgu: aynı koşunun çekirdeksiz kısmı pilot düzeltmelerinden (commit 7e4700b) sonra koştu; 8AB4 ve 8BR1'de artık 5/5 örnek süzgeçten geçiyor (pilotta 3/5 ve 2/5 kiralite reddi).
- Durum: Görev 10 tamamlanmadı. Devam için `nvidia-ml-py` indirmesi (ayrıca onay) ve motorda `use_kernels` açıkken CUDA 13 kitaplıklarını önceden yükleyen küçük bir uyum katmanı gerekir; çekirdekler varsayılan motorda kapalı, kurulum mevcut koşulara etki etmiyor.

## 21.10.2026: Plan 2 Görev 9 (dev pilotu) koşuldu; karar noktası: Plan 3'e geçilmedi

- Koşu (ara kapı dondurulduktan sonra, commit f050b1a üzerinde): betik (git dışı `g9_pilot.sh`) 09:37 ile 10:30 UTC, bütün aşamalar çıkış 0. Vakalar `random.Random(20261021).sample(dev_ids, 40)`, `artifacts/20261021T093708Z_pilot_v0/ids.txt` (SHA256 b1217a2b...); tohum 20261201; `tools/kite2_run.py` ile görev başına süreç: `artifacts/20261021T093708Z_pilot_v0_inpaint`, `..._pilot_v0_free`; değerlendirme `tools/pilot_report.py` (eval_venv), rapor `artifacts/20261021T093708Z_pilot_v0/report/report.json`, satırlar `rows_*.tsv`.
- Not: 09:56:12 ile 09:56:53 UTC arasında, kullanıcı onayıyla cuEquivariance kurulumu koştu (Görev 10); sabitleme koşusunun o sıradaki bir görevinin süresi az etkilenmiş olabilir.
- Sonuçlar (40 vaka, tek tohum; betimleyici, küçük örnek, üstünlük ya da aşağılık iddiası yok):
  - Sabitleme (`pilot_v0_inpaint`): "≤ 2 Å ve PB" 0,125; yalnız ≤ 2 Å 0,275; ≤ 1/2/5 Å 0,15/0,275/0,425. Durumlar: ok 24, `E_NO_VALID_SAMPLE` 8, `E_NO_POSE` 5, `E_INPUT_MISSING` 3. Başarılı pozlarda PB geçerli 0,375. Aynı vaka ve tohumda Vina 0,30, GNINA 0,40; fark KITE2 eksi Vina -0,175 [-0,35, 0,0], eksi GNINA -0,275 [-0,45, -0,10]. Son adım sabit atom tanısı 0,003 Å (185 örnek).
  - Serbest (`pilot_v0_free`): "≤ 2 Å ve PB" 0,025; ≤ 2 Å 0,05; RMSD ortanca 6,1 Å. Sabitleme eksi serbest +0,10 [0,025, 0,20].
  - Süre (girdisi olan 37 görev): uçtan uca ortanca 41,1 s (p90 46,9); çıkarım ortanca 32,7 s, model yükleme (içe aktarma ve CUDA dahil) 3,7 s, kurma 0,8 s, öznitelik 0,4 s; kırpılmış belirteç ortanca 227.
- Tanı (git dışı `pilot_diag.py`, dev vakaları):
  1. `E_NO_POSE` (sabitleme 5, serbest 7): KITE2 yazıcısının hatası. `SetKekulize(False)` ile aromatik bağ tipi yazılıyordu; `[nH]` içeren halkalarda RDKit dosyayı geri okurken kekulize edemiyor. Düzeltildi (Kekulé yazım; test `test_pose_sdf_is_readable_for_nh_heterocycle`). Bu vakalar pilotta başarısız sayıldı.
  2. Kiralite retleri (sabitlemede 185 örnekten 76): çoğu fosfatlı ligandlarda (ATP, NAD, FAD, UDP şekerleri). Sorgu SDF'inde fosfat fosforları uç O ile O-/OH ayrımından ötürü "kiral" işaretli; kimyasal değil. Süzgeç artık en az iki eşdeğer uç O/S taşıyan merkezleri denetlemiyor (`pseudo_stereo_atoms`; `# SOURCE_GAP`; test `test_phosphate_pseudo_stereo_is_ignored`). Gerçek merkezlerde de ters çevirme var (örneğin 10QH 5/5, 8C8V 5/5, 8YIF 5/5); kiral yönlendirme Plan 3 adayı.
  3. PB başarısızlığı (24 başarılı pozun 15'inde): en sık `minimum_distance_to_protein` (14 test başarısızlığı), sonra `non-aromatic_ring_non-flatness` (3), `minimum_distance_to_inorganic_cofactors` (2), `volume_overlap_with_protein` (1). 0,56 ile 1,45 Å RMSD'li 6 poz yalnız (ya da başlıca) proteine yakınlık yüzünden geçersiz. Ligand doğru yerde ama reseptöre birkaç atomda fazla yakın; sabit reseptör ile ağın önerdiği yan zincir konumları arasındaki küçük uyumsuzluk olası neden (BELİRSİZ). Bu bir yöntem konusudur (DESIGN'daki isteğe bağlı yerel iyileştirme ya da fiziksel yönlendirme); kullanıcıyla tartışılacak.
- Commit 7e4700b: iki hata düzeltmesi ve testleri (`tests/engine -m "not gpu"` 64 passed). Pilot yeniden koşulmadı.
- Karar (planın Görev 9 Adım 4 kuralı): hat çalışıyor ama iki hata ve bir yöntem açığı görüldü; Plan 3'e geçilmedi, kullanıcıyla tartışılacak.

## 21.10.2026: Plan 2 Görev 8 tamam (değerlendirme, koşucu, ara kapı dondurma)

- Dosyalar (commit c7c562f): `src/kite2/eval/compare.py` (vaka değeri, F3 bootstrap), `src/kite2/eval/kite2_rows.py` (top-1 `mapped_rmsd` ve PB; TSV), `tools/kite2_run.py` (görev başına süreç, 900 s zaman aşımında süreç grubu öldürülür, yük izleme, yalnız dev kimlikleri, başlangıçta ağırlık önbelleği SHA256 denetimi), `tools/dev_gate.py` (`freeze`, `check`), `tools/pilot_report.py` (Görev 9 değerlendirme ve rapor; dondurmaya dahil edilmesi için bu görevde yazıldı), `tests/eval/test_compare.py`, `tests/eval/test_kite2_rows.py`, `tests/engine/test_run_harness.py`.
- Testler (birim): `tests/eval` 33 passed (eval_venv), `tests/engine tests/boltz -m "not gpu"` 69 passed (boltz_venv); çıkış 0. `test_compare_reproduces_frozen_analysis`: dondurulmuş `analiz_A_asamaA.json`'daki P2 (H2 eksi GNINA, 1512 vaka) farkı -0,04630 ve GA [-0,06548, -0,02668] beş ondalığa kadar aynen; H2, Vina, GNINA ≤ 2 Å oranları ve "≤ 2 Å ve PB" oranları aynen. Koşucu: zaman aşımında `E_TIMEOUT`, çöken süreçte `E_NO_RESULT`, holdout kimliklerinde `E_NOT_DEV`.
- Plan sapması: `compare.success_2a` RMSD sütunu yerine `basari_2A` bayrağını kullanır (TSV RMSD'si 4 ondalığa yuvarlı; bayrak tam hassasiyetten).
- Ara kapı dondurması (ilk KITE2 dev değerlendirmesinden önce): `PYTHONPATH=src:tools ~/kite2_wsl/eval_venv/bin/python tools/dev_gate.py freeze --out artifacts/20261021T093610Z_dev_gate`, çıkış 0; `protocol_freeze.json` SHA256 c31f0a28157b1ea8301e353d6ca14b4ea46f68bf76738b11aad634f33ebf7f9e; ADR-K2-6. Vina dev oranı ("≤ 2 Å ve PB", 228 vaka, üç tohum) 0,48392. Betimleyici: GNINA 0,51023, GNINA havuz 0,57310, H2 0,47368, H0 0,32749. Not: dev diliminde H2 Vina'nın altında (tam kümede üstündeydi).
- Sıradaki iş: Plan 2 Görev 9 (40 vakalık dev pilotu, iki kip).

## 21.10.2026: Plan 2 Görev 7 tamam (tarama kipi)

- Dosyalar: `src/kite2/engine/screen.py` (`split_ligands`, `run_screen`), `cli.py` (`screen` alt komutu), `structure.build_target(receptor=...)` ve `dock.run_dock(receptor=...)` (önceden okunmuş reseptör), `tests/engine/test_screen.py`, `tools/screen_throughput.py`.
- Tasarım: model, CCD kanonikleri ve reseptör ayrıştırması bir kez; her ligand tek görev kipiyle aynı `run_dock` yolundan geçer (eşdeğerlik yapı gereği). Ligandlar GPU'da tek tek (kullanıcı onayı, plan onayıyla). Bir ligandın hatası diğerlerini durdurmaz; özet `screen_summary.jsonl`.
- Testler: birim 2 (çok kayıtlı SDF adları; klasör girdisi baytları korur). GPU `test_screen_equals_single` passed: 9PSQ hedefinde 3 ligand (9PSQ, 9RLY, 8X46 sorguları, yalnız teknik), hızlı ayar; her ligandda tarama ve tek görev durumu aynı, başarılılarda `poses.sdf` bayt olarak aynı.
- Verim ölçümü (betimleyici, poz kalitesi bakılmadı): `tools/screen_throughput.py --out artifacts/20261021T090617Z_screen_throughput`, çıkış 0, başlangıç yükü 0,73. 9PSQ hedefi, dev vakalarından 50 sorgu (`random.Random(20261021)`), `pilot_v0_inpaint` (geri dönüş 3, 200 adım, 5 örnek). Süreç toplamı 1682,6 s; hazırlık (model, kanonikler, reseptör) 8,8 s; ligand başı ortanca 33,2 s (ilk 33,8 s, sonrakiler 33,1 s); saatte 107 ligand. 43 ligand poz verdi, 7'si `E_NO_VALID_SAMPLE` (başka hedeflerin ligandları; süzgeç nedenleri `screen_summary.jsonl` altındaki `result.json`'larda).
- Bilinen sınır: verim pilot ayarıyla; hızlı ayarlarda (Görev 5'te 4 örnek, geri dönüş 0, 50 adım: 8 ile 10 s) çok daha yüksek olması beklenir, ölçülmedi.
- Sıradaki iş: Plan 2 Görev 8 (değerlendirme ve koşucu araçları, ara kapı dondurma).

## 21.10.2026: Plan 2 Görev 6 tamam (süzgeç, sıralama, çıktı, tek görev CLI)

- Kullanıcı yetkisi: "tüm görevleri sırayla tamamla. tam yetki verdim" (Görev 6 ile 10 sırayla; Görev 10'daki paket indirmesi ayrıca onaylanacak; ara kapı ve pilot durma kuralları geçerli).
- Dosyalar: `src/kite2/engine/{filters,rank,writer,dock,cli}.py`, `featurize.py` (`query_tokens`), `configs/pilot_v0_inpaint.json`, `configs/pilot_v0_free.json`, `tests/engine/test_dock.py`; plan Görev 6 uygulama notu.
- Akış (`dock.run_dock`): taban denetimi, hızlı yükleme, kurma, kırpma, öznitelik, örnekleme (sabitleme ya da serbest + cep C-alfa Kabsch), süzgeç (3D bağlantı ve CIP stereo), sıralama, `poses.sdf` ve `result.json`. Çıkış kodları 0, 2 (girdi), 3 (geçerli örnek yok), 4 (bellek), 5 (diğer); başarısızlıkta eski `poses.sdf` silinir, `result.json` her durumda.
- Testler (birim): `tests/engine -m "not gpu"` 56 passed (ilk koşuda E/Z testi başarısız: RDKit çift bağı CIS/TRANS işaretliyor; CIP etiketleyiciyle düzeltildi). GPU (`-k "determinism or modes_smoke"`): 2 passed, 120,6 s. 9PSQ `pilot_v0_inpaint` ile iki CLI koşusunun `poses.sdf`'i bayt olarak aynı; 5/5 örnek süzgeçten geçti. 9RLY hızlı ayarda serbest kip ve kiral yönlendirme çıkış 0.
- Süre (9PSQ, `pilot_v0_inpaint`: geri dönüş 3, 200 adım, 5 örnek): süreç içi toplam 45,4 s; çıkarım 33,4 s; "load_model" 8,1 s (bu adım motorun Boltz içe aktarmalarını ve CUDA başlatmasını da içeriyor; Görev 2 ölçümünde model yükleme ~1,2 s idi, fark Görev 8 zamanlayıcısıyla incelenecek); kurma 0,9 s, öznitelik 0,6 s. Pilot ayarı 30 s hedefinin üstünde; ayar seçimi Plan 3'ün işi.
- Sıradaki iş: Plan 2 Görev 7 (tarama kipi).

## 21.10.2026: Plan 2 Görev 5 tamam (reseptör sabitleme örnekleyicisi ve serbest kip)

- Dosyalar: `src/kite2/engine/sampler.py` (`kite_sample`, `install`, `chiral_potential`), `src/kite2/engine/kabsch.py` (`kabsch`, `align_ligand_by_pocket`), `src/kite2/engine/driver.py` (`predict` artık her zaman `kite_sample` üzerinden; `fixed_coords`, `fixed_mask`, `extra_potentials`, `trace`), `tests/engine/test_sampler.py`; plan Görev 5 uygulama notu, BOLTZ_NOTES bölüm 2 ölçüm notu, DESIGN bölüm 9.
- `kite_sample`, Boltz `AtomDiffusion.sample` kopyası: parçalama düzeltmesi; sabitlemede artırım ve yeniden hizalama kapalı, sabit atomlar her adımda bilinen konumdan gürültülendirilir, ağın `x0` önerisi önerilen proteini bilinen konuma oturtan katı dönüşümle taşınıp sabit atomlar yazılır, yönlendirme sabit atomları oynatmaz, son adımda sabit atomlar tam bilinen konumda; çıktı reseptör çerçevesinde. Model örneğinde geçici yönlendirme (`install`) ile Boltz'un `forward`'ı değişmeden kullanılır.
- Geliştirme bulgusu (kristal kullanılmadı; yalnız ligand merkezinin kutuya uzaklığı): ilk biçim `x0` sabit atomlarını hizalamasız değiştiriyordu; 9PSQ'da ligand 4/4 örnekte kutunun 29 ile 34 Å dışında (hızlı ayar), varsayılan ayarda 72 ile 81 Å. Adım izi: önerilen protein orta gürültüde bilinen konumdan ~10 ile 13 Å ötelenmiş. Hizalama eklenince 9PSQ hızlı ayarda 4/4, varsayılanda 2/4 örnekte merkez kutuda; 9RLY ve 8X46'da her iki ayarda 8/8. Serbest kipte (Kabsch ile hizalanmış) 9PSQ hızlı 2/4, varsayılan 0/4; 9RLY ve 8X46 8/8. Kayıtlar: `artifacts/20261021T084333Z_inpaint_debug` (hizalamasız), `artifacts/20261021T084621Z_inpaint_debug` (hizalamalı); betik git dışı, kopyası klasörde. Bu sayılar doğruluk değildir.
- Süre (model yüklü, kırpılmış cep ~230 belirteç, 4 örnek): hızlı ayar (geri dönüş 0, 50 adım) 7,7 ile 9,8 s; varsayılan (3, 200) 27,7 ile 33,4 s.
- Testler (birim, WSL): `tests/engine -m "not gpu"` 48 passed; `tests/engine -m gpu` 3 passed, çıkış 0. Sabitsiz kip sahte ağla kaynakla bayt olarak aynı (3 çoklukluk/parça bileşimi); sürücü ile CLI aynı yığında hâlâ 0,0 Å (`kite_sample` üzerinden). 9PSQ GPU testi: sabit atom en büyük sapma 1,9e-6 Å, son adım `x0` sabit atom Kabsch RMSD 0,003 Å, 2 örnekte ligand merkezi kutuda, tahmin 5,1 s (2 örnek, hızlı).
- Bilinen sınırlar: `guidance="chiral"` gerçek modelde henüz koşulmadı (Görev 6 CLI ile); serbest kipin cep hizalaması Görev 6'da akışa bağlanacak.
- Sıradaki iş: Plan 2 Görev 6 (süzgeç, sıralama, çıktı ve tek görev CLI).

## 21.10.2026: Plan 2 Görev 4 tamam (cep kırpma ve öznitelik çıkarımı)

- Dosyalar: `src/kite2/engine/config.py` (`EngineConfig`, `load_config`, `config_sha`), `src/kite2/engine/crop.py` (`select_tokens`, `pocket_token_dists`, `crop_structure`, `pocket_crop`), `src/kite2/engine/featurize.py` (`featurize`, `molecules_for`, `dummy_msa_by_res_idx`), `src/kite2/engine/driver.py` (`collate_one`), `tests/engine/test_crop.py`, `tools/dev_crop_scan.py`; plan Görev 4 uygulama notu, BOLTZ_NOTES bölüm 4 düzeltmesi, DESIGN bölüm 9.
- Uygulama sırasında bulunan iki kaynak davranışı ve çözümleri:
  1. Boltz kalıntı kısıtları yapı atom indeksleriyle tutuluyor; belirteç düzeyinde kırpma bunları bozar. Kırpma yapı düzeyinde: seçilen atomlarla yeni `StructureV2`, indeksler ve kısıtlar yeniden yazılıyor. Test: 9PSQ'da kiral kısıtlar kırpmadan sonra aynı atom adlarını gösteriyor.
  2. MSA'sız zincirde Boltz'un sahte MSA'sı boşluklu `res_idx`'te dizinin dışına taşıyor (öznitelik `AssertionError`). BOLTZ_NOTES'taki "MSA kullanılmadığı için sorun yok" notu yanlıştı, düzeltildi. `res_idx` konumlu sahte MSA kopyası; bitişik numaralamada Boltz'unkiyle bayt olarak aynı.
  - Ayrıca kaynaktaki komşuluk döngüsü boşluklu numaralamada sonsuza dönebiliyor; pencere tükenince duruyor. `AffinityCropper` ile seçim aynılığı 6 rastgele sentetik yapıda gösterildi.
- Testler (birim, WSL): `tests/engine -m "not gpu"` 39 passed, çıkış 0. GPU testleri (`-m gpu`, sürücü değişikliğinden sonra) 2 passed, çıkış 0 (taşımadan önceki koşuda).
- Dev kırpma taraması (kurma + kırpma + öznitelik, CPU, çıkarım yok, kristal okunmadı): `tools/dev_crop_scan.py --out artifacts/20261021T083417Z_dev_crop_scan`, çıkış 0. Varsayılan `EngineConfig`. 213 kuruldu, 15 `E_INPUT_MISSING`, başka hata yok (`E_LIGAND_TOO_LARGE` 0). Belirteç sayısı önce ortanca 464 (p90 1112, en çok 4048), sonra ortanca 227 (p90 248, en çok 256). Protein belirteci sınırına (200) ulaşan 72 vaka; kırpılmadan sığan 18 küçük vaka. Kırpmada sabit bileşen kalan 81 vaka. Seçilen en uzak belirtecin kutuya uzaklığı ortanca 17,5 Å. Hazırlık süresi ortanca: kurma 0,18 s, kırpma 0,06 s, öznitelik 0,11 s.
- Önceki yarım tarama (`artifacts/20261021T065456Z_dev_crop_scan`, klasör taşıma nedeniyle kesildi) saklandı, kullanılmadı.
- Bilinen sınırlar: kırpma değerleri henüz yalnız kaynak değerleri; doğruluk etkisi Plan 3'te. Görev 2'nin 30 s bütçesinde kırpılmış ~230 belirteçle çıkarımın süresi Görev 5'ten sonra ölçülecek.
- Sıradaki iş: Plan 2 Görev 5 (reseptör sabitleme örnekleyicisi ve serbest kip).

## 21.10.2026: Proje klasörü taşındı (D:\yandexdisk_kurtarma -> D:\BULUT_DEPO)

- Kullanıcı kök klasörün adını değiştirdi: proje artık `D:\BULUT_DEPO\PROJE\2026\DOCKING_ALGORITHM_PROJECT\KITE2` (WSL'de `/mnt/d/BULUT_DEPO/...`). Değişiklikten önce çalışan Görev 4 dev kırpma taraması durduruldu; yarım klasör `artifacts/20261021T065456Z_dev_crop_scan/` (127/228 satır, `KESILDI.txt`) saklandı, sonuç olarak kullanılmaz. Aynı betikte önce koşan `tests/engine -m gpu` 2 passed.
- Taşıma sonrası denetim: git deposu ve commit edilmemiş Görev 4 dosyaları yerinde.
- Eski yol şu dosyalarda yenisiyle değiştirildi: `AGENTS.md`, `docs/PLAN1_ALTYAPI.md`, `tools/wsl/run_plan1_gpu.sh`, `tools/wsl/setup_boltz_env.sh`, `tools/wsl/setup_eval_env.sh`. Bu kayıttan önceki STATE kayıtları ve `artifacts/` içindeki günlükler eski yolu geçmiş bilgisi olarak taşır. `AGENTS.md`'ye motor test komutu eklendi.

## 21.10.2026: Plan 2 Görev 3 tamam (girdi okuma ve yapı kurma)

- Dosyalar: `src/kite2/engine/inputs.py` (`CaseInputs`, `from_case_dir`, `Box.distance`, `load_box`, `read_query`), `src/kite2/engine/structure.py` (`read_receptor`, `residue_indices`, `build_target`, tohumlu `compute_3d_conformer` kopyası), `tests/engine/test_structure.py`, `tools/dev_build_scan.py`; DESIGN bölüm 9'a yapı kurma seçimleri; plan Görev 3 test notu.
- Yol: reseptör PDB'si gemmi ile okunur; protein zincirleri Boltz şemasına (`msa: empty`, standart dışı kalıntılar `modifications`), HETATM bileşenleri CCD koduyla, sorgu ligandı kanonik izomerik SMILES ile verilir ve Boltz'un `parse_boltz_schema`'sı çalıştırılır (konformer üreteci tohumlu kopyayla geçici olarak değiştirilir). Ardından `res_idx` PDB numarasından yeniden yazılır, bilinen koordinatlar atom adıyla eşlenir; sorgu ligandının Boltz atom sırası SMILES çıktı sırasından sorgu atomlarına eşlenir, element sırası ve kanonik SMILES denetlenir.
- Testler (birim, `tests/engine -m "not gpu"`): 24 passed, çıkış 0. İlk koşu 3 başarısız: (1) uydurma bileşen kodu `QQQ` Boltz mols klasöründe gerçekten var (45227 CCD; denenen büyük harfli 3 karakterli kodların hepsi var), küçük harfli `zzz` ile değiştirildi; bu yüzden serbest atom testi de 16 sayıyordu (QQQ şablonunun 15 atomu); (2) `kristal` araması açıklama satırına takıldı, `kristal_ligand` aranıyor.
- Dev taraması (yalnız kurma, kristal okunmadı): `PYTHONPATH=src:tools ~/kite2_wsl/boltz_venv/bin/python tools/dev_build_scan.py --out artifacts/20261021T063327Z_dev_build_scan`, çıkış 0. 228 vakada 213 kuruldu, 15 `E_INPUT_MISSING` (hazırlığı başarısız vakalar), başka hata yok. Kırpma öncesi belirteç tahmini ortanca 464, en büyük 4048, 900'ün üstünde 34 vaka (kırpma zorunlu). Sorgu ağır atomu en çok 53. Serbest şablon atomu olan vaka 8; düşen PDB atomlarının hepsi OXT (115). Kalan bileşenler çoğunlukla metal ve kofaktör (MG 70, NA 61, ZN 37, CA 28, SF4 25, K 24, CD 17, MN 15, NAD 14 ...); CCD'siz düşen bileşen 0. Kurma süresi ortanca 0,2 s, en çok 1,7 s.
- Girdi denetimi (git dışı `g3_audit.py`, kopyası ve çıktısı aynı klasörde `g3_audit.py`, `audit.txt`): 21 dev vakasında reseptör dosyasında sorgu ligandıyla aynı kimyada (stereo hariç) 31 bileşen kopyası var (örneğin sorgu FAD iken diğer alt birimlerdeki FAD). Kutuya en yakını 8RAY ATP (kutuya 0,40 Å; hazırlık kaydına göre kristal ligandına 5,85 Å, B zincirindeki komşu bağlanma yeri). Bunlar BENCH_F hazırlığının "listelenen kofaktör" kuralıyla tutulmuş ve Vina ile GNINA'ya da aynı reseptör dosyasıyla verilmiş; DESIGN'ın "rakiplerle aynı girdi" kuralına uygun. Ancak sabitlenen bu kopyalar KITE2'nin difüzyon girdisinde görünür; Plan 3 raporunda bu vakalar ayrıca işaretlenecek. Kutunun içinde atomu olan bileşen 89 (çoğu metal).
- Bilinen sınırlar: glikan ve başlık gibi kovalent bileşenler bağsız; çok parçalı sorgu desteklenmiyor.
- Sıradaki iş: Plan 2 Görev 4 (cep kırpma ve öznitelik çıkarımı).

## 21.10.2026: Plan 2 Görev 2 tamam (hızlı başlatma)

- Dosyalar: `src/kite2/engine/fastload.py` (yeni), `src/kite2/engine/driver.py` (`model_kwargs` ayrıldı), `tools/startup_probe.py`, `tests/engine/test_fastload.py`; plan Görev 2'ye uygulama notu.
- Ağırlık önbelleği: `~/kite2_wsl/cache/kite2/boltz2_conf/` (2,0 GB; `state_dict.pt` 5102 tensör, hepsi float32, SHA256 a58bdca2...; `hparams.pt` bc713f0f...); kaynak checkpoint SHA256 090e82ac... doğrulandı. Kurma 7,3 s, çıkış 0; kayıt `artifacts/20261021T051146Z_weight_cache/` (receipt.json, time.txt, sha256.txt). Keşif betiğinin kopyası `artifacts/20261021T051832Z_startup_probe/load_breakdown.py`.
- Ölçüm 1, Lightning yükleyici (`artifacts/20261021T050818Z_startup_probe/rows_lightning.jsonl`, 3 dev vakası, ayrı süreçler, fast ayar, yük 0,00): model hazır olma (süreç başından) 21,8, 19,1, 18,0 s; süreç toplamı 29,1, 34,9, 52,5 s. İçe aktarmalar 2,2 ile 4,0 s, CUDA 0,2 s, girdi işleme ve öznitelik 0,3 ile 0,5 s, çıkış ~0,7 s.
- İlk hızlı yükleyici (aynı klasör, `rows_fast.jsonl`): yalnız ~3,5 s kazanç (model hazır 14,8 ile 15,6 s). Keşif betiği (git dışı `load_breakdown.py`): kurulumun 10,9 s'si, bunun ~9,3 s'si Boltz'un CPU'da scipy `truncnorm` ile yaptığı ilklendirme (`boltz/model/layers/initialize.py:47-58`); `meta` cihazda kurulum da 9 s.
- Düzeltmeler: ilklendirme kurulumda atlanıyor (ağırlıklar hemen ezildiği için), `boltz.main` içe aktarılmıyor (~1 s), kurulum 0,5 s, `load_state_dict` mmap'ten ~1,0 s.
- Ölçüm 2, son hızlı yükleyici (`artifacts/20261021T051832Z_startup_probe/rows_fast.jsonl`, yük 0,93): model hazır olma 3,8, 4,0, 3,6 s; süreç toplamı 11,7 (9PSQ, 284 belirteç), 20,5 (9RLY, 451), 38,9 s (8X46, 607). Önce: 29,1, 34,9, 52,5 s. Sabit maliyet (çıkarım dışı) vaka başına ~21 ile 24 s'den ~5 s'ye indi; bunun ~0,7 s'si yalnız bu ölçüm betiğinde olan `boltz.main` içe aktarması.
- Testler (birim, WSL betiğinden): `tests/engine -m "not gpu"` 14 passed, çıkış 0; `test_fastload.py -m gpu` 1 passed, çıkış 0: hızlı modelin bütün parametre ve tamponları Lightning modeliyle bayt olarak aynı (değer, dtype, cihaz), hiperparametreler aynı, 9PSQ fast tahmini bayt olarak aynı.
- Bilinen sınırlar: ölçüm 3 vakada; `/home` sayfa önbelleği sıcakken (ilk soğuk yükleme daha uzun olabilir; G-HIZ koşuları sırayla olduğundan sıcak durum temsilîdir, ama raporda belirtilecek). Kalan sabit maliyetin en büyüğü içe aktarmalar (~2,3 s: torch ~1 s, Boltz modeli ve Lightning ~1,2 s).
- Sıradaki iş: Plan 2 Görev 3 (girdi okuma ve yapı kurma).

## 21.10.2026: Plan 2 onaylandı; Görev 1 tamam (ince fork, taban denetimi, Trainer'sız sürücü)

- Kullanıcı onayı: "evet uygun, onaylıyorum, Görev 1'e başla" (hızlı başlatmanın kritikliği ve tarama kipinde v1'in ligandları tek tek işlemesi dahil). `docs/PLAN2_FORK.md` durumu ONAYLANDI.
- Dosyalar: `src/kite2/engine/{__init__.py, BOLTZ_LICENSE, base.py, driver.py}`, `tests/engine/{conftest.py, test_base.py, test_driver.py}`; ADR-K2-5 (ince fork); `docs/BOLTZ_NOTES.md` bölüm 5'e `ref_pos` artırımı notu; plan Görev 1 Adım 3 ve Görev 4 `featurize` arayüzüne uygulama notu.
- `base.verify_boltz_base()`: kurulu `boltz` paketindeki 107 `boltz/...` dosyası `SOURCE.json` ile aynı; kayıtsız `.py` dosyası da hata.
- `driver`: `load_model` (`boltz predict` ile aynı argümanlar, `setup("predict")`), `featurize_processed` (sessiz `__getitem__(0)` yedeği yok, `E_FEATURIZE`), `predict` (`seed_everything`, `inference_mode`, bf16 autocast; bellek taşması `E_OOM`).
- Test komutları (betik dosyasından, WSL): `PYTHONPATH=src:tools ~/kite2_wsl/boltz_venv/bin/python -m pytest tests/engine -q -m "not gpu"` 5 passed, çıkış 0; `-m gpu` 1 passed, çıkış 0 (51 s).
- Eşdeğerlik testinin ilk biçimi başarısız oldu ve nedeni bulundu: sürücü ile CLI arasında en büyük fark 1,56 Å, CLI'nin iki koşusu arasında 0,0 Å. Hata ayıklama betiği (git dışı, `drv_debug.py`, çıktı `~/kite2_wsl/work/g1_debug_*`): öznitelik anahtarlarından yalnız `ref_pos` farklı; CUDA RNG durumu tahmin başında aynı; sürücü kendi içinde belirlenimci (0,0). Neden Boltz'un öznitelikte `ref_pos`'a küresel CPU RNG'sinden uyguladığı katı artırım (`featurizerv2.py:1495-1500`). Test, eşik değiştirilmeden iki parçaya bölündü: aynı yığınla sürücü ile CLI farkı 0,0 Å; `ref_pos` en kötü grupta katı dönüşüm sonrası 6,5e-7 Å.
- Görev 4 için çıkarım: motor öznitelik çıkarımını `fork_rng` ve tohumla yapmalı; öznitelikleyici gerçek koordinatları merkezlediği için sabit reseptör çerçevesi ayrıca saklanmalı.
- Bilinen sınırlar: eşdeğerlik tek vakada (9PSQ) ve fast ayarda gösterildi.
- Sıradaki iş: Plan 2 Görev 2 (hızlı başlatma).

## 21.10.2026: Plan 2 taslağı yazıldı (onay bekliyor)

- Kullanıcı kararı ("evet, isteğe bağlı adım olarak koy, Plan 2'yi yaz"): `cuequivariance_torch` çekirdekleri Plan 2'de isteğe bağlı Görev 10; kurulum ayrıca sürüm ve boyutla onaya sunulacak.
- `docs/PLAN2_FORK.md` (TASLAK): ince fork ve taban denetimi, Trainer'sız sürücü (Boltz CLI ile eşdeğerlik), hızlı başlatma, bilinen reseptör ve bileşenlerle yapı kurma, `AffinityCropper` tabanlı kutu merkezli kırpma, reseptör sabitleme örnekleyicisi ve serbest Kabsch kipi, süzgeç, sıralama, tek görev CLI, tarama kipi, değerlendirme ve koşucu araçları, ara kapı dondurma, 40 vakalık dev pilotu, isteğe bağlı çekirdek denetimi.
- Taslakta kullanıcıya sorulacak iki nokta: (1) G-HIZ görev başına süreç ve model yüklemeyi içerdiği için hızlı başlatma (Görev 2) kritik; (2) tarama kipinde v1 ligandları GPU'da tek tek işler, DESIGN bölüm 5'teki "GPU'ya toplu" ifadesinden sapma.
- Kod değişikliği yok; test koşulmadı.
- Sıradaki iş: kullanıcı onayı; onaydan sonra Plan 2 Görev 1.

## 21.10.2026: Plan 1 Görev 6 tamam (Boltz-2 kaynak notu); Plan 1 bitti

- `docs/BOLTZ_NOTES.md`: çağrı zinciri, örnekleyici ve reseptör sabitleme müdahale noktası, koşullama, kırpma ve kalıntı indeksi, ligand ve kiralite, aşama süreleri, Plan 2 önerisi. Kaynak okuması üç paralel okuma ajanıyla yapıldı; kritik satırlar elle doğrulandı. Not: KITE2 `.gitignore`'daki `data/` deseni ripgrep'te `third_party/boltz-2.2.1/boltz/data/`'yı da gizliyor; ilk aramalar bu yüzden eksik döndü, `Select-String` ile doğrulandı.
- Kaynaktan çıkan kritik bulgular: (1) model bir klasördeki tüm girdiler için bir kez yüklenir; (2) yapı tahmininde kırpma yok, YAML koordinat ve boşluklu indeks kabul etmez; (3) örnekleyici her adımda rastgele katı artırım ve Kabsch yeniden hizalama yapar, reseptör sabitleme bunların kapatılmasını gerektirir; (4) `ref_chirality` hesaplanır ama model okumaz, kiral potansiyel yalnız `--use_potentials` ile açılır, SMILES konformeri tohumsuz ETKDG; (5) `max_parallel_samples` parçalama hatası; (6) öznitelik hatasında sessizce kayıt 0'a dönülmesi.
- Aşama ölçümü (tek seferlik keşif, git dışı betik `stage_probe.py`; kopyası, günlük ve sonuçlar `artifacts/20261021T010114Z_boltz_stage_probe/`): `start_stage_probe.sh`, 01:01 ile 01:06 UTC, iki ayar da çıkış 0. 3 dev vakası (9PSQ 284, 9RLY 451, 8X46 607 belirteç). Model yüklü vaka süresi default 23,1, 54,1, 124,5 s; fast 6,7, 14,5, 33,3 s. Süreç başlatma ve yükleme vaka başına 21 ile 24 s. Default'ta gövde yüzde 57 ile 74, difüzyon yüzde 37 ile 24. Gövde ~N^2,6, difüzyon adımı ~N^1,6. Checkpoint: `token_s` 384, `token_z` 128, `atom_s` 128, `atom_z` 16.
- Bilinen sınırlar: aşama ölçümü 3 vaka; kazanç tahminleri yansıtmadır. Doğruluk ölçülmedi. `cuequivariance_torch` kurulu değil.
- Plan 1 durumu: Görev 1 ile 7 tamam; E1 ve E2 geçti; E3 raporlandı.
- Sıradaki iş: Plan 2 (fork) taslağı, `docs/BOLTZ_NOTES.md` bölüm 7 sırasıyla; kullanıcı onayına sunulur.

## 21.10.2026: Plan 1 Görev 7 tamam (E3 GNINA yeniden zamanlama; yalnız rapor)

- Kullanıcı onayı ("olur A yap"): eski GNINA ortamının kalan 8 CUDA 12 paketi aynı sürümlerle (cuda-nvrtc 12.9.86, curand 10.3.9.90, cuda-cupti 12.8.90, cufile 1.13.1.3, nvtx 12.8.90, cusparselt 0.7.1, nccl 2.28.9, nvshmem 3.4.5; indirme ~850 MB). `tools/wsl/setup_gnina_cuda12.sh` artık 15 paketin tamamını kurar ve `ldd`'nin göremediği `libnvrtc.so.12`, `libcurand.so.10` için ayrıca denetler (betik SHA256 32132774...). Çıkış 0; kayıt `artifacts/20261021T002436Z_gnina_cuda12/` (setup.log, env.json, packages.txt). `~/kite2_wsl/bin/gnina-1.3.3` toplam 6,2 GB (cuda12 4,2 GB).
- Ön denetim: dev 10QH üzerinde E3 komutuyla tek GNINA koşusu, rc 0, 13,4 s, 9 poz. Yalnız bu geçerse E3 başlayacak biçimde bağlandı.
- Koşu: `STAGES=e3 bash tools/wsl/run_plan1_gpu.sh`, 00:26 ile 01:00:44 UTC, çıkış 0, günlük `artifacts/20261021T002620Z_plan1_gpu_run.log`, sonuç `artifacts/20261021T002620Z_e3_gnina/`. Başlangıç yükü kaydedildi; izleme süresince 1 dk yük medyanı 1,0, en çok 1,08.
- Sonuç: 60/60 rc 0. GNINA GPU yeni medyan 22,5 s, ortalama 35,1 s, p90 98,9 s; eski adil hız v2 medyan 25,7 s, ortalama 41,4 s, p90 115,2 s. Eşleşik (aynı 60 vaka) medyan fark yeni eksi eski -3,6 s, bootstrap yüzde 95 GA [-4,5, -2,0] (10000, tohum 20261004); vaka başı oran medyanı 0,86 (0,75 ile 1,29). Yeni ölçüm yaklaşık yüzde 14 daha hızlı; olası neden temiz WSL kurulumu ve daha düşük arka plan yükü (BELİRSİZ). E3 kapı değildir; KITE2 hız karşılaştırmalarında GNINA için bu yeni ölçüm kullanılacak, çünkü KITE2 de aynı ortamda ölçülecek.
- Önceki başarısız E3 (`artifacts/20261020T195345Z_e3_gnina`, 60/60 libnvrtc hatası) saklandı.

## 21.10.2026: Plan 1 Görev 5 tamam (Boltz duman testi ve süre profili); Görev 7 E3 GNINA kütüphanesi bekliyor

- GPU koşusu 1 (`artifacts/20261020T195345Z_*`, günlük `artifacts/20261020T195345Z_plan1_gpu_run.log`; başarısız, saklandı):
  - `boltz_profile.py` ilk vakadan sonra `TypeError: 'Event' object is not callable` ile çöktü. Neden: `GpuSampler`'daki `self._stop` adı `threading.Thread`'in iç metodunu eziyordu. İlk Boltz tahmini (10QH) başarılıydı.
  - PyTorch çekirdek önbellek klasörü yoktu; uyarı verip önbelleği kapattı.
  - E3: 60 GNINA koşusunun hepsi rc -6, "Error in dlopen for library libnvrtc.so.12". Kurulan 7 CUDA 12 paketi `ldd`'nin gördükleriydi; GNINA nvrtc'yi çalışma anında `dlopen` ile yüklüyor. Eski ortamda 15 paket vardı.
  - E3 aracı hatalara rağmen çıkış 0 döndürüyordu.
- Düzeltmeler: `_stop` yerine `_halt`, `test_gpu_sampler_start_stop` eklendi; önbellek klasörleri `main()` başında oluşturuluyor; `tools/wsl/run_plan1_gpu.sh` aşamaları `STAGES` ile seçilebilir; `e3_gnina_timing.py` hata varsa 3 döndürür.
- GPU koşusu 2: önce `tests/boltz` 8 passed; ardından `STAGES="smoke profile" bash tools/wsl/run_plan1_gpu.sh`, 20:36:43 ile 23:05:27 UTC, tüm aşamalar çıkış 0. Günlük `artifacts/20261020T203643Z_plan1_gpu_run.log`; satırlar `artifacts/20261020T203643Z_boltz_smoke/`, `artifacts/20261020T203643Z_boltz_profile/`; özet `profile_summary.json`.
- Sonuçlar (yalnız süre ve bellek, poz kalitesi bakılmadı; süre model yüklemeyi içerir; tohum 20261201, MSA boş, `--no_kernels`, RTX 4070 Laptop 8 GB):
  - Duman testi (dev ilk 3, default): 3/3 model üretti; 340, 552, 641 token için 52,6, 120,3, 166,7 s.
  - Profil default (dev 10, örnek tohumu 20261020): 10/10, medyan 93,4 s; 8I6I hariç medyan 76,5 s (44 ile 148 s).
  - Profil fast (`--recycling_steps 0 --sampling_steps 50 --diffusion_samples 1`): 9/10, medyan 36,5 s (28 ile 56 s); 900 token altı vakalarda fast/default oranı medyan 0,48.
  - 8I6I (949 token): default 7541 s (2 sa 6 dk), tepe GPU belleği 7894/8188 MiB; fast rc 1, `CUDA error: unspecified launch failure`. Yorum: ~950 token 8 GB kartın sınırında; bellek taşınca sürücü sistem belleğine taşıyor ve süre 50 kat artıyor ya da çekirdek çöküyor. Cep kırpma (DESIGN bölüm 4) hız için zorunlu.
  - Süre token sayısıyla yaklaşık karesel artıyor (284 token 44 s, 641 token 167 s, default). Fast ayarda en küçük vakalar bile ~28 s; bunun önemli bir kısmı süreç başlatma ve model yükleme. Tarama modunda model bir kez yüklenmeli.
- Bilinen sınırlar: profil 10 vaka; hız kapısı (medyan < 30 s) için kanıt değil, yalnız darboğaz yönü. Doğruluk ölçülmedi.
- E3 (Görev 7): eksik CUDA 12 paketleri için kullanıcı onayı bekleniyor (önerilen: eski ortamın kalan 8 paketi aynı sürümlerle).
- Sıradaki iş: Görev 6 Boltz kaynak notu (`docs/BOLTZ_NOTES.md`); onay gelince GNINA kütüphaneleri ve `STAGES=e3` koşusu.

## 20.10.2026: Plan 1 Görev 5 ve 7 kurulumları tamam (Boltz-2 ortamı, GNINA); disk düzeni

- Yerel arama (kullanıcı isteği, indirmeden önce): KITE ve LIPDOCK'ta Boltz ağırlıkları, GNINA ikilisi ya da uygun PyTorch yok (hepsi kayıp WSL diskindeydi). Bulunan kayıtlar doğrulama için kullanıldı: KITE `artifacts/20261011T162214Z_bench_f2_boltz_memory/model_weights_receipt.json` (ağırlık SHA256), `setup_retry_execution.json` (`boltz==2.2.1 torch==2.14.1`), `artifacts/20261011T031647Z_bench_f2_gnina_local/protocol_freeze.json` (GNINA CUDA 12 kütüphane sürümleri), `artifacts/20261012T071014Z_bench_f3_stageB_prep/device_audit.json` (GNINA SHA256).
- Boltz (kullanıcı onayı "evet, başlat"): `tools/wsl/setup_boltz_env.sh`. İlk deneme son adımda çıkış 1 (dist-info lisansı bir klasörde; `find` dosya yerine klasörü seçti); kurulum ve ağırlıklar tamamdı. Kayıt `artifacts/20261020T182438Z_boltz_env` (başarısız, saklandı). Düzeltme `-type f`; yarım anlık görüntü (107 dosya, LICENSE yok) silinip yeniden koşuldu, çıkış 0, kayıt `artifacts/20261020T182749Z_boltz_env`. Python 3.11.17, boltz 2.2.1, torch 2.14.1+cu130 (CUDA 13.0), GPU görünüyor. Ağırlıklar BENCH_F ile aynı: `boltz2_conf.ckpt` 090e82ac..., `boltz2_aff.ckpt` dcc5cd37..., `mols.tar` 39e076d9... (sha256sum -c OK). Anlık görüntü `third_party/boltz-2.2.1/` 108 dosya, `SOURCE.json`, lisans MIT.
- GNINA (aynı onay): `tools/wsl/setup_gnina.sh`; GitHub v1.3.3 `gnina.cuda12.8.static` SHA256 3340c1f4... BENCH_F ikilisiyle aynı; `--version` "gnina v1.3.3 master:6fe1ce2". CUDA 12 kütüphaneleri (ek kullanıcı onayı "evet, indir ama aynı klasörde düzenli tut"): `tools/wsl/setup_gnina_cuda12.sh`, BENCH_F sürümleri (cudnn 9.19.0.56, cublas 12.9.2.10, cuda-runtime 12.8.90, cufft 11.3.3.83, cusolver 11.7.3.90, cusparse 12.5.8.93, nvjitlink 12.8.93); `ldd`'de eksik yok. Düzeltme: başta "GNINA için ayrı CUDA indirilmeyecek" dendi; yanlıştı, torch 2.14.1 CUDA 13 getiriyor, eski GNINA CUDA 12'yi başka bir ortamın önbelleğinden alıyordu. Her şey `~/kite2_wsl/bin/gnina-1.3.3/{gnina,cuda12/,env.json}`.
- Disk düzeni (kullanıcı isteği): uv'nin `~/.local/bin/python3.13` kısayolu ve CUDA'nın `~/.nv` klasörü silindi; betikler `UV_PYTHON_BIN_DIR`, `XDG_CACHE_HOME`, `TORCH_HOME`, `TRITON_CACHE_DIR`, `BOLTZ_CACHE`, `CUDA_CACHE_PATH` ile `~/kite2_wsl` içine yönlendirildi; `tools/wsl/disk_report.sh`; kural AGENTS.md'de. `~/kite2_wsl` gerçek toplam 19 GB (Boltz ağırlıkları 7,6 GB; Boltz ortamı ve uv önbelleği ~9 GB, sabit bağlantılı; GNINA 4,8 GB); WSL diski 936 GB boş. Ev dizininde `.antigravity-server` ve `.gemini` (kullanıcının Antigravity aracı, 20:30'da bağlanmış; şu an süreci yok) dokunulmadı.
- Ek dosyalar: `tools/boltz_profile.py`, `tests/boltz/`, `tools/e3_gnina_timing.py`, `tests/eval/test_e3.py`, `baselines/fair_timing_v2/` (KITE adil hız v2 kopyası, 5 dosya, manifeste eklendi).
- Testler (birim): `tests/boltz` 7 passed; `tests/eval` 28 passed.
- Sıradaki iş: Görev 5 duman testi (dev ilk 3) ve süre profili (dev 10 vaka, default ve fast); Görev 6 Boltz kaynak notu; Görev 7 E3 koşusu. GPU koşuları sırayla, eşzamanlı başka iş yokken.

## 20.10.2026: Plan 1 Görev 4 tamam: E1 ve E2 GEÇTİ

- Araç `tools/e1e2_equivalence.py` ve `tests/eval/test_e1e2.py` (önce toplama hatası: geçersiz anahtar adı `..._5e-5`, düzeltildi; ardından 26 passed). Dondurma koşudan önce: `artifacts/20261020T172839Z_e1e2/protocol_freeze.json` SHA256 35a6dcdfd1a39acdb7fb36a0cb11f632a4d375fe01fcd20cdd2ac3840922a0ed, commit ccfab45 (araç SHA256 81f6cf0f...).
- İlk koşu girişimi başlamadı: PowerShell'den `wsl.exe`'ye geçen tek tırnaklı komuttaki çift tırnaklar yutuldu, `pgrep` deseni bozuldu ve araç hiç çalışmadı (çalışma klasöründe yalnız dondurma dosyası vardı, sonuç yoktu). Aynı klasörde betik dosyasıyla koşuldu.
- Koşu: `tools/e1e2_equivalence.py run --study artifacts/20261020T172839Z_e1e2 --workers 16`, 17:29:39 ile 17:31:29 UTC, çıkış 0 (E1 32,6 s, E2 76,5 s). Dondurulmuş dosya SHA256'ları koşu başında doğrulandı.
- E1 GEÇTİ: h2, vina, gnina kollarında 12562 SDF; 12553 `ok` pozun hepsi `match`, en büyük mutlak fark 0,0 Å (bit düzeyinde aynı); 9 `E_MAPPING` pozu (her kolda 3) yine eşlenemedi; MISMATCH, MAPPING_LOST, MAPPING_GAINED 0; `tum_gorevler.tsv`'de SDF'i olmayan `ok` satır 0.
- E2 GEÇTİ: 300 görevin (tohum 20261020) 300'ünde yeni PoseBusters kararı dondurulmuş `pb_gecerli` ve SDF `PB_GECERLI` alanıyla aynı; 285 geçerli, 15 geçersiz.
- Çapraz denetimler: SDF ve TSV durum uyuşmazlığı 0; SDF ve TSV RMSD farkı > 5e-5 olan 0; `selected.jsonl` ve TSV katman uyuşmazlığı 0.
- Sonuç: yeni değerlendirme ortamı BENCH_F docking kollarının dondurulmuş RMSD ve PB değerlerini birebir üretiyor; KITE2 satırları rakip satırlarıyla karşılaştırılabilir.
- Sıradaki iş: Görev 5 (Boltz-2 ortamı), kullanıcı onayıyla indirmeler.

## 20.10.2026: Plan 1 Görev 3 tamam (bölme donduruldu)

- `src/kite2/split.py` (`cluster_stratum`, `make_split`; SHA256 f0269942...), `tools/make_split.py` (0d6d481e...), `tests/eval/test_split.py`.
- Testler (birim): önce kırmızı (toplama hatası), sonra `tests/eval/test_split.py` 4 passed. Beklenen dev listesi uygulamadan bağımsız, yalnız `hashlib` ile hesaplanan küme sırasından elle kuruldu (karışık katmanlı küme, tam sayıya denk gelmeyen hedef, hedefi bir kümeyle aşma).
- Koşu: `PYTHONPATH=src:tools ~/kite2_wsl/eval_venv/bin/python tools/make_split.py --out splits`, çıkış 0. Hiçbir sonuç dosyası açılmadı. Evren 1512 vaka, 976 küme; `selected.jsonl`'daki 8YX5, 9AWX, 9BKQ evren dışı (BENCH_F F1 G1 graf kapısı dışlaması; araç bu listeyi denetler).
- Sonuç: dev 228, holdout 1284. Küme düzeyi katmanlar (karışık kümeler en benzer katmana): similar 398 vaka/233 küme, dev 60/34; known_target_new_ligand 481/237, dev 73/40; new_target 633/506, dev 95/72. Vaka düzeyi katmanlara göre dev payı: similar 41/282 (yüzde 14,5), known_target_new_ligand 90/590 (yüzde 15,3), new_target 97/640 (yüzde 15,2). Karışık katmanlı küme 80.
- Dondurma: `splits/dev_ids.txt` af56a0ca022d6d4aeb9da1cd523102fbf715281660e4ba06a15c1e4f68ce8741, `splits/holdout_ids.txt` b65c0311ee38aab1bedcea617384ce3f0772389231e4b1c62e7fc54de72dad7b (ADR-K2-2). Bu commit'ten sonra holdout kilitlidir.
- Sıradaki iş: Görev 4 (E1 ve E2).

## 20.10.2026: Plan 1 Görev 2 tamam (değerlendirici)

- `src/legacy_eval/`: `evalkit.py` ve `errors.py` `legacy_kite/src/kitedock/`'tan bayt olarak aynı (SHA256 3c74b200... ve 331f22d1...); `f3_mapping.py` yalnız import satırı `legacy_eval.evalkit` olarak değişti.
- `src/kite2/eval/`: `rmsd.mapped_rmsd` (`f3_rows.mapped_rmsd` mantığı), `pb.PBChecker` (posebusters 0.6.5, "dock", `energy_ratio` tek iş parçacığı, F3 karar kuralı), `baselines.load_rows`/`success_pb` (`tum_gorevler.tsv`, 36288 satır, 8 kol, 1512 vaka).
- Testler (birim, `tests/eval`): önce kırmızı (toplama hatası, modül yok), sonra 17 passed 1 failed: simetri testi 4,8e-5 Å verdi; neden testteki hassasiyet farkı (referans SDF 4 ondalık, poz tam hassasiyet), kod değil. Test pozu SDF'ten geri okunan koordinatlardan kuracak biçimde düzeltildi; 18 passed, çıkış 0.
- Plan sapması: simetri testinde benzoat yerine `FC(F)(F)c1ccc(Cl)cc1` (benzoatın iki O'su graf düzeyinde eşdeğer değil); plan metni güncellendi.
- Sınır: bu testler değerlendiricinin eskisiyle aynı karar verdiğini yalnız birkaç örnekte gösterir; asıl eşdeğerlik kanıtı Görev 4'teki E1 ve E2'dir.
- Sıradaki iş: Görev 3 (bölme dondurma).

## 20.10.2026: Proje açıldı; tasarım ve Plan 1 onaylandı; Görev 1 sürüyor

- 19.10.2026'da bilgisayar çöktü; WSL sanal diski (`ext4.vhdx`) kayboldu: `~/kite_wsl` altındaki venv, önbellekler, Boltz MSA dosyaları ve KITE DESIGN_G (Argon) koşusu (runner işi 421, 19.10 10:34 UTC başladı, sonucu bilinmiyor). Kod, belgeler, KITE git geçmişi ve BENCH_F nihai çıktıları korundu; proje `D:\yandexdisk_kurtarma\PROJE\2026\DOCKING_ALGORITHM_PROJECT` altına taşındı.
- KITE git deposunda YandexDisk çakışma kopyası `refs/heads/motor-b (1)` (32e1f6d) zararsız: `motor-b` (8fca748) geçmişinin atası.
- Kullanıcıyla tasarım konuşması: Boltz-2 forku, ad KITE (Known-receptor Inpainting in Trimmed Environments), hedefler ve kapılar. `docs/DESIGN.md` bağımsız inceleyici denetiminden geçti ve kullanıcı tarafından onaylandı ("onaylıyorum"). ADR-K2-1 ile 4.
- Kopyalama: `../KITE`'den 32173 dosya (yaklaşık 6,1 GB), robocopy, her klasörde dosya sayısı ve bayt toplamı kaynakla aynı, hata 0; `MANIFEST_SHA256.tsv` ve `KAYNAK.md`.
- Ortam: kullanıcı `wsl --install -d Ubuntu-24.04` çalıştırdı ve yeniden başlattı. Doğrulama: WSL 3.0.3.0, çekirdek 6.18.54.1-microsoft-standard-WSL2, Ubuntu 24.04.5 LTS, kullanıcı `zekeriya`, RTX 4070 Laptop GPU 8188 MiB (sürücü 617.42) WSL içinden görünüyor, git 2.43.0, 32 mantıksal çekirdek, WSL belleği 31 GB, kök diskte 955 GB boş.
- Görev 1 dosyaları: `tools/wsl/setup_eval_env.sh`, `tools/verify_manifest.py`, `tests/eval/test_env.py`, `tests/eval/test_verify_manifest.py`, `AGENTS.md`, `README.md`, `.gitignore`, `.gitattributes`, `docs/decisions/DECISIONS.md`, bu dosya.
- Kurulum (kullanıcı onayı "evet, başlat"): `bash tools/wsl/setup_eval_env.sh`. İlk deneme pin denetiminde çıkış 3 ile durdu: yerel tekerlekten kurulan paketler `uv pip freeze`'de `@ file://` biçiminde görünüyor; ayrıca sabitlenmemiş dolaylı bağımlılıklar KITE'den yeni geldi (pillow 13.0.0, iniconfig 2.3.1, pluggy 1.7.0). Düzeltme: denetim `uv pip list --format freeze` ile, dolaylı bağımlılıklar `kite.lock` sürümlerine sabit (pillow 12.3.0, iniconfig 2.3.0, packaging 26.3, pluggy 1.6.0, pygments 2.21.0); yarım ortam silinip yeniden kuruldu, çıkış 0. Kayıt `artifacts/20261020T171017Z_eval_env/`. Python yapısı eski KITE ortamıyla aynı ("3.13.15 (main, Sep 29 2026, 15:01:28) [Clang 22.1.3]"), uv 0.12.22.
- Testler (birim): `PYTHONPATH=src:tools ~/kite2_wsl/eval_venv/bin/python -m pytest tests/eval -q` 6 passed, çıkış 0.
- Manifest: `tools/verify_manifest.py MANIFEST_SHA256.tsv` "TAMAM 32173 dosya", çıkış 0; süre 12 dk 40 s. `/mnt/d` üzerinden WSL G/Ç'si yavaş: ağır okuma işleri girdileri önce `~/kite2_wsl/work` altına almalı.
- Git: `git init -b main`; yerel kimlik KITE ile aynı (Zekeriya Duzgun). İlk denemede PowerShell'den `wsl.exe`'ye geçen çift tırnaklar yutuldu (`user.name` yalnız "Zekeriya"); `--replace-all` ile düzeltildi. Ders: WSL komutları tırnak içeriyorsa betik dosyasından çalıştırılır.
- Sıradaki iş: Görev 2 (değerlendirici).

## 26.10.2026: Plan 4 Görev 3 TRUBA havuz üretimi TAMAMLANDI (dizi 6842931)

- 8 parça × 2 tohum (20261101, 20261102) = 16 arşiv `artifacts/20261024T162710Z_truba_pool/pool_s<tohum>_shard<i>.tar.gz` (TRUBA, toplam 661 MB); yarım arşiv 0; `.sha256` denetimi 16/16 geçti; kuyruk boş. Son üç öğe (3, 6, 7) 20261102 tohumunu yarım arşivden sürdürüp bitirdi (çıkış 0; 16:58, 21:08, 21:43); hepsi COMPLETED, yeniden kuyruk sınırına (6) ulaşılmadı. İzleyici günlüğü `~/kite2_wsl/work/truba_izle_20261026.log`.
- Sıradaki iş: arşivlerin dizüstüne alınması ve SHA denetimi (kullanıcı kararı), ardından Plan 4 Görev 4 (sıralayıcı eğitimi için birleştirme).
- 27.10.2026 (kullanıcı kararı): 16 arşiv dizüstüne indirildi, `~/kite2_wsl/work/20261024T162710Z_truba_pool/` (rsync, 661 MB); `sha256sum -c` 16/16 ve `gzip -t` 16/16, çıkış 0. Kayıt `artifacts/20261027T105859Z_truba_pool_indirme/` (betik, günlük, yerel SHA256 listesi). TRUBA'daki kopyalar duruyor. Sıradaki iş: Plan 4 Görev 4 (arşivleri açıp öznitelik ve etiketleri birleştirme).

## 26.10.2026 gece: KITE1 JCIM, bağımsız denetçi bulguları (A + B)

- Bağımsız denetçi (Opus, yalnız makale ve SI): genel 55/100, JCIM için major revision (Google eski sürüme 83). Gerçek sayısal hatalar düzeltildi: KITE-GA Stage B 0.358 → 0.357 (1585/4434); Tablo S6 KITE-Judge Stage B ortak 0.476 → 0.477 (2113/4434; E/Z betiğinde çift yuvarlama); Tablo S3 ve SI havuz sayısı 4187/58351 → 4085/56924 (Stage B); Boltz-2 yapı döndüren 1916, yerleşen 1906; 58360 havuz pozu açıklaması; 0.376 paydası; Tablo 3 Part A yuvarlama notu; Limitations 4 ve 5.
- Benchmark odaklı çerçeve: özet (224 kelime, 4 cümle), katkı sırası (BENCH_F başta), Discussion konum paragrafı (GNINA Vina-5 0.536, PB 0.671), Conclusions girişi, kapak mektubu. Belgeler 65 / 25 sayfa; yayin 123 dosya SHA ile aynı. Betik `artifacts/20261024T112736Z_kite1_makale_denetim/duzeltme_denetci_AB.py`, yedek `*.denetci_oncesi_yedek.md`.
- Başlık kararı (27.10.2026, kullanıcı): mevcut başlık kalıyor; kite-judge ve Zenodo'da değişiklik gerekmedi (anlık görüntü `c9768e0` güncel). BENCH_F adı KITE tasarım belgesi DESIGN_F'ten geliyor ("F tasarımının benchmark'ı").

## 27.10.2026: KITE1 JCIM, ikinci bağımsız denetçi (59/100) ve düzeltmeler 1-8

- İkinci bağımsız denetçi (Opus, yalnız güncel makale ve SI): genel 59/100 (ilk denetçi eski sürüme 55), major revision; rapor `yayin/1-JCIM/08_revizyon_talimatı/bagimsiz_denetci_raporu_2_2026-10-27.md`.
- Kayıtlı veriden sayılar (post hoc, yeni koşu yok): `artifacts/20261027T041500Z_denetci2_duzeltme/` (`denetci2_veri.py`, çıkış 0). Üretimde iki Vina koşusu karma havuzun 1,53 katı toplam arama süresi (294,6 / 192,0 tek-işçi saati; ortanca 134,15 / 101,4 s); eski 73,8 s ve 101,4 s ortancaların toplamıydı. 116 hazırlanamayan kompleks: 37 makrosiklik ligandın hepsi 68 genel hazırlık hatası içinde. TRUBA: 4188 görevde havuz ve öznitelik dosyaları aynı; 88 küçük havuz (51 KITE-GA < 9, 37 Vina < 5). Fosfor düzeltmesinin değerlendirilebilir yaptığı 691 görevin 495'i başarılı.
- Makalede düzeltilen gerçek hata: tabaka Tanimoto'su koddaki gibi bütün referans ligandlara karşı en büyük değer (makale "homolog hedeflerin ligandları" diyordu; `KITE/tools/bench_f/select.py`). Tabaka sayıları değişmedi.
- Metin: bozuk poz dizini cümlesi; özetin ilk cümlesi (benchmark başarısızlık kaynakları); "no other jobs running"; 15,45 s ölçütünün Vina tabanı (5,15 s, 4 iş parçacığı); 62 komplekslik doğrulama alt kümesinin amacı; Tablo 4 son sütunu tek referans (KITE-GA); "recovered 691 tasks" → değerlendirilebilir 691, başarılı 495; iki Vina koşusu kontrolünün Vina lehine olduğu (Results, Discussion, Conclusions, özet "1.5 times"). Yeni kaynaklar (PubMed, Crossref, NeurIPS ile doğrulandı): RDKit, OpenMM 7 (PDBFixer), Meeko (JCIM 2025), LambdaRank, ColabFold, QuickVina 2; kaynakça 35 → 41, ilk geçiş sırasına göre yeniden numaralandı (eski 30-32 sırası da düzeldi).
- Betik `artifacts/20261024T112736Z_kite1_makale_denetim/duzeltme_denetci2.py`, yedek `*.denetci2_oncesi_yedek.md`. zd-humanizer denetimi: yeni sorun yok (yalnız önceden var olan tablo başlıkları), hedge farkı 0. Özet 230 kelime. Belgeler 67 / 26 sayfa; yayin 125 dosya SHA ile aynı.
- kite-judge (kullanıcı onayı): `dc74f8a` "Report per-task search times in the two-run Vina control"; step8 özetinde `ortanca_sure_s` yerine görev bazında `arama_suresi` (üretim: iki Vina 134,15 s / 294,58 saat, karma havuz 101,4 s / 192,03 saat, oran 1,534). `cozumle` WSL'de yeniden koşuldu (çıkış 0); diğer bütün alanlar ve görev tablosu içeriği aynı. Zenodo anlık görüntüsü `dc74f8a` (`anlik_goruntu_dc74f8a.sh`; bağımsız denetim `anlik_goruntu_dogrula.sh`: 4 değişen dosya = git diff, 376 dosya, CRLF 16, `sha256sum -c` tamam). Eski dosyalar `~/kite2_wsl/work/20261025T162535Z_zenodo_bench_f_eski_c9768e0/`. Kullanıcı üç dosyayı taslakta değiştirdi; Claude açıklamadaki commit adını `dc74f8a` yaptı (yalnız `description` değişti, üç yer; Save draft) ve sekiz dosyanın MD5'ini API'den yerel dosyalarla doğruladı. Kayıt hâlâ taslak, yayın tarihi 2026-10-26. Denetçinin büyük önerileri (OpenStructure, tüm PDB'ye göre tabakalar, cep koşullu Boltz-2, eşit süreli Vina kolu, dağıtılabilir ağırlıklar) yapılmadı.

## 27.10.2026: KITE1 makalesinin Türkçe sürümü

- Kullanıcı isteği: kendi Türkçe taslağını yazmak için ana metnin Türkçe sürümü; taslak sonra birebir İngilizceye çevrilecek. Klasör `artifacts/20261027T110235Z_kite1_makale_turkce/` (`KITE1_makale_TR.docx`, `.pdf` 71 sayfa, `manuscript_main_tr.md` İngilizceyle satır satır hizalı, `sozluk.md`, README). Altı paralel çeviri parçası, `birlestir.py` denetimi 0 sorun (satır, başlık, tablo, atıf, satır başına sayılar, görsel, em dash); zd-humanizer TR akademik: 1. kademe kalıp yok. Sayılar ondalık noktayla bırakıldı; "GA" yalnız güven aralığı. SI çevrilmedi.
- `md2docx.py` Türkçe başlık kalıpları (`Şekil N.`, `Tablo N.`, `Bölüm A:`) için genişletildi (yedek `md2docx.turkce_oncesi_yedek.py`); İngilizce ana metin ve SI docx `word/document.xml` çıktıları değişiklikten önceki dosyalarla bayt bayt aynı.

## 27.10.2026: Ana metinde üç iki anlamlı cümle netleştirildi (İngilizce ve Türkçe)

- Kullanıcı onayı "evet, üç cümleyi netleştir". Sayı değişmedi; yalnız 766 = 495 + 271 toplamı yazıldı. Satır 163: 1129 protein kümesi bütün 6214 havuzun çapraz doğrulama gruplarıdır (KITE `STATE.md` 08.10.2026), cümle "pools from 1129 protein clusters (86631 poses, 17802 of them positive)". Satır 261: SI Tablo S2 Bölüm B'ye göre `-c 0` tanımında P1 ve P2 katman farklarının işareti, büyüklüğü ve anlamlılık deseni aynı; cümle bunu açık söylüyor. Satır 315: 0.173 iki düzeltmenin toplamı (Tablo S2 Bölüm A 1396 → 2162; 766 / 4434), 271 görev önceden değerlendirilebilen görevler; cümle ikiye bölündü.
- Betikler `artifacts/20261024T112736Z_kite1_makale_denetim/duzeltme_netlestirme.py` (yedek `*.netlestirme_oncesi_yedek.md`) ve `artifacts/20261027T110235Z_kite1_makale_turkce/netlestirme_tr.py`; `birlestir.py` yeniden koşuldu, 0 sorun. zd-humanizer EN ve TR: 1. kademe kalıp yok, hedge farkı 0 (ritim uyarısı özgün uzun cümlelerden). Ana metin ve Türkçe sürüm yeniden derlendi (67 ve 71 sayfa, değişmedi; SI dokunulmadı); `yayin_guncelle.py` sonrası yayin 125 dosya SHA ile aynı.
- BENCH_F adı (kullanıcı onayı "evet, BENCH_F yarım cümlesini ekle"): Yöntem "BENCH_F Benchmark Construction" ilk cümlesine (satır 45) "(F labels the internal design document in which the benchmark was specified and is not an abbreviation)" eklendi; Türkçesi "(F, kümenin tanımlandığı iç tasarım belgesinin harfidir; bir kısaltma değildir)". Kaynak KITE `docs/DESIGN_F_BENCHMARK.md`. Betikler `duzeltme_benchf_adi.py` (yedek `*.benchf_adi_oncesi_yedek.md`) ve `benchf_adi_tr.py`; `birlestir.py` 0 sorun, zd-humanizer 0 sorun; 67 ve 71 sayfa; yayin 125 dosya SHA ile aynı.
- Ad değişikliği değerlendirmesi (27.10.2026): BENCH_F yerine FreshBench, PostCut, ChronoDock ve DockHorizon adayları web aramasıyla çakışma açısından tarandı (docking ve benchmark literatüründe aynı ad bulunmadı). Kullanıcı kararı "benchf iyi bozmayalım": ad BENCH_F olarak kalıyor; başlık, metin, şekiller, Zenodo ve kite-judge değişmiyor. Bu konu yeniden açılmaz.

## 27.10.2026: Plan 4 Görev 4 başladı: arşivler açıldı, etiketleme sürüyor, gruplar ve eğitim betiği hazır

- Kullanıcı: "başla" (Görev 4).
- Havuz özeti (16 arşivdeki `rows_0of1.jsonl`): 20.322 görev (10.161 kompleks x 2 tohum); ok 19.601 (0,965), E_RES_NUMBERING 502, E_NO_VALID_SAMPLE 219; iki tohumda da ok 9.781 kompleks; aday 765.840 (görev başına en çok 40; türler polish, flip0, flip1, flip2); ok görevlerin toplam süresi 130,6 GPU-sa. Hata veren görevlerin havuzu yok, eğitime girmez.
- Açma: `~/kite2_wsl/work/20261024T162710Z_truba_pool` SHA256_YEREL denetimi OK; `~/kite2_wsl/work/20261027T152326Z_pool_tasks/shard<i>/s<tohum>/` (3,9 GB, 19.601 `features.jsonl`).
- Etiketler: `artifacts/20261027T152326Z_pool_labels/run_labels.sh` (16 klasör sırayla `tools/pool_labels.py`, 30 işçi; betik SHA256'ları `script_sha256.txt`, git HEAD `git_head.txt`), çıktı `~/kite2_wsl/work/20261027T152326Z_pool_tasks/labels.jsonl`. 15:28 UTC başladı; hız dakikada yaklaşık 1.650 aday, tahmini bitiş 23:00 UTC civarı. Deneme (33 görev, 1.308 aday): eşleme hatası 0, pozitif oranı 0,136. Profil (3 görev): sürenin %95'i PoseBusters (enerji oranı konformer üretimi ve geometri denetimi); değerlendirme yolu değişmesin diye toplu çağrıya geçilmedi.
- Gruplar: yeni `tools/train_groups.py` (prep_venv; kite-judge 2.0.0 `mmseqs_cluster` ve `complex_groups` aynen, KITE-Judge çapraz doğrulama gruplarıyla aynı yöntem: bütün zincirler `easy-cluster --min-seq-id 0.30 -c 0.5 --cov-mode 0`, ortak zincir kümesi olan kompleksler aynı grup; diziler Görev 1'in `candidates.fasta` dosyasından). `artifacts/20261027T152935Z_train_groups` (groups.tsv, summary.json), çıkış 0: 10.161 kompleks, 1.021 grup, en büyük grup 638 kompleks (0,063). Karar notu (plan belirsizliği): plan "MMseqs2 kümeleri" diyor, parametre vermiyor; KITE1 ile aynı yöntem seçildi.
- Eğitim: yeni `tools/ranker_train.py` (boltz_venv, scikit-learn 1.6.1; yeni paket yok). Izgaralar koşudan önce betikte ve bu commit'te: L1 `HistGradientBoostingClassifier` (max_iter 300, l2 0, min_samples_leaf 20, erken durdurma yok), `max_leaf_nodes` {15, 31, 63} x `learning_rate` {0,05, 0,1}; L2 ortanca ile eksik doldurma + standartlaştırma + `MLPClassifier` (relu, adam, batch 512, lr 1e-3, en çok 100 dönem, iç %10 rastgele doğrulamayla erken durdurma, 5 dönem sabır), `hidden_layer_sizes` {(128,), (256, 64)} x `alpha` {1e-3, 1e-4}. GroupKFold(5); ölçüt kat dışı tahminlerle görev başına top-1 (eşitlikte küçük cand); ayar eşitliğinde listede önce gelen. Seçilenler bütün eğitim kümesinde yeniden eğitilir; L1 ile L2 arasındaki seçim Görev 5'te. Betimleyici (seçimde kullanılmaz): en düşük ChemPLP adayı (F2c seçimine yakın), en yüksek güven puanı, kahin; grup düzeyinde eşleşik bootstrap (2000).
- Karar notları: öznitelik listesi `features.py` alanlarından açıkça yazıldı (45 sayısal + 4 tür göstergesi; `cand`, `sample` kimlik olduğu için dışarıda); `rec_min_vdw_ratio` 6 Å içinde reseptör atomu yoksa sonsuzdur, sonsuz değer NaN sayılır (L1 eksik değeri kendisi işler, L2 ortanca ile doldurur). L2 erken durdurmasının iç doğrulaması gruplu değil; yalnız durma dönemini etkiler, seçim kat dışı ölçülür.
- Testler: `tests/engine/test_ranker_train.py` 5 geçti (top-1 eşitliği, kahin, eksik/sonsuz değer ve tür, etiket birleştirme ve tür uyuşmazlığı hatası, bootstrap); `tests/engine -m "not gpu"` 81 geçti; çıkış 0. Duman (ilk etiketlenen 247 görev, `~/kite2_wsl/work/20261027T153532Z_ranker_smoke`): çıkış 0, 83 s, bütün çıktılar yazıldı; sayılar yalnız duman, yorumlanmaz. İlk dumanda iş parçacığı sınırı uygulanmıyordu (scikit-learn sınırdan sonra içe aktarılıyordu, işçiler 4-5 çekirdek kullandı); düzeltildi, o koşu durduruldu.
- Görev 5 için ön bulgu: dev kapısı koşusunda (`artifacts/20261022T065252Z_dev_gate_kite2_v1`) `features.jsonl` yok (öznitelik kaydı sonradan eklendi). Plandaki "çevrimdışı (GPU yok)" karşılaştırma için tohum 20261201'de 228 dev vakası `--features` ile dizüstünde yeniden koşulmalı (yaklaşık 1,7 sa GPU; `--features` `poses.sdf`'i değiştirmez, eski koşuyla bayt eşitliği denetlenebilir). Kullanıcı kararı gerekir.
- Sıradaki: etiketleme bitince `ranker_train.py` tam koşusu (`artifacts/<damga>_ranker`), sonra Görev 5 kararı.
- Etiketleme kesintisi: ilk koşu `5joh_20261101`'de durdu (`RUN_EXIT=1`; `candidates.sdf` 0 bayt, RDKit "Invalid input file"). 4 görev "ok" ama F2c havuzu boş (`n_candidates` 0, `poses.sdf` var). Düzeltme: `pool_labels.py` boş havuzu atlayıp sayar (commit cdff063; etiket hesabı değişmedi), `ranker_train.py` boş havuzlu görevi atlayıp `empty_pools_skipped` olarak raporlar (ed7deed, test 5 geçti). Kesilmeden önce yazılan 35.559 etiket satırı geçerli; koşu aynı `labels.jsonl` üzerinden sürdürüldü. İlk koşunun günlüğü ve betik SHA256'ları `run_labels_1_kesildi.log`, `script_sha256_1_kesildi.txt`.

## 27.10.2026: Plan 4 Görev 5 ön koşusu: dev havuzları öznitelikli yeniden üretiliyor

- Kullanıcı onayı: "evet, dev koşusunu başlat" (dev kapısı koşusunda `features.jsonl` olmadığı için; bkz. Görev 4 kaydı).
- `tools/kite2_run.py` dev kapısının dondurulmuş dosyası (`dev_gate.FROZEN_FILES`) olduğu için değiştirilmedi. Yeni `tools/dev_features_run.py` (commit 55fc58d): `kite2_run.main`'i aynen çağırır, yalnız dock komutuna `--features` ekler; `features_wrapper.json` yazar.
- Duman (1 vaka, 10QV, `~/kite2_wsl/work/*_dev_features_smoke`): ok, `features.jsonl` 40 aday, `poses.sdf` 20261022 dev kapısı koşusuyla bayt eşit; `kite2_run.py` SHA256 b3d44f84... (dondurulmuş değer).
- Koşu `artifacts/20261027T160213Z_dev_features/` (`run_dev_features.sh`, betik SHA256'ları, git HEAD): 228 dev vakası, tohum 20261201, `configs/kite2_v1.json`, `--max-load 64` (etiketlemeyle eşzamanlı; süreler kullanılmaz). Görev klasörleri `~/kite2_wsl/work/20261027T160213Z_dev_features_s20261201`. Bitince bütün `poses.sdf` dosyaları eski koşuyla bayt bayt karşılaştırılır (günlükte `POSES`).
- Kullanıcı genel onayı (27.10.2026): "İŞ BİTİNCE OTOMATİK DİĞER AŞAMAYA GEÇ. HAFIZAYA KAYDET BUNU. ONAYLIYORUM HEPSİNİ." Plan 4 adımları (Görev 4 eğitimi, Görev 5 karşılaştırma ve motora bağlama, Görev 6 dev kapısı) sormadan sırayla yürütülür; dondurulmuş kapılar ve planın durma kuralları aynen geçerli, kilitli nihai küme, push, paket kurulumu ve silme bu onaya girmez.
- Görev 5 karşılaştırma betiği koşudan önce yazıldı: `tools/ranker_dev_compare.py` (boltz_venv, GPU yok). Kollar: F2c (dev kapısı resmi satırı, tohum 20261201), L1, L2 (havuzda en yüksek olasılık, aday etiketi; havuzu olmayan görevde F2c satırı). Karar kuralı (başarı sayıları, 228 vaka): aday = L2 eğer L2 > L1, değilse L1; aday > F2c ise motora bağlanır, değilse durulur. Bootstrap yalnız betimleyici. Testler `tests/engine/test_ranker_dev_compare.py` 2 geçti.
- Zincir (genel onayla): `artifacts/20261027T163212Z_plan4_zincir/zincir.sh` 16:32 UTC başladı. Adımlar: etiketleme RUN_EXIT=0 bekler, `ranker_train.py` tam koşusu (`--jobs-l1 6 --threads-l1 5 --jobs-l2 3 --threads-l2 10`), dev koşusu EXIT=0 ve `POSES ... farkli=0` bekler, dev aday etiketleri (`pool_labels.py`, `data/bench_f/inputs`), `ranker_dev_compare.py`. Hata ya da poz farkında "DUR" ile durur; günlük `zincir.log`. Motora bağlama ve Görev 6 zincirden sonra elle (kod işi).
- Etiketleme gözlemi: sonuçlar sırayla yazıldığı için her klasörün sonunda en yavaş görev bekleniyor (ör. `5eij_20261102` tek işçide uzun sürdü); klasör başına yaklaşık 35 dk, tahmini bitiş 01:30 UTC. Yinelenen etiket anahtarı yok (95.685 satır = 95.685 anahtar, denetim 16:40 UTC).

## 28.10.2026: Beklenmedik kapanma sonrası Plan 4 koşuları sürdürüldü

- Bilgisayar 27.10.2026 20:31'de (yerel) beklenmedik kapandı: Windows Sistem günlüğünde Kernel-Power 41 ve EventLog 6008; öncesinde pil, ısı ya da WHEA kaydı yok. Şu an adaptör takılı, pil %95. Neden belirsiz (ani güç kesintisi ya da kayıt bırakmayan ısı kapanması); o sırada etiketleme 30 CPU işçisi ve dev koşusu GPU'da yaklaşık 2 saattir eşzamanlı tam yükteydi. Önlem: etiketleme 24 işçiyle sürdürüldü (`run_labels.sh` `WORKERS` değişkeni, öntanımlı 30).
- Durum çökme anında: etiket satırı 191.263, 4.875 görev; dosya sağlam (yarım satır yok, her görevin satır sayısı `features.jsonl` ile aynı); 16 klasörün 4'ü tamam. Dev koşusu 108/228 vaka (8VIQ yarım: klasörde yalnız boş `stdout.log`). Zincir adım 1'de bekliyordu, hiçbir şey başlatmamıştı.
- Günlükler saklandı: `run_labels_2_cokme.log`, `script_sha256_2_cokme.txt`, `run_dev_features_1_cokme.log`, `zincir_1_cokme.log`.
- Sürdürme (04:56 UTC): etiketleme aynı `labels.jsonl` üzerinden (kayıtlı görevler atlanır); dev koşusu `artifacts/20261027T160213Z_dev_features/run_dev_features_devam.sh` (kalan 120 vaka yeni koşu klasörüne; iki koşunun satırları `birlesik/rows.jsonl`, görev bağlantıları `birlesik/tasks`, yarım 8VIQ klasörü dışarıda; 228 vakada `poses.sdf` eski dev kapısı koşusuyla bayt karşılaştırması); zincir `zincir2.sh` (aynı adımlar, dev tarafı birleşik satırlarla, dev etiketleri 24 işçi).
