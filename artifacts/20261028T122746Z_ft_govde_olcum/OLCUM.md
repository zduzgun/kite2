# Plan 5 Görev 1 ölçümleri (28.10.2026, dizüstü RTX 4070)

Salt okuma; hiçbir eğitim yapılmadı. Betikler bu klasörde, SHA256'ları `script_sha256.txt`.

## 1. Kristal hedef eşlemesi (`ft_ornek_olcum.py`, 60 vakalık örneklem, CPU)

| Ölçü | Değer |
|---|---|
| Başarı | 60/60 |
| Süre | ortanca 0,08 s/vaka |
| Simetri eşleşmesi | ortanca 2, p90 8, azami 16; %30'unda tek |
| Ligand ağır atom | ortanca 27, azami 51 |
| `ligand_atom_order` birim olan oran | 0,983 |
| Bütün simetrilerin depolanması | yaklaşık 13 MB (10.161 vaka) |

Doğruluk denetimi: eşlenen hedefin kristal dosyasına göre RMSD'si 3 vakada tam 0,000000.
Eşleme zinciri: `structure.build_target` -> `ligand_atom_order`; `mapping_targets_noh` -> sorgu sırası;
`order` ile Boltz sırasına. `ligand_atom_order` her zaman birim olmadığı için eşleme korunur.

## 2. Gövde ve koşullama önbelleği (`ft_govde_olcum.py`, 3 vaka, GPU)

`sampler.kite_sample` yakalanır; örnekleme yapılmaz. `structure_module.sample`'a giden tensörler ölçüldü.

| Parça | Şekil | Tür | Boyut (10gs) |
|---|---|---|---|
| `token_trans_bias` | (1, 228, 228, 384) | bfloat16 | 39,92 MB |
| `atom_enc_bias` | (1, 50, 32, 128, 12) | bfloat16 | 4,92 MB |
| `atom_dec_bias` | (1, 50, 32, 128, 12) | bfloat16 | 4,92 MB |
| `q` | (1, 1600, 128) | float32 | 0,82 MB |
| `c` | (1, 1600, 128) | float32 | 0,82 MB |
| `s_trunk` | (1, 228, 384) | float32 | 0,35 MB |
| `s_inputs` | (1, 228, 384) | float32 | 0,35 MB |
| `to_keys` | `functools.partial` | - | 0 (yeniden kurulabilir) |
| **Toplam** | | | **52,09 MB** |

Üç vaka: 52,09 / 48,52 / 55,61 MB; belirteç 228 / 219 / 239, atom 1600 / 1536 / 1536.
Gövde ileri geçiş süresi: 3,86 s (ilk, ısınma dahil), sonra 1,54 ve 1,87 s.

**Sonuçlar:**

- Önbellek boyutu belirteç sayısının karesiyle büyür; `token_trans_bias` tek başına toplamın yaklaşık %77'si.
- 10.161 vaka için **yaklaşık 529 GB**. Başvuruda istenen scratch 2 TB; sığar ama baskın kalemdir.
- Gövde üretimi 10.161 vaka için **yaklaşık 6,8 GPU-saat** (ortalama 2,42 s/vaka ile; ısınma çıkarılırsa daha az).
  Plan 5'in Görev 1 için ayırdığı 50 GPU-saat sınırının içindedir.
- `to_keys` bir `functools.partial`'dır (`single_to_keys`, indeksleme matrisi ve W=32, H=128). Serileştirilmesi
  gerekmez; eğitimde `get_indexing_matrix(K, W, H)` ile yeniden kurulur.

## 3. Seçenek B ölçümü (`ft_secenek_b.py`, `ft_secenek_b2.py`, 3 vaka, GPU)

Koşullama modülü (`model.diffusion_conditioning`) sarıldı; girdileri ve süresi ölçüldü.
Girdiler: `s_trunk` (1, N, 384) fp32, `z_trunk` (1, N, N, 128) fp32, `relative_position_encoding` (1, N, N, 128) bf16.
Eğitim adımının ayrıca `s_inputs` (1, N, 384) fp32'ye ihtiyacı var (koşullamanın değil, difüzyonun girdisi).

İki bulgu önbelleği küçültüyor:

1. **`relative_position_encoding` saklanmaz.** `boltz2.py:424`: `self.rel_pos(feats)`, yani yalnız özniteliklerden
   gelir, gövdeden değil. Yeniden hesabı **1,3 ms** ve çıktısı yakalananla **birebir aynı** (üç vakada `torch.equal`).
   Kazanç: vaka başına yaklaşık 13 MB.
2. **`z_trunk` bf16'ya yuvarlanabilir mi:** hayır, kayıpsız değil. Azami mutlak fark 1,97; bağıl hata p99,9
   3,76e-3 (bf16'nın beklenen hassasiyeti). Gövde bf16 autocast altında koşsa da `z` fp32 birikiyor.

| Seçenek | Vaka başına | 9.908 vaka | Adıma eklenen | Sayısal fark |
|---|---|---|---|---|
| A. Koşullama çıktısını sakla | 52,07 MB | **516 GB** | yok | yok |
| B1. `s_inputs`, `s_trunk`, `z` (fp32); `rel_pos` ve koşullama yeniden | 27,51 MB | **273 GB** | 1,3 ms + ~30 ms | **yok** |
| B2. Aynısı, `z` bf16 | 14,11 MB | **140 GB** | 1,3 ms + ~30 ms | bağıl ~0,4 % |
| C. Eğitim kümesini küçült (3.000 kompleks, A ile) | 52,07 MB | ~156 GB | yok | yok (veri azalır) |
| D. Önbellek yok | 0 | 0 | gövde ~1,7 s | yok; elenir (difüzyon adımından kat kat pahalı) |

Adıma eklenen süre kompleks başınadır, gürültü örneği başına değil: `diffusion_multiplicity` 32 ile tek koşullama
32 örneğe hizmet eder, yani örnek başına yaklaşık 1 ms. İhmal edilebilir.

## 4. Öneri: B1

- Diski **A'nın yarısına** indirir (516 GB yerine 273 GB), 2 TB scratch'te rahat yer bırakır.
- **Hiçbir sayısal fark getirmez**: `rel_pos` birebir aynı, `z` tam saklanır.
- Eklediği hesap ihmal edilebilir (örnek başına ~1 ms).
- B2 (140 GB) daha ucuz ama koşullamaya yaklaşık %0,4 bağıl hata sokar; bu, eğitim ile çıkarım arasında
  sayısal uyumsuzluk demektir. Plan 5'in dersi gereği (kararlar yalnız ölçülene dayanır) ve disk sıkışık
  olmadığı için bu risk alınmaz. Disk daralırsa B2 ölçülerek yeniden değerlendirilebilir.
- C'ye gerek yok: B1 ile tam küme sığıyor.
