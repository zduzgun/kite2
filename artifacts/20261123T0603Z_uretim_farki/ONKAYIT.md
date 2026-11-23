# Üretim farkı tanısı: KITE2 örneklerinde doğru poz neden çoğu vakada yok? Ön kayıt (23.11.2026)

Bu belge analizler çalıştırılmadan ÖNCE yazıldı ve itildi. Kullanıcı kararı: "Üretim farkına bak".
Tanı çalışmasıdır; yeni kural ya da aday yoktur. Yeni docking, GPU ve indirme yok; yalnız kayıtlı sonuçlar okunur. Kural, eşik, aday ve dev bakış sayacı (1/12) değişmez; holdout vakalarına dokunulmaz; KITE3 klasörleri salt okunur.

## Soru ve arka plan

`kite2_v1` her vakada 10 difüzyon örneği üretir (ChemPLP ile cilalanıp çevrilir, örnek başına bir poz saklanır). Önceki ölçümler (22.10.2026 dev kapısı tanısı, 22.11.2026 seçim farkı çalışmaları): 213 girdili dev vakasında tohum başına ≤ 2 Å poz içeren vaka 140 / 138 / 133 (%62-66); ham Boltz örneklerinde (seçim ve cila öncesi, tohum 1) ≤ 2 Å kahin 0,657; başarısız seçilen birinci pozun sınıfı: yanlış yönelim 48, yanlış konformer 35, yanlış yer 11, geçerli örnek yok 4. Soru: "Üretim farkı" nedir ve ne kadar kapanabilir?

- Apex havuzunda ≤ 2 Å poz 189/213 (%88,7); Apex ile KITE2'nin birleşik kapsamı 194-196/213.
- "Üretim farkı": hiçbir örneğin ≤ 2 Å olmadığı vakalar; sıralama ya da seçimle düzelmez.

## Veri (salt okunur)

- KITE2 dev kapısı koşuları (3 tohum, 228 vaka): poz başına RMSD ve PB `artifacts/20261022T122838Z_pool_ceiling_kite2_v1/result/poses_eval.jsonl`; `poses.sdf` koordinatları WSL iş dizinlerinde.
- Ham Boltz örnekleri (tohum 1, 213 girdili vaka): `artifacts/20261022T065252Z_dev_gate_kite2_v1/diag_s20261201/diag_rows.jsonl` (örnek başına kristale RMSD, güven skorları).
- Katman, durum: `report_s20261201/rows_kite2_v1.tsv`; ligand büyüklüğü: kristal ligandın ağır atom sayısı; burulma sayısı: Apex `panel.json`.
- Apex kapsamı: `artifacts/20261122T1803Z_apex_secim_farki/havuz.json.gz`.
- Panel: KITE2 dev 228'in girdisi olan vakaları (Apex karşılaştırmasında Apex kaydı olan 213).

## Analizler (sonuca bakmadan sabit; hepsi betimleyici)

- **G1 kapsam eğrisi:** ≤ 2 Å poz içeren vaka oranı, örnek sayısına göre. (a) Ham örnekler (tohum 1): rastgele k örnek için beklenen kapsam, k = 1...10 (kombinatoryal olasılık). (b) Cilalı havuz: tek tohum (10 poz), iki tohumun birleşimi (üç çift ortalaması, 20 poz) ve üç tohumun birleşimi (30 poz). Soru: örnek sayısı 3 kat artınca kapsam ne kadar artıyor?
- **G2 kalıcı başarısızlık:** 30 cilalı pozdan hiçbiri ≤ 2 Å olmayan vaka sayısı ve en iyi RMSD dağılımı (2-3 Å yakın ıska, 3-5 Å, ≥ 5 Å); ham örnek ile cilalı havuz arasındaki kapsam uyuşmazlığı (ham ≤ 2 Å ama cilalıda yok ve tersi, tohum 1).
- **G3 kalıcı başarısızlıkların özellikleri:** katman (similar, known_target_new_ligand, new_target), ligand ağır atom sayısı, burulma sayısı; Apex havuzunun bu vakalardaki kapsamı.
- **G4 örnek çeşitliliği:** her vaka ve tohum için 10 cilalı pozun 2 Å'da açgözlü kümelenmesi (ağır atom, simetri düzeltmesiz RMSD, ortak koordinat çerçevesi): küme sayısı dağılımı; küme sayısı ile kapsam ilişkisi; doğru pozun bulunduğu vakalarda isabet oranı (poz başına doğru oran).
- **G5 ikisinin de kapsamadığı vakalar:** Apex havuzunda ve KITE2 üç tohum birleşiminde ≤ 2 Å poz olmayan vaka sayısı, listesi ve özellikleri.

## Yorum kuralı (önceden)

- Bu çalışma yalnız boşluğun boyutunu ve türünü gösterir; hiçbir kural ya da aday benimsenmez.
- "Daha çok örnek yardımcı olur" ancak üç tohum birleşimi (30 poz) tek tohuma göre kapsamı ≥ 5 puan artırıyorsa yazılır; daha azsa "örnek sayısı artırmak sınırlı".
- "Çeşitlilik sorunu" yorumu ancak ortanca küme sayısı 4'ün altındaysa ya da kalıcı başarısızlıkların çoğunda (≥ %50) cilalı havuz ≤ 3 kümeye çöküyorsa yazılır.
- Sonraki üretim deneyi (örnekleme ayarı, GPU) bu çalışmanın konusu değildir; yalnız bulgulara dayanan öneri olarak sunulur ve ayrı ön kayıt ister.

## Sınırlar (baştan)

- Dev paneli; tek KITE2 yapılandırması (`kite2_v1`), üç örnekleme tohumu (bağımsız örnek değil, ama farklı örnekler); ham örnek verisi yalnız tohum 1 için.
- Cilalı havuz örnek başına yalnız en iyi ChemPLP adayını tutar (alt sınır); G1(b) cilalı havuza göre ölçülür.
- Küme sayısı simetri düzeltmesiz RMSD ile hesaplanır (simetrik ligandlarda küme sayısı fazla çıkabilir; tutucu yönde).
- Dev paneli üzerinde tanı; üstünlük iddiası yazılmaz.

Maliyet: yalnız CPU, dakikalar.
