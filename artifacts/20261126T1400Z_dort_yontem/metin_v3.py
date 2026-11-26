"""Makaleyi (v2 -> v3), şekil açıklamalarını ve Ek Bilgi şekil açıklamalarını yeni yöntem kümesine göre yazar.

Yöntemler: KITE2 (ChemPLP), KITE2 (3-CNN, C1), AutoDock Vina, GNINA 1.3.3, Boltz-2. Diğer KITE yöntemleri makalede yer almaz.
Sayılar veri tablolarından okunur (veri/*.csv, Boltz-2 raporları); elle yazılmaz. Yorum cümlelerinin yönü (yüksek, düşük, ayırt edilemez)
güven aralığından hesaplanır.

  python -I metin_v3.py
"""
import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KOK = HERE.parent.parent
V2 = KOK / "yayin/2-KITE2/v2"
V3 = KOK / "yayin/2-KITE2/v3"
V3.mkdir(exist_ok=True)
VERI = HERE / "veri"
YEDEK = HERE / "yedek_alti_yontem"


def rd(p):
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def rd_tsv(p):
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter=chr(9)))


yo = {r["anahtar"]: r for r in rd(VERI / "yontem_oranlari.csv")}
ef = {(r["ref_anahtar"], r["anahtar"]): r for r in rd(VERI / "eslesik_fark.csv")}
kto = {(r["katman"], r["anahtar"]): r for r in rd(VERI / "katman_oranlari.csv")}
ktf = {(r["katman"], r["ref_anahtar"], r["anahtar"]): r for r in rd(VERI / "katman_fark.csv")}
b2g = {r["sonuc"]: int(r["gorev"]) for r in rd(VERI / "boltz2_gorev_sonuc.csv")}
b2s = rd(VERI / "boltz2_duyarlilik.csv")
kis = rd(VERI / "duyarlilik_kisitli.csv")
eg = rd(VERI / "rmsd_egri.csv")
sc = {r["kural"]: r for r in rd(VERI / "secici.csv")}
b2u = json.loads((VERI / "boltz2_k24_uyum.json").read_text(encoding="utf-8"))
rep = json.loads((KOK / "artifacts/20261124T2150Z_holdout_analiz/birincil/report.json").read_text(encoding="utf-8"))
MIN = "−"


def pct(x):
    return f"{100 * float(x):.2f}"


def sgn(x, d=2):
    return f"{100 * float(x):+.{d}f}".replace("-", MIN)


def cir(lo, hi):
    return f"{100 * float(lo):.2f} to {100 * float(hi):.2f}".replace("-", MIN)


def D(ref, arm):
    e = ef[(ref, arm)]
    return sgn(e["fark"]), cir(e["ga_alt"], e["ga_ust"])


def direction(ref, arm):
    """KITE2 varyantı eksi yöntem farkının yönü, aralıktan."""
    e = ef[(ref, arm)]
    lo, hi = float(e["ga_alt"]), float(e["ga_ust"])
    return "higher" if lo > 0 else ("lower" if hi < 0 else "indistinguishable")


def dtxt(ref, arm):
    d, c = D(ref, arm)
    return f"{d} percentage points (95% confidence interval, {c})"


def rate(a):
    return pct(yo[a]["oran"])


K, C1, V, G, B = "kite2_v1", "kite2_c1", "vina", "gnina", "boltz2"
n_not_run = b2g.get("calistirilmadi_buyuk", 0)
n_not_run_cases = n_not_run // 3
b2_rmsd_only = next(float(r["oran"]) for r in b2s if r["tanim"].startswith("RMSD ≤ 2 Å only"))
b2_pb_pred = next(float(r["oran"]) for r in b2s if "predicted by Boltz-2 itself" in r["tanim"])
k2_rmsd_only = float(next(r["oran"] for r in eg if r["anahtar"] == K and r["olcut"] == "RMSD" and abs(float(r["esik_A"]) - 2.0) < 1e-9))
b2_inp = {r["anahtar"]: r for r in kis if r["oran"]}
n_keep = int(kis[0]["n_vaka"])
B2ROWS = rd_tsv(KOK / "artifacts/20261126T1230Z_boltz2_kilitli/rows_boltz2_kilitli.tsv")
_ok2 = [r for r in B2ROWS if r["sym_durum"] == "ok" and float(r["sym_rmsd"]) <= 2.0]
PBS = {(a, b): sum(1 for r in _ok2 if int(r["sym_pb_hazirlanmis"]) == a and int(r["sym_pb_tahmin"]) == b) for a in (0, 1) for b in (0, 1)}
n_b2_le2 = len(_ok2)
n_b2_map = b2g.get("diger_hata:E_MAPPING", 0)
strat_n = {k: int(kto[(k, K)]["n"]) for k in ("new_target", "known_target_new_ligand", "similar")}

# ------------------------------------------------------------------------------------------------ yorum cümleleri
dir_v = {a: direction(K, a) for a in (C1, V, G, B)}
dir_c1 = {a: direction(C1, a) for a in (K, V, G, B)}


# ------------------------------------------------------------------------------------------------ v2 metnini oku, yedekle
YEDEK.mkdir(exist_ok=True)
SRC = {
    "manuscript": V2 / "manuscript_v2_final.md",
    "leg": V2 / "FIGURE_LEGENDS_v2.md",
    "sileg": V2 / "SI_FIGURE_LEGENDS_v2.md",
}
for p in SRC.values():
    if not (YEDEK / p.name).exists():
        (YEDEK / p.name).write_bytes(p.read_bytes())
M = (YEDEK / SRC["manuscript"].name).read_text(encoding="utf-8")
LEG = (YEDEK / SRC["leg"].name).read_text(encoding="utf-8")
SLEG = (YEDEK / SRC["sileg"].name).read_text(encoding="utf-8")


def once(text, old, new):
    n = text.count(old)
    if n != 1:
        sys.exit(f"E_ESLESME ({n}): {old[:90]!r}")
    return text.replace(old, new)


def replace_para(text, starts, new):
    """`starts` ile başlayan tek paragrafı (satırı) değiştirir."""
    lines = text.split("\n")
    idx = [i for i, l in enumerate(lines) if l.startswith(starts)]
    if len(idx) != 1:
        sys.exit(f"E_PARAGRAF ({len(idx)}): {starts[:80]!r}")
    lines[idx[0]] = new
    return "\n".join(lines)


# metnin geri kalani ikinci dosyada (aynı ad alani)
exec(compile((HERE / "metin_v3_ikinci.py").read_text(encoding="utf-8"), "metin_v3_ikinci.py", "exec"))

exec(compile((HERE / "metin_v3_ucuncu.py").read_text(encoding="utf-8"), "metin_v3_ucuncu.py", "exec"))
