# S1 seçimleri donduruldu (24.11.2026 22:11 UTC), RMSD ve PB okunmadan

Birincil değerlendirme bu kayıttan SONRA başlatıldı. Seçimler `s1_secimler/seed_<tohum>/secimler.json`; SHA256 dosyaları `secimler_sha256.txt`. Puanlama dondurulmuş Apex ikilisiyle (SHA256 doğrulandı), betikler değiştirilmeden her tohum için ayrı çağrıldı (`s1_puanla_sec.sh`).

| Tohum | Puanlanan görev | Poz | `secimler.json` SHA256 | Kayıt 0'dan farklı (C1 / C2 / C3) |
|---|---:|---:|---|---|
| 20261201 | 1155 | 10769 | cd28740728b4abf21c65390f2ad186f53490aef8bb40994a671df1f7ab66b07e | 870 / 806 / 548 |
| 20261202 | 1154 | 10761 | 8634381f97c514010c57dd6937b902d72e9b0d4304d620b1c6024cf7e3346ccb | 893 / 837 / 553 |
| 20261203 | 1151 | 10729 | e1389d4f2952fa86cb6b8fabb5291ddd2f9e2fde6e009e3e9ec24b0c7cbdfb07 | 888 / 836 / 574 |

Belirlenimcilik denetimi (ilk 4 vaka iki kez puanlandı): en büyük fark 0,0 (üç tohumda). Toplam puanlanan görev 3460 = durum `ok` sayısı.

Not: `dev100_cnn_puanla.py` çalışma kopyası dondurma özetinden farklıdır (commit 7e502a2, belirlenimcilik döngüsünde değişken adı düzeltmesi, 4 satır; `run_case` ve puanlama aynı). Dondurma commit'indeki sürüm (1c0f02f) dondurulmuş özetle aynıdır; kanıt `butunluk.json` içindedir. Özgün sürüm `--repeat` döngüsünde `cases` sözlüğünü ezip çökerdi, bu yüzden düzeltilmiş sürüm kullanıldı.
