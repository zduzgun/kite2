# Plan 5 A2: 9.908 vakada çerçeve taraması (28.10.2026)

Amaç: eğitimde hedef ligand ile sabit reseptör atomları arasındaki en küçük uzaklığın `ft_train.check_frame`
ölçütünü ([1,0 6,0] Å; koşudan önce yazılmış sabitler `FRAME_MIN`, `FRAME_MAX`) geçmediği vakaları listeden çıkarmak.

## Komut

```bash
D=artifacts/20261028T122236Z_ft_data
PYTHONPATH=src:tools ~/kite2_wsl/boltz_venv/bin/python tools/ft_cache.py frame-scan --targets $D/targets.npz \
  --cases ~/kite2_wsl/work/20261022T134919Z_train_prep/cases --out artifacts/20261028T175549Z_ft_frame_scan \
  --train $D/train_ids_ok.txt --val $D/val_ids_ok.txt --workers 24 --progress 1000
```

Çıkış 0, 9.908 vaka 150 s (24 işçi, CPU). Betik SHA256 `kanit/script_sha256.txt`, git `kanit/git_head.txt` (betik değişikliği
koşudan sonra commit'lendi; SHA256 commit'teki dosyayla aynıdır). Sabit atomlar eğitimdeki yoldan kurulur:
`structure.build_target` ve `crop.pocket_crop` (`kite2_v1` kırpması), `featurize.py:109-112` ile aynı maske ve koordinat.

## Sonuç

- Hata 0, ölçüt dışı 41 vaka (`frame_scan_report.json` alanı `bad`). Hiçbiri 6,0 Å üstünde değil: yanlış çerçeve (Görev 2'deki
  hata türü) yok. Ölçüt içindeki vakalarda en küçük uzaklık ortanca 2,67 Å, %1'lik 1,70 Å, %99'luk 3,27 Å, en çok 3,64 Å.
- Listeler: eğitim 9.374 → 9.337 (37 çıkarıldı), doğrulama 534 → 530 (4 çıkarıldı). `train_ids_ok2.txt`, `val_ids_ok2.txt`;
  SHA256 ve çıkarılanlar raporun `lists` alanında.
- Bağımsız sağlama: hızlı yol (öznitelik üretmeden) ile Görev 2'deki tam öznitelik yolu (`targets_frame_check.json`, 400 vaka)
  400 vakanın hepsinde aynı uzaklığı verdi (azami fark 0,0; `kanit/tarama_incele_cikti.txt`).

## 41 vakanın niteliği (`kanit/kovalent_denetim.py`: PDB ve SDF doğrudan okunur, RDKit yok)

- 38 vakada uzaklık tam 0,00 Å ve çakışan ligand atomu 1 (1i8j ve 1l6s'de iki ayrı LYS ile 2): ligand atomu nükleofilik bir
  kalıntı atomuyla aynı konumda (vaka sayısı: SER OG 22, CYS SG 7, LYS NZ 6, TYR OH 2, GLU OE1 1). Hazırlanmış reseptörün bu atomdaki hidrojeni ligand karbonuna
  0,5 ile 1,0 Å uzaklıkta. Yorum: kovalent bağlı ligandlar; kristal ligand dosyası bağlanma atomunu da içeriyor (bazı
  dosyalarda element farklı yazılmış, ör. 3g3m'de LYS NZ konumunda I, 2qnz'de CYS SG konumunda O).
- **Devir belgesindeki önceki yorum (bölüm 4.6 b, "reseptörde ligandın kendisi ya da kopyası var") bu vakalar için yanlıştı:**
  kopya olsaydı ligandın bütün atomları çakışırdı; yalnız 1 ile 2 atom çakışıyor. Çıkarma kararı değişmez (ölçüt önceden
  yazılıydı), gerekçe düzeltildi.
- 3 vaka ağır çakışma: 5hk9 (LEU174 CD1, 0,47 Å), 4i74 (NI406, 0,73 Å), 4v04 (GLY643 N, 0,76 Å).

## Sınırlar

- Ölçüt yalnız en küçük uzaklığa bakar; kovalent olup bağlanma atomunu ligand dosyasına koymayan vakalar 1 Å üstünde kalır ve
  listede durur. Bu tarama onları ayırmaz.
- Dev ve kilitli nihai küme (BENCH_F) bu taramaya girmedi ve girmeyecek; yalnız eğitim kümesi süzüldü.
