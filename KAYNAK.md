# KITE2: kopyalanan dosyaların kökeni

Tarih: 20.10.2026. KITE2, Known-receptor Inpainting in Trimmed Environments: Boltz-2 tabanlı, bilinen reseptöre ve cebe koşullu hızlı docking projesi (tasarım aşamasında, henüz kod yok).

Bilgisayar çöktükten sonra WSL sanal diski (`ext4.vhdx`) kayboldu. Bu nedenle `~/kite_wsl` altındaki venv, önbellekler, Boltz MSA dosyaları ve DESIGN_G (Argon) koşusu (runner işi 421) yoktur. Aşağıdaki dosyalar `../KITE` klasöründen salt okunarak kopyalandı; kaynaklar değiştirilmedi. `__pycache__`, `.pytest_cache` ve YandexDisk çakışma kopyaları (`*(1)*`) alınmadı.

| KITE2 yolu | Kaynak (`../KITE/`) | Neden |
|---|---|---|
| `data/bench_f/inputs/` | `BENCH_F_KOMPLEKSLER/00_HAM_GIRDILER/` | 1512 vaka: kristal protein, hazırlanmış reseptör, kristal ve sorgu ligandı, kutu, Boltz YAML |
| `data/bench_f/selection/` | `data/bench_f/` | BENCH_F seçim kayıtları ve ham yapı dosyaları (Boltz kalıp girdisi için) |
| `data/posebusters_v1/` | `data/posebusters_v1/` | PoseBusters V1; `test_ids.txt` (222) KİLİTLİ |
| `data/prepared_pb1/` | `data/prepared_pb1/` | 408 hazırlanmış PoseBusters vakası |
| `data/splits_kite/` | `splits/` | motor B tune/val bölmesi; val (62) kilitli |
| `baselines/bench_f/results/` | `BENCH_F_KOMPLEKSLER/03_SONUCLAR/` | Bütün kolların görev satırları ve dondurulmuş analizler (karşılaştırma tabanı) |
| `baselines/bench_f/analysis/` | `BENCH_F_KOMPLEKSLER/04_ANALIZ/` | Rapor ve figürler |
| `baselines/bench_f/README_BENCH_F.md` | `BENCH_F_KOMPLEKSLER/README.md` | Klasör ve sütun açıklamaları |
| `legacy_kite/src/kitedock/` | `src/kitedock/` | Eski motor; evalkit (RMSD), ChemPLP ve yerel iyileştirme başvuru kodu |
| `legacy_kite/tools/bench_f/` | `tools/bench_f/` | F3 satır ve analiz kodu, kayıt 24 (permütasyon ve fosfor stereo) |
| `legacy_kite/docs/` | `docs/` | STATE, DESIGN_F ve diğer belgeler |
| `legacy_kite/{AGENTS,README}.md`, `MANIFEST_SHA256.json` | kök | Eski kurallar ve veri manifesti |
| `literature/` | `literature/` | Birincil kaynak PDF'leri |

## Sonradan kopyalanan kod

| KITE2 yolu | Kaynak | Tarih ve neden |
|---|---|---|
| `src/kite2/score/{errors,params,typing,metal,terms,tripos,torsion,ligand,reference,grid,fastscore,fastexact,fastpose,fastlocal,local,receptor}.py`, `src/kite2/score/data/*.json` | `legacy_kite/src/kitedock/` (aynı adlar) | 21.10.2026, Plan 3B Görev 1: ChemPLP (Korb 2009 M5) kesin puanı ve Nelder-Mead cilası. İçerik değiştirilmedi (bayt eşdeğerliği `tests/score/test_score_port.py`); `__init__.py` yeniden yazıldı (Numba önbelleği `~/kite2_wsl/cache/numba`); `rescore.py` KITE2'nin. |

Kopyalanmayanlar (yerinde başvurulur): `../KITE/BENCH_F_KOMPLEKSLER/01_*`, `02_*`, `05_HAM_CIKTILAR/` (seçilmiş pozlar, kompleksler, ham motor çıktıları; 2,2 GB) ve `../PDBbind v2020.R1/` (`P-L.tar.gz`, 3,3 GB).

`MANIFEST_SHA256.tsv`: bu klasördeki kopyalanmış her dosyanın SHA256 değeri ve boyutu (32173 dosya, bu not ve manifestin kendisi hariç).

Bilimsel kısıtlar KITE'den devralınır: PoseBusters test (222) ve val (62) kümeleri kilitli. BENCH_F'te rakiplerin (Vina, GNINA, H2, Boltz-2) sonuçları görüldü; KITE2 için bu vakaların nasıl kullanılacağı `docs/DESIGN.md` bölüm 4'te kararlaştırılmıştır (kullanıcı kararı 20.10.2026: yüzde 15 geliştirme dilimi, yüzde 85 kilitli nihai küme).
