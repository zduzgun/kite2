# Codex'in KITE2 Linux paketinin bağımsız sınaması

27 Kasım 2026 · Sınayan: Claude · Sınanan: `20261126T174926Z_linux-prototip` (temel paket) ve `20261126T184000Z_apex-support` (`apex-support` komutlu ayrı kopya) · Ubuntu 24.04 WSL2, RTX 4070 Laptop GPU

**Sonuç:** Codex'in kayıtlı iddialarının hepsi bağımsız sınamada doğrulandı. Hiçbir sınamada fark çıkmadı. Depodaki motor kodu (`src`, `configs`) `kite2-v1-final-freeze` etiketiyle aynı kaldı (0 dosya farkı).

## Doğrulananlar

| # | Sınama | Sonuç |
|---|---|---|
| 1 | `sha256sum -c SHA256SUMS`, iki paket | 94.507 dosya, 0 hata |
| 2 | `doctor --verify-weights`, iki paket | durum `ok`, tam model karma denetimi geçti |
| 3 | Paketteki motor kaynağı ile etiket | Temel paket: 55 dosya bayt bayt aynı, fark yok. Apex kopyası: 53 aynı, yalnız `dock.py` ve `writer.py` farklı (`patch-support.py` yamasının beklenen yeri) |
| 4 | Ağırlıklar: paket önbelleği ile resmî `boltz2_conf.ckpt` (SHA256 090e82ac…, dondurma kaydındaki ağırlık) | 5.102 tensörün hepsi eşit, `hparams` eşit |
| 5 | `dock` 10QH, yeni ağ ad alanında (`unshare -rn`, yalnız kapalı `lo`) | Çıkış 0, `poses.sdf` ve `result.json` depo motoruyla aynı (4 poz) |
| 6 | `dock` 9PSQ | Aynı (10 poz) |
| 7 | `screen`, 10QH reseptörüne karşı iki ligand (10QH, 9PSQ) | Özet satırları, iki ligandın `poses.sdf` ve `result.json` dosyaları aynı (4 + 10 poz) |
| 8 | Önceki oturumda depo motoruyla alınan 10QH referansı | Paket çıktısı bayt bayt aynı (SHA256 ad62146a…). Codex'in `PARITY.json` kaydındaki SHA256 değerleriyle de aynı (dock 10QH, dock 9PSQ ve screen 10QH için) |
| 9 | Apex kopyasında normal `dock` 10QH | Referansla aynı |
| 10 | `apex-support` 10QH | Çıkış 0, 4 poz (örnek 0, 1, 6, 8). Depo motorunun yalnız `rescore: none` ile aynı tohumda ürettiği örneklerle koordinatlar örnek örnek bayt eşit (en büyük fark 0,0 Å). SD alanlarında ChemPLP ve güven alanı yok; `KITE2_RANK` ve `KITE2_SCORE` da yazılmıyor |
| 11 | Olumsuz denemeler | Eksik `size_z`, negatif `size_x`, var olan `--out`, eksik `receptor.pdbqt`, geçersiz `--seed`: hepsi çıkış 2 ve açık hata iletisi |
| 12 | Başlatıcı `kite2` | 336.840 bayt, ELF x86-64, iki pakette de aynı SHA256 (`d851ae20…944c2`), yalnız `libc` ve `ld-linux`'a bağlı |
| 13 | `launcher.rs`'den yeniden derleme (aynı `rustc` 1.99.1 ve bayraklar, paketin `zigcc`'si) | Aynı boyut, **yalnız 6 bayt farklı**: ofset 4203-4208 rustc'nin rastgele geçici klasör adı (`rustcDAiMIk` karşı `rustcoCGOY8`). Başlatıcı kaynağından yeniden üretilebilir |
| 14 | Kaynak betik karmaları | `launcher.rs` ve `portable_cli.py` (temel paket) `FINAL-SCRIPTS.sha256` kaydıyla aynı |

Girdiler Codex'in `inputs/` klasöründen değil, depodaki `data/bench_f/inputs` geliştirme vakalarından yeniden kuruldu (`hazirla.py`); `config.txt` `box.json` değerlerinden tam duyarlıkla yazıldı. Referans, depo motoruyla (`configs/kite2_v1.json`, tohum 20261201) bu sınamada yeniden koşuldu. Holdout vakası kullanılmadı.

## Sınırlar

- Kapsam iki geliştirme vakası (10QH, 9PSQ), iki ligandlık bir tarama ve `apex-support` için 10QH ile sınırlı. Başka GPU modeli ve başka sürücü sınanmadı; bu bir paket eşliği testidir, doğruluk ölçümü değil.
- Codex'in tam yalıtımını (sistem Python'u, referans ortam ve proje klasörünün gizlenmesi, başka konuma taşıma) tekrarlamadım. Yalnız ağ ad alanında kapalı çalışmayı sınadım.
- Bu sınamada hız ölçümü yoktur; günlükteki süreler yalnız bilgi içindir.
- Apex+ tarafı (üç CNN ile skorlama, `KITE3_PRODUCT` altındaki kabul raporu) sınanmadı; bu sınama KITE2 paketinin kendisiyle sınırlıdır.
- `apex-support` KITE2'nin dondurulmuş seçim kuralını (güven, ChemPLP, sıralama) kapatır. Makaledeki KITE2 sonuçlarına girmez.
- Başlatıcı ve paket (11 GB) git dışındadır; yeniden üretim kaynakları (`launcher.rs`, `build.sh`, `portable_cli.py`, `zigcc`) bu depodaki `20261126T174926Z_linux-prototip` klasöründedir.

## Dosyalar

`parite.sh` (ana sınama) · `ek_sinama.sh` (tarama karşılaştırması, ikili karmaları, yeniden derleme) · `butunluk.sh` (SHA256SUMS ve model karması) · `hazirla.py` · `karsilastir.py` · `kaynak.py` · `agirlik.py` · `apex_karsilastir.py` · günlükler `parite_log.txt`, `ek_sinama_log.txt`, `butunluk_*.log`.
