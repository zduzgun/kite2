# KITE2 devir belgesi: Plan 5 (28.10.2026 akşam)

Yeni sohbet buradan sürer. Bu belge, önceki sohbetin (oturum 942b2037) yaptıklarını, bulgularını ve yapılacakları taşır.
Hafızadaki `kite2-project.md` genel çerçeveyi, `docs/STATE.md` ayrıntılı kronolojiyi, bu belge ise "şimdi nereden devam
edilir" bilgisini verir. Okuma sırası: `AGENTS.md`, bu belge, `docs/STATE.md` (`## 28.10.2026: Plan 5 Görev 2 tamam` başlığından dosya sonuna), `docs/PLAN5_FINETUNE.md`,
`docs/decisions/DECISIONS.md` (ADR-K2-15), gerekirse `docs/DESIGN.md` bölüm 9 (Plan 5 sapmaları) ve `docs/BOLTZ_NOTES.md` bölüm 8.

## 1. Neden yeni sohbet

Önceki sohbette Opus 5.5'in güvenlik süzgeci (kategori `bio`, "biyoloji araştırmasına yakın iş" uyarısı) oturumu defalarca
Opus 5'e düşürdü ve bazı yanıtları geri çekti; oturum çok uzadı. Süzgeç içerik açıklaması vermiyor (`explanation` boş),
yani neyin tetiklediği bilinmiyor.

- Günlük sistemi kurulu: `node C:/Users/Zekeriya/.claude/refusal-log/refusal_log.js --list` (kancalar `~/.claude/settings.json`
  içinde, `Stop` ve `PostModelSwitch`). Ayrıntı: hafıza `refusal-log.md`.
- `~/.claude/settings.json` içinde `switchModelsOnFlag: true`: süzgeç işaretleyince oturum kendiliğinden başka modele geçer.
- Yeni oturumda önce modeli seçin (Opus 5.5 önerilir: model seçici ya da `/model claude-opus-5-5`). Yanıt "stopped by a safety classifier" ile kesilirse geri çekilen içeriği
  yeniden üretme; daha kısa ve üst düzey yaz, işi küçük adımlara böl, tool çağrılarıyla ilerle.
- Kalıcı iş (dosya, commit, STATE) kesilen yanıtta kaybolmasın diye her adımdan sonra hemen kaydedilir.

> **22.11.2026 notu: Plan 5 DURDURULDU** (kullanıcı kararı, ADR-K2-20). Bu belge 28.10.2026 akşamının devridir ve tarihsel kayıttır; aşağıdaki "yapılacaklar" artık geçerli değil. Güncel durum `docs/STATE.md` son bölümleri (B4 tanı 2, bölüm A-F) ve `docs/decisions/DECISIONS.md` ADR-K2-20'dedir. Motor `kite2_v1` kalır.

## 2. Bir bakışta durum

| Konu | Durum |
|---|---|
| Motor | `kite2_v1` (F2c: Boltz örnekleri + ChemPLP cilası + ters çevirme, seçilene çakışma gidericisi). Dev kapısında Vina ile berabere (331/331, `pass_exact` false), ortanca 26,5 s |
| Plan 4 (öğrenilmiş sıralayıcı) | Olumsuz kapandı: dev'de F2c 111, L1 97, L2 97, Boltz öznitelikleri çıkarılmış P1 95 (228 vaka). Eğitim CV'de +9 puan, dev'e taşınmadı. Motor `kite2_v1` kaldı; `rescore="learned"` kodu duruyor, kullanılmıyor |
| Plan 5 (difüzyon ince ayarı + damıtma) | ONAYLANDI (ADR-K2-15, 28.10.2026). Eşikler donduruldu (aşağıda). Dev bakış sayacı **0 / 12** |
| Görev 0, 1, 2 | Tamam (dizüstünde). Görev 2'de eğitim çerçevesi hatası bulundu ve düzeltildi (bölüm 4.1) |
| A listesi (A1 ile A8) | TAMAM (28.10.2026 akşam, ikinci sohbet; ayrıntı STATE). Eğitim listeleri `ok2` (9.337 ve 530); kontrol noktası ve devam bit düzeyinde sınandı; dizüstünde `--ema-device cpu` şart (8 GB GPU taşması); pilot protokolü donduruldu (ADR-K2-17, `artifacts/20261028T184340Z_plan5_pilot_freeze`); pilotta DDP yok, 8 bağımsız iş; MN5 aktarım ve tekerlek kilidi yerelde sınandı |
| Görev 3 (MN5 pilot) | MN5 hesabı bekleniyor (16.11.2026); B listesiyle başlar |
| MN5 | Proje TURKITE2, 16.11.2026 ile 15.05.2027, ACC 9.500 GPU-saat (190 bin çekirdek-saat) ve GPP 10.000 çekirdek-saat, disk 200/2000/1000 GB. Tablo 28.10'da gönderildi. Dosyalar `../MN5_PROJECT` (başvuru belgeleri `BASVURU/`) |
| Testler | `tests/engine -m "not gpu"` 142 geçti, `tests/eval` 35 geçti (28.10.2026 akşam); GPU: `test_ft_weights.py` 2 geçti (Görev 2) |
| Git | `main`; uzak `github.com/zduzgun/kite2` (ÖZEL, ADR-K2-16), düz push. Bugün 21+ commit. Sonuç: bölüm 6 |

