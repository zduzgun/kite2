"""n=30 CNN ikinci hakem sinamasi, adim 2: DONDURULMUS secimler (ONKAYIT.md).

Kristal ligand, RMSD ve PB OKUNMAZ. Girdi: puanlar.json (cnn_puanla.py). Cikti: secimler.json ve SHA256'si.
Kayit 0 = motorun kendi birinci pozu (ChemPLP, cakisma gidericili); diger kayitlar ChemPLP artan sirada (ornek basina en iyi).
Kurallar (ayarsiz):
  C0  kayit 0 (motorun secimi)
  C1  tum kayitlar icinde en yuksek ortalama CNN skoru; esitlikte dusuk kayit indeksi
  C2  ilk bes kayit (indeks < 5; kayit sayisi azsa hepsi) icinde en yuksek ortalama CNN skoru; esitlikte dusuk indeks
  C3  (kayit indeksi + 1) + CNN sirasi toplami en kucuk; CNN sirasi = skora gore azalan, esitlikte dusuk indeks onde, 1'den baslar;
      esitlikte dusuk kayit indeksi
  python cnn_sec.py --puanlar puanlar.json
"""
import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def mean3(s):
    return (s[0] + s[1] + s[2]) / 3.0


def select(scores):
    m = [mean3(s) for s in scores]
    n = len(m)
    order = sorted(range(n), key=lambda i: (-m[i], i))
    cnn_rank = {i: r + 1 for r, i in enumerate(order)}
    c1 = order[0]
    top5 = range(min(5, n))
    c2 = max(top5, key=lambda i: (m[i], -i))
    c3 = min(range(n), key=lambda i: ((i + 1) + cnn_rank[i], i))
    return {"C0": 0, "C1": c1, "C2": c2, "C3": c3}, m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--puanlar", default=str(HERE / "puanlar.json"))
    ap.add_argument("--out", default=str(HERE / "secimler.json"))
    a = ap.parse_args()
    d = json.loads(Path(a.puanlar).read_text(encoding="utf-8"))
    sel = {}
    for cid, r in sorted(d["cases"].items()):
        s, m = select(r["scores"])
        sel[cid] = {"n": r["n"], **s}
    out = {"rule": "C0 kayit 0; C1 en yuksek CNN; C2 ilk bes icinde en yuksek CNN; C3 ChemPLP sirasi + CNN sirasi",
           "cases": sel}
    text = json.dumps(out, sort_keys=True)
    Path(a.out).write_text(text, encoding="utf-8")
    sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
    Path(a.out).with_name("secimler_sha256.txt").write_text(sha + "  secimler.json\n", encoding="utf-8")
    print("secimler.json SHA256", sha)
    n = len(sel)
    for k in ("C1", "C2", "C3"):
        print(f"{k}: kayit 0'dan farkli secilen vaka {sum(1 for v in sel.values() if v[k] != 0)}/{n}")
    print("kayit sayisi ortanca", sorted(v["n"] for v in sel.values())[n // 2])


if __name__ == "__main__":
    main()
