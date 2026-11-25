# KITE2 Zenodo yükleme paketi: onay listesi (25.11.2026)

Durum: paket yerelde hazır, **Zenodo'ya hiçbir şey gönderilmedi**. Karar ADR-K2-27 (Zenodo, CC BY 4.0). Kullanıcı "önerilere göre" dedi (25.11.2026); aşağıdaki kararlar buna göre işlendi. Yazar bilgisi işlendi (25.11.2026): tek yazar Düzgün, Zekeriya, Giresun University, ORCID 0000-0001-6420-6292 (kamusal ORCID kaydıyla doğrulandı; kayıtta soyadı ASCII "Duzgun" yazılı, kayıtta çalışma yeri Giresun University Faculty of Medicine, Department of Medical Biology). Makale DOI'si yok, ilişkili tanımlayıcı alanı çıkarıldı.

## Yüklenecek iki dosya

| Dosya | Boyut | SHA256 | İçerik |
|---|---|---|---|
| `kite2_supporting_data_v1.0.0.zip` | 6,67 MB | `31f936ac...b5f8` | ana paket: 187 dosya, 12,19 MB açık hâlde, `SHA256SUMS` 182/182 tuttu |
| `kite2_locked_set_raw_outputs_v1.0.0.zip` | 29,53 MB | `bf9eef02...2503` | nihai kümenin ham çıktıları: 3852 görevin `result.json` dosyası, 3460 `poses.sdf`, shard satırları, iş kayıtları ve makbuzlar, 60 Slurm günlüğü |

Üreticiler: `paket_kur.py`, `zip_kur.py`, `ham_zip_kur.py` (WSL içinde), doğrulama `ham_zip_dogrula.py`. Dondurulmuş kod, bölmeler, tasarım belgesi ve rakip satırları protokoldeki SHA256 değerleriyle karşılaştırıldı, hepsi uyuştu.

## Ana paketin içeriği

| Klasör | Dosya | Boyut | İçerik |
|---|---|---|---|
| `protocol/` | 1 | 0,01 MB | `protocol_freeze_final.json` |
| `code/` | 56 | 0,33 MB | donmuş motor, değerlendirme, puanlama ve koşu kodu, Boltz 2.2.1 MIT lisansı ve kaynak kaydı |
| `splits/` | 3 | 0,01 MB | geliştirme (228) ve nihai küme (1284) listeleri, bölme makbuzu |
| `benchmark/` | 1 | 0,24 MB | 1512 kompleksli türetilmiş BENCH_F tablosu |
| `comparators/` | 1 | 4,34 MB | rakip satırları, değiştirilmemiş |
| `locked_set_analysis/` | 32 | 0,67 MB | analiz betikleri, görev başına KITE2 satırları (3852), ön kayıt, bütünlük denetimi, S1 seçim kayıtları |
| `figures/` | 43 | 6,15 MB | betikler, veri tabloları, Şekil 1-6 ve S1, alt yazılar |
| `speed_laptop/` | 41 | 0,34 MB | dizüstü süre ölçümü kayıtları |
| `docs/` | 2 | 0,07 MB | `DESIGN.md`, `DECISIONS.md` |
| kök | 2 | 0,01 MB | `README.md`, `LICENSE.md` (+ manifest ve `SHA256SUMS`) |

## Pakette olmayan içerik

| Dışarıda | Neden |
|---|---|
| Boltz-2 ağırlıkları, Boltz kaynağı | resmî sürümden alınır; hash kaydı protokolde |
| KITE-GA ve KITE-Judge kodu | yayımlanmamış karşılaştırıcılar; yalnız sonuç satırları var |
| hazırlanmış girdiler (yaklaşık 4 GB, tahmin) | kararla şimdilik eklenmedi; README yeniden üretilebilirlik sınırını yazıyor |
| girdi hazırlama kodu | donmuş kümede değil |
| görev `stdout.log` dosyaları, preflight işleri | küme yolları içeren kütüphane uyarıları, sonuç yok; preflight geliştirme vakasıyla yapıldı |
| PDBbind türevi veri, `AGENTS.md`, `STATE.md`, `legacy_kite/` | gizlilik ve kapsam |

## Kararlar (hepsi "önerilere göre")

| # | Karar | Uygulama |
|---|---|---|
| 1 | ChemPLP kodu pakette kalsın | `code/src/kite2/score/` ve `code/src/legacy_eval/` pakette (GA yok), README'de kökeni yazılı |
| 2 | `DESIGN.md` ve `DECISIONS.md` kalsın | ikisi de `docs/` altında, olduğu gibi |
| 3 | Yol önekleri olduğu gibi | WSL yolları (`/home/zekeriya`, `/mnt/d/...`) ham kayıtta duruyor; **istisna aşağıda** |
| 4 | Ham pozlar eklensin, hazırlanmış girdiler eklenmesin | ham çıktı ayrı zip, girdiler yok |
| 5 | Tek kayıt, CC BY 4.0 | `zenodo_metadata.json`: `cc-by-4.0` |
| 6 | Yazar bilgisi | tek yazar, Giresun University, ORCID doğrulandı; makale DOI'si yok |

