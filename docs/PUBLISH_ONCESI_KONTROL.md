# Yayımlamadan önce kullanıcıdan beklenen kontroller

Hatırlatma notu (26.11.2026, kullanıcı isteği). Zenodo taslağı yayımlanmadan, depo herkese açılmadan ve makale gönderilmeden önce bu liste gözden geçirilir. Bu belge yalnız depoda durur, Zenodo paketine girmez. Bir madde bitince buradaki durum güncellenir ve `docs/STATE.md` içine yazılır.

Taslak: https://zenodo.org/uploads/24539731 (durum `draft`, DOI yok). Taslaktaki dosyalar: ana zip `kite2_supporting_data_v1.0.0.zip` (MD5 d31503b3bdcbc66d1c9726ff13765f74, 214 dosya) ve ham çıktı zip'i `kite2_locked_set_raw_outputs_v1.0.0.zip` (MD5 ed544c8e26a578d90147a065a0718410). Lisanslar: `cc-by-4.0` ve `apache-2.0`.

| # | Madde | Kim | Neden ve ne yapılır | Durum |
|---|---|---|---|---|
| 1 | **Kurum denetimi**: TTO, SMK 121, kurum fikri mülkiyet politikası, varsa fon koşulları | Kullanıcı | Kayıt yayımlanınca Apache-2.0 ve CC BY 4.0 hakları geri alınamaz. Depo da herkese açılmadan önce aynı denetim gerekir. Telif satırı "Zekeriya Düzgün" (kullanıcı kararı 09.10.2026, eski projede) KITE2 için de uygun mu, o da buradan teyit edilir. Kaynak: ADR-K2-30, ADR-K2-31, `legacy_kite/docs/DESIGN_D_PACKAGE.md` bölüm 4. | Açık |
| 2 | **DOI yer tutucusu** | Kullanıcı | Yayımlanınca kayıttaki dosyalar değişmez. Paket README'sindeki "DOI of this record" ve "How to cite" satırları ile paketin içindeki Ek Bilgi PDF'sinin S11'i "[to be assigned]" olarak kalır. İki yol: (a) yayımlamadan önce DOI'yi ayırmak (Zenodo'da "No, I need one"), sonra S11, README ve zip'i güncelleyip yeniden yüklemek; (b) yer tutucuyla yayımlayıp DOI'yi makalede ve yeni sürümde vermek. DOI ayırmak kullanıcı işidir. | Açık, karar bekliyor |
| 3 | **Dondurulmuş kayıtlardaki adlar** | Kullanıcı | Pakete giren sekiz dondurulmuş kayıt dosyasında "apex" ya da "kite3" adı geçiyor (dosya listesi: STATE ek 8), dondurulmuş raporlarda KITE-Judge ve KITE-GA adları var. Dondurma kaydına bağlı oldukları için değiştirilmedi. Yayımlamadan önce "olduğu gibi mi, temizlensin mi" karar verilir. | Açık, karar bekliyor |
| 4 | **Hedef dergi ve makale başlığı** | Kullanıcı | Başlık, biçim ve Veri ve Kod Erişilebilirliği ifadesi derginin yönergesine göre ayarlanır. | Açık |
| 5 | **GNINA süresi** | Kullanıcı | Makale eski ölçümü (25,7 s, `baselines/fair_timing_v2`) kullanıyor. STATE 21.10.2026 kaydı yeni ölçümün (22,5 s, `artifacts/20261021T002620Z_e3_gnina`) kullanılacağını söylüyor. "GNINA daha hızlı" sonucu ikisinde de aynı; hangi sayının yazılacağı karar bekliyor. | Açık |
| 6 | **Yeni şekil ve tabloların incelenmesi** | Kullanıcı | Şekil 2, Şekil 3, Tablo 1 ve Boltz-2 yorumu (PoseBusters farkı, `E_MAPPING` payı) kullanıcı tarafından henüz incelenmedi. | Açık |
| 7 | **Publish** | Kullanıcı | Taslağı yayımlayan düğme kullanıcıdadır. Claude yayımlamaz ve DOI ayırmaz. Basmadan önce sunucudaki taslakta yukarıdaki iki MD5 ve iki lisans bir kez daha okunur. | Bekliyor |

## Kaynaklar

- Karar kayıtları: `docs/decisions/DECISIONS.md` ADR-K2-27 (Zenodo ve CC BY 4.0), ADR-K2-30 (depo Apache-2.0), ADR-K2-31 (Zenodo kaydına Apache-2.0).
- Durum kayıtları: `docs/STATE.md` ek 8, ek 11, ek 13, ek 14.
- Paket: `artifacts/20261126T1712Z_zenodo_v5_apache/` (`kayit_belgeleri/LICENSE.md`, `NOTICE`, `zenodo_metadata.json`).
