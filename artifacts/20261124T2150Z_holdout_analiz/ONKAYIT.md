# Nihai küme (holdout) tek seferlik analiz: ön kayıt (24.11.2026, sonuçlara bakmadan)

Bu belge analizden ÖNCE yazıldı. Motor `kite2_v1` dondurulmuştur (ADR-K2-24, etiket `kite2-v1-final-freeze`, `artifacts/20261123T1900Z_final_freeze/donmus_protokol/protocol_freeze_final.json`). MN5 koşusu 3852/3852 görev bitti; çıktılar dizüstüne çekildi ve SHA256 ile doğrulandı (11531 dosya, `sha256sum -c` çıkış 0). Hiçbir poz, RMSD ya da PB sonucu henüz okunmadı.

## Karar kuralı (değişmez)

- Birincil: G_DOGRULUK. KITE2 eksi Vina, başarı (RMSD <= 2,0 Å ve PoseBusters geçerli), vaka değeri üç tohumun ortalaması, 1284 vaka eşleşik fark, bootstrap 10000 tekrar, tohum 20261004, yüzde 2,5 ve 97,5 yüzdelik. Alt sınır > 0 ise geçer. Aksi halde "ayırt edilemedi" yazılır; üstünlük iddiası yalnız geçerse.
- Başarısız, çöken, eşlenemeyen ya da girdisi olmayan görev (303 görev, 101 vaka) başarısız sayılır ve paydada kalır.
- Hesap yalnız dondurulmuş koddur: `tools/pilot_report.py` (`summarize`), `kite2.eval.kite2_rows.evaluate`, `kite2.eval.compare`, `kite2.eval.pb`, `kite2.eval.rmsd`. Yeni kod yalnız birleştirme, paralelleştirme ve yazım içindir; ölçüt ve istatistik değişmez.
- G-HIZ bu adımda ölçülmez (dizüstü, ayrı koşu). H100 süreleri yalnız betimleyicidir.

## İkincil (karar vermez, önceden bildirilmiş)

- S1: üç GNINA CNN seçimi C1, C2, C3 (dondurulmuş betikler `cnn_sec.py`, `dev100_cnn_puanla.py`, `dev100_rafine.py`; Apex ikilisi dondurulmuş SHA256). Her tohum için ayrı çağrılır (betik değişmez).
- S2: ilk 10 pozda ilk PB geçerli poz (hiçbiri yoksa kayıt 0 kalır).
- Ek betimleyici dökümler (karar vermez): katman kırılımı, girdisi olan vakalarla sınırlı oran, Vina dışı rakiplerle eşleşik fark.

## Sıra (S1 seçimleri RMSD ve PB okunmadan dondurulur)

1. Dondurulmuş dosya SHA256 denetimi (`frozen_sha256`, `secondary_scripts_sha256`, `apex_binary_sha256`).
2. Bütünlük: 1284 vaka x 3 tohum = 3852 görev, kopya ve eksik yok, `result.json` ile `rows_*.jsonl` durumları tutarlı.
3. S1 puanlama (Apex ikilisi, her tohum ayrı), `cnn_sec.py` seçimleri, `secimler.json` SHA256'sı dondurulur. Bu adımlarda kristal ligand, RMSD, PB OKUNMAZ.
4. S1 iyileştirme (`dev100_rafine.py`, seçilen kayıt 0 değilse).
5. Birincil değerlendirme (dondurulmuş `evaluate`, `summarize`).
6. Havuz değerlendirmesi: S1 ve S2.

## Tek seferlik kuralı

Kod hatası (çökme, yol) dışında analiz yeniden koşulmaz. Hata olursa nedeni ve düzeltmesi bu klasörde `HATA_KAYDI.md` içine yazılır ve ölçüt ya da girdi değiştirilmez. Sonuç yönü hiçbir zaman gerekçe olarak kullanılmaz.
