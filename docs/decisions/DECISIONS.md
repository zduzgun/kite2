# KITE2 karar günlüğü

En yeni karar en üsttedir. KITE kararları `legacy_kite/docs/decisions/DECISIONS.md` içindedir.

## 20.10.2026 ADR-K2-4: Hesaplama yeri

Doğruluk koşuları (geliştirme taraması ve nihai koşu) dizüstünde ya da TRUBA'da yapılabilir (kullanıcı kararı). Hız ölçümleri (ara kapı ve G-HIZ) yalnız dizüstünde, adil hız v2 düzeninde yapılır. TRUBA'da aynı sabit kod, ağırlık ve bağımlılıklar (SHA256 kayıtlı imaj) kullanılır; nihai koşu tek ortamda. Ayrıntı: `docs/DESIGN.md` bölüm 3.

## 20.10.2026 ADR-K2-3: Başarı tanımı ve nihai kapılar

Başarı RMSD ≤ 2,0 Å ve PoseBusters geçerli (kullanıcı kararı). G-DOĞRULUK: kilitli nihai kümede KITE2 eksi Vina eşleşik farkının yüzde 95 GA alt sınırı > 0. G-HIZ: ortanca uçtan uca görev süresi < 30 s (RTX 4070 Laptop). GNINA, H2 ve Boltz-2 ile karşılaştırma betimleyicidir. Ön koşul: yeni ortamda RMSD (E1) ve PoseBusters (E2) eşdeğerliği. Ayrıntı: `docs/DESIGN.md` bölüm 6.

## 20.10.2026 ADR-K2-2: BENCH_F bölmesi ve görülmüşlük

BENCH_F'in 1512 vakası `cluster_id` bazında, katmanlı ve sabit tuzlu SHA256 sırasıyla yüzde 15 geliştirme, yüzde 85 kilitli nihai küme olarak bölünür (kullanıcı kararı). Rakiplerin BENCH_F sonuçlarının ve Boltz-2 hata kalıplarının görülmüş olması kabul edilir; KITE2 hiçbir vakada koşulmadan bölme dondurulur. Ayar ve eğitim yalnız 01.06.2023 öncesi veriyle (Boltz-2 eğitim kesimi) ve geliştirme diliminde. PoseBusters V1, Boltz-2 eğitim verisiyle örtüşebildiği için nihai sınav değildir. Ayrıntı: `docs/DESIGN.md` bölüm 4.

## 20.10.2026 ADR-K2-1: Boltz-2 forku; KITE2

Bilgisayar çökmesi ve WSL diskinin kaybından sonra kullanıcı yön değiştirdi: KITE GA motoru tek başına Vina'nın altında kaldı (BENCH_F 1478 vakada H0 35,7, Vina 43,9); Boltz-2 doğru cebi bulduğunda çok hassas ama yavaş ve cebi bilmiyor. Sıfırdan motor yerine Boltz-2 (MIT lisansı) forku yazılır: bilinen reseptör sabit tutulur (inpainting), yalnız cep verilir, yalnız ligand üretilir. Ad KITE korunur, açılım "Known-receptor Inpainting in Trimmed Environments"; klasör `KITE2`. KITE'nin "sıfırdan, yayımlanmış tariflerden" kuralı KITE2'de kaldırılır; Boltz'un lisans ve telif bildirimleri korunur. Ayrıntı: `docs/DESIGN.md`.
