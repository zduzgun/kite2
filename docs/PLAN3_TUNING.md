# KITE2 Plan 3: geliştirme dilimi ayarı, ara kapı ve motor dondurma

Tarih: 21.10.2026. Durum: kullanıcı yetkisiyle yürürlükte ("kalan her şeyi yap. tam yetki veriyorum", 21.10.2026).
Dayanak: `docs/DESIGN.md` bölüm 5 (yapıcıya bırakılanlar, seçim kuralı) ve bölüm 7 aşama 5 (ara kapı);
`docs/PLAN2_FORK.md` pilot bulguları (`docs/STATE.md` 21.10.2026 kayıtları).

## Hedef

Geliştirme diliminde motor ayarını seçmek ve dondurulmuş ara kapıyı (`artifacts/20261021T093610Z_dev_gate`,
ADR-K2-6) uygulamak. Ara kapı geçilirse motor dondurulur ve Plan 4 (kilitli nihai küme) yazılır; geçilmezse durulur
ve kullanıcıyla tartışılır (yetki bu kuralı kaldırmaz).

## Kısıtlar

- Plan 1 ve 2 genel kısıtları aynen. Bütün koşular dev vakalarında; holdout ve PoseBusters test/val açılmaz.
- Ara kapı eşikleri ve değerlendirme dosyaları dondurulmuştur; değiştirilmez (`dev_gate.py check` dondurulmuş
  dosyalardan biri değişmişse geçmez).
- Seçim kuralı (DESIGN bölüm 5): hız kapısını (görev başına uçtan uca ortanca < 30 s, dizüstü) sağlayan ayarlar
  içinde "≤ 2 Å ve PB" başarısı en yüksek olan; eşitlikte daha hızlı olan.
- Tarama tek tohumla (20261201) ayar alt kümesinde; seçilen son ayar dev 228 vakada üç tohumla doğrulanır (DESIGN
  aşama 5).
- Serbest kip taramadan çıkarılır (pilotta sabitlemenin açıkça altında: 0,025 ile 0,125; fark GA [0,025, 0,20]).

## Görevler

### Görev 1: Fiziksel yönlendirme seçeneği
- `EngineConfig.guidance` değerleri: `none` (Boltz varsayılanı), `chiral` (yalnız `ChiralAtomPotential`),
  `physical` (Boltz'un `physical_guidance_update` potansiyel kümesi: zincirler arası VDW çakışması, bağlantılar,
  PoseBusters potansiyeli, kiral, stereo bağ, düzlemsellik; FK kapalı; Boltz'un kendi parametreleri). Sabitlemede
  yönlendirme sabit atomları oynatmaz (Plan 2 Görev 5).
- Test: `physical` kod yolu sahte ağla ve gerçek modelde (duman) çalışır; sabit atomlar yerinde.

### Görev 2: Sabit reseptörde çakışma giderici yerel iyileştirme (DESIGN bölüm 5 isteğe bağlı son işlem)
- `EngineConfig.refine`: `none` ya da `clash`. `clash`: ligand (hidrojenler eklenmiş) MMFF94 iç enerjisi (MMFF
  kurulamazsa UFF) + sabit reseptör ağır atomlarıyla çakışma cezası + başlangıç ağır atom konumlarına harmonik
  bağ; L-BFGS. Çakışma eşiği PoseBusters tanımının üstünde bir pay: organik atomlar için vdW yarıçapları toplamının
  0,80'i, metaller için kovalent yarıçaplar toplamının 0,80'i (PoseBusters 0,75 kullanır). Ağırlıklar ve pay
  `SOURCE_GAP`/`DEV_TUNED`. İyileştirmeden sonra süzgeç yeniden uygulanır; bozulan örnek iyileştirilmemiş haliyle
  kalır ve kaydedilir.
- Test: yapay çakışan bir poz iyileştirmeden sonra eşik altında çakışma içermez; stereo ve bağlantı korunur; RMSD
  kayması sınırlı.

### Görev 3: Hızlandırılmış çekirdekler (Plan 2 Görev 10'un tamamlanması)
- WSL'de C derleyicisi yok, `sudo` kullanıcı şifresi ister. Triton için `~/kite2_wsl` altına sabit sürümlü
  `ziglang` (PyPI) kurulur ve `CC="zig cc"` ile denenir. Çalışırsa `EngineConfig.use_kernels` seçeneği eklenir ve
  `tools/kernels_check.py` ile eşdeğerlik ve hız ölçülür; çalışmazsa çekirdekler kapsam dışı kalır ve kaydedilir.

### Görev 4: Ayar taraması (tek tohum)
- Ayar alt kümesi: dev vakalarından `random.Random(20261022).sample(dev_ids, 60)`.
- Aday ayarlar: hız ayarları (geri dönüş, adım, örnek sayısı) × yönlendirme × iyileştirme; çekirdek seçeneği
  Görev 3 sonucuna göre. Her aday `tools/kite2_run.py` ile görev başına süreç (zamanlama dahil) ve
  `tools/pilot_report.py` ile değerlendirilir.
- Seçim kuralıyla son ayar; gerekçe ve bütün aday sonuçları STATE'e.

### Görev 5: Üç tohumla dev doğrulaması ve ara kapı
- Son ayar `configs/kite2_v1.json` olarak commitlenir; dev 228 vaka üç tohumla (20261201 ile 20261203);
  zamanlama tohum 20261201 koşusundan. `tools/dev_gate.py check`. Geçerse Görev 6; geçmezse durulur.

### Görev 6 (yalnız ara kapı geçilirse): motor dondurma
- `protocol_freeze.json` (motor kaynak SHA256'ları, ağırlık önbelleği makbuzu, yapılandırma, ortam freeze),
  ADR, Plan 4 taslağı (nihai küme, DESIGN bölüm 6 kapıları).
