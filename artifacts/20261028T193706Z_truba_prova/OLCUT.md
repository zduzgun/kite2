# MN5 öncesi TRUBA provası: plan ve önceden yazılmış ölçüt (28.10.2026, koşudan önce)

Kullanıcı onayı: "TRUBA provası" seçeneği ve VPN bağlantısı (28.10.2026). Plan 5 Görev 0: "MN5 hesabı açılana kadar
TRUBA'da deneme". Dev'e bakılmaz; kilitli küme açılmaz. TRUBA kuralı: GPU işleri debug kuyruğuna (akya ve barbun en çok 4'er).

## Kimlikler (bu klasör; tohum 20261129, numpy permütasyonu)

- `ids_laptop20.txt`: dizüstündeki 20 vakalık gövde önbelleğinin kimlikleri (çapraz denetim için).
- `ids_val20.txt`: `val_ids_ok2.txt`'ten 20 kimlik (seçim adımı denemesi).
- `ids_prova.txt`: bu ikisi ve `train_ids_ok2.txt`'ten 100 kimlik, toplam 140.

## İşler

1. `tools/truba/ft_prova.slurm` (debug, akya-cuda, 1 V100): vakaları açma, gövde önbelleği (çekirdeksiz), çokluk 32 ile 200
   adımlık eğitim (EMA GPU'da, kontrol noktası her 100 adımda), `ft_eval.py` doğrulama diliminde.
2. `tools/mn5/ft_pilot_array.slurm` aynen (dizi öğesi 0: T1, lr 1e-4, EMA açık; dondurulmuş protokolden), kısa adım sayısı ve
   `LIMIT_MIN=2`: süre sınırında kontrol noktası, çıkış 75, kendini yeniden kuyruğa alma ve `--resume` ile tamamlama.

## Önceden yazılmış ölçütler

- **Gövde önbelleği çapraz denetimi (B3 ölçütünün provası; `tools/ft_cache.py` `CROSS_SIGMA_REL_TOL` = 0,05):** TRUBA
  önbelleği (çekirdeksiz, V100) ile dizüstü çekirdeksiz önbelleği aynı 20 vakada. Dizüstünde aynı ağırlık (taban), aynı
  gürültü (`ft_eval.py`, 4 sigma, 8 örnek, tohum 20261201) ile iki önbellek ölçülür; her sigmada atom başına RMS hatanın
  bağıl farkı en çok %5 ise geçer. Tensör farkları yalnız betimleyicidir. Ek bilgi (karar değil): dizüstü çekirdekli ile
  çekirdeksiz önbellek arasındaki aynı ölçü (çekirdek etkisi). Geçmezse MN5'e geçmeden önce neden araştırılır; plan durmaz,
  çünkü dev değerlendirmeleri zaten dizüstünde yapılır ve önbellek yalnız eğitim girdisidir.
- **Maliyet:** ölçüt yok, ölçümdür (adım süresi ortancası, tepe bellek, kontrol noktası yazımı). V100 ile H100 arasındaki fark
  nedeniyle MN5 bütçesine yalnız kaba üst sınır olarak taşınır; pilot adım sayısı MN5'teki 200 adımlık ölçümden gelir
  (ADR-K2-17).
- **Kesip sürdürme:** öğe en az bir kez 75 ile çıkıp yeniden kuyruğa alınmalı ve `--resume` ile istenen adıma ulaşmalı;
  `resumed_at` boş olmamalı. Dizüstündeki gibi bit eşitliği burada aranmaz.
