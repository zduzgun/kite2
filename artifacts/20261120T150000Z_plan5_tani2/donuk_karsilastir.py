"""Nedensellik sınaması: kanal 259/601 donuk koşu (T2, lr 3e-4, 3600 adım) ile pilot görev 6 (kontrol). Çalıştırma: python3 -X utf8 -I donuk_karsilastir.py"""
import gzip, json, statistics as st
from pathlib import Path
HERE = Path(__file__).resolve().parent
ctl = [json.loads(l) for l in gzip.open(HERE.parents[1] / "artifacts/20261118T0100Z_plan5_tani/log/task_6.jsonl.gz", "rt", encoding="utf-8") if l.strip()][:3600]
frz = [json.loads(l) for l in gzip.open(HERE / "donuk_log.jsonl.gz", "rt", encoding="utf-8") if l.strip()]
frz = [r for r in frz if "grad_norm" in r]
print("kayit: kontrol", len(ctl), "donuk", len(frz))
assert all(a["id"] == b["id"] and abs(a["sigma_median"] - b["sigma_median"]) < 1e-6 for a, b in zip(ctl, frz)), "ayni veri sirasi degil"
print("ayni adimda ayni kompleks ve sigma: tamam (3600/3600)")
G = lambda r: r.get("grad_norm_full", r["grad_norm"])
print("\npencere        |  kontrol: >100 >1000 en_buyuk ort_grad kayip  |  donuk(tam norm): >100 >1000 en_buyuk ort_grad kayip | donuk maskeli>100")
for lo, hi in ((1,1000),(1001,1500),(1501,2000),(2001,2500),(2501,3000),(3001,3600)):
    c = [r for r in ctl if lo <= r["step"] <= hi]; f = [r for r in frz if lo <= r["step"] <= hi]
    cg = [r["grad_norm"] for r in c]; fg = [G(r) for r in f]
    print(f"{lo:5d}-{hi:5d}   | {sum(x>100 for x in cg):4d} {sum(x>1000 for x in cg):4d} {max(cg):9.1f} {st.median(cg):6.2f} {st.median(r['loss'] for r in c):.3f} | {sum(x>100 for x in fg):4d} {sum(x>1000 for x in fg):4d} {max(fg):9.1f} {st.median(fg):6.2f} {st.median(r['loss'] for r in f):.3f} | {sum(r['grad_norm']>100 for r in f):3d}")
cs = [r["step"] for r in ctl if r["grad_norm"] > 100]; fs = [r["step"] for r in frz if G(r) > 100]
print("\ntoplam >100: kontrol", len(cs), "donuk", len(fs), "| ilk patlama adimi: kontrol", cs[0] if cs else None, "donuk", fs[0] if fs else None)
print(">10 (kirpilan, tam norm): kontrol", sum(r["grad_norm"] > 10 for r in ctl), "donuk", sum(G(r) > 10 for r in frz))
print("kayip ortanca son 720 adim: kontrol", round(st.median(r["loss"] for r in ctl[-720:]), 4), "donuk", round(st.median(r["loss"] for r in frz[-720:]), 4))
print("ortanca grad son 720: kontrol", round(st.median(r["grad_norm"] for r in ctl[-720:]), 2), "donuk (tam)", round(st.median(G(r) for r in frz[-720:]), 2), "donuk (maskeli)", round(st.median(r["grad_norm"] for r in frz[-720:]), 2))
# maskeli / tam oran: donuk kanallarin gradyan payi
rat = [r["grad_norm"] / G(r) for r in frz if G(r) > 0]
print("maskeli/tam norm orani ortanca", round(st.median(rat), 3), "(1 - oran: donuk kanallardan gelen pay)")
# olasilik: bagimsizlik varsayimiyla, kontroldeki patlama orani p=len(cs)/3600; donukte 0 beklenmesi
p = len(cs) / 3600
print(f"kontrol patlama orani {p:.4f}; 3600 adimda bagimsiz olsa 0 gozlem olasiligi {(1-p)**3600:.2e} (kumelenme nedeniyle yalniz gosterge)")
# kumelenmeyi hesaba katan: 100 adimlik bloklar
import math
blk = lambda s: len({(x - 1) // 100 for x in s})
print("100 adimlik blok: kontrolde patlama iceren blok", blk(cs), "/ 36; donukte", blk(fs), "/ 36")
