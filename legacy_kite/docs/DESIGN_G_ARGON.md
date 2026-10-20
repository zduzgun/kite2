# DESIGN_G: Antigravity "Argon" profillerinin bağımsız sınaması (taslak)

Durum: ONAYLANDI (kullanıcı, 19.10.2026, "onaylıyorum"). Bölüm 1 ile 6 dondurulmuştur; sonuca göre değişmez. Değişiklik ancak kullanıcı kararıyla, sonuçlara bakılmadan ve kayıt düşülerek yapılır.

## 0. Soru

Başka bir yapay zeka ajanının (Antigravity) önerdiği üç profil (Turbo, Solo, H2+; `artifacts/20261019T051135Z_antigravity_argon_kesif`), yargıç modellerinin hiç görmediği vakalarda, dondurulmuş KITE kollarından ve Vina'dan daha başarılı mı; hız iddiaları aynı makinede tutuyor mu?

İlkeler (proje kuralları aynen geçerli): adaylar olduğu gibi dondurulur, hiçbir ayar yapılmaz; ölçüt ve kapılar koşudan önce dondurulur; analiz tek seferlik; hata, zaman aşımı ve hazırlık başarısızlığı paydada başarısızdır; RMSD graf ve stereo eşlemeli, reseptör çerçevesinde, fitsiz (kayıt 16 eşlemesi); kristal koordinat arama başlangıcı olamaz; 222'lik test ve 62'lik val kümeleri bu çalışmada kullanılmaz.

## 1. Adaylar (dondurulur)

- Kod: `kite_cli/` (cli.py, dock_engine.py, presets.py) ve `bin/kite`, SHA256 listesi dondurmada. Modeller: `kite_cli/models/{solo,pool}_{reg,bin,rank}.txt` (bütün BENCH_F ile eğitilmiş son modeller), SHA256 ile.
- Dondurulmuş SHA256 (kök `artifacts/20261019T051135Z_antigravity_argon_kesif/`):
  - `bin/kite` 1e2c138169aeca2d915717f4cd329bf31290151a6d138cca64abd0fcf0b4a42f
  - `kite_cli/__init__.py` d06fab3504ae7b51c1f6f6a6d1aa74a9f4c8983b993fa3611b5b9db4a6e0673f
  - `kite_cli/__main__.py` 018c5da14528f6a866818e5e2bfbf379bf051feb4cae734df630e59729b94fae
  - `kite_cli/cli.py` bca8c3860f4bae20b2a5bd5ddbcd1a528b8da558df2125961839bcdb16acf461
  - `kite_cli/dock_engine.py` c8f8ad1ef4119d9c8f3a004e46876e59af7257a5da9a3c17950835642b7227a5
  - `kite_cli/presets.py` 3f296a7f15284370beb217acf1333d1e4c116ba5d2fa0fe1c853628a762c1f6c
  - `kite_cli/models/pool_bin.txt` 69a6ccf98e26f080a25e8a726307104a3ba78754182fc68f5e1de3adb2971679
  - `kite_cli/models/pool_rank.txt` 38b099da3193e1448c6523423b503bc245235f591d9769d961ee71ec7a19ecb7
  - `kite_cli/models/pool_reg.txt` c38429037dde1541be3829c759adc02472b0e2d9205febb6c115fd2d467c1aec
  - `kite_cli/models/solo_bin.txt` dd1728bf9fd6d1fa511298db3ccf5be5faa0df879b886d4c4465d90d40770e3d
  - `kite_cli/models/solo_rank.txt` 5020e6c3493ac8dc3d61e7e3e38256a506714a6822aad5fef87cc45bd2ca03dc
  - `kite_cli/models/solo_reg.txt` 814ceedd0bf88c278220802765590c409b23d56a35bcc4ca4c8f35a9ba67931a
- Profiller: `turbo`, `solo`, `h2plus`; `presets.py`'deki ayarlar aynen; `--threads 1`.
- Kod hatası çıkarsa düzeltilmez; görev başarısız sayılır ve sayısı raporlanır. Çalışmayı tümden engelleyen bir hata olursa durulur ve kullanıcıyla görüşülür.

## 2. Değerlendirme kümesi

