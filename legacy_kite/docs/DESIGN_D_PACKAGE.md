# DESIGN_D: kite-judge tekrar üretim paketi (1. aşama)

Durum: uygulandı 09.10.2026 (Plan 6; R0, R1, R2 geçti, `docs/STATE.md`). Kullanıcı onayı 08.10.2026 (sohbette bölüm bölüm: mimari, komutlar, doğrulama, yayın; lisans Apache-2.0). Önceki döngü: havuz hakemi (`DESIGN_C.md`; Kapı T testte geçti, `docs/STATE.md` 08.10.2026).

## 0. Amaç ve sıralama

Kullanıcı, testi geçen hakem iş akışının yüksek başarımlı bir uygulamaya (Rust) taşınmasını istedi; amaç kullanım, tarama hızı ve tekrar üretimin üçü birden. Kararlaştırılan sıra:

1. **Bu belge:** testi geçen Python düzenini olduğu gibi dondurup konteyner olarak paketlemek. Yayın için gerekir ve sonraki her hızlandırmanın ölçüleceği referans olur.
2. Hız çekirdeği (ayrı tasarım): Vina'nın kütüphane olarak tek ızgarayla çağrılması, sıcak döngülerin Rust'a taşınması, her bileşen için eşdeğerlik kapısı.
3. Kullanıcı uygulaması (ayrı tasarım): tek çalıştırılabilir dosya.

Başarı ölçütü: paket, Kapı T sonucunu bölüm 3'teki toleranslarla yeniden üretir ve ham PDB + SDF girdisinden tek komutla sıralı poz verir.

## 1. Mimari ve paket yapısı

KITE deposunda yeni `package/` klasörü:

- `package/kite_judge/`: ince Python paketi; tek giriş noktası `kite-judge` (alt komutlar `prepare`, `dock`, `reproduce-test`, `train`). Algoritma kodu yazmaz; `src/kitedock` ve `tools/kite_judge_*` modüllerini çağırır (testi geçen kodun kendisi). Yeni kod yalnız CLI, girdi ve çıktı biçimleri, rapor.
- `package/vendor/lipdock_prep/`: hazırlık zincirinin gerektirdiği LIPDock_Codex dosyaları, bayt düzeyinde değiştirilmeden; `MANIFEST.json` her dosyanın kaynak yolunu ve SHA256'sını taşır. Dosya listesi uygulamada içe aktarma izlenerek çıkarılır (şu an görülen zincir: `lipdock/chemistry.py`, `geometry.py`, `molecule_io.py`, `lipdock_studio/preparation.py`, `raw_structure.py`, `protein_profiles.py`, `lipdock_research/metal_receptor.py`, `tools/b_ccd_receptor.py`, `b_named_receptor.py`, `b_panel_extended_preparation.py`, `multicomplex_study.py`, `vina_comparison_study.py`). Kullanıcı bu kodun pakete girmesine izin verdi (08.10.2026).
- `package/envs/`: iki kilit dosyası. `prep.lock`: Python 3.13.15, rdkit 2025.9.4, meeko 0.8.0, openmm 8.6.1, pdbfixer 1.12.0, gemmi 0.7.5, numpy 2.3.5, scipy 1.17.0 ve bağımlılıkları (bugünkü `~/lipdock_wsl/venv`). `kite.lock`: `tools/truba/requirements-truba.txt` ile aynı 14 paket (numpy 2.3.5, scipy 1.17.0, rdkit 2025.9.4, numba 0.63.1, llvmlite 0.46.0, gemmi 0.7.5, lightgbm 4.7.0 ve bağımlılıkları); motor B paketleri (torch, aimnet) dışarıda. Hazırlık bugünkü gibi alt süreçte `prep` ortamıyla koşar.
- `package/assets/`: `model_h1.txt` (SHA256 `c6ef593f...`), `model_h2.txt` (SHA256 `f157546c...`), K3 motor A dondurması, Vina 1.2.7 ikilisi (SHA256 `f31f774f...`), MMseqs2 18-8cc5c ikilisi, CCD önbelleği, test kimlikleri, test hazırlık SHA listesi (`data/prepared_pb1` test vakaları), referans `analysis.json` (Kapı T), test kapısı onay dosyası. Hepsi `assets/MANIFEST.json` içinde SHA256 ile.
- `package/Dockerfile`: iki aşamalı; taban imaj resmi Python 3.13 Debian imajı (digest ile sabit); uv iki ortamı kilit dosyalarından kurar. `package/kite-judge.def`: TRUBA için Apptainer tanımı (Docker arşivinden).

