# MareNostrum 5 ortamı (Plan 5)

Durum: TASLAK, 28.10.2026 (Plan 5 Görev 0). Hesap henüz açılmadı; tahsis dönemi 16.11.2026 ile 15.05.2027.
Proje kısaltması TURKITE2. Bu klasördeki betikler MN5'te hiç koşturulmadı.

İlgili kayıtlar: `docs/PLAN5_FINETUNE.md` (Görev 0 ve 3), ADR-K2-9 (MN5 onaylı ortam, koşullar),
`tools/truba/` (aynı düzenin TRUBA'da çalışan karşılığı; bu betikler ondan türetildi).

## Dosyalar

| Dosya | Ne yapar | Durum |
|---|---|---|
| `probe_mn5.sh` | İlk girişte bilinmeyenleri ölçer (salt okuma: dosya sistemi, kota, SLURM, modüller, GPU, dış ağ) | koşulmadı |
| `setup_mn5_env.sh` | `boltz_venv` karşılığını kurar, ağırlıkları SHA256 ile doğrular, hızlı yükleme önbelleğini üretir | koşulmadı |

Aktarım betiği (`sync_to_mn5.sh`) henüz yazılmadı; `tools/truba/sync_to_truba.sh` ile aynı işi yapacak
(kod ağacı, `SYNC.json` makbuzu ve dizüstü sürüm dökümü `env/laptop_boltz_freeze.txt`).

## Sıra

1. Hesap açılınca `probe_mn5.sh` koşulur, çıktısı `artifacts/<damga>_mn5_yoklama/` altına konur.
2. Aşağıdaki "Yoklama sonrası kararlar" doldurulur ve `setup_mn5_env.sh` başındaki üç değişken ayarlanır.
3. Kod aktarılır, `setup_mn5_env.sh` koşulur, `ORTAM.json` makbuzu projeye kopyalanır.
4. ACC'de kısa bir duman işi; ardından Plan 5 Görev 2 eğitim dumanı.

## Yoklama sonrası kararlar (hesap açılınca doldurulacak)

Bunların hiçbiri şu an doğrulanmamıştır; betikler bu belirsizliği varsayarak yazıldı.

| Soru | Neden önemli | Yanıt |
|---|---|---|
| `MN5ROOT` hangi dosya sistemi? | Ağır G/Ç ve 2 TB scratch kotası oraya yazılmalı (AGENTS.md disk düzeni) | |
| ACC GPU modeli, sürücü ve CUDA sürümü | CUDA 13 destekleniyorsa dizüstüyle aynı torch ve cuEquivariance çekirdekleri; desteklenmiyorsa CUDA 12 derlemesi ve `use_kernels=false` | |
| Giriş düğümünde dış ağ var mı? | Yoksa `OFFLINE=1`: tekerlekler ve ağırlıklar dizüstünde indirilip aktarılacak | |
| SLURM bölüm adları, QOS ve iş sınırları | İş betikleri ve kuyruk stratejisi | |
| Dosya sayısı kotası | TRUBA'da bu kotaya takılmıştık (yaklaşık 1 milyon dosya); eğitim havuzu çok sayıda küçük dosya üretir | |
| Modül sistemi ne sunuyor? | GCC (çekirdek derlemesi) ve varsa hazır CUDA | |

## Kurallar (ADR-K2-9)

- Kaynak kod, molekül girdileri ve sonuçlar yalnız bu hesaba ve depolamasına aktarılır; başka servise gitmez.
- Her koşuda GPU modeli, kod commit'i, ağırlık ve ortam SHA256'ları kayda geçer.
- Hız ölçümleri MN5'te yapılmaz; yalnız dizüstünde, başka iş eşzamanlı koşmazken.
- Plan 5 kuralı: eğitim MN5'te, bütün dev değerlendirmeleri dizüstünde.
- Yayınlarda çağrının teşekkür metni kullanılır (metin `../MN5_PROJECT/BASVURU/1_TR_BasvuruHakkindaGenelBilgiler_PilotErisim.pdf` içinde; depo dışıdır).
