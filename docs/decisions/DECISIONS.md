# KITE2 karar günlüğü

En yeni karar en üsttedir. KITE kararları `legacy_kite/docs/decisions/DECISIONS.md` içindedir.

## 22.10.2026 ADR-K2-11: Plan 4 onaylandı; öğrenilmiş sıralayıcı ve kapı (a) tam sayı denetimi

Kullanıcı kararı ("evet, plan 4'ü onaylıyorum, tam sayı denetimi de eklensin"). (1) `docs/PLAN4_RANKER.md` yürürlükte. DESIGN bölüm 5'teki "v1'de eğitim yok" maddesi şöyle güncellenir: Boltz-2 ağırlıkları değişmez; tek öğrenilmiş bileşen, Boltz örneklerinden türetilen F2c aday havuzundan seçim yapan poz sıralayıcısıdır (ADR-K2-8 sınırları içinde). Eğitim verisi yalnız PDBbind v2020.R1, BENCH_F'in 1512 vakasına karşı sızıntı süzgecinden geçmiş olarak (ADR-K2-2, ADR-K2-9 koşul 3). (2) Ara kapı (a) bundan sonra `tools/dev_gate_exact.py` ile tam sayı olarak da uygulanır: KITE2 ve Vina başarı sayıları aynı paydada (228 x 3) karşılaştırılır, karar `pass_exact`tır; beraberlik geçmez. Dondurulmuş `dev_gate.py` ve eşikler değişmez; kural "kesin büyük" aynıdır, yalnız kayan nokta yuvarlamasının beraberliği geçiş saymasının önüne geçilir. Gerekçe: `kite2_v1` kapısında iki oran tam 331/684 iken `dev_gate.py` toplama sırası farkıyla (1 ulp) `gate_a` true verdi; tam sayı denetimi `pass_exact` false (`artifacts/20261022T065252Z_dev_gate_kite2_v1/gate_exact.json`). Araç SHA256 43d36b728d720ffdd9d0f028627dcd9eca3d383dd3b7fc4231058b672ebcfed3; Plan 4 Görev 6'dan önce dondurma makbuzuna eklenir.

## 22.10.2026 ADR-K2-10: Kilitli nihai küme öğrenilmiş sıralayıcıdan sonraya ertelenir

Kullanıcı kararı (soru: "Dev kapısı bugün geçerse kilitli nihai kümeyi (tek hak) ne zaman koşalım?", yanıt: "Sıralayıcıdan sonra"). `kite2_v1` dev kapısını (ADR-K2-6) geçse bile nihai kümede koşulmaz; ara sürüm olarak kaydedilir. Nihai küme, öğrenilmiş sıralayıcılı son motor aynı dondurulmuş dev kapısından (aynı eşikler, aynı tohumlar) geçip dondurulduktan sonra bir kez koşulur. Gerekçe: nihai küme tek kullanımlıktır; ilk tohumda `kite2_v1` Vina ile başa baş (0,487 ile 0,491) ve bir sonraki sürüm planlanmışken tek hakkı sınırdaki bir sürüme harcamak sonraki motoru bağımsız sınayacak küme bırakmaz. Bedel: dev dilimi birden çok sürümün seçiminde kullanılacağı için dev sonuçları daha iyimserdir; bu yüzden asıl iddia yalnız nihai kümeden yapılır. Plan 4 taslağı: `docs/PLAN4_RANKER.md`.

## 21.10.2026 ADR-K2-9: MareNostrum 5 onaylı hesaplama ortamı

Kullanıcı kararı ("evet, şablonu indir, ADR'yi ekle ve taslağı hazırla"; "morenostrum kullanma yetkimiz var"). MareNostrum 5 (BSC, TÜBİTAK ULAKBİM ulusal erişim çağrısı), ADR-K2-4'teki TRUBA ile aynı koşullarla onaylı hesaplama ortamıdır; AGENTS.md gizlilik kuralı bu ortam için de esnetilir: kaynak kod, molekül girdileri ve sonuçlar yalnız projeye tahsis edilen MN5 hesabına ve depolamasına aktarılır, başka servise gönderilmez. Koşullar: (1) hız ölçümleri yalnız dizüstünde (ara kapı ve G-HIZ); MN5'te yalnız doğruluk koşuları, eğitim ve veri üretimi; (2) her MN5 koşusunda donanım (GPU modeli), kod commit'i, ağırlık ve ortam SHA256'ları kayda geçer; nihai koşu tek ortamda (ADR-K2-4); (3) eğitim verisi yalnız 01.06.2023 öncesi yayımlanmış yapılardan ve BENCH_F'in 1512 vakasının tamamına (geliştirme ve kilitli küme) karşı protein ve ligand benzerlik süzgecinden geçmiş olarak kullanılır (ADR-K2-2); (4) kilitli holdout, PoseBusters test ve val kuralları aynen geçerlidir; (5) MN5 kaynak kullanımı için yayınlarda çağrının teşekkür metni kullanılır. Başvuru taslağı `artifacts/20261021T200036Z_mn5_basvuru/`; başvuruyu kullanıcı gönderir.

