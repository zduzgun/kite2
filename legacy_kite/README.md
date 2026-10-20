# KITE

**K**absch-fitted **I**sland **T**orsion **E**volution: GOLD (Jones ve ark. 1997) tipi H-bağı eşlemeli genetik algoritma ve PLANTS-ChemPLP (Korb ve ark. 2009) skoru üzerine sıfırdan yazılan, özel (yayımlanmamış) bir protein-ligand docking motoru. Sahibi: Zekeriya Düzgün (Giresun Üniversitesi).

Hedef: (1) AutoDock Vina'yı tamamlayan motor: tek başına Vina'ya yakın, Vina'nın kaçırdığı vakaları yakalayan, önceden tanımlı uzlaşı kuralıyla top-1 başarısını artıran; (2) GOLD/iGEMDOCK yöntem ailesinin açık, yeniden üretilebilir, belgelenmiş uygulaması. Studio (grafik arayüz) en son aşamadır.

KITE, kapatılan LIPDock projesinin (`../LIPDOCK`) bilimsel altyapısını devralır ama onun motor koduna bağlı değildir. Neden kapatıldığı ve neler öğrenildiği: `docs/HISTORY_LIPDOCK.md`.

## Önce okunacaklar

1. `AGENTS.md` (çalışma kuralları)
2. `docs/STATE.md` (güncel durum ve sıradaki adım)
3. `docs/DESIGN.md` (tasarım ve kapılar)
4. `docs/PLAN1_SCORE_K0.md` (yürürlükteki uygulama planı)
5. `docs/decisions/DECISIONS.md`

## Klasörler

| Klasör | İçerik | Git |
|---|---|---|
| `src/kitedock/` | Motor kodu | evet |
| `tests/` | pytest testleri | evet |
| `tools/` | Ölçüm ve koşu araçları, `tools/wsl/` kurulum betikleri | evet |
| `docs/` | Durum, tasarım, plan, kararlar; `docs/legacy_source/` LIPDock'tan dondurulmuş özgün belgeler | evet |
| `data/posebusters_v1/` | PoseBusters V1 kaynak kaydı, `test_ids.txt` (222, kilitli), `dev_ids.txt` (186) | id listeleri evet, zip hayır |
| `data/prepared_pb1/` | 408 hazırlanmış vaka: `cases/<id>/{receptor.pdbqt, query.pdbqt, query.sdf, reference_ligand.sdf, result.json}` ve `cases.json` | hayır (manifestle izlenir) |
| `baselines/pb2_compare/` | Eşit koşul karşılaştırması (R04-PB2): analiz dosyaları ve ham pozlar (`runs_<motor>.tar.gz`) | analizler evet, arşivler hayır |
| `baselines/r05_dev_pool/` | Dev kümesi Vina havuzu (3 tohum x 20 poz): `r05_pool.tar.gz` ve analizler | analizler evet, arşiv hayır |
| `literature/` | Birincil kaynak PDF'leri | hayır |
| `third_party/qvina2/` | QuickVina 2.1 ikilisi | hayır |
| `legacy_reference/` | LIPDock araçlarının salt okunur kopyaları (çalıştırılmaz; yalnız başvuru) | evet |
| `artifacts/` | Yeni deney çıktıları, `<UTC damga>_<ad>/` | hayır |

`MANIFEST_SHA256.json`: kopyalanan tüm veri, arşiv ve PDF'lerin SHA256 değerleri ve kökenleri. Veri değiştirilmez; şüphede manifestle doğrulanır.

## Ortam

- Platform: Windows 11 + WSL2 Ubuntu 24.04. Proje yolu WSL'de `/mnt/c/Users/Zekeriya/YandexDisk/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE`.
- Python ortamı: `~/kite_wsl/venv` (Python 3.13.15), `tools/wsl/setup_kite_wsl.sh` ile kurulur (Plan 1, Görev 1).
- Karşılaştırıcılar: Vina 1.2.7 ve GNINA 1.3 `~/lipdock_wsl/bin/` altında (LIPDock döneminde kuruldu, SHA256 değerleri `baselines/pb2_compare/protocol_freeze.json` içinde). QuickVina 2.1 `third_party/qvina2/`.
- YandexDisk üzerinden dosya erişimi yavaştır (dosya başına onlarca ila yüzlerce ms). Ağır koşular girdileri `~/kite_wsl/work/` altına çıkarır, önbellekleri `~/kite_wsl/cache/` altında tutar; projeye yalnız sonuç özetleri yazılır.

## Kaynaklar

- Jones G, Willett P, Glen RC, Leach AR, Taylor R. J Mol Biol 1997;267:727-48. doi:10.1006/jmbi.1996.0897 (`literature/jones1997_gold_jmb.pdf`)
- Korb O, Stützle T, Exner TE. J Chem Inf Model 2009;49:84-96. doi:10.1021/ci800298z (`literature/korb2009_chemplp_jcim.pdf`, Ek Bilgi `literature/korb2009_chemplp_SI.pdf`)
- Yang JM, Chen CC. Proteins 2004;55:288-304. doi:10.1002/prot.20035 (GEMDOCK; PDF henüz yok)
- Buttenschoen M, Morris GM, Deane CM. PoseBusters. Chem Sci 2024 (veri seti; Zenodo 8278563)
