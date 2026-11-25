# KITE2 figürleri: veri kaynağı eşlemesi ve denetim (25.11.2026)

Kullanıcı kuralı: veri uydurulmaz. Her çizilen sayı kayıtlı bir sonuçtan gelir; Şekil 1 veri içermez (belgelenmiş yöntem değerleri). Ortam: R 4.6.2 (kullanıcı onayıyla kuruldu: `R-4.6.2-win.exe`, 91.363.600 bayt, cran.r-project.org, MD5 CRAN parmak iziyle aynı; kullanıcı dizini `AppData\Local\Programs\R`), CRAN ikili paketleri ggplot2 4.0.4, patchwork 1.3.2, ragg 1.5.2, svglite 2.2.2, scales, dplyr, readr, tidyr, jsonlite, ggrepel, ggbeeswarm.

## Akış

1. `figur_veri.py` (eval_venv, dondurulmuş `kite2.eval` kodu) `veri/*.csv` üretir ve her değeri kayıtlı sonuca karşı denetler (tolerans 2e-5); uyuşmazlıkta durur. Çıktı: "TUM DENETIMLER GECTI".
2. `figurler.R` (R) bu CSV'leri ve G-HIZ ile MN5 süre satırlarını okuyup `cikti/` altına PDF (cairo, gömülü yazı tipi), SVG, 600 dpi PNG ve TIFF yazar; süre ortancalarını kayıtlı değerlerle denetler (28,234 s, 28,649 s, 17,193 s) ve durur.

## Şekil ve panel kaynakları

| Şekil, panel | Veri | Denetlendiği kayıt |
|---|---|---|
| 2a yöntem oranları ve GA | `veri/yontem_oranlari.csv` (`birincil/vaka_degerleri.tsv` ve `baselines/bench_f/results/tum_gorevler.tsv`, `compare.boot_ci`) | `birincil/report.json` oranları (KITE2 0,46314, Vina 0,41822, GNINA 0,53011, pool 0,54958, H2 0,47845, H0 0,32632) |
| 2b eşleşik fark | `veri/eslesik_fark.csv` | `report.json` `G_DOGRULUK` ve `diger_rakipler_eslesik` (fark ve alt sınır) |
| 2c tohum başına | `veri/tohum_oranlari.csv` | `report.json` `tohum_basina` |
| 2d görev sonuçları | `veri/gorev_sonuc.csv` (`birincil/rows_kite2_v1.tsv`) | `report.json` `gorev_ayrisimi` (1784, 52, 1624, 303, 77, 12; toplam 3852) |
| 3a, 3b katman | `veri/katman.csv` | `katman_ga.json` (n, fark, GA) |
| 3c uyum matrisi | `veri/uyum_matrisi.csv` | toplam 1284 vaka |
| 4a, 4b RMSD eşik eğrileri | `veri/rmsd_egri.csv` (1152 satır; RMSD ve RMSD+PB) | 2 Å, RMSD+PB satırları yöntem oranlarıyla birebir (denetim) |
| 5a, 5b seçiciler ve havuz | `veri/secici.csv` (`havuz/havuz_vaka_degerleri.tsv`) | `havuz/havuz_report.json` (oranlar, C0'a göre fark ve GA, kapsam 0,5584) |
| 6a, 6c süre | `artifacts/20261125T0510Z_g_hiz_dizustu/kosu_tekrar/rows.jsonl` ve `kosu/rows.jsonl` (150 görev); MN5 `birincil/rows_kite2_v1.tsv` `wall_s` (3549 girdili görev) | `sonuc_tekrar.json` ortanca 28,234 s; koşu 1 28,649 s; `report.json` `wall_s` ortanca 17,193 s; r = 0,597 |
| 6b aşama ortancaları | laptop: `kosu_tekrar/rows.jsonl` `timings_s` (aşama kaydı olan görevler); H100: `report.json` `stage_median_s` | `sonuc_tekrar.json` aşama ortancaları (3,77, 17,64, 3,50 s) |
| 1 şema | veri yok | DESIGN bölüm 5, `configs/kite2_v1.json`, ADR-K2-8, ADR-K2-24 |

## Bilinçli sınırlar

- Boltz-2 kolu çizilmedi: taban satırlarında PoseBusters bayrağı yok (oran yapay 0,0 çıkar).
- Rakip oranlarının GA'ları yalnız bu çalışmada hesaplandı (vaka düzeyi bootstrap; birincil analizle aynı ayar); eşleşik farklar kayıtlı değerlerle aynı.
- Katman, RMSD eşik eğrileri ve rakip kıyasları post hoc betimleyicidir (SONUC.md ile aynı etiketleme).
- Aşama ortancaları toplamı uçtan uca ortancaya eşit değildir (ortancalar toplanmaz, süreç başlangıcı aşamalar dışındadır); şekilde ortanca ayrıca elmasla gösterilir.
