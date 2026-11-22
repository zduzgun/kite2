"""Birlesik secim sinamasi, adim 2: dogrulama kontrolleri V1/V2 ve DONDURULMUS secimler (ONKAYIT_BIRLESIK_SECIM.md).

Kristal ligand, RMSD ve PB OKUNMAZ. Girdi: puanlar.json (puanla.py). Cikti: secimler.json ve SHA256'si (secimler_sha256.txt).
Kural: en yuksek ortalama CNN skoru; esitlikte Apex pozu once, sonra KITE2 (tohum ici sira). Ayar yok.
"""
import hashlib
import json
import statistics as st
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEEDS = (20261201, 20261202, 20261203)
SHIFTS = {"union": 0.0, "union_p02": 0.02, "union_m02": -0.02}


def mean3(s):
    return sum(s) / 3.0


d = json.loads((HERE / "puanlar.json").read_text(encoding="utf-8"))
cases = d["cases"]

# V1: ikili uyumu (Apex birinci pozu yeniden puanlama ile arsiv skoru)
v1 = [abs(mean3(r["apex_top1"]) - r["apex_top1_cnn_archive"]) for r in cases.values()]
v1m = [max(abs(a - b) for a, b in zip(r["apex_top1"], r["apex_top1_archive"])) for r in cases.values()]
print(f"V1 ikili uyumu ({len(v1)} vaka): ortalama skor farki en buyuk {max(v1):.2e}, model skoru farki en buyuk {max(v1m):.2e}; <=1e-6: {max(v1) <= 1e-6}")
# Apex birinci poz = arsivde en yuksek skorlu poz mu
top_ok = sum(1 for r in cases.values() if r["apex_top1_cnn_archive"] == max(r["apex_scores_archive"]))
print(f"Apex birinci poz arsivde en yuksek skorlu: {top_ok}/{len(cases)}")

# V2: hidrojen duyarliligi
v2 = [mean3(r["apex_top1_heavy"]) - mean3(r["apex_top1"]) for r in cases.values()]
av = sorted(abs(x) for x in v2)
print(f"V2 hidrojensiz fark (hidrojensiz eksi hidrojenli, ortalama skor): ortalama {st.mean(v2):+.4f}, ortanca {st.median(v2):+.4f}, "
      f"mutlak 90. yuzdelik {av[int(0.9 * len(av))]:.4f}, mutlak en buyuk {av[-1]:.4f}, |fark|>0.02: {sum(1 for x in av if x > 0.02)}/{len(av)}")

sel = {}
n_switch = {k: {s: 0 for s in SEEDS} for k in SHIFTS}
for cid, r in sorted(cases.items()):
    apex = r["apex_scores_archive"]  # sirali poz skorlari; 0 = Apex birinci poz
    best_apex = max(range(len(apex)), key=lambda i: (apex[i], -i))  # esitlikte kucuk indeks
    row = {"apex_top1_index": best_apex}
    for seed in SEEDS:
        k2 = [mean3(s) for s in r.get(f"k2_{seed}", [])]
        for name, sh in SHIFTS.items():
            cand = [(apex[best_apex], 0, "apex", best_apex)]
            cand += [(s + sh, 1 + i, "k2", i) for i, s in enumerate(k2)]
            # en yuksek skor; esitlikte once gelen (Apex once)
            b = max(cand, key=lambda c: (c[0], -c[1]))
            row[f"{name}_{seed}"] = {"source": b[2], "index": b[3], "score": round(b[0], 6)}
            if b[2] == "k2":
                n_switch[name][seed] += 1
        row[f"k2_cnn_{seed}"] = ({"index": max(range(len(k2)), key=lambda i: (k2[i], -i)), "score": round(max(k2), 6)} if k2 else None)
        row[f"k2_n_{seed}"] = len(k2)
    sel[cid] = row

out = {"rule": "max mean CNN score; ties: Apex first, then KITE2 order", "shifts": SHIFTS, "seeds": SEEDS, "cases": sel}
text = json.dumps(out, sort_keys=True)
(HERE / "secimler.json").write_text(text, encoding="utf-8")
sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
(HERE / "secimler_sha256.txt").write_text(sha + "  secimler.json\n", encoding="utf-8")
print("secimler.json SHA256", sha)
for name in SHIFTS:
    print(f"{name}: birlesik secimin KITE2 pozu sectigi vaka (tohum 201/202/203): " + " / ".join(str(n_switch[name][s]) for s in SEEDS))