## 21.10.2026 ADR-K2-8: Poz üreticisi Boltz-2'dir; fiziksel puan yalnız son adımdır

Kullanıcı kararı ("evet, ADR olarak kaydet"; soru: "yine kite e dönmeyelim ga tarzında?"). KITE2'de pozu Boltz-2 difüzyonu üretir. Fiziksel puan (ChemPLP, `src/kite2/score/`, Plan 3B) yalnız Boltz örnekleri üzerinde son adım olarak kullanılır: örnek başına kısa yerel cila (Nelder-Mead, sabit bütçe), ana eksenlerde 180 derece ters çevirme adayları, aralarından seçim ve çakışma giderme. Sınırlar: (1) GA, rastgele başlangıçlı arama, kutu taraması ya da Boltz örneklerinden bağımsız poz üretimi eklenmez; (2) aday havuzu Boltz örneklerinden türetilen sabit, küçük bir küme olarak kalır; (3) doğruluk açığı kalırsa çözüm önce Boltz tarafında aranır (örnek çeşitliliği, cep koşullandırması, adım sayısı, yönlendirme potansiyelleri). Bu sınırların dışına çıkacak her değişiklik yeni bir ADR ve kullanıcı onayı gerektirir. Gerekçe: KITE'de aynı puan kendi GA havuzunu sıralamada zayıf kaldı (havuzda doğru poz %82,5 iken top-1 0,446); Plan 3B'de ChemPLP Boltz örnekleri arasından tek başına seçim yaptığında (R1) Boltz güven puanının altında kaldı (0,433 ile 0,467), kazanç Boltz pozları ile küçük fiziksel düzeltmenin birleşiminden geldi (F2c 0,533, 60 vakalık ayar kümesi).

## 21.10.2026 ADR-K2-7: Gizlilik kuralında Antigravity istisnası

Kullanıcı kararı ("gizlilik kuralını esnetelim. antigravity istisna olsun"): AGENTS.md gizlilik kuralı (kaynak kod, molekül girdileri ve sonuçlar yapay zeka servislerine gönderilmez) kullanıcının kendi kodlama ajanı Antigravity için esnetildi; Antigravity proje dosyalarını okuyabilir. Paralel çalışmada çakışmayı ve süre ölçümlerinin bozulmasını önlemek için koşullar: GPU kullanmaz; `src/`, `tools/`, `configs/`, `tests/`, `docs/` dosyalarına yazmaz; çıktısını yalnız `artifacts/<UTC damga>_antigravity_<ad>/` altına bırakır; salt okunur klasörler, kilitli holdout ve PoseBusters test/val kuralları aynen geçerlidir. Başka yapay zeka servisleri için kural değişmedi.

## 21.10.2026 ADR-K2-6: Ara kapı donduruldu

DESIGN bölüm 7 aşama 5 ara kapısı, ilk KITE2 dev değerlendirmesinden önce donduruldu: `artifacts/20261021T093610Z_dev_gate/protocol_freeze.json` (SHA256 c31f0a28157b1ea8301e353d6ca14b4ea46f68bf76738b11aad634f33ebf7f9e; commit c7c562f üzerinde). Seçilen son ayar dev 228 vakada üç tohumla (a) "≤ 2 Å ve PB geçerli" vaka ortalamasında Vina'nın nokta tahmini 0,48392'den kesin yüksek ve (b) görev başına uçtan uca süre ortancası (dizüstü, `tools/kite2_run.py`, tohum 20261201, girdisi olan vakalar) 30 s'nin altında olmalı. Değerlendirme ve koşucu dosyalarının SHA256'ları dondurmada; kapı `tools/dev_gate.py check` ile uygulanır ve dondurulmuş dosyalardan biri değişmişse geçmez. Betimleyici dev oranları: GNINA 0,51023, GNINA havuz 0,57310, H2 0,47368, H0 0,32749. Eşikler sonuca bakılarak değiştirilmez.

## 21.10.2026 ADR-K2-5: İnce fork

