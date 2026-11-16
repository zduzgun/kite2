# Plan 5 B3 sonucu: MN5 gövde önbelleği (16.11.2026)

Ölçüt koşudan önce yazıldı ve itildi: `OLCUT.md` (commit 7f0ac19). Dev'e bakılmadı; kilitli küme açılmadı.

## Önbellek

- Vakalar: 9.867 (`{train,val}_ids_ok2.txt`), `sync_to_mn5.sh cases 16`: 16 parça, sıkıştırılmış 2,2 GB, 1.118 s, SHA256
  denetimli (`sync_cases.log`).
- Sınama (iş 49105135, `acc_debug`, öğe 0, `LIMIT=20`): 20/20, hata 0, ortanca 1,39 s/vaka (ilk vakalarda ısınma).
- Tam koşu (iş 49105229, `acc_ehpc`, 16 öğe, her biri 1 H100, çekirdekler açık, `CC` gcc): 16/16 COMPLETED, öğe başına
  10 dk 30 s ile 11 dk 12 s; toplam yaklaşık 2,9 GPU-saat (Görev 1 payı 50). 9.847 yazıldı + 20 sınamadan = 9.867, hata 0;
  parça ortancaları 0,884 ile 0,909 s/vaka; 252,7 GB (236 GiB), ortalama 26,5 MB/vaka (`rapor_ozeti.log`).
- `merge_cache_parts.sh`: beklenen 9.867, eksik 0 (`merge.log`). Önbellek MN5'te
  `$MN5ROOT/kite2_wsl/work/20261116T112949Z_ft_cache_mn5/cache` (parça raporları `reports/`), açık vakalar
  `$MN5ROOT/data/20261022T134919Z_train_prep/acik/cases`.

## Çapraz denetim (karar): GEÇTİ

Dizüstü çekirdekli 20 vakalık önbellek ile MN5 önbelleğinin aynı 20 dosyası (SHA256 denetimli kopya), ikisi de bugün
dizüstünde `ft_eval.py` (taban ağırlık, 8 gürültü örneği, tohum 20261201), `ft_cache.py compare` (`karsilastirma_mn5.json`):

| sigma | dizüstü önbellek | MN5 önbellek | bağıl fark |
|---|---|---|---|
| 0,5 | 0,335 | 0,335 | 0,0015 |
| 2 | 0,912 | 0,913 | 0,0009 |
| 8 | 1,903 | 1,902 | 0,0003 |
| 32 | 3,090 | 3,085 | 0,0017 |

Eşik 0,05 (`CROSS_SIGMA_REL_TOL`); bağımsız değişkenler aynı, atlanan 0, `passes: true`. Tensör farkları (betimleyici,
bağıl L2 ortanca / en büyük): `s_inputs` 0,00006 / 0,0002, `s_trunk` 0,0015 / 0,0021, `z_trunk` 0,0051 / 0,0089
(TRUBA provasında 0,00008 / 0,0003, 0,0016 / 0,0036, 0,0051 / 0,0170).

Ek bilgi: dizüstü önbelleğinin bugünkü ölçümü 28.10'daki `eval_dizustu_cekirdekli.json` ile dört sigmada birebir aynı
(ölçüm deterministik).