- PoseBusters v1 dev içindeki tune kümesi: 124 vaka (`splits/motorB/tune_ids.txt`, SHA256 6848118f...). Gerekçe: Argon yargıçları BENCH_F ile eğitildi; BENCH_F seçiminde PoseBusters kimlikleri dışlandı (DESIGN_F bölüm 3), dolayısıyla aynı kompleksler görülmedi. H2 bu kümeyi kapı sınaması için gördü, eğitimde görmedi (PLAN5).
- Sızıntı katmanı (docking sonucundan önce hesaplanır): her tune vakası için BENCH_F eğitim komplekslerine en yüksek dizi kimliği (MMseqs2, %30 kimlik, `-c 0.5 --cov-mode 0`, DESIGN_F ile aynı) ve en yakın ligand ECFP4 Tanimoto. Katmanlar DESIGN_F ile aynı tanımla: "yeni", "tanıdık hedef, yeni ligand", "benzer".
- Birincil analiz kümesi: tune'un "benzer" katmanı dışındaki vakaları. Bu küme 60 vakadan azsa birincil analiz bütün tune kümesindedir ve "benzer" dışı küme ikincil verilir. Her iki sonuç her durumda raporlanır.
- Tohumlar: 20261201, 20261202, 20261203 (BENCH_F ile aynı).
- Hazırlık: dondurulmuş kite-judge 2.0.0 `prepare` (BENCH_F F2 ile aynı komut; `--ligand` ve `--box-ligand` PoseBusters `<id>_ligand.sdf`, protein `<id>_protein.pdb`, zip SHA256 495a8f43...); RMSD referansı aynı `<id>_ligand.sdf`, PB geçerliliği hazırlığın `repaired.pdb` dosyasıyla (F3 ile aynı); bütün yöntemler aynı `receptor.pdbqt`, `query.sdf`/`query.pdbqt` ve `box.json` dosyalarını kullanır.

## 3. Karşılaştırılan yöntemler

- Adaylar: Argon Turbo, Argon Solo, Argon H2+.
- Dondurulmuş: kite-judge 2.0.0 `dock` (H0, H1, H2, Vina birinci poz tek koşudan), GNINA 1.3.3 (BENCH_F F2 komutu; doğruluk kolu F2 üretimindeki gibi GPU açık, yalnız CPU kipi yalnız süre için), GNINA havuz yeniden puanlaması (kayıt 12 kuralı).
- Hız: bütün yöntemler aynı makinede (i9-13900HX, WSL), görev başına tek çekirdek, adil hız v2 düzeninde (8 sabit çekirdek, yük izleme; GNINA GPU ayrı evrede tek işçi). Başka iş eşzamanlı koşmaz.

## 4. Ölçütler

- Başarı: seçilen pozun RMSD'si <= 2,0 Å. Vaka değeri üç tohumun ortalaması; oran vaka ortalaması.
- Fark ve GA: vaka bazında eşlemeli fark, bootstrap 10000 tekrar, tohum 20261004, %95 yüzdelik GA (f3_analysis ile aynı).
- İkincil: PoseBusters "dock" geçerliliği ile birlikte başarı, ortanca RMSD, süre (ortanca, ortalama, p90), saatlik başarılı poz.
- Güç notu (önceden): n yaklaşık 124 vakada eşlemeli farkın GA yarı genişliği yaklaşık 0,05; daha küçük farklar ayırt edilemez.

## 5. Kapılar (koşudan önce dondurulur)

- G0 teknik: (a) Argon CLI, 3 tune vakasında hatasız koşar ve aynı tohumla iki kez koşulduğunda `top1.sdf` bayt olarak aynıdır; (b) "batch local" eşdeğerliği: 20 vaka ve 1 tohumda tek süreçli `vina --batch --local_only` çıktıları, tek tek `--local_only` çıktılarıyla bayt olarak aynıdır. (a) geçmezse durulur. (b) yalnız raporlanır; geçerse ayrı bir kayıtla H2 hattına alınması önerilebilir.
- G1 Turbo: Turbo eksi Vina başarı farkının GA alt sınırı > 0 VE Turbo ortanca süresi < H2 ortanca süresi.
- G2 H2+: H2+ eksi H2 başarı farkının GA alt sınırı > 0.
- G3 Solo: Solo eksi H0 başarı farkının GA alt sınırı > 0.
- Kapılar birbirinden bağımsızdır; geçemeyen profil ileri taşınmaz. GNINA ve GNINA havuz karşılaştırmaları betimleyicidir (kapı değildir) ve her durumda raporlanır.

## 6. Sonrası

- Hiçbir kapı geçmezse: Argon profilleri keşif olarak kalır; makalede yer almaz.
- En az bir kapı geçerse: val (62) ya da test (222) kümesinin açılması ayrı bir kullanıcı kararıdır; bu belge onu yetkilendirmez.

## 7. Sınırlar

- Tune kümesi küçüktür; olumsuz sonuç "fark yok" değil "ayırt edilemedi" olarak yazılır.
- Argon yargıçları BENCH_F'te eğitildi, H2 PDBbind'de; eğitim verisi büyüklüğü ve zamanı farklıdır; bu karşılaştırma yöntemi değil, sunulan haliyle profilleri sınar.
