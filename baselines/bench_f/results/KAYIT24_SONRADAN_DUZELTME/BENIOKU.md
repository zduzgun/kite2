# Kayıt 24: sonradan düzeltme (ayrı etiketli)

Bu klasördeki sonuçlar dondurulmuş aşama B sonucunu **değiştirmez**; sonuçlar görüldükten sonra bulunan iki değerlendirme hatasının düzeltilmiş halidir (DESIGN_F kayıt 24).

1. Boltz-2: dizisi özdeş protein zincirleri arasında bütün permütasyonlar denenir, en küçük RMSD alınır (homodimerin eşdeğer cebi başarı sayılır; aynı zincirdeki başka bölge sayılmaz).
2. Bütün kollar: dört bağlı fosfordaki stereo etiketi RMSD eşlemesinden önce iki tarafta da kaldırılır.

Girdi: kayıt 23 yeniden koşusu (özgünle bayt aynı). Kod: `tools/bench_f/f3_record24.py`. Docking kollarında hiçbir satır değişmedi; Boltz-2'de 691 E_MAPPING görevi değerlendirilebilir oldu, 440 görevde RMSD permütasyonla küçüldü.

| | Dondurulmuş | Kayıt 24 |
|---|---|---|
| P3 birincil (1478): H2 / Boltz-2 | 50,0 / 31,5 | 50,0 / 48,8 |
| Fark (GA95) | +18,5 (+15,7; +21,3) "geçer" | +1,2 (−1,6; +4,1) "ayırt edilemez" |
| P3 duyarlılık (1512): fark | +19,3 | +2,4 (−0,3; +5,2) "ayırt edilemez" |
