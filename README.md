# KITE2

**K**nown-receptor **I**npainting in **T**rimmed **E**nvironments: Boltz-2 tabanlı, yapısı bilinen reseptöre ve cebe koşullu, hızlı protein-ligand docking aracı. Sahibi: Zekeriya Düzgün (Giresun Üniversitesi). Özel araştırma kodu.

Uçurtma havada serbestçe uçar ama yerde sabit bir noktaya iple bağlıdır: KITE2'de ligand difüzyonla üretilir, ama bilinen reseptöre ve cebe bağlıdır. Boltz-2 ise bütün biyolojik birimi baştan katlar ve cebi kendisi arar.

Hedef (`docs/DESIGN.md` bölüm 1 ve 2): Vina'dan bağımsız, tek başına çalışan, Vina'dan doğru (başarı: RMSD ≤ 2 Å ve PoseBusters geçerli) ve hızlı (RTX 4070 Laptop GPU'da tek kompleks için ortanca 30 saniyenin altı) bir araç; GNINA'nın altında kalması kabul edilir. Hız iyi olursa sanal tarama.

KITE2, KITE'nin (`../KITE`, Jones 1997 GA ve Korb 2009 ChemPLP) devamıdır; KITE'nin BENCH_F benchmark'ı ve değerlendirme altyapısı burada yeniden kullanılır.

## Önce okunacaklar

1. `AGENTS.md` (çalışma kuralları)
2. `docs/STATE.md` (güncel durum ve sıradaki adım)
3. `docs/DESIGN.md` (tasarım, kapılar; ONAYLANDI 20.10.2026)
4. `docs/PLAN1_ALTYAPI.md` (yürürlükteki plan)
5. `docs/decisions/DECISIONS.md`

## Klasörler

| Klasör | İçerik | Git |
|---|---|---|
| `src/` | `kite2/` (KITE2 kodu), `legacy_eval/` (KITE değerlendiricisinin birebir kopyası) | evet |
| `tests/eval/`, `tests/boltz/` | iki ortamın testleri | evet |
| `tools/` | araçlar, `tools/wsl/` kurulum betikleri | evet |
| `docs/` | durum, tasarım, plan, kararlar | evet |
| `splits/` | dondurulmuş geliştirme ve nihai küme kimlikleri | evet |
| `data/bench_f/` | BENCH_F 1512 vaka girdileri ve seçim kayıtları | hayır (manifest) |
| `data/posebusters_v1/`, `data/prepared_pb1/`, `data/splits_kite/` | PoseBusters V1 ve KITE bölmeleri (kilitli kümeler dahil) | hayır (manifest) |
| `baselines/bench_f/` | rakiplerin (Vina, GNINA, H2, Boltz-2) dondurulmuş satırları, analizleri ve figürleri | analiz JSON'ları evet, satır tabloları hayır |
| `legacy_kite/` | KITE kodu ve belgelerinin salt okunur kopyası | evet |
| `literature/` | birincil kaynak PDF'leri | hayır |
| `third_party/` | Boltz-2 kaynak anlık görüntüsü (Görev 5) | hayır |
| `artifacts/` | deney çıktıları, `<UTC damga>_<ad>/` | hayır |

`MANIFEST_SHA256.tsv`: kopyalanan bütün dosyaların SHA256 değerleri; kökeni `KAYNAK.md`.

## Ortam

Windows 11, WSL 3.0.3, Ubuntu 24.04.5 LTS; i9-13900HX, RTX 4070 Laptop 8 GB, 64 GB RAM. Ortamlar `~/kite2_wsl/` altında (`AGENTS.md` bölüm "Ortam ve yürütme").

## Kaynaklar

- Passaro S ve ark. Boltz-2: Towards Accurate and Efficient Binding Affinity Prediction. bioRxiv 2025. doi:10.1101/2025.06.14.659707
- Buttenschoen M, Morris GM, Deane CM. PoseBusters. Chem Sci 2024.
