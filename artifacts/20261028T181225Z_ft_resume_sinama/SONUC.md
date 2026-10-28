# Plan 5 A3: kontrol noktası ve devam, gerçek veride sınama (28.10.2026)

Amaç: `ft_train.py`'nin MN5'te SLURM süre sınırı ve kesintiye dayanıklı olduğunu göstermek: kesilip `--resume` ile
sürdürülen koşu, kesintisiz koşuyla aynı sonucu vermeli.

## Düzen

`kanit/kosu.sh` ve `kanit/kosu_sinyal.sh`: aynı 4 eğitim kompleksi (`ids4.txt`; 10gs, 13gs, 16pk, 1a0q), gövde önbelleği
`~/kite2_wsl/work/20261028T130000Z_ft_cache_deneme`, T1, 16 adım, çokluk 4, `--lr 3e-4 --warmup 4`, EMA AÇIK (gölge kopya
CPU'da, `--ema-device cpu`; neden: `artifacts/20261028T181500Z_ema_bellek_olcum/OLCUM.md`), `--ckpt-every 8`.
Betik SHA256 `kanit/script_sha256.txt` (`ft_train.py` 254c219f...), git 381120c. İlk deneme durduruldu
(`artifacts/20261028T180217Z_ft_resume_sinama/DURDURULDU.md`).

| Koşu | Ne | Çıkış kodları |
|---|---|---|
| A | kesintisiz | 0 |
| A2 | kesintisiz, tekrar (belirlenimcilik tabanı) | 0 |
| B | `--max-minutes 0.35`: süre sınırında adım 15'te kontrol noktası ve çıkış; sonra `--resume` | 75, 0 |
| C | adım 6 günlüğe düşünce `kill -USR1` (SLURM `--signal` yolu): adım 7'de durdu; sonra `--resume` | 75, 0 |

## Sonuç (`karsilastirma.json`, `kanit/karsilastir.py`)

- A ile A2, A ile B, A ile C: adım adım kompleks ve sigma dizisi aynı, kayıp farkı 0,0, son ağırlıklarda 720/720 tensör bit
  düzeyinde eşit (azami fark 0,0). Üç koşunun `state_dict.pt` SHA256'sı aynı (be3e30616d02...).
- Devam kaydı: B `resumed_at` [15], C [7]. EMA, AdamW, zamanlayıcı, numpy ve torch RNG durumları ve karıştırma sırası
  doğru geri yüklendi (aksi halde ağırlıklar ayrışırdı).
- Bu düzende GPU eğitimi belirlenimci (A = A2). MN5'te farklı çekirdeklerle bu eşitlik beklenmez; ölçüt orada yine aynı
  dizinin (kompleks, sigma) korunması ve kaybın yakınlığıdır.
- Kontrol noktası 4,41 GB (parametre, AdamW iki moment, EMA; fp32), yazımı birkaç saniye. Adım ortancası 1,0 s, PyTorch tepe
  belleği yaklaşık 6,4 GB (EMA CPU'da).

## Sınırlar

- B'nin ilk koşusunun günlüğü ikinci koşuyla aynı dosyaya yazıldığı için ezildi (`kanit/B.log` yalnız devam koşusu); çıkış
  kodu 75 ve `resumed_at` [15] kayıtlı. C'nin iki günlüğü ayrı (`C1.log`, `C2.log`).
- Eğitim kalitesi ölçülmedi; bu yalnız mekanik sınamadır. Dev'e bakılmadı (sayaç 0).
