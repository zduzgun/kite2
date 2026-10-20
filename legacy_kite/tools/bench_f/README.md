# BENCH_F F0 araçları

Bilimsel şartname `docs/DESIGN_F_BENCHMARK.md`, görev tarifi
`docs/CODEX_PROMPT_BENCH_F.md`. Sayısal eşikler değiştirilmez. Bu araçlar
bench_f verisi üzerinde docking, skor veya RMSD çalıştırmaz.

Çalışma klasörü: `artifacts/20261010T093951Z_bench_f_select/`.
WSL dağıtımı Ubuntu-24.04, Python `~/kite_wsl/venv/bin/python`,
`PYTHONPATH=src:tools:package`. Paket kurulumu ve Git yazma işlemi yoktur.

## Kaynak ve test kayıtları

- `verify_sources.py`: yalnız kullanıcının izin verdiği sabit PLINDER
  commit'indeki iki dosyayı indirir; liste SHA256'sını ve gerekli fonksiyonları
  doğrular. Yeni kayıt `source_prerequisites_v2.json`; mevcut kaydın üzerine
  yazmaz.
- `source_probe.py`: ilk, durdurulmuş kaynak incelemesinin tarihsel aracıdır.
  İçerdiği eski GitHub erişimleri artık izinli değildir; yeniden çalıştırılmaz.
- `tests/test_bench_f_select.py`: sentetik kurallar, sınır değerler, küçük
  mmCIF örnekleri, PLINDER ile fonksiyon eşdeğerliği, yeniden başlatma ve F0
  kapısı. Teknik testler benchmark sonucu sayılmaz.
- `unit_tests_verified.json` ve `full_tests_verified.json`: gerçek test
  çıkışları, günlük SHA256'sı ve test edilen seçici SHA256'sını kaydeder.

## Yürütme

`select.py freeze --study <klasör>` birim testi ve kaynak kayıtlarını
doğrulayarak `protocol_freeze.json` oluşturur. Var olan dondurmanın
üzerine farklı kaynak ya da eşiklerle yazmaz. Alt komutlar:
`search`, `meta`, `filter`, `download`, `geom`, `cluster`, `strata`, `finalize`.
Her aşamanın JSON özeti, girdi/çıktı sayıları ve ret nedenleri ayrı kaydedilir.
Önceki aşamanın çıktı SHA256'sı denetlenir; tamamlanmış API ve indirme
parçaları, yanlarındaki SHA256 kayıtlarıyla yeniden kullanılır.

`prefetch_ccd.py` yalnız 255 artefakt CCD kodunun RCSB üst verisini alır;
komplekslere filtre uygulamaz. `search` ve `meta`, B2 sürerken çalışabilir.
Filtreleme ve sonraki seçim aşamaları, tam test takımının başarılı kaydını
gerektirir.

`workflow.py` şu sırayı uygular:

1. `114_b2_run_rust.rc` ve `115_b2_analyze.rc` dosyalarını, ardından
   koşucunun boş iş kuyruğunu bekler. Başka B2 analizi okumaz.
2. `tests/` tam teknik takımını çalıştırır; günlük ve çıkışı kaydeder.
3. Üst veri tamamlanınca filter, download, geom, cluster, strata ve finalize
   aşamalarını sırayla çalıştırır. Hata olursa durur, günlüğü korur.

MMseqs2 ve referans veri açma işlemleri
`~/kite_wsl/work/20261010T093951Z_bench_f_select/` altında yürütülür.
İndirmelerde en fazla dört eşzamanlı istek vardır. `select.py` ağ erişimini
üç izinli RCSB alan adıyla sınırlar ve başka alan adına yönlendirmeyi reddeder.

## Çıktılar ve sınırlar

Ham yapı dosyaları `data/bench_f/raw/`; dosya kaynakları ve SHA256 kayıtları
`files.jsonl`; son seçim `selected.jsonl`, sıralı kimlikler `selected_ids.txt`
ve köken kayıtları `manifest.jsonl`. Ham RCSB GraphQL yanıtları, ligand
doğrulama alanları dahil, çalışma klasöründeki `api/` altında korunur.
Tamamlandıktan sonra bench_f veri klasörü salt okunur kabul edilir.

PLINDER yapısal eşanlamlıları, RCSB'nin stereo olmayan SMILES alanından
RDKit kanonik SMILES ile karşılaştırılır; bu fark dondurmada kayıtlıdır.
MMseqs2 eşleşmesi bulunmayan sorgularda max_identity sıfır ve
identity_no_alignment true olur; bu değer, bütün olası global hizalamaların
hesaplandığı anlamına gelmez. Okunamayan referans ligandları varsa katman
hesabı sessizce eksik referansla devam etmez, gerekçesiyle durur.

F0 PASS yalnız toplam seçim en az 1000 ve new_target en az 200 ise yazılır.
FAIL, veri akışının teknik hatası değildir; sonuç kaydedilir ve sonraki
bilimsel aşamaya geçilmez. Eşik gevşetilmez.
