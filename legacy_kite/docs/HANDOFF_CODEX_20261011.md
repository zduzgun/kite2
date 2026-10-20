# Codex'e geçici devir (11.10.2026, Claude kotası bitmek üzere)

Dal motor-b. Önce AGENTS.md, docs/STATE.md, DESIGN_F bölüm 9 kayıt 9-13, docs/CODEX_PROMPT_BENCH_F1.md Addendum 6 ve 7. Ayrıntılı günlük: .superpowers/sdd/PLAN8_SPEED_B/progress.md.

## Durum (11:00 UTC)
- KITE/Vina F2 (TRUBA): 4188/4188 bitti. 4099 OK, 88 INVALID_OUTPUT (hepsi E_RETURN_POOL_SIZE, kayıt 10 adayı), 1 FAILED (21ZF/20261203, Vina 0 poz). Sonuçlar TRUBA'da /arf/scratch/zduzgun/Studies/KITE_BENCHF/f2_bundle/{results,status}. Henüz WSL'ye çekilmedi.
- Yerel GNINA GPU (artifacts/20261011T031647Z_bench_f2_gnina_local, PID 1316166): 10:17 UTC 2640/4188 OK; tahmini bitiş ~14:30 UTC. Bitince completion.json, results_manifest.json, rapor, STATE otomatik yazılır.
- Havuz (kayıt 12, karar B): yerel aynı ikiliyle CPU'da; Addendum 6 çalışması artifacts/20261011T085900Z_bench_f2_pool_local (Codex yürütüyor).
- Boltz-2 (kayıt 13): tamamen Colab; Addendum 7 henüz başlamadı. TRUBA Boltz duman işi 6775035 kullanılmaz (kullanıcı scancel edebilir).

## Kesin kurallar
1. Yerel GNINA bitene dek (completion.json yokken) artifacts/20261009T072219Z_runner/queue/ ya da current'a HİÇBİR iş konmaz; run_local.py E_CPU_BUSY ile durur.
2. RMSD, poz, skor açılmaz; F3 analizi başlatılmaz. Kapı eşikleri değişmez. 222 test kümesi kapalı. Commit yalnız kullanıcı emriyle.
3. Ağ/TRUBA erişimi yalnız kullanıcının açık onayıyla.

## GNINA bitince sırayla
1. completion.json (4188 görev, durum dağılımı), results_manifest.json (mühür sayısı = 4188) ve report/STATE kaydını doğrula; mühür hash'lerini örnekle değil tamamıyla denetle.
2. Kullanıcı onayıyla fetch_kite_results.sh (Addendum 6) ile TRUBA'dan yalnız results/ ve status/ çek, status json'daki files hash'leriyle doğrula.
3. Havuz koşucusunu (Addendum 6) başlat; 4188 görev, 21ZF/20261203 havuz kolunda da FAILED.
4. Sonra Addendum 7 (Colab Boltz paketi).
5. F3: DESIGN_F dondurmadan sonra değişti (kayıt 8-13); f3_analysis freeze yeniden yapılmalı (kullanıcıyla). Stage A tüm docking kolları (h0,h1,h2,vina,gnina,gnina_pool,ceiling) hazır olunca tek sefer.
6. Bekleyen commit adayları: DESIGN_F kayıt 8-13, CODEX prompt Addendum 4-7, f2_prep.py+testleri, tests_in_image.txt, f2_arms, bu devir notu, STATE. Kullanıcı emri gerekir.

## Diğer notlar
- TRUBA dosya kotası: grup 1.0M yumuşak sınır, şu an ~765k; KITE için _work düğüm-yerel (artifacts/20261011T003401Z_truba_quota).
- MareNostrum 5 başvurusu kullanıcı hafızasına kaydedildi; 30.10.2026'da hatırlatma kurulu.