Donmuş Plan 5 eşikleri (ADR-K2-15, sonuca bakılarak değiştirilmez): pilot kapısı dev tek tohumda (20261201) başarı ≥ 117
(F2c 111 artı 6, eşitlik geçmez); tur ilerlemesi önceki tura göre en az artı 3 vaka (en çok 3 tur); damıtma öğretmenden en
çok 3 vaka geride ve ortanca sürede en az %25 düşük (en çok 2 deneme); dev bakış üst sınırı 12. Gövde donuk, yalnız
`structure_module` eğitilir; pilot geçmezse plan durur ve kullanıcıyla konuşulur.

## 3. Bu sohbette yapılanlar (kronolojik özet; ayrıntı STATE'te)

Plan 4 kapanışı (28.10, öğleden önce)
- Etiketleme (766 bin aday), L1 ve L2 eğitimi (L2 ilk koşuda bellek taşmasıyla durdu, 2 işle yeniden koşuldu), dev
  karşılaştırması: F2c'yi geçmedi, kural gereği durulup kullanıcıyla konuşuldu. Tanı (`artifacts/20261028T111541Z_ranker_tani`).
- Ek deneme B (kullanıcı onayıyla, plan dışı): Boltz öznitelikleri olmadan L1 (`tools/ranker_physics.py`, kural koşudan önce
  commit'lendi, d99bb71): dev'de 95, yine geçmedi. Yorum: PDBbind'de öğrenilen seçim kuralı 2023 sonrası BENCH_F'e
  genellenmiyor, nedeni belirlenemedi.

MareNostrum 5
- Başvuru kabul edildi. Excel (`MN5_TURKITE2.xlsx`) dolduruldu (kısaltma TURKITE2, 16.11.2026 ile 15.05.2027, kCPU 10,
  kGPU 190) ve kullanıcı yanıt mailiyle gönderdi. Başvuru belgeleri `../MN5_PROJECT/BASVURU` altına taşındı.

Plan 5
- Taslak yazıldı, kullanıcı iskeleti "uygun" buldu (K1: gövde donuk, pilot geçmezse dur, en çok 3 tur) ve "evet,
  onaylıyorum, eşiklerle başla" dedi (K2). ADR-K2-15, DESIGN bölüm 2 ve 5 güncellendi (fca3c41).
- Görev 0 (a1727a7): Boltz eğitim kodu okundu (`docs/BOLTZ_NOTES.md` bölüm 8); MN5 ortam taslağı `tools/mn5/`.
- Görev 1 (52c647b, 3847823, 2ae2855): grup birimli eğitim/doğrulama bölmesi (9.374 ve 534), kristal hedefler (9.908 vaka,
  bütün simetri eşleşmeleriyle), gövde önbelleği aracı (B1) ve 20 kompleksta bit düzeyinde eşdeğerlik.
- Görev 2 (ca9d465, 044961a, 8538f63): motora `weights_cache` ve `weights_sha256`; `tools/ft_train.py`, `tools/ft_eval.py`;
  eğitim çerçevesi hatasının bulunması ve düzeltilmesi; sağlama koşusu; motor uçtan uca.

## 4. Kritik bulgular ve dersler (unutulmamalı)

4.1 **Eğitim çerçevesi hatası (en önemli ders).** İlk duman koşusu reseptör koordinatlarını öznitelikleyicinin
`batch["coords"]` çıktısından aldı. Öznitelikleyici bunları kaydırır: 5 kompleksta sabit atomlarda `feats.fixed_coords` ile
22 ile 82 Å fark (en iyi katı hizalama RMSD'si 0,0000). Kristal ligand o çerçevede reseptörden 11 ile 65 Å uzakta kalıyordu;
doğru çerçevede (`fixed_coords`, çıkarımda örnekleyicinin kullandığı reseptör çerçevesi) 2,55 ile 2,80 Å. Koşu GEÇERSİZ
(`artifacts/20261028T151452Z_ft_train_duman/GECERSIZ.md`). Belirti koşu sırasında görülebiliyordu (küçük sigmada hata
gürültüden büyüktü); onu kayıp değerlerine bakıp "başarılı" saymak yerine bağımsız bir denetimle yakaladım.
Kural: reseptör `fixed_coords`'tan, ligand kristal hedeften (`ft_train.training_coords`); `ft_train.check_frame` her adımda
ligand-reseptör en küçük uzaklığını [1,0 6,0] Å içinde denetler. Genel ders: eğitim kaybı gürültülüdür ve öğrenmeyi
göstermez; sabit tohumlu bir ölçüm (`ft_eval.py`) ve bağımsız bir geometrik denetim şarttır.

4.2 **Hiperparametreler checkpoint'in içinde.** `~/kite2_wsl/cache/kite2/boltz2_conf/hparams.pt` → `training_args`,
`diffusion_loss_args`, `diffusion_process_args` (AdamW betaları 0,9 ve 0,95, `max_lr` 1e-3, `af3` çizelgesi, ısınma 1000,
`weight_decay` 0,003, EMA 0,999, `diffusion_multiplicity` 32, `ligand_loss_weight` 10, gürültü `P_mean` -1,2 ve `P_std` 1,5).
Yayımlanan checkpoint `structure_prediction_training = False` ile üretilmiş (son aşama yalnız güven başlığı); "yalnız
difüzyon modülü" kipi kaynakta yok, `ft_train.py` yazıyor (`# SOURCE_GAP`). Gradyan kırpma 10,0 kaynaktan DOĞRULANMADI.

4.3 **Eğitim adımı tek adımlı gürültü giderme** (çıkarımdaki 30 adımlı döngü değil). Gövde donuk olduğundan çıktısı
önbelleğe alınabilir; bu yüzden ince ayar maliyeti ılımlı olabilir. Gerçek maliyet ölçülmedi (Görev 3 ölçecek).

4.4 **Gövde önbelleği (B1).** Kompleks başına `s_inputs`, `s_trunk`, `z_trunk` (fp32) saklanır; `relative_position_encoding`
ve koşullama eğitimde yeniden hesaplanır (bit düzeyinde aynı). 20 kompleksta ölçülen: 23,8 MB ve ortanca 1,80 s /vaka;
9.908 vaka için yaklaşık 236 GB ve yaklaşık 5 GPU-saat. `z_trunk` bf16'ya kayıpsız sığmaz (bağıl hata yaklaşık %0,4), bu
yüzden fp32. Önbellek MN5'te üretilecek (236 GB'ı aktarmak pratik değil); dizüstünde yalnız 20 vakalık doğrulama önbelleği var.

4.5 **Hedefler.** Kristal ligand koordinatları Boltz atom sırasına `tg[:, order, :]` ile taşınır (`order = ligand_atom_order`,
Boltz atomu k sorgu atomu `order[k]`'dır). Bütün simetri eşleşmeleri saklanır (ortanca 2, azami 64); kayıp en yakınına göre.
Bağımsız denetim (`ft_cache.py check-targets`): 900 vakada eleman uyuşmazlığı yok, sırası birim olmayan 26 vakanın hepsinde
Boltz referans konformeriyle geometrik tutarlılık 0,99 ile 1,0.

4.6 **Veri kalitesi.** (a) 253 kompleks motorun kuramadığı yapı (`E_RES_NUMBERING`), bölmeden düşürüldü. (b) 400 vakalık
çerçeve denetiminde 2 kompleksin (`3g3m`, `4x68`) kristal ligandı sabit reseptör atomlarıyla aynı koordinatta (uzaklık 0,0 Å).
A2 tam taraması (`artifacts/20261028T175549Z_ft_frame_scan`) 41 vaka buldu ve listeden çıkardı (`train_ids_ok2.txt` 9.337,
`val_ids_ok2.txt` 530). DÜZELTME: ilk yorum ("reseptörde ligandın kopyası var") yanlıştı. 38 vakada yalnız 1 ile 2 ligand atomu
nükleofilik bir kalıntı atomuyla (SER OG, CYS SG, LYS NZ, TYR OH, GLU OE1) aynı konumda: kovalent bağlı ligandlar, kristal
ligand dosyası bağlanma atomunu içeriyor. 3 vaka ağır çakışma (5hk9, 4i74, 4v04). (c) Boltz referans konformeri kullanılamayan ligand oranı yaklaşık %1,3
(RDKit ETKDG başarısız, `ref_pos` rastgele).

4.7 **Taban model doğru çerçevede mantıklı**: 20 kompleksta atom başına RMS hata σ 0,5 / 2 / 8 / 32 için 0,336 / 0,888 / 1,902 /
3,253 Å (girdi 0,883 / 3,475 / 13,677 / 54,727); σ=32'de bile ligandı kristale 3,25 Å yaklaştırıyor.

4.8 **Sağlama koşusu** (`artifacts/20261028T163504Z_ft_train_saglama/SONUC.md`): 4 kompleks, 120 adım, lr 3e-4, EMA'sız. Sabit
gürültülü hata (taban, sağlama): σ 0,5: 0,353 ve 0,352; σ 2: 1,053 ve 0,623; σ 8: 2,123 ve 0,883; σ 32: 4,127 ve 1,081.
EZBERLEME testidir, genelleme kanıtı değildir, hiçbir Plan 5 kapısında sayılmaz.

4.9 **Motor uçtan uca**: ince ayarlı ağırlıkla aynı tohumda iki koşu bayt eşit; tabana göre koordinatlar belirgin farklı;
`result.json`'da `weights_sha256`; yanlış SHA reddediliyor. Poz doğruluğu ölçülmedi.

4.10 **Ortam dersleri.**
- WSL boşta kapanır ve yeniden başlayınca `/tmp` silinir: kalıcı bilgiyi `/tmp`'ye yazma (`~/kite2_wsl/work` ya da `artifacts/`).
- Windows'ta `python` yok (yalnız mağaza kısayolu); Node var: `C:/Program Files/nodejs/node.exe`. Python işleri WSL'de:
  `wsl -e bash -lc '...'` ve Git Bash'ten çağrıda `MSYS_NO_PATHCONV=1`. Karmaşık betikleri tek tırnaklı kabuk dizgisine gömme;
  dosyaya yaz (bu sohbette iki kez alıntı hatası verdi).
- 8 GB dizüstü GPU eğitimde bellek sınırında (7.897 / 8.188 MiB); ilk koşuda 46 dakikalık açıklanamayan duraklama oldu
  (kompleks kaynaklı değil, Windows güç günlüğünde uyku yok, dizüstü üretici yazılımı güç planını 3 kez değiştirmiş; kanıtlanmadı).
  `ft_train.py --no-ema` EMA kopyasını ayırmaz. MN5 H100'de sorun beklenmez.
- Test tuzakları: `poses.sdf` özellik başlığı `>  <KITE2_CONFIG_SHA>  (1) ` biçimindedir ve ağırlık alanları `config_sha`'yı
  değiştirir (iki yapılandırmanın dosyası bayt eşit olamaz); `artifacts/` `.gitignore`'dadır, kanıt dosyaları `git add -f` ile eklenir.
- Adım süresi dizüstünde çokluk 4 ile 0,9 ile 1,1 s (A3, A4 ölçümü; eski "3,4 s" değeri büyük olasılıkla EMA açık, bellek taşmalı ilk koşudandı, kanıtlanmadı). İçinde CPU öznitelik üretiminin payı: A7 ölçümü.

## 5. Yapılacaklar (öncelik sırasıyla)

A. Hemen, MN5 beklemeden (dizüstü)
1. **Push**: KITE2 için ve `kite-judge`'daki 7 commit için YAPILDI (bölüm 6). Bundan sonra her görevin commit'lerinden sonra `git push origin main` (KITE2); `kite-judge`'da yeni commit olursa kullanıcıya sor.
2. **Tam çerçeve taraması.** YAPILDI (28.10.2026, bölüm 4.6 ve STATE): 41 vaka çıkarıldı, eğitim listeleri artık
   `artifacts/20261028T175549Z_ft_frame_scan/{train,val}_ids_ok2.txt`. Önceki tanım: 9.908 vakanın hepsinde hedef ligand ile sabit reseptör arasındaki en küçük uzaklığı hesapla,
   [1,0 6,0] Å dışındakileri çıkar (`train_ids_ok2.txt`, `val_ids_ok2.txt`, makbuzlu). Hızlı yol: `structure.build_target` ile
   `kt.known_coords[kt.known_mask]` ve hedef (yaklaşık 0,1 s/vaka); tam öznitelik yolu (`ft_cache.py check-targets --n 9908`)
   saatler sürer.
3. **Kontrol noktası ve devam (resume).** YAPILDI (A3, STATE). Önceki tanım: `ft_train.py` periyodik ağırlık, iyileştirici durumu, EMA, adım ve RNG yazmıyor.
   MN5'te SLURM süre sınırı ve kesinti için şart; `--resume` ekle ve test et.
4. **T2 formülasyonu** için kısa sağlama YAPILDI (A4, STATE). Önceki tanım: (aynı 4 kompleks; `--formulation T2`, `ft_eval.py --formulation T2`).
5. **Normal yolun duman testi**: YAPILDI (A5, STATE). Önceki tanım: EMA açık ve ısınma/öğrenme hızı varsayılanlarıyla kısa koşu (ağırlıkların sağlıklı yazıldığı).
6. **Pilot protokolünü dondur**: YAPILDI (A6, ADR-K2-17, `artifacts/20261028T184340Z_plan5_pilot_freeze`). Önceki tanım: eşikler ADR-K2-15'te; yazılacak olanlar küçük ızgara (en çok 4 ayar:
   öğrenme hızı, EMA), T1 ve T2, seçim kuralı, dev bakış sayacı, dev değerlendirme akışı (dizüstünde `tools/kite2_run.py` ile
   `configs/kite2_v2.json` taslağı: `kite2_v1` artı `weights_cache` ve `weights_sha256`).
7. **DDP / ölçekleme.** YAPILDI (A7, STATE): pilotta DDP yok, 8 bağımsız iş. Önceki tanım: İlk pilot tek GPU ile başlayabilir; 1 ile 4 düğüm ölçeklemesi Görev 3'te ölçülür, gerekirse `torchrun` desteği.
8. **`tools/mn5/sync_to_mn5.sh`** YAPILDI (A8, STATE; `build_wheelhouse.sh`, yalnız yerelde sınandı). Önceki tanım: (kod ağacı, `SYNC.json`, `env/laptop_boltz_freeze.txt`; `tools/truba/sync_to_truba.sh` örnek) ve
   çevrimdışı tekerlek önbelleği hazırlığı (MN5 giriş düğümünün dış ağ erişimi doğrulanmadı).

B. 16.11.2026 ve sonrası (MN5 hesabı açılınca)
1. YAPILDI (16.11.2026, `artifacts/20261116T102234Z_mn5_yoklama/`, STATE). Önceki tanım: `tools/mn5/probe_mn5.sh` → çıktı `artifacts/<damga>_mn5_yoklama/`; `tools/mn5/README.md` "yoklama sonrası kararlar" tablosunu doldur
   (scratch yolu, ACC GPU/sürücü/CUDA sürümü, dış ağ, SLURM bölümleri, dosya sayısı kotası, modüller).
2. YAPILDI (16.11.2026, `artifacts/20261116T102956Z_mn5_b2/`, STATE). Önceki tanım: `setup_mn5_env.sh` (üç değişken: `MN5ROOT`, `TORCH`/`TORCH_INDEX`, `OFFLINE`); ACC'de kısa duman işi.
3. YAPILDI (16.11.2026, `artifacts/20261116T112949Z_mn5_b3/SONUC.md`, çapraz denetim GEÇTİ). Önceki tanım: Gövde önbelleğini MN5'te üret (yaklaşık 236 GB, yaklaşık 5 GPU-saat; Görev 1 payı en çok 50) ve 20 vakalık dizüstü önbelleğiyle
   çapraz denetle (mimari farkı nedeniyle bayt eşitliği beklenmez; ölçüt Plan 4 Görev 2'deki gibi yazılır, koşudan önce).
3a. **Pilottan önce, dev'e bakmadan: ızgara değişikliği (kullanıcı, 29.10.2026: "MN5 açılınca orda yaparız").** Öneri:
   EMA her koşuda açık, formülasyon başına 4 koşu {3e-5 EMA açık, 1e-4 EMA açık, 3e-4 EMA açık, 1e-4 EMA kapalı (kontrol)};
   şimdiki ADR-K2-17 ızgarası {1e-4, 3e-4} x EMA {açık, kapalı}. Gerekçe: kaynak tepe lr 1e-3, ince ayar genelde 3 ila 30 kat
   altı; ızgarada 1e-4 altı yok; A4'te hızlı ezberleme; EMA ekseni büyük olasılıkla belli bir soruya iki koşu harcıyor.
   GPU-saat, iş sayısı (8) ve dev bakışı (en çok 2) değişmez. Sınır: 3e-5 aynı adım bütçesinde yakınsamayabilir; düşük uçta
   kazanç yoksa "bu bütçede yetmedi" diye okunur. Uygulama: karar kullanıcıyla kesinleşir, ADR-K2-18, `ft_pilot_gate.py`
   ızgarası ve testleri, protokolün yeniden dondurulması (yeni SHA256), `ft_pilot_array.slurm` 8 öğe denetimi. Karar
   verilmeden pilot başlatılmaz.
4. **Görev 3 pilot**: maliyet ölçümü (GPU-saat/epoch, bellek, ölçekleme), T1 ve T2, dev'de tek tohum tek bakış, kapı ≥ 117.
   Ağırlık aktarımı: MN5'ten dizüstüne (2 GB/aday) kullanıcı erişimiyle. Pilot geçmezse DUR ve kullanıcıyla konuş.
5. Geçerse Görev 4 (en çok 3 tur), Görev 5 (damıtma), Görev 6 (dev kapısı, `pass_exact`), Görev 7 (ablasyonlar); `docs/PLAN5_FINETUNE.md`.

C. Kullanıcı kararı bekleyenler
- K3: 01.06.2023 sonrası yayımlanmış, BENCH_F'te olmayan PDB yapıları eğitime alınsın mı (varsayılan hayır; ADR gerekir).
  K4: nihai küme koşu ortamı (dizüstü ya da MN5).

D. Başka işler (KITE2 dışı, kullanıcı tetikler; unutma)
- KITE1 JCIM gönderim günü: Zenodo "Publish" (kullanıcı), DOI doğrulama, `kite-judge` deposunu herkese açık yapma
  (onayla; 28.10.2026'da 7 commit zaten itildi, depo hâlâ özel), kapak mektubunda `[DATE]`, ACS yükleme (kullanıcı). Türkçe taslağın geri çevirisi (`sozluk.md`).
- `KITE2/yayin/` izlenmeyen klasördür, benim oluşturduğum değil: dokunma.

## 6. Push: karar verildi ve uygulandı (ADR-K2-16)

Kullanıcı kararı (28.10.2026): "github da kite2 reposu açalım. oraya pushlayalım." Önceki istek: "pushlamayı da unutma, aşırı commit birikti."

- Hedef: `github.com/zduzgun/kite2`, ÖZEL (private), dal `main`. Uzak depo bu karardan önce yoktu; AGENTS.md ve ADR-K2-16 buna göre güncellendi.
- İtilen: yalnız izlenen içerik (kod, test, belge, küçük JSON/TSV; yaklaşık 320 dosya, 7 MiB). Dışarıda: `data/`, `artifacts/`, `literature/`, `third_party/`, model ağırlıkları (PDBbind türevi; PDBbind+ sözleşmesi madde 2.4) ve `yayin/` (izlenmiyor, bana ait değil).
- İlk itme öncesi denetim temizdi (ADR-K2-16 madde 3): geçmişte ikili dosya yok, en büyük nesne 3,8 MB, sır deseni yok, commit kimliği yalnız kullanıcının kendisi.
- Sonuç (28.10.2026, 17:24 UTC): depo oluşturuldu (`gh repo create zduzgun/kite2 --private --source=. --remote=origin --push`) ve `main` itildi. Doğrulama: yerel HEAD = `origin/main` = 57b1b7f, GitHub API `private: true`, uzakta 138 commit, `git status` izleme eşit (`main...origin/main`). Bu belgenin ve STATE devir kaydının commit'i ikinci itmeyle gitti.
- Kural: her plan görevinin commit'lerinden sonra `git push origin main` (düz itme; `--force` ve geçmiş yeniden yazma yok). Depoyu herkese açık yapmak, ikinci uzak depo eklemek ve ağırlık itmek ayrı kullanıcı kararı ve ADR ister.
- `kite-judge` (KITE1 makalesinin özel GitHub deposu): kullanıcı onayıyla ("evet iste", 28.10.2026) 7 commit itildi (`d1d3403..dc74f8a`: 90be585, 93589ae, 16ae959, 094f761, 8114473, c9768e0, dc74f8a; 34 dosya, +8.888/-22). İtme öncesi denetim: uzakla ayrışma yok (0 geride, 7 önde), depo ÖZEL, yasaklı kategori (ağırlık, TRUBA betiği, LIPDock/RMSDpred, büyük arşiv) yok, sır deseni yok; 5 küçük `.gz` dosyası görev düzeyi sonuç tablosu (en büyüğü 1 MB, 4.187 skor TSV'si; yapı ya da poz yok) ve uzakta benzerleri zaten var. Doğrulama: yerel HEAD = `origin/main` = dc74f8a, `pushed_at` 2026-10-28 17:40 UTC, görünürlük `private`. Yerel klon: `artifacts/20261025T130822Z_kite_judge_github/push_klon`. Bundan sonraki kite-judge itmeleri için kullanıcıya yine sorulur; depoyu herkese açmak gönderim günü adımıdır (kullanıcı onayıyla).

## 7. Kalıcı kurallar (özet; ayrıntı AGENTS.md ve hafızada)

- Dil: açıklamalar Türkçe, tanımlayıcılar İngilizce, em dash yok. Her yeni işe "Bismillahirrahmanirrahim." ile başla.
  Akademik metin `zd-humanizer`'dan geçer. Commit mesajları Türkçe; son satırda sistemin verdiği `Co-Authored-By` satırı.
- Genel onay (27.10.2026): iş bitince sormadan sıradaki plan adımına geç. Sınırlar: dondurulmuş kapılar ve durma kuralları, kilitli
  holdout, paket kurulumu, silme, dış servisler ve KITE2'nin özel deposu dışındaki her push ayrı onay ister. "Bitince haber ver"
  denmişse `PushNotification`.
- Push (ADR-K2-16): her görevin commit'lerinden sonra `git push origin main` (KITE2, özel depo; kullanıcı: "pushlamayı da unutma").
  Düz itme; `--force`, geçmiş yeniden yazma, herkese açık yapma, ağırlık itme yok.
- Salt okunur: `data/`, `baselines/`, `literature/`, `legacy_kite/`, `third_party/`, `../KITE` ve PoseBusters `test_ids`, `val_ids`.
  Çıktılar yalnız `artifacts/<UTC damga>_<ad>/`; ağır G/Ç `~/kite2_wsl/work`. Silme yalnız onayla, kenara taşı.
- Kilitli holdout (`splits/holdout_ids.txt`) motor dondurulmadan asla koşulmaz. Kristal ligand motor girdisi olmaz.
- Başarı: RMSD ≤ 2 Å ve PoseBusters geçerli. Hız ölçümü yalnız dizüstünde ve başka iş koşmazken.
- Kaynakta olmayan her ayar `# DEV_TUNED` ya da `# SOURCE_GAP` ile işaretlenir ve `docs/DESIGN.md` bölüm 9'a yazılır.
- Her görev sonunda `docs/STATE.md` güncellenir; kapı geçilmezse durulur ve kullanıcıyla konuşulur.
- Dondurulmuş dev kapısı dosyaları (`dev_gate.FROZEN_FILES`) değiştirilmez.
- TRUBA: GPU işleri debug kuyruğuna, akya 4 + barbun 4 (toplam 8). MN5 koşulları ADR-K2-9'da.
- Süzgeç kesintisi olursa: içeriği yeniden üretme, kısalt, kaydet, günlüğe bak (bölüm 1).

## 8. Yollar ve komutlar

Yollar
- Proje: `D:\BULUT_DEPO\PROJE\2026\DOCKING_ALGORITHM_PROJECT\KITE_project\KITE2` (16.11.2026 taşıması; WSL: `/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2`).
- Eğitim verisi: `artifacts/20261028T122236Z_ft_data/` (`train_ids_ok.txt` 9.374, `val_ids_ok.txt` 534, `targets.npz`, raporlar,
  `targets_order_check.json`, `targets_frame_check.json`). Vaka klasörleri `~/kite2_wsl/work/20261022T134919Z_train_prep/cases` (10.161 vaka, 38 GB).
- 20 vakalık gövde önbelleği: `~/kite2_wsl/work/20261028T130000Z_ft_cache_deneme` (469 MB).
- Ağırlıklar: sağlama `~/kite2_wsl/work/20261028T163504Z_ft_train_saglama/weights` (SHA256 983d996f...fde); geçersiz ilk koşu
  `~/kite2_wsl/work/20261028T151452Z_ft_train_duman_GECERSIZ/weights`. Taban: `~/kite2_wsl/cache/kite2/boltz2_conf`.
- Kanıtlar: `artifacts/20261028T163504Z_ft_train_saglama/` (`SONUC.md`, `kanit/`), `artifacts/20261028T122746Z_ft_govde_olcum/OLCUM.md`,
  `artifacts/20261028T135659Z_ft_cache_esdegerlik`.
- Hesaplama dışı: `../MN5_PROJECT` (kabul maili, Excel'ler, `BASVURU/`).

Komutlar (WSL; Windows Git Bash'ten `MSYS_NO_PATHCONV=1 wsl -e bash -lc '...'`)
```bash
cd /mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2
export PY=~/kite2_wsl/boltz_venv/bin/python
# Testler (GPU yokken)
PYTHONPATH=src:tools $PY -m pytest tests/engine -q -m "not gpu" -p no:cacheprovider
# GPU testleri (başka GPU işi yokken)
PYTHONPATH=src:tools $PY -m pytest tests/engine/test_ft_weights.py -m gpu -q -p no:cacheprovider
# Hedef ve önbellek denetimleri
D=artifacts/20261028T122236Z_ft_data; C=~/kite2_wsl/work/20261022T134919Z_train_prep/cases
PYTHONPATH=src:tools $PY tools/ft_cache.py check-targets --targets $D/targets.npz --cases $C --n 200
# Sabit tohumlu değerlendirme (taban ile ağırlık karşılaştırma)
PYTHONPATH=src:tools $PY tools/ft_eval.py --ids IDS --cases $C --cache CACHE --targets $D/targets.npz --weights base WEIGHTS_DIR
# Eğitim (çıktı: rapor artifacts'a, ağırlık work'e)
PYTHONPATH=src:tools $PY tools/ft_train.py --ids IDS --cases $C --cache CACHE --targets $D/targets.npz \
  --out artifacts/<damga>_ft_train_<ad> --work ~/kite2_wsl/work/<damga>_ft_train_<ad> --steps N [--formulation T1|T2] [--no-ema]
```
Süzgeç günlüğü: `node C:/Users/Zekeriya/.claude/refusal-log/refusal_log.js --list 10`.

## 9. Sayılar (hızlı başvuru)

- Eğitim kümesi: PDBbind v2020.R1, 10.161 hazırlanmış kompleks, 1.021 MMseqs2 grubu; hedefi olan 9.908; eğitim 9.374, doğrulama 534.
- Dev: 228 vaka (`splits/dev_ids.txt`), tohumlar 20261201/02/03; Vina dev oranı 0,48392 (331/684). Kilitli küme 1.284 vaka.
- Eğitilen parametre: 279,6 M (`structure_module`). Önbellek 23,8 MB/vaka. Adım süresi dizüstünde 0,9 ile 1,1 s (çokluk 4; A3, A4).
- Plan 5 bütçesi (MN5 ACC GPU-saat, üst sınırlar): Görev 1 önbellek 50, pilot 500, üç tur 6.000, damıtma 2.000, yedek 950.
