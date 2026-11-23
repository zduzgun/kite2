"""TF32 ön kaydı, aşama 2: dev 228 doğruluk değerlendirmesi (ONKAYIT.md). eval_venv, GPU yok.

A = kayıtlı `kite2_v1`, n=10, tohum 20261201 (rows_kite2_v1.tsv). T = TF32 kolu (tools/pilot_report.py satırları).
Başarı = RMSD <= 2,0 A ve PB geçerli; payda 228 (çöken, zaman aşımı, girdisi olmayan görev başarısız). Eşleşik: kazanılan, kaybedilen, kesin iki yönlü McNemar.
Sınıf (ön kayıtlı): net >= -5 ve PB oranı (ok içinde) A'dan en fazla 0,03 düşükse "kabul (eşdeğer ya da daha iyi)"; net >= -5 ama PB oranı
0,03'ten fazla düştüyse "PB kaybı, kabul değil"; net <= -6 ve p < 0,05 "doğruluk kaybı (kanıtlı)"; net <= -6 ve p >= 0,05 "doğruluk kaybı işareti".

  tf32_degerlendir.py --a ROWS_A.tsv --t ROWS_T.tsv --t-run RUN_DIR_T [--out FILE]
"""
import argparse
import csv
import json
import math
import statistics as st
from collections import Counter
from pathlib import Path

import numpy as np

N_EXPECT = 228
BOOT_N = 10000
BOOT_SEED = 20261123
MARGIN = -5
PB_DROP = 0.03
IGNORED = {"python", "ps"}  # kendi süreç ağacı ve durum denetimi sayılmaz


def load(path):
    return {r["pdb_id"]: r for r in csv.DictReader(open(path, encoding="utf-8"), delimiter="\t")}


def ok(r):
    return r["basari_2A"] == "1" and r["pb_gecerli"] == "1"


def mcnemar_p(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2.0 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def pb_fraction(rows):
    okrows = [r for r in rows.values() if r["durum"] == "ok"]
    return sum(1 for r in okrows if r["pb_gecerli"] == "1") / len(okrows), len(okrows)


def dirty_fraction(run):
    p = Path(run) / "load_log.json"
    if not p.is_file():
        return None
    log = json.loads(p.read_text(encoding="utf-8"))
    bad = 0
    for e in log:
        for line in e["top"]:
            parts = line.split(None, 1)
            if len(parts) == 2 and float(parts[0]) >= 25 and parts[1].split()[0] not in IGNORED:
                bad += 1
                break
    return bad / len(log) if log else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", required=True)
    ap.add_argument("--t", required=True)
    ap.add_argument("--t-run", required=True)
    ap.add_argument("--out")
    a = ap.parse_args()
    A, T = load(a.a), load(a.t)
    ids = sorted(set(A) & set(T))
    assert len(ids) == N_EXPECT, f"vaka {len(ids)} != {N_EXPECT}"
    sa = np.array([ok(A[i]) for i in ids])
    sT = np.array([ok(T[i]) for i in ids])
    win = [i for i, x, y in zip(ids, sa, sT) if y and not x]
    loss = [i for i, x, y in zip(ids, sa, sT) if x and not y]
    net = len(win) - len(loss)
    p = mcnemar_p(len(win), len(loss))
    pbA, nA = pb_fraction(A)
    pbT, nT = pb_fraction(T)
    if net >= MARGIN:
        cls = "kabul (esdeger ya da daha iyi)" if pbT >= pbA - PB_DROP else "PB kaybi, kabul degil"
    else:
        cls = "dogruluk kaybi (kanitli)" if p < 0.05 else "dogruluk kaybi isareti"
    rng = np.random.default_rng(BOOT_SEED)
    idx = rng.integers(0, len(ids), size=(BOOT_N, len(ids)))
    diffs = (sT[idx].mean(1) - sa[idx].mean(1)) * 100
    ci = [float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))]
    res = {"A": int(sa.sum()), "T": int(sT.sum()), "kazanilan": len(win), "kaybedilen": len(loss), "net": net, "p": p, "sinif": cls,
           "bootstrap_fark_puan": [round(float(sT.mean() - sa.mean()) * 100, 2), round(ci[0], 2), round(ci[1], 2)],
           "pb_orani_ok_icinde": {"A": round(pbA, 4), "T": round(pbT, 4), "n_A": nA, "n_T": nT},
           "kazanilan_vakalar": win, "kaybedilen_vakalar": loss}
    strata = {}
    for k in sorted({A[i]["katman"] for i in ids}):
        sel = [i for i in ids if A[i]["katman"] == k]
        w = sum(1 for i in sel if ok(T[i]) and not ok(A[i]))
        l = sum(1 for i in sel if ok(A[i]) and not ok(T[i]))
        strata[k] = {"n": len(sel), "A": sum(ok(A[i]) for i in sel), "T": sum(ok(T[i]) for i in sel), "kazanilan": w, "kaybedilen": l}
    res["katman"] = strata
    rows = [json.loads(l) for l in (Path(a.t_run) / "rows.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    okr = [r for r in rows if r["status"] == "ok"]
    res["durum_T"] = dict(Counter(r["status"] for r in rows))
    res["durum_A"] = dict(Counter(r["durum"] for r in A.values()))
    bad = sum(1 for r in rows if r["status"] not in ("ok", "E_INPUT_MISSING", "E_NO_VALID_SAMPLE")) + sum(1 for r in rows if r.get("timed_out"))
    res["cokenler"] = bad
    res["olcum_kusurlu"] = bad > 5
    walls = [r["wall_s"] for r in okr]
    res["sure"] = {"T_ortanca_s": round(st.median(walls), 3), "A_kayitli_ortanca_s": 26.523, "n": len(walls),
                   "T_asama_ortancalari_s": {k: round(st.median(r["timings_s"][k] for r in okr), 2) for k in ("load_model", "predict", "rescore")},
                   "g_hiz_30s_saglandi": st.median(walls) < 30.0, "kirli_ornek_orani": dirty_fraction(a.t_run)}
    d = res["sure"]["kirli_ornek_orani"]
    res["sure"]["olcum_gecerli"] = d is not None and d <= 0.05
    print(f"A {res['A']}/228, T {res['T']}/228; kazanilan {len(win)}, kaybedilen {len(loss)}, net {net:+d}, McNemar p = {p:.4f}")
    print(f"SINIF (onkayitli kural): {cls}")
    print(f"bootstrap fark (puan, %95): {res['bootstrap_fark_puan']}; PB orani ok icinde A {pbA:.4f} T {pbT:.4f}")
    for k, v in strata.items():
        print(f"  {k:26s} n={v['n']:3d} A {v['A']:3d} T {v['T']:3d} kazanilan {v['kazanilan']} kaybedilen {v['kaybedilen']}")
    print("durum T:", res["durum_T"], "| cokenler (zaman asimi, OOM benzeri):", bad, "| olcum kusurlu:", res["olcum_kusurlu"])
    print("sure:", res["sure"])
    if a.out:
        Path(a.out).write_text(json.dumps(res, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
