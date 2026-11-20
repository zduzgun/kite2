# Bu deneme geçersiz: altyapı hatası (20.11.2026)

192 vakanın tamamı model yüklenirken `E_WEIGHT_CACHE: değişmiş state_dict.pt` ile düştü (rc 5, vaka başına 6-12 sn); hiçbir vakada çıkarım
çalışmadı, dev başarı bilgisi üretilmedi. `pilot_report.py` ve `ft_pilot_gate.py check` çalıştırılmadı; koşu elle durduruldu.
Neden: aktarımda dosya değişiklik zamanları nanosaniye duyarlığını yitirdi, motor `check_weight_cache` boyut ve `mtime_ns`'yi makbuzla karşılaştırıyor.
Düzeltme: yalnız mtime makbuzdaki değere ayarlandı; `state_dict.pt` içeriği değişmedi (SHA256 ADR-K2-19 ile aynı).
Yeniden koşu yeni klasörde yapılır ve aynı planlı bakış 1'dir (sayaç 1/12 olarak kalır). Bu klasör silinmez.
