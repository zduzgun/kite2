# Boltz-2 satırlarının kilitli kümede KITE2 değerlendiricisiyle yeniden değerlendirilmesi (ön kayıt, 26.11.2026)

Kullanıcı kararı (26.11.2026): makalede yalnız KITE2, AutoDock Vina, GNINA ve Boltz-2 karşılaştırılır; Boltz-2 için BENCH_F'de koşulmuş veriler kullanılır; saklı Boltz-2 pozlarına PoseBusters yeniden koşulur.

Bu not, Boltz-2 sonuçları bu değerlendirme yoluyla okunmadan ÖNCE yazıldı. Yeni docking ve yeni Boltz-2 tahmini yoktur; GPU kullanılmaz.

## Girdi (salt okunur)

- Boltz-2 tahminleri: `../KITE/BENCH_F_KOMPLEKSLER/05_HAM_CIKTILAR/<PDB>/<tohum>/BOLTZ2/<PDB>_model_0.cif` (dondurulmuş BENCH_F Boltz-2 kolunun ham çıktısı, 3 tohum).
- Vaka listesi: `splits/holdout_ids.txt` (1284 vaka, 3852 görev). Tohumlar 20261201, 20261202, 20261203.
- Referans ve reseptör: `data/bench_f/inputs/<PDB>/` (`kristal_ligand.sdf`, `protein_kristal.pdb`, `reseptor_hazirlanmis.pdb`, `boltz_girdi.yaml`).

## Yöntem (değiştirilmeyecek)

1. Araç: `tools/boltz2_reeval.py` ve `tools/boltz_api_eval.py` mantığı (ADR-K2-12 ile geliştirme kümesinde kullanıldı), yeni değişiklik yok. Kayıt 24 fosfor sahte stereo kuralı açık (`KAYIT24 = True`).
2. Poz, kristal ligand ağır atomlarına 10 Å içindeki kristal cep Cα atomları üzerinden Kabsch ile kristal reseptör çerçevesine taşınır. Özdeş kopyalar arasındaki zincir permütasyonlarından en küçük RMSD veren seçilir (birincil, `sym`). Sabit tek eşleme (`fixed`) yalnız raporlanır.
3. RMSD: `kite2.eval.rmsd` ile aynı eşleme (graf, stereo, simetri, ağır atom, fit yok) ve fosfor kuralı.
4. PoseBusters 0.6.5, `dock` yapılandırması. Birincil: poz, hazırlanmış reseptöre (`reseptor_hazirlanmis.pdb`) karşı denetlenir; diğer kollarla aynı alıcı ve aynı karar kuralı. Duyarlılık: poz, Boltz-2'nin kendi tahmin ettiği proteine karşı denetlenir (dondurulmuş BENCH_F Boltz-2 kolunun amaçladığı tanım; orada mmCIF okunamadığı için 0 yazılmıştı).
5. Başarı: durum `ok`, RMSD ≤ 2,0 Å ve birincil PoseBusters geçerli. Hazırlık hatası, çalıştırılmayan (`E_NOT_RUN_BIG`), bellek yetersiz (`E_OOM`), eşlenemeyen ve eksik model görevleri başarısızdır ve paydada kalır. Vaka değeri üç tohumun ortalaması. Eşleşik bootstrap 10000 tekrar, tohum 20261004 (birincil analizle aynı).

## Karar vermez

Bu değerlendirme betimleyicidir. Ölçüt, eşik ve istatistik sonuca bakılarak değiştirilmez. KITE2 ile Boltz-2 farkı için üstünlük iddiası yalnız eşleşik aralık sıfırı dışındaysa yazılır. Boltz-2 görevleri BENCH_F'de ayrı bir koşu düzeninde yapılmıştır (girdi yaml dosyalarında MSA yolu vardır; örnek sayısı ve donanım ayrıntıları DESIGN_F kayıtlarından doğrulanıp makaleye yazılır, burada varsayılmaz). Boltz-2 farklı bir görev tanımıdır (reseptörü de tahmin eden cofolding); bu makalede açıkça yazılır.

## Doğrulama (okumadan önce tanımlandı)

- Kayıt 24 satırlarıyla (`baselines/bench_f/results/KAYIT24_SONRADAN_DUZELTME/rows_boltz2_kayit24.jsonl`) kesişim: her ortak `ok` görev için RMSD farkı raporlanır; sapmalar sayılır ve yazılır, sonuç ona göre değiştirilmez.
- Yalnız RMSD ≤ 2 Å başarı oranı arşivlenmiş Kayıt 24 oranıyla (kilitli kümede) yan yana verilir.