PDBbind ve PoseBusters verisi imaja girmez.

## 2. Komutlar, girdiler, çıktılar

Her komut çıktı klasörüne `run.json` yazar (paket sürümü, ortam sürümleri, girdi ve model SHA256'ları, tohum, süreler). Vaka düzeyindeki hata komutu çökertmez, kayda geçer; çıkış kodu sıfırdan farklı olur.

- `kite-judge prepare --protein P.pdb --ligand L.sdf (--box-ligand REF.sdf | --center X Y Z --size A B C) --out DIR`: `kite_judge_prep.prepare_judge_case` ile aynı adımlar (sular atılır; metal, kofaktör, kovalent ve cep bileşenleri kalır; PDBFixer; CCD tiplemesi; ligand grafından bağımsız ETKDG konformeri; Meeko). Çıktı `receptor.pdbqt`, `query.sdf`, `query.pdbqt`, `box.json`, `prep.json`. `--box-ligand`: kutu = ligand sınır kutusu +5,0 Å; cep bileşeni eşiği 6,0 Å (doğrulanmış yol). `--center/--size`: yeni kural, kutu içindeki ya da kutu yüzeyine 6,0 Å'dan yakın bileşen kalır; `prep.json` bunu `validated: false` diye işaretler.
- `kite-judge dock --prepared DIR [--seed 20260926] [--threads N] [--arm h2|h1] --out DIR`: Kapı T akışı. KITE motor A (K3 dondurması, 10 koşu, cila 5000) 9 poz; Vina 1.2.7 `--exhaustiveness 8 --num_modes 20 --energy_range 5 --cpu 1 --seed <tohum>` ilk 5 poz; 34 öznitelik; H2 (varsayılan) ya da H1 ile sıralama. `--threads` yalnız KITE'nin 10 koşusunu paralel koşar (koşu tohumları ve sıra sabit, sonuç değişmez); Vina `--cpu 1` sabit (artırmak pozları değiştirir). Çıktı `ranked_poses.sdf` (14 poz, seçilen kol sırasıyla; kaynak motor, motor içi sıra, H2 skoru, H1 olasılığı, ChemPLP ve Vina skoru SDF özelliklerinde), `top1.sdf`, `features.tsv`.
- `kite-judge reproduce-test --posebusters-zip PB.zip --out DIR [--workers N]`: zip SHA256 (`495a8f43...`) doğrulanır; 222 test vakası hazırlanır ve gömülü SHA listesiyle karşılaştırılır; 3 tohumla havuz ve öznitelik; dondurulmuş modellerle analiz; gömülü referans `analysis.json` ile karşılaştırma. Çıktı `reproduction.json`: hazırlık SHA eşleşme oranı ve eşleşmeyen dosyalar, vaka-tohum seçim uyumu (kol başına), kol başına top-1 farkı, karar (bölüm 3 R2). Test kapısı gömülü onay dosyasıyla açılır (`evalkit.test_gate`).
- `kite-judge train --pdbbind DIR --posebusters-zip PB.zip --out DIR [--workers N]`: `kite_judge_data` (MMseqs2), `kite_judge_prep`, `kite_judge_pool`, `kite_judge_feat`, `kite_judge_train` sırasıyla; sonunda yeni CV tablosu ve öznitelik önemi gömülü modellerinkiyle karşılaştırılır. Tam veri ~270 çekirdek-saat; README TRUBA/Apptainer yolunu anlatır.

## 3. Doğrulama

Eşikler bu belgede dondurulur; sonuca bakılarak değişmez. R1 ya da R2 kalırsa paket yayımlanmaz; fark kaynağı bulunup kayda geçer ve kullanıcıyla tartışılır.

- **R0 (her derleme):** `docker run kite-judge pytest`: mevcut KITE takımı ve yeni paket testleri (CLI ayrıştırma ve hatalı girdide sıfırdan farklı çıkış; kutu çözümü; `run.json` alanları; `ranked_poses.sdf` sırası ve `--arm`; vendor ve assets manifest SHA eşleşmesi; kurulu sürümlerin kilit dosyasıyla birebir aynı olması). Uçtan uca fikstür: bir tune vakası (`data/prepared_pb1`).
- **R1 (her sürüm, duman eşdeğerliği):** 5 tune vakası, tohum 20260926; `kite-judge dock` konteyner dışında (WSL, aynı kod) ve içinde. Geçme: poz dosyaları aynı, öznitelik vektörlerinde en büyük mutlak fark <= 1e-6, seçilen poz 5/5 aynı.
- **R2 (sürüm kapısı, test yeniden üretimi):** `reproduce-test` konteynerde. Geçme: hazırlanan 222 vakanın dosyaları gömülü SHA listesiyle %100 eşleşir (eşleşmeyen her dosya gerekçesiyle raporlanır ve kapıyı kaldırır); H2 seçimi 666 vaka-tohumun en az %99'unda referansla aynı; her kolun top-1 değeri referanstan en çok 0,005 farklı; "H2 Vina'yı geçer" kararı değişmez. Bu, bilinen sonucun yeniden üretimidir, yeni karar için kullanılmaz; STATE'e kayıt düşülür.
- **R3 (isteğe bağlı, kapı değil):** TRUBA'da `train` tam koşusu; seçilen hiperparametreler ve CV top-1 (fark <= 0,01) raporlanır.

## 4. Yayın, belgeler, lisans, kapsam dışı

- Sürüm `kite-judge 1.0.0`, yerel git etiketi `kite-judge-v1.0.0`. Uzak git ya da kayıt deposu yok (proje kuralı). İmaj `docker save` ile tek `.tar` dosyası olarak `artifacts/<UTC>_kite_judge_image/` altına, SHA256'sıyla; TRUBA için `.sif` bu dosyadan üretilir. Dış paylaşım yeri sonra kullanıcı kararı.
- İmaj derlemesi ağ ister (Docker Hub'dan sabit digest'li taban imaj, PyPI'den kilitli paketler, uv): kurulum onayı gerektirir, plan aşamasında açıkça sunulur.
- Belgeler: `package/README.md` İngilizce (kurulum, dört komut, örnekler, donanım ve süre beklentisi: vaka-tohum başına tek çekirdekte ~2,5 dk; bilinen sınırlar: GNINA testte 0,671 ile önde, 4 test vakasında Vina 900 s zaman aşımı, açık kutu yolu doğrulanmamış), kısa Türkçe özet `package/README.tr.md`.
- Lisans: KITE ve vendor edilen LIPDock kodu **Apache-2.0** (kullanıcı kararı 08.10.2026; gerekçe: bilimsel etki ve yayın, OSI onaylı, patent hakkı devri). İlk dış paylaşımdan önce kurum (TTO, SMK 121 ve kurum fikri mülkiyet politikası) ve varsa fon koşulları kullanıcı tarafından kontrol edilir. `package/LICENSE`, `package/NOTICE`, `package/THIRD_PARTY_LICENSES`: Vina Apache-2.0, RDKit BSD-3, LightGBM MIT, OpenMM ve PDBFixer MIT, Meeko LGPL-2.1, gemmi MPL-2.0, MMseqs2 GPL-3.0 (ayrı ikili, değiştirilmemiş, kaynak bağlantısıyla), numba ve llvmlite BSD-2, numpy ve scipy BSD-3.
- Kapsam dışı: Rust ve her türlü hızlandırma (2. aşama); algoritma, model, öznitelik ya da eşik değişikliği; Windows'a özgü çalıştırılabilir ve grafik arayüz (3. aşama); GPU ve RMSD-Pred; başka docking motorları; PDBbind ve PoseBusters verisinin dağıtılması.

## 5. Sınırlar

- Paket, Kapı T'yi geçen düzenin aynısıdır; hız iyileştirmesi içermez (vaka-tohum başına ~2,5 dk tek çekirdek).
- Farklı CPU'larda Numba kayan nokta farkı olabilir; R2 toleransları bunun için tanımlıdır.
- Açık kutu (`--center/--size`) hazırlık kuralı yenidir ve doğrulanmamıştır.
