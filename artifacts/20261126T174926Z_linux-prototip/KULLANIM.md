# KITE2 v1 Linux prototipi

İç kullanım · Linux x86-64 · Yerel NVIDIA GPU

Klasördeki `kite2` yerel başlatıcıdır. Aynı klasördeki `runtime/`, `models/`, `data/` ve `work/` ile birlikte taşınır. `work/` yazılabilir olmalıdır. Python, model, kimyasal bileşen verisi ve CUDA kullanıcı alanı kütüphaneleri pakettedir. Makinede uyumlu NVIDIA sürücüsü gerekir. Referans motor `kite2-v1-final-freeze` etiketinden alınmıştır.

## Girdiler

- Hazırlanmış reseptör PDB’si.
- Bir 3B ligand SDF’si veya tarama için SDF klasörü ya da çok kayıtlı SDF.
- Cep `config.txt` dosyası. `center_x`, `center_y`, `center_z`, `size_x`, `size_y`, `size_z` alanları Å cinsindendir. `size` değerleri kutunun tam kenar uzunluklarıdır. Örnek için `config.example.txt` dosyasına bakın.
- Dondurulmuş ChemPLP aşaması için hazırlanmış `receptor.pdbqt`, varsayılan olarak `config.txt` yanında. Başka bir konum için `--receptor-pdbqt` verilebilir. Tekli işte varsa ligand SDF’sinin yanında aynı isimli ligand PDBQT de motorun mevcut davranışıyla kullanılır.

## Çalıştırma

```bash
./kite2 doctor --verify-weights

./kite2 dock --receptor /girdiler/receptor.pdb --ligand /girdiler/query.sdf \
    --box /girdiler/config.txt --out /sonuclar/ilk-dock

./kite2 screen --receptor /girdiler/receptor.pdb --ligands /girdiler/ligandlar \
    --box /girdiler/config.txt --out /sonuclar/ilk-screen
```

`--out` yeni bir klasör olmalıdır. Varsayılan tohum `20261201`. Gerekirse `--seed` ile açıkça seçilebilir. Tekli iş `poses.sdf` ve `result.json`, tarama ligand başına sonuçlar ve `screen_summary.jsonl` yazar. Tarama sonuçları için özetteki ligand durumlarına bakın. `SHA256SUMS`, paket dosyalarını `sha256sum --quiet -c SHA256SUMS` ile doğrular.

Yerel örnek girdiler, bu prototipin doğrulama çalışma alanında `inputs/` klasöründedir. Örnek 10QH için `inputs/10QH`, tarama için ayrıca `inputs/screen-ligands` kullanılır.
