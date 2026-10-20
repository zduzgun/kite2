# KITE2 durum kaydı

En yeni kayıt en üsttedir.

## 20.10.2026: Plan 1 Görev 4 tamam: E1 ve E2 GEÇTİ

- Araç `tools/e1e2_equivalence.py` ve `tests/eval/test_e1e2.py` (önce toplama hatası: geçersiz anahtar adı `..._5e-5`, düzeltildi; ardından 26 passed). Dondurma koşudan önce: `artifacts/20261020T172839Z_e1e2/protocol_freeze.json` SHA256 35a6dcdfd1a39acdb7fb36a0cb11f632a4d375fe01fcd20cdd2ac3840922a0ed, commit ccfab45 (araç SHA256 81f6cf0f...).
- İlk koşu girişimi başlamadı: PowerShell'den `wsl.exe`'ye geçen tek tırnaklı komuttaki çift tırnaklar yutuldu, `pgrep` deseni bozuldu ve araç hiç çalışmadı (çalışma klasöründe yalnız dondurma dosyası vardı, sonuç yoktu). Aynı klasörde betik dosyasıyla koşuldu.
- Koşu: `tools/e1e2_equivalence.py run --study artifacts/20261020T172839Z_e1e2 --workers 16`, 17:29:39 ile 17:31:29 UTC, çıkış 0 (E1 32,6 s, E2 76,5 s). Dondurulmuş dosya SHA256'ları koşu başında doğrulandı.
- E1 GEÇTİ: h2, vina, gnina kollarında 12562 SDF; 12553 `ok` pozun hepsi `match`, en büyük mutlak fark 0,0 Å (bit düzeyinde aynı); 9 `E_MAPPING` pozu (her kolda 3) yine eşlenemedi; MISMATCH, MAPPING_LOST, MAPPING_GAINED 0; `tum_gorevler.tsv`'de SDF'i olmayan `ok` satır 0.
- E2 GEÇTİ: 300 görevin (tohum 20261020) 300'ünde yeni PoseBusters kararı dondurulmuş `pb_gecerli` ve SDF `PB_GECERLI` alanıyla aynı; 285 geçerli, 15 geçersiz.
- Çapraz denetimler: SDF ve TSV durum uyuşmazlığı 0; SDF ve TSV RMSD farkı > 5e-5 olan 0; `selected.jsonl` ve TSV katman uyuşmazlığı 0.
- Sonuç: yeni değerlendirme ortamı BENCH_F docking kollarının dondurulmuş RMSD ve PB değerlerini birebir üretiyor; KITE2 satırları rakip satırlarıyla karşılaştırılabilir.
- Sıradaki iş: Görev 5 (Boltz-2 ortamı), kullanıcı onayıyla indirmeler.

## 20.10.2026: Plan 1 Görev 3 tamam (bölme donduruldu)

- `src/kite2/split.py` (`cluster_stratum`, `make_split`; SHA256 f0269942...), `tools/make_split.py` (0d6d481e...), `tests/eval/test_split.py`.
- Testler (birim): önce kırmızı (toplama hatası), sonra `tests/eval/test_split.py` 4 passed. Beklenen dev listesi uygulamadan bağımsız, yalnız `hashlib` ile hesaplanan küme sırasından elle kuruldu (karışık katmanlı küme, tam sayıya denk gelmeyen hedef, hedefi bir kümeyle aşma).
- Koşu: `PYTHONPATH=src:tools ~/kite2_wsl/eval_venv/bin/python tools/make_split.py --out splits`, çıkış 0. Hiçbir sonuç dosyası açılmadı. Evren 1512 vaka, 976 küme; `selected.jsonl`'daki 8YX5, 9AWX, 9BKQ evren dışı (BENCH_F F1 G1 graf kapısı dışlaması; araç bu listeyi denetler).
- Sonuç: dev 228, holdout 1284. Küme düzeyi katmanlar (karışık kümeler en benzer katmana): similar 398 vaka/233 küme, dev 60/34; known_target_new_ligand 481/237, dev 73/40; new_target 633/506, dev 95/72. Vaka düzeyi katmanlara göre dev payı: similar 41/282 (yüzde 14,5), known_target_new_ligand 90/590 (yüzde 15,3), new_target 97/640 (yüzde 15,2). Karışık katmanlı küme 80.
- Dondurma: `splits/dev_ids.txt` af56a0ca022d6d4aeb9da1cd523102fbf715281660e4ba06a15c1e4f68ce8741, `splits/holdout_ids.txt` b65c0311ee38aab1bedcea617384ce3f0772389231e4b1c62e7fc54de72dad7b (ADR-K2-2). Bu commit'ten sonra holdout kilitlidir.
- Sıradaki iş: Görev 4 (E1 ve E2).

## 20.10.2026: Plan 1 Görev 2 tamam (değerlendirici)

