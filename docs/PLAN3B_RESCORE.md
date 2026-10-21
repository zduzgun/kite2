# KITE2 Plan 3B: kendi fiziksel puanla yeniden sıralama, yönelim araması ve hız

Tarih: 21.10.2026. Durum: kullanıcı onayıyla yürürlükte ("evet, onaylıyorum, tüm görevleri tamamla", 21.10.2026).
Dayanak: Plan 3 Görev 4 aşama 1 ve tavan deneyi (`docs/STATE.md` 21.10.2026 kayıtları); Antigravity analiz ve
literatür notları (`artifacts/20261021T164830Z_antigravity_analiz`, ADR-K2-7).

## Neden

- Cep koşullandırması ve 15 örnekle (`s3_phys_pocket_n15`) 60 vakalık ayar kümesinde "≤ 2 Å ve PB" 0,467 (Vina
  0,517; fark -0,05 [-0,217, 0,117]). Süzgeçten geçen örnekler arasında en iyisini seçme tavanı ≤ 2 Å 0,625; aynı
  56 vakada Vina 0,571. Boltz güven puanı tavanın 0,125 altında kalıyor.
- 5 örnekte "doğru cep, yanlış yönelim" olan 18 vakanın 9'unda 15 örnek arasında doğru yönelimli bir örnek var;
  güven puanı bunların 3'ünü seçiyor. Yanlış yönelimlerin 12/18'i 140 ile 175 derece arası ters dönme (yarısı uçtan
  uca, yarısı uzun eksen etrafında); bu vakalarda kristal ligandın polar teması az (10/18'inde en çok 3) ve cepte
  metal sık (5/18). Vina bu 18 vakanın 12'sini çözüyor (Antigravity `yonelim_ozet.md`).
- Süre: 15 örnekte görev başına ortanca 60 s; hız kapısı < 30 s.

## Kısıtlar

- Plan 1, 2 ve 3 kısıtları aynen; ara kapı ve eşikleri dondurulmuş (ADR-K2-6), değişmez. Yalnız dev vakaları.
- Vina ve GNINA gömülmez. Puan, Korb 2009 (ChemPLP, `literature/` altında) yayımlanmış tarifinin KITE projesinde
  sıfırdan yazılmış uygulamasıdır (`legacy_kite/src/kitedock`: `fastexact.ExactFastScorer`, `fastlocal`, ilgili
  tipleme ve parametre modülleri). Bu kod KITE2'ye kopyalanır (`src/kite2/score/`), kökeni `KAYNAK.md`'ye ve dosya
  başlıklarına yazılır; `legacy_kite/` salt okunur kalır. Yeni paket yok (numba 0.61.0 boltz_venv'de Boltz
  bağımlılığı olarak kurulu).
- Aşırı uyumu sınırlamak için ayar kümesinde yalnız önceden yazılmış az sayıda seçenek karşılaştırılır (aşağıda);
  seçilen ayar Görev 5'te 228 dev vakada üç tohumla doğrulanır (dev kapısı aynen).

## Görevler

### Görev 1: ChemPLP'nin KITE2'ye taşınması
- `legacy_kite` ChemPLP kesin puanlayıcısı ve gerektirdiği modüller `src/kite2/score/` altına kopyalanır; yalnız içe
  aktarma yolları ve KITE2 reseptör girdisi (`reseptor_hazirlanmis.pdb`) için uyum katmanı değişir, her değişiklik
  `# KITE2:` ile işaretlenir.
- Test: KITE'nin kendi testlerinden puan eşdeğerliği (aynı girdide KITE ile KITE2 puanı aynı); 3 dev vakasında
  kristal pozun puanı, aynı vakadaki rastgele döndürülmüş pozlardan iyi (duman; yalnız teknik).

### Görev 2: Çevrimdışı yeniden sıralama çalışması (GPU yok)
- Girdi: tavan deneyinin mevcut pozları (`s3_phys_pocket_n15`, `poses.sdf` içinde süzgeçten geçen bütün örnekler).
- Önceden yazılmış seçenekler (yalnız bunlar):
  - R0: Boltz güven puanı (bugünkü);
  - R1: ChemPLP kesin puan;
  - R2: ChemPLP, kısa yerel Nelder-Mead cilasından sonra (rijit + burulma, KITE `fastlocal`, sabit değerlendirme
    bütçesi);
  - R3: R2 ile güven puanının sıra ortalaması.
- Ölçüt: top-1 ≤ 2 Å ve "≤ 2 Å ve PB" (PB cilalı poz üzerinde), 56 vaka; tavan ve R0 ile karşılaştırma, eşleşik
  bootstrap. Süre: poz başına puan ve cila süresi.
- Çıktı: `artifacts/<damga>_rescore_offline/`.

### Görev 3: Ters çevirme adayları
- Her örnek için ana eksenler etrafında 180 derece döndürülmüş 3 aday üretilir (Antigravity Hipotez 1), Görev 2'nin
  cilasıyla iyileştirilir, Görev 2'de seçilen puanla sıralanır. Çevrimdışı, aynı ölçütler; tavan ve top-1 değişimi
  ile `ok_2A` vakalarında bozulma sayısı ayrıca raporlanır.

### Görev 4: Motora bağlama
- `EngineConfig.rank_by` yeni değerleri (seçilenler) ve `EngineConfig.flip_candidates` (bool); sıralama sonrası
  süzgeç ve PB'ye yakın denetimler aynen. Testler: birim (puanlayıcı ve aday üretimi), GPU duman, belirlenimcilik
  (aynı tohumla `poses.sdf` bayt olarak aynı).

### Görev 5: Hız
- Seçilen sıralamayla 60 vakada en çok 4 önceden yazılmış ayar: örnek sayısı 10 ve 15; adım sayısı 100 ve 50;
  cuEquivariance çekirdekleri açık. Seçim DESIGN bölüm 5 kuralıyla (ortanca < 30 s içinde en yüksek başarı).
- 30 s'nin altında hiçbir ayar Vina'nın ayar kümesi oranına yaklaşmıyorsa durulur ve doğruluk ile süre dengesi
  kullanıcıya getirilir (hız kapısı dondurulmuş; değiştirilmez).

### Görev 6: Plan 3 Görev 5'e dönüş
- Seçilen ayar `configs/kite2_v1.json`; 228 dev vakası, tohumlar 20261201/02/03; `tools/dev_gate.py check`.

## Uygulama notları ve sapmalar

- Sapma 1 (Görev 2 ilk koşusu, `artifacts/*_rescore_offline_s3_phys_pocket_n15` ilk klasör): cilalı seçimlerde
  (R2, F2) PB geçerliliği 0,95'ten 0,80 ile 0,82'ye düştü; PB hatalarının hepsi `minimum_distance_to_protein`
  (ChemPLP apolar temaslarda protein H atomlarını görmüyor). Önceden sabitlenmiş listeye iki seçenek eklendi: R2c ve
  F2c, yani R2 ve F2 seçimine motorun mevcut çakışma gidericisi (Plan 3 Görev 2, `refine.refine_clash`) son adım
  olarak. Yeni parametre yok.

## İsteğe bağlı (bu planın dışında, ayrıca onay)

- Difüzyon sırasında metal ile ligand akseptörleri arasında yumuşak çekici potansiyel (Antigravity Hipotez 4).
- `step_scale` düşürerek örnek çeşitliliği.

## Riskler

- 60 vakalık ayar kümesine uyum: seçenekler önceden sabitlendi; asıl karar 228 vakalık kapıda.
- Sıfırdan yazılmış puanların özgün ikiliden zayıf kalabildiği KITE'de görüldü (LIPDock 0,454 ile Vina 0,554);
  ChemPLP uygulaması KITE K0'da Vina havuzunu yeniden sıralamada Vina'nın kendi puanına eşdeğerdi (110/186 ile
  112/186), ama KITE'nin kendi GA havuzunda doğru poz %82,5 oranında varken top-1 0,446'da kaldı
  (`legacy_kite/docs/LITSCAN_RANKING.md`). Yani bu puan, kendi aradığı havuzu sıralamada zayıftı; Boltz havuzunda
  nasıl davranacağı bilinmiyor. Görev 2 bu yüzden motora bağlamadan önce, çevrimdışı ve ucuz.
- Antigravity literatür notlarındaki sayıların bir kısmı grafiklerden okunmuş ya da doğrulanmamış (`BENIOKU.md`
  BELİRSİZ maddeleri); plan kararları bu sayılara değil, kendi ölçümlerimize dayanır.
