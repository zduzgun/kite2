# KITE2 v1 · Apex destek paketi

Mevcut yerel Linux başlatıcısı ve sabitlenmiş ağırlıklar kullanılır. Bu ayrı paket `apex-support` komutunu ekler. Komut, hazırlanmış reseptör PDB’si, ligand SDF’si ve cep `config.txt` girdilerinden kimyasal filtreden geçen pozları üretir. Güven skoru, ChemPLP iyileştirmesi ve KITE2 sıralaması kapalıdır. Destek modu PDBQT istemez. Pozlar `poses.sdf` ve koşu bilgisi `result.json` olarak kaydedilir.

```bash
./kite2 apex-support --receptor reseptor.pdb --ligand ligand.sdf --box config.txt --out kite2-pozlar
```

Yerel RTX 4070 üzerinde 5V8O / 8ZM girdisi 10 destek pozu verdi. Poz blokları dondurulmuş KITE2 v1 örnekleyicisinden gelen referans bloklarla eşleşti. Normal `dock` ve `screen` dosya eşliği önceki prototipin çıktıları üzerinden denetlendi.

[Linux paketi](<KITE2 Linux paketi.lnk>) · [Apex+ kabul raporu](<D:/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE3_PRODUCT/deliveries/kite-apex-1.0-hazirlik-20261125/apex-plus-pilot-20261126/SONUC.md>) · [Paket değişikliğini uygulayan betik](patch-support.py)

