# Plan 5 B3: MN5 gövde önbelleği, plan ve önceden yazılmış ölçüt (16.11.2026, koşudan önce)

Kullanıcı onayı: "Evet, B3'e geç" (16.11.2026). Dev'e bakılmaz, kilitli küme ve PoseBusters açılmaz. Bu dosya önbellek
işleri gönderilmeden önce yazılıp itilir; eşikler sonuca bakılarak değiştirilmez.

## Girdiler

- Kimlikler: `artifacts/20261028T175549Z_ft_frame_scan/{train,val}_ids_ok2.txt` birleşimi, 9.867 vaka (A2 listeleri).
- Vakalar: dizüstü `~/kite2_wsl/work/20261022T134919Z_train_prep/cases`, `tools/mn5/sync_to_mn5.sh cases 16` ile 16 parça,
  SHA256 denetimli aktarım.
- Kod: aktarılan HEAD (`SYNC.json`); `tools/ft_cache.py` 463fb6b'den (TRUBA provası) beri değişmedi.

## İşler

1. Sınama: `tools/mn5/ft_cache_array.slurm` öğe 0, `LIMIT=20`, `acc_debug`. Amaç: zincirin MN5'te çalışması ve vaka başına
   süre (dizi işlerinin süre sınırı buradan).
2. Tam koşu: aynı betik `--array=0-15`, `acc_ehpc`, çekirdekler açık (H100, `CC` gcc). Sonra `tools/mn5/merge_cache_parts.sh`.
3. Çapraz denetim (aşağıda).

## Önceden yazılmış ölçütler

- **Çapraz denetim (karar):** TRUBA provasındaki ölçütün aynısı, aynı çekirdek ayarında. Dizüstündeki 20 vakalık çekirdekli
  önbellek (`~/kite2_wsl/work/20261028T130000Z_ft_cache_deneme`, kimlikler
  `artifacts/20261028T193706Z_truba_prova/ids_laptop20.txt`, hepsi 9.867 içinde) ile MN5 önbelleğinin aynı 20 dosyası
  dizüstüne kopyalanır. İkisi de şimdi, aynı kodla, dizüstünde `ft_eval.py` ile ölçülür: taban ağırlık, `--n-noise 8`,
  tohum 20261201, 4 sigma (0,5 / 2 / 8 / 32). `ft_cache.py compare --eval-a --eval-b`: her sigmada atom başına RMS hatanın
  bağıl farkı en çok `CROSS_SIGMA_REL_TOL` = 0,05, bağımsız değişkenler aynı, atlanan kompleks 0 ise GEÇER. Tensör farkları
  (`s_inputs`, `s_trunk`, `z_trunk`) yalnız betimleyicidir. Ek bilgi (karar değil): dizüstü önbelleğinin 28.10'daki
  ölçümüyle (`eval_dizustu_cekirdekli.json`) bugünkü ölçümün aynı çıkıp çıkmadığı.
- **Geçmezse:** pilot başlamaz; neden araştırılır ve kullanıcıyla konuşulur (önbellek eğitim girdisidir; dev değerlendirmeleri
  zaten dizüstünde).
- **Eksiksizlik (karar değil, kayıt):** 9.867 vakanın hepsi beklenir. Hata veren vakalar nedenleriyle yazılır; eğitim
  listesinden çıkarılmaları ayrı STATE kaydı ve ADR-K2-17 dondurulmuş protokolüyle uyum denetimi ister.
- **Bütçe:** Görev 1 önbellek payı en çok 50 GPU-saat (PLAN5 bütçe tablosu); tahmin yaklaşık 5. Sınamadan çıkan tahmin
  25 GPU-saati aşarsa tam koşu gönderilmeden kullanıcıya sorulur.
