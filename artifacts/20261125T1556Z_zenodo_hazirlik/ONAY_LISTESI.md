# KITE2 Zenodo yükleme paketi: onay listesi (25.11.2026)

Durum: paket yerelde hazır, **Zenodo'ya hiçbir şey gönderilmedi**. Karar ADR-K2-27 (Zenodo, CC BY 4.0). Bu liste yüklemeden önce senin onayın içindir.

Paket: `artifacts/20261125T1556Z_zenodo_hazirlik/paket/kite2_supporting_data/` (git dışı kopya), yükleme zip'i `kite2_supporting_data_v1.0.0.zip` (6,67 MB, SHA256 `ecaeacbd...5666`). 182 dosya, 12,17 MB açık hâlde; `SHA256SUMS` 182/182 tuttu. Üretici `paket_kur.py`, zip `zip_kur.py`. Dondurulmuş kod, bölmeler, tasarım belgesi ve rakip satırları protokol dondurma dosyasındaki SHA256 değerleriyle karşılaştırıldı, hepsi uyuştu.

## Pakete giren içerik

| Klasör | Dosya | Boyut | İçerik |
|---|---|---|---|
| `protocol/` | 1 | 0,01 MB | `protocol_freeze_final.json` (61 dondurulmuş dosyanın SHA256'sı, kapılar, ortam) |
| `code/` | 56 | 0,33 MB | donmuş motor, değerlendirme, puanlama ve koşu kodu (`src`, `tools`, `configs`), Boltz 2.2.1 MIT lisansı ve kaynak kaydı |
| `splits/` | 3 | 0,01 MB | `dev_ids.txt` (228), `holdout_ids.txt` (1284), `split_receipt.json` |
| `benchmark/` | 1 | 0,24 MB | `bench_f_complexes.tsv`: 1512 kompleks, küme, katman, bölme, çözünürlük, ligand bileşeni, benzerlik (seçim kaydından türetildi; katman sayıları 640/590/282 doğrulandı) |
| `comparators/` | 1 | 4,34 MB | `tum_gorevler.tsv` rakip satırları, değiştirilmemiş |
| `locked_set_analysis/` | 32 | 0,67 MB | nihai küme analiz betikleri ve çıktıları, görev başına KITE2 satırları (3852), ön kayıt, bütünlük denetimi, S1 seçim kayıtları ve dört CNN betiği |
| `figures/` | 43 | 6,15 MB | R ve Python betikleri, şekil veri tabloları, Şekil 1-6 ve S1 (PDF, SVG, PNG, TIFF), alt yazılar |
| `speed_laptop/` | 41 | 0,34 MB | dizüstü süre ölçümünün ön kaydı, betikleri, görev başına satırları, yük günlükleri, sonuçları |
| `docs/` | 2 | 0,07 MB | `DESIGN.md` ve `DECISIONS.md` (önceden belirlenmiş kapılar, Türkçe) |
| kök | 2 | 0,01 MB | `README.md`, `LICENSE.md` (+ `MANIFEST_SHA256.tsv`, `SHA256SUMS`) |

## Pakette olmayan içerik

| Dışarıda | Neden |
|---|---|
| Boltz-2 ağırlıkları, Boltz kaynağı | resmî sürümden alınır; hash kaydı protokolde |
| KITE-GA ve KITE-Judge kodu | yayımlanmamış karşılaştırıcılar; yalnız sonuç satırları var |
| hazırlanmış girdiler (reseptör, ligand, kutu) | büyük (1512 vaka, tek vakadan tahmin yaklaşık 4 GB); PDB'den türetilir; aşağıda seçenek |
| ham pozlar (3852 görev, 189 MB, 11.591 dosya) | aşağıda seçenek |
| girdi hazırlama kodu | donmuş kümede değil; aşağıda not |
| PDBbind türevi veri, `AGENTS.md`, `STATE.md`, `legacy_kite/` | gizlilik ve kapsam |

## Taranan riskler

- Parola, anahtar, jeton deseni yok; e-posta adresi yok (paket tamamı tarandı).
- Kullanıcı adı izi: `/home/zekeriya/...` dizüstü süre kayıtlarında (6 dosya), `DESIGN.md` sahip satırında "Zekeriya Düzgün (Giresun Üniversitesi)"; `/mnt/d/...` yolları 11 dosyada.
- `DECISIONS.md` içinde özel GitHub deposu adı (`zduzgun/kite2`), Giresun Üniversitesi Boltz API kredisi ve Antigravity istisnası geçiyor.

## Senin kararın gereken noktalar

1. **ChemPLP kodu.** `code/src/kite2/score/` ve `code/src/legacy_eval/` KITE'nin yayımlanmamış kodundan kopya (GA yok). Motorun son adımı buna bağlı. *Öneri: pakette kalsın.* Çıkarırsan motor yeniden koşturulamaz.
2. **`DESIGN.md` ve `DECISIONS.md`.** Önceden belirlenmiş kapıları ve SI'daki ADR numaralarının dayanağını taşıyor, ama iç yazışma izleri de var (üstteki risk listesi). *Öneri: kalsın.* Çıkarırsan SI'daki ADR atıfları dayanaksız kalır; istersen `DECISIONS.md`'den yalnız ilgili satırları çıkarılmış bir sürüm hazırlarım (`DECISIONS.md` dondurulmuş dosya değil). `DESIGN.md` ise dondurulmuş dosyadır: SHA256'sı protokolde, değiştirilirse hash uyuşmaz; sahip satırı olduğu gibi kalır.
3. **Yol önekleri.** *Öneri: olduğu gibi (ham kayıt).* İstersen `/home/zekeriya` ve `/mnt/d/...` önekleri değiştirilir, değişen dosyaların iki SHA256'sı kayda geçer.
4. **İsteğe bağlı ek içerik.** Ham pozlar (189 MB) yeniden değerlendirmeyi sağlar: *öneri: ekle.* Hazırlanmış girdiler (yaklaşık 4 GB) motorun yeniden koşturulması için gerekir: *öneri: şimdilik ekleme*, hazırlama kodu da pakette olmadığından yeniden üretilebilirlik sınırı README'de yazılı.
5. **Lisans.** Tek kayıt CC BY 4.0. Yazılım için CC BY önerilen bir lisans değil; kodu ayrı bir kayıtta MIT ile vermek mümkün. *Öneri: tek kayıt kalsın*, karar sende.
6. **Yazar bilgisi.** `zenodo_metadata.json` içinde ad, sıra, bağlılık ve ORCID yer tutucu. Makale DOI'si de yer tutucu.

## Yükleme nasıl olacak

Yayınlama geri alınamaz: Zenodo'da yayımlanan kaydın dosyaları silinemez, düzeltme yeni sürümle yapılır. Önerilen sıra: onayından sonra Zenodo'da önce **taslak kayıt** açılır (DOI ayrılır, kimse görmez), içerik ve metin kontrol edilir, "Publish" düğmesini sen basarsın. Zenodo hesabı ve erişim jetonu senin; jeton bana verilmez. Taslağı sen yüklersen zip ve `zenodo_metadata.json` hazır; ya da Zenodo'da oturumunu tarayıcı panelinde açarsan taslağı ben doldururum, yayınlamayı yapmam.
