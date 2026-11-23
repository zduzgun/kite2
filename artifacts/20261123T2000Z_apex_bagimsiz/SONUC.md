# Apex F_Bench birinci poz başarısı: bağımsız yeniden hesap (23.11.2026)

Soru (kullanıcı): "apex skoru hatalı mı? Sen de F_Bench için bağımsız hesaplar mısın? GPT, best-1 RMSD 2 altı için %65 başarı demişti."
Yöntem: Apex'in (KITE3 + QVina2 + GNINA + KITE-GA dört motorlu arşiv) teslim edilmiş sonuç arşivlerinden her vakanın birinci pozu (`poses.sdf` blok 0) okundu ve KITE2'nin değerlendiricisiyle (`kite2.eval.mapped_rmsd`, `PBChecker`) BENCH_F'in kristal ligandına ve hazırlanmış reseptörüne karşı yeniden ölçüldü. KITE3'ün RMSD'si, rapor sayıları ve `per-case.csv` hesaba katılmadı; yalnız sonradan karşılaştırıldı. Betik `apex_bagimsiz.py`, ham sonuç `apex_top1_bagimsiz.json`. Yeni docking ve GPU yok; KITE2 hiçbir F_Bench vakasında koşulmadı.

## Sonuç: Apex skoru hatalı değil; %65 doğru

| Küme | N | Top1 ≤ 2 Å | Top1 ≤ 2 Å ve PB |
|---|---:|---:|---:|
| Tüm destekli panel | 1396 | 914 (%65,5) | 870 (%62,3) |
| İlk 300 (KITE3'ün mod seçimi kümesi) | 300 | 200 (%66,7) | 185 (%61,7) |
| Kalan 1096 | 1096 | 714 (%65,1) | 685 (%62,5) |
| KITE2 dev kesişimi | 213 | 138 (%64,8) | 131 (%61,5) |
| KITE2 holdout kesişimi | 1183 | 776 (%65,6) | 739 (%62,5) |

- **KITE3'ün kendi tablosuyla karşılaştırma:** KITE3 915 ve 871 diyor. 1395 vakada ağır atom RMSD farkı ortanca 0,00003 Å, en büyük 0,0000 Å (4 haneli yazımda); ≤ 2 Å kararı uyuşmayan vaka 0, PB uyuşmayan 0. Tek fark: 9gic için KITE2 değerlendiricisi atom eşlemesi yapamadı (`E_MAPPING`, AGENTS kuralıyla başarısız sayıldı); KITE3 aynı vaka için 0,68 Å ve PB geçerli diyor. Bu vaka sayılsaydı bağımsız toplam 915 ve 871 olurdu, yani KITE3'le birebir.
- **%65 hangi tanım?** Yalnız RMSD ≤ 2 Å (PB'siz). PB'li tanım %62. GPT'nin "%65" rakamı Top1 RMSD sütunudur; önceki bakışta verdiğim "131/213 (%61,5)" aynı Apex'in PB'li hali (PB'siz 138/213 = %64,8).
- **Payda:** %65,5 yalnız KITE3'ün girdisinin hazırlanabildiği 1396 vaka üzerinde. F_Bench'in 1478'lik birincil kümesinde (hazırlanamayanlar başarısız) %61,8 ve PB'li %58,9; 1512 hedefin tamamında %60,4 ve PB'li %57,5.

## Sınırlar

Bu, aynı arşivdeki aynı pozların bağımsız ölçümüdür; Apex'i yeniden koşmadı (poz üretimi bağımsız doğrulanmadı). KITE3'ün raporu ilk 300 vakanın mod seçimine katıldığını belirtir (bağımsız dış test değil); kalan 1096'da oran aynı (%65,1) olduğundan etki görünmüyor. Apex ve KITE2 farklı hazırlık hatları kullandı (KITE3'te 116 hedef hazırlanamadı).
