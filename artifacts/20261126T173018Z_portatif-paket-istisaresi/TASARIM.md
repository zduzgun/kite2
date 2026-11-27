# KITE2 taşınabilir GPU paketi tasarımı

26 Kasım 2026 · Yerel ürün tasarımı · KITE2 v1 referans etiketi `kite2-v1-final-freeze` (commit `1c0f02f`)

## Kullanıcı deneyimi

KITE2 kendi klasöründen açılır. Windows’ta çift tıkla `KITE2.exe`, terminalde `tools/kite2-cli.exe` çalışır. İkisi aynı Rust çekirdeğini ve aynı iş sözleşmesini kullanır. Linux’ta `kite2` parametresiz açıldığında pencereyi gösterir, komut verildiğinde terminalden çalışır. Girdi alanları hazırlanmış reseptör PDB, 3B ligand SDF veya SDF klasörü, cep JSON’u ve sonuç konumudur. Cep dosyası merkez ve üç kenar uzunluğunu Å cinsinden taşır. Apex ile ortak girdi biçimleri ve cep şeması, iki program arasında dosya taşımayı kolaylaştırır. Apex’in tek tık örneği `config.txt` dosyasından `center_A` ve `size_A` alanlı aynı JSON şemasını üretiyor. Mevcut Apex örnek klasörleri için altı koordinat alanını aynen aktaran bir içe aktarma yolu eklenebilir. Sade ekran ön denetimi, ilerlemeyi, durdurmayı ve sonuç klasörünü açmayı gösterir.

İlk prototipte hazır ChemPLP girdileri alınır. İlk ürün ekranında ayrı bir **Hazırla** adımı ile oluşturulmaları ve **Çalıştır** ile kullanılmaları hedeflenir. Hazırlık eşliği ölçüldükten sonra tek **Çalıştır** düğmesi her iki adımı sırayla başlatabilir. Hazırlanmış PDBQT’ler aynı doğrulamadan geçerek açıkça seçilebilir. GUI’de ayrıntılar açıldığında kullanılan girdi ve hazırlık dosyaları, GPU, tohum, etkili ayarlar ve kopyalanabilir komut gösterilir. Sade görünümde **Örnek Aç** ile tek bir küçük tarama denenebilir. Bütün desteklenen bilimsel ayarlar CLI ve yapılandırma dosyasından erişilebilir.

### ChemPLP dosya sözleşmesi

- Dondurulmuş `chemplp_flip` yolu reseptör PDBQT’si ister. Motor doğal olarak `receptor.pdbqt` dosyasını cep JSON’unun yanında arar. Başlatıcı iç çalışma dizininde doğru düzeni kurar.
- Ligand PDBQT sağlandığında torsiyon ağacı oradan alınır. Sağlanmadığında mevcut SDF/SMARTS kuralı kullanılır. Amit bağlarının ele alınışı farklı olabilir. Mevcut tarama, her ligandın SDF’sini aşamalandırır ve kaynak ligand PDBQT’sini kopyalamaz. Referans kabulü hazırlanmış PDBQT’li `dock` ve mevcut `screen` yollarını kendi karşılıklarıyla ölçer.
- Otomatik hazırlık için sabitlenmiş PDBFixer/OpenMM/Meeko yolunun uygun adımları denenir. Cep sınırları kullanıcının JSON’undan gelir. Hazırlık manifesti kaynak ve türetilmiş dosya özetlerini, araç sürümlerini, atom eşlemesini ve kimyasal uyarıları gösterir. Ligand PDBQT kararının etkisi `result.json` ve kullanıcı ekranında görünür.
- Yayın örneği dağıtım izni doğrulanmış küçük bir girdiden seçilir. İlk prototipte yerel geliştirme girdileri kullanılabilir.

## Dağıtım

```text
KITE2/
  KITE2.exe veya kite2
  tools/        Windows konsol başlatıcısı
  runtime/      özel Python, motor ve yerel kütüphaneler
  models/       sürümlü, kayıpsız model
  data/         kimyasal bileşen sözlüğü
  presets/     referans JSON ve doğrulama şeması
  docs/        hızlı başlangıç ve komut başvurusu
  examples/    dağıtım izni doğrulanmış küçük örnek
  licenses/    bileşen bildirimleri
  manifest.json
```

