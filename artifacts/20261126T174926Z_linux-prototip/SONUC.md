# KITE2 v1 çevrimdışı Linux prototipi

26 Kasım 2026 · Yerel teslim · Ubuntu 24.04.5 WSL2 x86-64 · GeForce RTX 4070 Laptop GPU

**Sonuç:** İki tekli docking işi ve iki tarama girdisi, dondurulmuş KITE2 v1 ile birebir eşleşti. Başlatıcı 336.840 bayt. Açılmış paketin tamamı yaklaşık 10,9 GB. Pakette Python 3.11, PyTorch 2.14.1+cu130, model ağırlıkları, kimyasal bileşen verisi ve gerekli yerel kütüphaneler bulunuyor. Mevcut NVIDIA sürücüsü kullanılıyor.

[Linux paket klasörünü aç](<Linux paket klasoru.lnk>) · [Girdi ve komut kılavuzu](KULLANIM.md) · [Birebir eşlik kaydı](PARITY.json) · [Apex config.txt okuma kontrolü](APEX-CONFIG.json)

| Çalıştırma | Başarılı iş | Birebir SDF pozları |
| --- | ---: | ---: |
| `dock`, geliştirme vakaları 10QH ve 9PSQ | 2/2 | 14/14 |
| `screen`, 10QH reseptöründe iki ligand | 2/2 | 13/13 |
| **Toplam** | **4/4** | **27/27** |

Referans `kite2-v1-final-freeze` etiketindeki `1c0f02f` commit’inden alındı. Her iki ortamda tohum `20261201` kullanıldı. `poses.sdf` dosyaları bayt düzeyinde eşleşti. `result.json` içindeki skorlar, Top1, poz sayısı, örnek durumu, yapılandırma ve diğer bilimsel alanlar eşleşti. Yalnız dosya yolları ve süreler eşlik karşılaştırmasının dışında tutuldu. Tarama özetinde ligand sırası, ligand sayısı, durum ve puanlar eşleşti. Bu bir paket eşliği testidir. Doğrulama kapsamı bu geliştirme paneli ve bu GPU ile sınırlıdır.

Prototip başka bir boşluklu yola bağlandı. Ağ ad alanında yalnız kapalı loopback vardı ve rota bulunmuyordu. Sistem Python’u, asıl KITE2 ortamı ve proje klasörü prototipten gizlendi. Modelin tam SHA‑256 denetimi, 94.507 paket dosyasının bütünlük denetimi ve hatalı cep dosyasının reddi geçti. WSL’de cuEquivariance NVML sorgusunun geri dönüş uyarısı hem referansta hem prototipte görüldü. Gerçek aygıt `doctor` ile RTX 4070 olarak doğrulandı.

`config.txt` başlatıcı tarafından `box.json` biçimine çevrilir ve çalıştırmanın girdi klasörüne kaydedilir. Referansla aynı cep değerleri ve reseptör PDBQT özeti doğrulandı. Dondurulmuş ChemPLP yolu için `receptor.pdbqt` cep dosyasının yanında bulunur veya `--receptor-pdbqt` ile gösterilir. Bu prototip hazır PDBQT ile çalışır.

## Yerelde deneme

Ubuntu WSL terminalinde aşağıdaki komutlar mevcut örnek dosyaları kullanır.

```bash
base="/home/zekeriya/kite2_wsl/work/20261126T174926Z_linux-prototip"
case_dir="$base/inputs/10QH"
run="$base/deneme-$(date +%Y%m%d-%H%M%S)"

"$base/KITE2 Linux/kite2" dock \
  --receptor "$case_dir/receptor.pdb" --ligand "$case_dir/query.sdf" \
  --box "$case_dir/config.txt" --out "$run/dock"

"$base/KITE2 Linux/kite2" screen \
  --receptor "$case_dir/receptor.pdb" --ligands "$base/inputs/screen-ligands" \
  --box "$case_dir/config.txt" --out "$run/screen"
```

Derleme ve karşılaştırma kaynakları bu klasördedir. [Başlatıcı](launcher.rs) · [Girdi bağdaştırıcısı](portable_cli.py) · [Derleme](build.sh) · [Ağsız kabul](accept.sh) · [Eşlik denetimi](parity.py)