- `src/legacy_eval/`: `evalkit.py` ve `errors.py` `legacy_kite/src/kitedock/`'tan bayt olarak aynı (SHA256 3c74b200... ve 331f22d1...); `f3_mapping.py` yalnız import satırı `legacy_eval.evalkit` olarak değişti.
- `src/kite2/eval/`: `rmsd.mapped_rmsd` (`f3_rows.mapped_rmsd` mantığı), `pb.PBChecker` (posebusters 0.6.5, "dock", `energy_ratio` tek iş parçacığı, F3 karar kuralı), `baselines.load_rows`/`success_pb` (`tum_gorevler.tsv`, 36288 satır, 8 kol, 1512 vaka).
- Testler (birim, `tests/eval`): önce kırmızı (toplama hatası, modül yok), sonra 17 passed 1 failed: simetri testi 4,8e-5 Å verdi; neden testteki hassasiyet farkı (referans SDF 4 ondalık, poz tam hassasiyet), kod değil. Test pozu SDF'ten geri okunan koordinatlardan kuracak biçimde düzeltildi; 18 passed, çıkış 0.
- Plan sapması: simetri testinde benzoat yerine `FC(F)(F)c1ccc(Cl)cc1` (benzoatın iki O'su graf düzeyinde eşdeğer değil); plan metni güncellendi.
- Sınır: bu testler değerlendiricinin eskisiyle aynı karar verdiğini yalnız birkaç örnekte gösterir; asıl eşdeğerlik kanıtı Görev 4'teki E1 ve E2'dir.
- Sıradaki iş: Görev 3 (bölme dondurma).

## 20.10.2026: Proje açıldı; tasarım ve Plan 1 onaylandı; Görev 1 sürüyor

- 19.10.2026'da bilgisayar çöktü; WSL sanal diski (`ext4.vhdx`) kayboldu: `~/kite_wsl` altındaki venv, önbellekler, Boltz MSA dosyaları ve KITE DESIGN_G (Argon) koşusu (runner işi 421, 19.10 10:34 UTC başladı, sonucu bilinmiyor). Kod, belgeler, KITE git geçmişi ve BENCH_F nihai çıktıları korundu; proje `D:\yandexdisk_kurtarma\PROJE\2026\DOCKING_ALGORITHM_PROJECT` altına taşındı.
- KITE git deposunda YandexDisk çakışma kopyası `refs/heads/motor-b (1)` (32e1f6d) zararsız: `motor-b` (8fca748) geçmişinin atası.
- Kullanıcıyla tasarım konuşması: Boltz-2 forku, ad KITE (Known-receptor Inpainting in Trimmed Environments), hedefler ve kapılar. `docs/DESIGN.md` bağımsız inceleyici denetiminden geçti ve kullanıcı tarafından onaylandı ("onaylıyorum"). ADR-K2-1 ile 4.
- Kopyalama: `../KITE`'den 32173 dosya (yaklaşık 6,1 GB), robocopy, her klasörde dosya sayısı ve bayt toplamı kaynakla aynı, hata 0; `MANIFEST_SHA256.tsv` ve `KAYNAK.md`.
- Ortam: kullanıcı `wsl --install -d Ubuntu-24.04` çalıştırdı ve yeniden başlattı. Doğrulama: WSL 3.0.3.0, çekirdek 6.18.54.1-microsoft-standard-WSL2, Ubuntu 24.04.5 LTS, kullanıcı `zekeriya`, RTX 4070 Laptop GPU 8188 MiB (sürücü 617.42) WSL içinden görünüyor, git 2.43.0, 32 mantıksal çekirdek, WSL belleği 31 GB, kök diskte 955 GB boş.
- Görev 1 dosyaları: `tools/wsl/setup_eval_env.sh`, `tools/verify_manifest.py`, `tests/eval/test_env.py`, `tests/eval/test_verify_manifest.py`, `AGENTS.md`, `README.md`, `.gitignore`, `.gitattributes`, `docs/decisions/DECISIONS.md`, bu dosya.
- Kurulum (kullanıcı onayı "evet, başlat"): `bash tools/wsl/setup_eval_env.sh`. İlk deneme pin denetiminde çıkış 3 ile durdu: yerel tekerlekten kurulan paketler `uv pip freeze`'de `@ file://` biçiminde görünüyor; ayrıca sabitlenmemiş dolaylı bağımlılıklar KITE'den yeni geldi (pillow 13.0.0, iniconfig 2.3.1, pluggy 1.7.0). Düzeltme: denetim `uv pip list --format freeze` ile, dolaylı bağımlılıklar `kite.lock` sürümlerine sabit (pillow 12.3.0, iniconfig 2.3.0, packaging 26.3, pluggy 1.6.0, pygments 2.21.0); yarım ortam silinip yeniden kuruldu, çıkış 0. Kayıt `artifacts/20261020T171017Z_eval_env/`. Python yapısı eski KITE ortamıyla aynı ("3.13.15 (main, Sep 29 2026, 15:01:28) [Clang 22.1.3]"), uv 0.12.22.
- Testler (birim): `PYTHONPATH=src:tools ~/kite2_wsl/eval_venv/bin/python -m pytest tests/eval -q` 6 passed, çıkış 0.
- Manifest: `tools/verify_manifest.py MANIFEST_SHA256.tsv` "TAMAM 32173 dosya", çıkış 0; süre 12 dk 40 s. `/mnt/d` üzerinden WSL G/Ç'si yavaş: ağır okuma işleri girdileri önce `~/kite2_wsl/work` altına almalı.
- Git: `git init -b main`; yerel kimlik KITE ile aynı (Zekeriya Duzgun). İlk denemede PowerShell'den `wsl.exe`'ye geçen çift tırnaklar yutuldu (`user.name` yalnız "Zekeriya"); `--replace-all` ile düzeltildi. Ders: WSL komutları tırnak içeriyorsa betik dosyasından çalıştırılır.
- Sıradaki iş: Görev 2 (değerlendirici).