Başlatıcı için ilk hedef **10 MB altı**. Linux klasör dağıtımının sıkıştırılmış toplamı bugün **yaklaşık 5.300 MB** olarak planlanabilir. Bu tahmin 1.740 MB ölçülen kayıpsız ağırlık, yaklaşık 345 MB kimyasal bileşen verisi, örneklenmiş GPU çalışma ortamı ve paketleme payını içerir. Otomatik hazırlık bağımlılıkları ve gerçek GUI derlemesi boyut ölçümüne dahil edilecektir. Araştırma hazırlık ortamı Python 3.13, motor ortamı Python 3.11 kullanıyor. Ortamların birleştirilmesi ayrıca eşlik gerektirdiğinden paket şimdilik bu tasarrufu varsaymıyor. Klasör düzeni başlatıcıyı küçük, model ve çalışma ortamını sürümlü ve servis edilebilir tutar.

Linux’ta taşınabilir CPython ve sabitlenmiş paketler uygulama klasöründen yüklenir. Arşiv, farklı konumlara taşınmış ve ağ kapalı durumdayken denenir. Desteklenen işletim sistemi ve GPU tabanı test sonucu ilan edilir. Eldeki NVIDIA sürücüsü ön koşuldur. Uygulama içinden sistem ayarı, `PATH`, Python veya pip kurulumu gerekmez. Linux GPU prototipi Ubuntu 24.04 x86-64’ü hedefler. Yerel Windows x64 paketi için CUDA uzantıları ve Microsoft çalışma zamanı temiz Windows üzerinde ayrıca ölçülür. Windows paketinin açılması ile referans sayısal eşlik farklı kabul adımlarıdır. [Python sanal ortam taşınabilirliği](https://docs.python.org/3.11/library/venv.html) · [Windows uygulamaya özel CPython](https://docs.python.org/3.11/using/windows.html#the-embeddable-package) · [NVIDIA cuEquivariance işletim sistemi desteği](https://docs.nvidia.com/cuda/cuequivariance/)

## CLI ve çalışma kayıtları

İsimler tasarım önerisidir. Mevcut `dock` ve `screen` bayraklarının anlamı korunur. Windows konsol başlatıcısında argümanlar aynıdır. Pencere ve terminal girişleri Windows’un farklı alt sistemleriyle derlenir. [Microsoft Windows alt sistemleri](https://learn.microsoft.com/en-us/cpp/build/reference/subsystem-specify-subsystem)

```text
kite2 doctor [--json]
kite2 prepare --receptor reseptor.pdb --box cep.json --ligands ligandlar/ --out hazir/
kite2 dock --receptor reseptor.pdb --box cep.json --ligand ornek.sdf --out sonuc/
kite2 screen --receptor reseptor.pdb --box cep.json --ligands ligandlar/ --out sonuc/
kite2 config show
kite2 verify
```

- GUI ve CLI aynı sürümlü iş isteğini çözümler. Standart yol varsayılan referans profili ve tohum gösterir. Kullanıcının seçtiği motor parametreleri etkili ayarlar dosyasına yazılır ve referans profilden sapmalar görünür olur.
- Bash veya PowerShell betiği yerine başlatıcı yerel programı açık dosya yolları ve argüman listesiyle açar. Makinece okunur sonuçlar ve tanı günlüğü ayrı tutulur.
- `screen` modeli, reseptörü ve kanonik bileşenleri bir kez yükler. Ligandlar KITE2 v1 sırası ve mevcut tohum davranışı ile işlenir. Ekranda başarılı, başarısız ve bekleyen ligand adetleri gösterilir. Var olan `screen` çıkış kodu, ligand sonuçlarının ayrıca okunmasını gerektirir.
- Çıktı `poses.sdf`, `result.json` ve taramada özet JSONL içerir. Her ligandın tamamlanması dosyalar yazıldıktan sonra çıktı özetiyle birlikte kayda geçer. İlk prototip bu kaydı üretir. Sonraki aşamada devam özelliği hazırlanmış girdi özetleri, motor ve çalışma ortamı kimliği, etkili bilimsel ayarlar, işletim sistemi/GPU profili, tohum ve çıktı özeti eşleştiğinde tamamlanmış ligandları geçebilir. Konum, süre, GUI ayarları gibi alanlar bilimsel iş kimliğine girmez.
- `doctor` sürücü, CUDA, VRAM, dosya bütünlüğü ve girdiler hakkında somut neden gösterir. Yanlış backend ile sessizce devam etmek yerine tanı kaydı verir. Bileşen bildirimleri ve dağıtım izinleri seçilen gerçek dosyalar üzerinden doğrulanır. [CUDA dağıtım koşulları](https://docs.nvidia.com/cuda/eula/index.html)

## Uygulama ve kabul sırası

1. **Linux CLI prototipi.** Dondurulmuş motor, model, CCD, paket sürümleri ve mevcut CUDA yolu ile yerel başlatıcı bağlanır. Hazır girdiler baytlarına dokunulmadan iş klasörüne alınır. Mevcut motor taramada SDF kayıtlarını kendi dondurulmuş yolu ile ayırır. Otomatik PDBQT hazırlığı ayrı bir kabul adımıdır. Temiz Linux kurulumunda, uyumlu NVIDIA sürücüsü varken ancak sistem Python, CUDA Toolkit ve ağ olmadan `doctor`, `dock` ve `screen` çalışır. Klasör taşındıktan sonra tekrar denenir.
2. **Sonuç eşliği.** Geliştirme veya izinli sentetik panelde aynı hazırlık, donanım, tohum ve ayarla poz sayısı, koordinatlar/SDF, Top1 ve sıralama, skorlar ve başarısızlık statüleri karşılaştırılır. Süre, mutlak yol ve günlük zamanı karşılaştırma dışında tutulur. Referansın kendi tekrar ettiği bir koşuda bit düzeyinde eşlik istenir. Ayrışma görülürse ayrı raporlanır. Kilitli nihai kümeye yeni koşu yazılmaz.
3. **Hazırlık ve tek tık.** PDBQT hazırlığı, atom sırası ve torsiyon kararları sınanır. Ardından GUI ve CLI’nin aynı iş isteğinden aynı bilimsel çıktıyı ürettiği doğrulanır. Yanlış dosya, eksik sürücü, bozuk model, disk doluluğu ve kısmen başarısız tarama denenir. Türkçe karakterli ve boşluklu yollar ile yeniden konumlandırma kapsanır.
4. **Yerel Windows.** Aynı ürün sözleşmesi `KITE2.exe` ile uygulanır. cuEquivariance paketleri Linux olduğu için yerel CUDA uygulaması önce aynı GPU sınıfında ayrı bir deneyle doğrulanır. Çıktı eşliği ve WSL’siz temiz makine kabulü geçtikten sonra Windows paketi desteklenen sürüm olarak adlandırılır.

## Yerel kaynaklar

[Referans KITE2 kılavuzu](../../README.md) · [Motor CLI](../../src/kite2/engine/cli.py) · [Tarama döngüsü](../../src/kite2/engine/screen.py) · [PDBQT çözümleme](../../src/kite2/engine/inputs.py) · [ChemPLP hazırlığı](../../src/kite2/score/rescore.py) · [Sabit hazırlık ortamı](../../tools/wsl/setup_prep_env.sh)

## İstişare ve tasarım kararı

- Gemini 4 Carbon High yerel Rust başlatıcı, hash ile sabitlenmiş çevrimdışı paket, temiz Linux kabulü ve iki Windows girişini önerdi. İlk Linux kabulüne dosya aşamalandırmayı ve türetilmiş girdileri dahil etmeyi önermişti.
- Claude Opus 5.5 High ilk kabulde hazır girdilerle eşliği, hazırlık için ayrı kullanıcı adımını ve GUI ile CLI’de ortak bir iş isteğini önerdi. Çapraz değerlendirmede Carbon’un iki Windows girişini ve dosyaların baytları değişmeden iş klasörüne alınmasını destekledi. İlk sürümde devam özelliğinin kayıtlarını üretip çalıştırma özelliğini daha sonraya bırakmayı önerdi.
- Codex kararı olarak ilk kabulde hazır girdiler kopyalanıp özetleri kaydedilir. Otomatik PDBQT hazırlığı eşlik testi ayrı olan bir sonraki aşamadır. İki Windows girişinin çekirdeği ortaktır. İlk prototip tamamlanma ve çıktı özeti kaydı tutar.
- Carbon’un bir geçerli yanıtı ve Opus’un üç geçerli yanıtı alındı. Carbon’un ilk çağrısı kapasite hatası verdi. Çapraz değerlendirme için iki Carbon çağrısında zaman sınırı doldu. Opus’un bir takip yanıtı servis filtresinde kesildi. Carbon’un ilk önerileri Opus’a çapraz inceleme için gönderildi. Son görüşün Carbon tarafından onaylandığı varsayılmadı. [Model yanıtları ve durumları](ISTISARE.json)

Bu çalışma tasarım ve kaynak denetimidir. Prototip derlemesi, yeni GPU koşusu veya dağıtım kabulü bu aşamanın kapsamına girmedi.