KITE2, Boltz-2 kaynağının tamamını kopyalayıp değiştirmez. Kurulu `boltz==2.2.1` paketi olduğu gibi içe aktarılır; yalnız Plan 2'de adı geçen işlevler (örnekleyici, kırpma seçimi, öznitelik ve sürücü yolu) `src/kite2/engine/` altına kopyalanır, her değişiklik `# KITE2:` ile işaretlenir. Boltz MIT bildirimi `src/kite2/engine/BOLTZ_LICENSE`. Taban sürüm her koşuda `kite2.engine.base.verify_boltz_base()` ile `third_party/boltz-2.2.1/SOURCE.json` SHA256'larına karşı denetlenir (kayıtsız `.py` dosyası da hata). Gerekçe: değişiklik yüzeyi küçük ve denetlenebilir kalır; kaynakla bayt eşdeğerliği testlerle gösterilebilir. Lightning Trainer kullanılmaz; sürücünün CLI ile eşdeğerliği `tests/engine/test_driver.py` ile gösterildi (aynı yığınla fark 0,0 Å). Kullanıcı onayı: Plan 2, 21.10.2026.

## 20.10.2026 ADR-K2-4: Hesaplama yeri

Doğruluk koşuları (geliştirme taraması ve nihai koşu) dizüstünde ya da TRUBA'da yapılabilir (kullanıcı kararı). Hız ölçümleri (ara kapı ve G-HIZ) yalnız dizüstünde, adil hız v2 düzeninde yapılır. TRUBA'da aynı sabit kod, ağırlık ve bağımlılıklar (SHA256 kayıtlı imaj) kullanılır; nihai koşu tek ortamda. Ayrıntı: `docs/DESIGN.md` bölüm 3.

## 20.10.2026 ADR-K2-3: Başarı tanımı ve nihai kapılar

Başarı RMSD ≤ 2,0 Å ve PoseBusters geçerli (kullanıcı kararı). G-DOĞRULUK: kilitli nihai kümede KITE2 eksi Vina eşleşik farkının yüzde 95 GA alt sınırı > 0. G-HIZ: ortanca uçtan uca görev süresi < 30 s (RTX 4070 Laptop). GNINA, H2 ve Boltz-2 ile karşılaştırma betimleyicidir. Ön koşul: yeni ortamda RMSD (E1) ve PoseBusters (E2) eşdeğerliği. Ayrıntı: `docs/DESIGN.md` bölüm 6.

## 20.10.2026 ADR-K2-2: BENCH_F bölmesi ve görülmüşlük

BENCH_F'in 1512 vakası `cluster_id` bazında, katmanlı ve sabit tuzlu SHA256 sırasıyla yüzde 15 geliştirme, yüzde 85 kilitli nihai küme olarak bölünür (kullanıcı kararı). Rakiplerin BENCH_F sonuçlarının ve Boltz-2 hata kalıplarının görülmüş olması kabul edilir; KITE2 hiçbir vakada koşulmadan bölme dondurulur. Ayar ve eğitim yalnız 01.06.2023 öncesi veriyle (Boltz-2 eğitim kesimi) ve geliştirme diliminde. PoseBusters V1, Boltz-2 eğitim verisiyle örtüşebildiği için nihai sınav değildir. Ayrıntı: `docs/DESIGN.md` bölüm 4.

Dondurma (Plan 1 Görev 3, 20.10.2026): `splits/dev_ids.txt` 228 vaka, SHA256 af56a0ca022d6d4aeb9da1cd523102fbf715281660e4ba06a15c1e4f68ce8741; `splits/holdout_ids.txt` 1284 vaka, SHA256 b65c0311ee38aab1bedcea617384ce3f0772389231e4b1c62e7fc54de72dad7b; makbuz `splits/split_receipt.json`. Araç `tools/make_split.py` (0d6d481e...), kural `src/kite2/split.py` (f0269942...).

## 20.10.2026 ADR-K2-1: Boltz-2 forku; KITE2

Bilgisayar çökmesi ve WSL diskinin kaybından sonra kullanıcı yön değiştirdi: KITE GA motoru tek başına Vina'nın altında kaldı (BENCH_F 1478 vakada H0 35,7, Vina 43,9); Boltz-2 doğru cebi bulduğunda çok hassas ama yavaş ve cebi bilmiyor. Sıfırdan motor yerine Boltz-2 (MIT lisansı) forku yazılır: bilinen reseptör sabit tutulur (inpainting), yalnız cep verilir, yalnız ligand üretilir. Ad KITE korunur, açılım "Known-receptor Inpainting in Trimmed Environments"; klasör `KITE2`. KITE'nin "sıfırdan, yayımlanmış tariflerden" kuralı KITE2'de kaldırılır; Boltz'un lisans ve telif bildirimleri korunur. Ayrıntı: `docs/DESIGN.md`.
