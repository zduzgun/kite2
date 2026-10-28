# A3 sınaması: ilk deneme durduruldu (28.10.2026, 18:07 UTC)

`kanit/kosu.sh` ilk koşusu (A, EMA açık, GPU'da) 1. adımdan sonra 4 dakika ilerlemedi (`kanit/A.log`). O anda GPU belleği
7.842 / 8.188 MiB, kullanım %100, güç 28 W (bu GPU yük altında çok daha fazla çeker). Görev 2'deki 46 dakikalık açıklanamayan
duraklamanın tablosuyla aynı (o koşu da EMA açıktı: %96 bellek, %100 kullanımda 29,6 W). Yorum (bu noktada kanıtlanmadı): EMA
kopyası (279,6 M parametre fp32, 1,1 GB) ile ayrılmış bellek sınırı aşılıyor ve Windows sürücüsü taşan kısmı paylaşımlı sistem
belleğine koyuyor; hata vermek yerine çok yavaşlıyor.

Süreçler elle durduruldu (`pkill`); ağırlık yazılmadı, hiçbir sonuç kullanılmadı. Sınama, EMA kopyası CPU'da tutularak
(`--ema-device cpu`) yeni klasörde yeniden koşuldu. Bu klasör kayıt için saklanır.