**Karar 3'e bir istisna (kullanıcı onayladı, 25.11.2026 "Uyar"):** ham çıktıdaki `result.json` (3852) ve makbuz (60) dosyalarında MN5 hesap yolları vardı (`/gpfs/scratch/<proje>/<kullanıcı>/...`, `/home/gire/<kullanıcı>/...`). Bunlar senin WSL yollarından farklı bir kimlik türü (kümedeki oturum adı ve proje grubu), bu yüzden bu iki dosya türünde yalnız yol öneklerini `<MN5_SCRATCH>`, `<MN5_HOME>`, `<MN5_USER>`, `<MN5_PROJECT>` yer tutucularıyla değiştirdim; başka hiçbir şey değişmedi. Özgün ve yeni SHA256 `SANITIZE_MAP.tsv` içinde (3912 dosya). `stdout.log` aynı yollar yüzünden zip'e alınmadı. Slurm günlükleri temiz çıktı, olduğu gibi duruyor. İstersen yolların olduğu gibi kalmasını sağlarım; bunun için `ham_zip_kur.py` içindeki yer tutucu değişimini kapatıp zip'i yeniden kurmak yeterli.

## Doğrulama

- Ham zip: SHA256 listesi tuttu, 3852 `result.json` geçerli JSON, durum sayıları SI ile aynı (`ok` 3460, `E_INPUT_MISSING` 303, `E_NO_VALID_SAMPLE` 77, `E_RES_NUMBERING` 12), küme hesap yolu veya e-posta izi yok.
- Ana paket: parola, anahtar, e-posta izi yok; kullanıcı adı izi yalnız dizüstü süre kayıtlarında (`/home/zekeriya`, 6 dosya) ve `DESIGN.md` sahip satırında.

## Yükleme nasıl olacak

Yayınlama geri alınamaz: Zenodo'da yayımlanan kaydın dosyaları silinemez, düzeltme yeni sürümle yapılır. Önerilen sıra: önce Zenodo'da **taslak kayıt** açılır (DOI ayrılır, kimse görmez), iki zip ve üst veri yüklenir, içerik kontrol edilir, "Publish" düğmesini sen basarsın. Zenodo hesabı ve erişim jetonu senin; jeton bana verilmez. Taslağı sen yüklersen zip'ler ve `zenodo_metadata.json` hazır; ya da Zenodo'da oturumunu tarayıcı panelinde açarsan taslağı ben doldururum, yayınlamayı yapmam. Makale DOI'si olmadığından ilişkili tanımlayıcı yok; makale çıkınca eklemek yayımlanmış kayıtta yeni sürüm demektir. Zenodo DOI'yi taslakta ayırır; README'deki "DOI of this record" satırı DOI ayrıldıktan sonra doldurulacaksa zip yeniden kurulur ve hash değişir.

## Zenodo taslak kaydı (25.11.2026)

Kullanıcı "Sen doldur" dedi ve Claude in Chrome'da Zenodo oturumunu açtı. Taslak kayıt: https://zenodo.org/uploads/24539731 (durum `draft`, **yayımlanmadı**, DOI ayrılmadı). Yüklenen: `kite2_supporting_data_v1.0.0.zip` (6.666.010 bayt, Zenodo MD5 `718501cf...6cf632` yerel dosyayla aynı). Doldurulan alanlar API'den okunarak doğrulandı: tür Dataset, başlık, tarih 2026-11-25, sürüm 1.0.0, yazar Düzgün, Zekeriya (ORCID 0000-0001-6420-6292, Giresun University), CC BY 4.0, açık erişim, dil eng, yedi anahtar kelime, açıklama. Ham çıktı zip'i (29,5 MB) yüklenmedi: tarayıcı aracı dosya başına 10 MB sınırı koyuyor; kullanıcının elle sürüklemesi gerekiyor. Yayımlama (Publish) kullanıcıda.

## Yeniden üretilebilirlik düzeltmesi (25.11.2026, kullanıcı "Evet, gider")

Denetimde bulunan eksikler giderildi ve ana zip yeniden kuruldu (187 dosya; SHA256 `31f936ac...b5f8`, MD5 `523e0c7b...6c9`, 6.673.872 bayt). Eklenen: `code/src/kite2/__init__.py`, `code/src/kite2/split.py`, `code/tools/make_split.py` (etiketli sürümden, çalışma kopyasıyla aynı), `reproduce/recompute_primary.py` ve `reproduce/README.md` (ne yeniden üretilebilir, ne üretilemez). `figurler.R`, `figur_veri.py` ve `ornek_suzgec.py` hem depo düzeninde hem arşiv düzeninde çalışıyor. Temiz klasörde baştan denendi: birincil sonuç kayıtlı değerle birebir, sekiz veri tablosu ve Şekil S1 verisi (ham zip'ten) birebir, yedi şeklin SVG ve PNG dosyaları birebir (PDF'ler oluşturma tarihini taşıdığı için birebir değil), `import kite2` ve `kite2.split` çalışıyor. Zenodo taslağında eski zip silindi, yenisi yüklendi (MD5 yerel dosyayla aynı), açıklamaya yeniden üretilebilirlik cümlesi eklendi; taslak hâlâ yayımlanmadı. Ham çıktı zip'i değişmedi ve henüz taslakta yok.
