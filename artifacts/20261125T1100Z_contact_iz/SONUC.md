# Contact guidance izi: pocket koşullaması açık/kapalı (25.11.2026)

Soru (yayın taslağındaki son açık `[VERIFY]` noktası): Boltz-2'nin varsayılan `contact_guidance_update` ayarı, KITE2'nin pocket koşullamasıyla birlikte örnekleme sırasında guidance üretiyor mu? Motor ve dondurulmuş kod değişmedi (`git status` `src tools configs splits` temizdi); betik yalnız çalışma zamanında Boltz sınıflarını sarar ya da `get_potentials` çıktısından süzer. Vakalar dev diliminden (10QH, 10QV); holdout'a dokunulmadı. Yapılandırma `configs/kite2_v1.json` (SHA256 df3ab458...), tohum 20261201.

## Sonuç: contact (ve şablon) guidance KITE2'de etkisizdir

Kod yolu (okuma):
- `kite2.engine.crop.pocket_crop`, pocket kısıtını `(bağlayıcı, kalıntılar, 6,0 Å, force=False)` olarak üretir (`crop.py:205`).
- Boltz `process_contact_feature_constraints` (`featurizerv2.py:2059`) `force` False olan her kısıtı atlar (`if not force: continue`). Dolayısıyla `contact_pair_index`, `contact_union_index`, `contact_thresholds` BOŞ kalır; guidance potansiyeli (`ContactPotentital`) bunları okur.
- Pocket yalnız `contact_conditioning` öznitelik girdisi olarak (BINDER>POCKET ve POCKET>BINDER) ağa girer; bu bir koşullamadır, guidance değildir.
- `TemplateReferencePotential` `template_force` yoksa boş döner; KITE2 şablon kuvveti vermez.

Ölçüm (10QH; 10QV aynı):

| Öznitelik | Pocket açık | Pocket kapalı |
|---|---:|---:|
| Kırpmadaki pocket kalıntısı | 18 | 0 |
| `contact_conditioning` (BINDER>POCKET / POCKET>BINDER) | 378 / 378 | 0 / 0 (hepsi UNSPECIFIED) |
| `contact_pair_index` boyutu | [1, 2, 0] | [1, 2, 0] |
| `contact_thresholds` boyutu | [1, 0] | [1, 0] |
| `template_force` özniteliği | yok | yok |
| `ContactPotentital.compute_args` indeks boyutu | [2, 0] | [2, 0] |

Uçtan uca (aynı vaka, tohum, 10 örnek, 30 adım; her iki vakada aynı):

| Vaka | Koşu | `ContactPotentital` / `TemplateReferencePotential` çağrısı | Boş olmayan çıktı | `poses.sdf` SHA256 (ilk 12) |
|---|---|---:|---:|---|
| 10QH | A: kite2_v1 (pocket açık) | 115 / 290 | 0 / 0 | ad62146a4889 |
| 10QH | B: A ama contact ve şablon potansiyelleri `get_potentials`'tan atıldı | 0 / 0 | n/a | **ad62146a4889 (A ile bayt düzeyinde aynı)** |
| 10QH | C: pocket kapalı | 115 / 290 | 0 / 0 | ef20e12caf72 |
| 10QV | A | 115 / 290 | 0 / 0 | f946a15fcb21 |
| 10QV | B | 0 / 0 | n/a | **f946a15fcb21 (A ile aynı)** |
| 10QV | C | 115 / 290 | 0 / 0 | 22dcbd6a33f9 |

- A ve B bayt düzeyinde aynı, en büyük koordinat farkı 0,0 Å: contact guidance hiçbir şeyi değiştirmiyor.
- Potansiyel sınıfları örnekleyicide çağrılıyor (115 ve 290 çağrı) ama hiçbir çağrıda boş olmayan indeks üretmiyor.
- Pocket'in kendi etkisi (C ile A farkı) yalnız öznitelik koşullamasından gelir: top-1 en büyük koordinat farkı 10QH'de 0,17 Å, 10QV'de 18,2 Å (farklı bağlanma modu); poz sayıları 4 karşı 2 ve 10 karşı 8. İki vakalık betimleyici gözlemdir, pocket'in doğruluk katkısı için kanıt değildir (o, dev ablasyonlarında ölçüldü).

## Taslak ve kayıtlara etkisi

Yöntem taslağındaki "Boltz-2's default contact-guidance setting is left unchanged" cümlesi şu doğrulanmış ifadeyle değiştirildi: contact ve şablon potansiyelleri varsayılan olarak kurulur ama boş kısıt kümesi alır (pocket kısıtı `force=False` olduğundan yalnız koşullama özniteliği olarak girer) ve guidance üretmez; kaldırılmaları çıktıyı bayt düzeyinde değiştirmedi (iki dev vakası). Sınır: iki vaka, bir tohum; tüm dev ya da holdout üzerinde ölçülmedi, ama kod yolu vakadan bağımsızdır (kısıt `force=False` her görevde aynı).

## Dosyalar

`contact_iz.py` (iz betiği), `kos.sh`, `oznitelik/contact_iz.json` (yalnız öznitelik, 10QH), `tam/contact_iz.json` (öznitelik ve uçtan uca, 10QH ve 10QV), `tam/ham/` (koşu çıktıları, 832 KB), `sha256_*.txt`, `git_head_*.txt`. SHA256: `tam/contact_iz.json` 908ee0c1000bded7b400ae0fb921c129a7402f517f396108eeedcf0f6fa9c233; betik özetleri `sha256_tam.txt` içinde.
