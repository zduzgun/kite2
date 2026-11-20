# Plan 5 pilot, dev bakışı 1: sonuç (20.11.2026)

**Kapı geçilmedi.** Aday (ADR-K2-19: T2, lr 3e-5, EMA, `--skip-spike 50`, 37.348 adım) dev diliminde 228 vakadan **115** başarı verdi. Kapı en az 117, F2c tabanı (`kite2_v1`) 111.

| Ölçüt | Değer |
|---|---|
| Vaka | 228 (tek tohum 20261201) |
| Başarı sayısı (≤ 2 Å ve PB geçerli, kapı ölçütü) | 115 (oran 0,5044) |
| Kapı eşiği | 117 (2 eksik) |
| F2c tabanı | 111 |
| `passes` | false (`check` çıkış 3) |
| `frozen_files_changed`, `config_errors` | boş |
| `weights_sha256` | `fed706a43b835c95570c976c734e8c657cc6df2e807e11db415db51d83199363` (ADR-K2-19 ile aynı) |
| Durumlar | ok 211, E_INPUT_MISSING 15, E_NO_VALID_SAMPLE 2 (taban: 209, 15, 4) |
| RMSD (ok vakalar) | ortanca 1,692 Å, p90 5,54 Å |

## Betimleyici karşılaştırma (kapıyı değiştirmez)

- Taban ile aynı 228 vakada eşleşik: ikisi de başarılı 92, yalnız aday 23, yalnız taban 19. Net +4. McNemar kesin iki yönlü p = 0,644; fark gürültü ile ayırt edilemiyor.
- Dondurulmuş Vina ile fark +0,013 (%95 GA -0,057, 0,083); GNINA ile -0,022 (GA -0,096, 0,053).
- Katman başına (n, taban, aday): new_target 97, 48, 48; known_target_new_ligand 90, 39, 40; similar 41, 24, 27.
- Yalnız RMSD ≤ 2 Å (PB denetimi olmadan) 118/228 görünür; kapı PB geçerli sayısını kullanır, kural değişmez.

## Kayıt ve sınırlar

- Bu, planlanan bakış 1'dir (ilk deneme altyapı hatasıyla düşmüştü, bkz. `../20261120T100725Z_plan5_dev_bakis1/IPTAL.md`). Bakış sayacı 1/12; pilot için en çok 2 bakış kuralından 1 kullanıldı.
- Aday, kural ve eşikler sonuca bakılarak değiştirilmedi. Yeni aday yeni ADR ve yeni bakış ister.
- Git'e yalnız küçük kanıt eklendi (`check.json`, `report_s20261201/*`, `git_head.txt`, `dev_bakis1.sh`, bu dosya). Ham koşu klasörü ve yerel yol içeren `config.json`, `sha256.txt` izlenmez.
