"""KITE2 makale figürleri için tidy veri tabloları (eval_venv; dondurulmuş değerlendirme koduyla). Yeni sayı ÜRETMEZ.

Her tablo kayıtlı sonuçlardan türetilir ve kayıtlı değerlere karşı DENETLENİR (tolerans 2e-5, TSV 6 ondalığa yuvarlı olduğu için): uyuşmazlıkta durur.
Kaynaklar: artifacts/20261124T2150Z_holdout_analiz/{birincil,havuz}/ (vaka_degerleri.tsv, rows_kite2_v1.tsv, report.json, havuz_*),
katman_ga.json, baselines/bench_f/results/tum_gorevler.tsv (rakip satırları), splits/holdout_ids.txt.
Bootstrap: kite2.eval.compare (10000 tekrar, tohum 20261004, vaka yeniden örnekleme; birincil analizle aynı).

  ~/kite2_wsl/eval_venv/bin/python -I figur_veri.py
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

# Düzen: Zenodo arşivinde bu betik <arşiv>/figures/ içindedir; depoda artifacts/<ad>/ içindedir.
HERE = Path(__file__).resolve().parent
ZIP = HERE.parent
if (ZIP / "locked_set_analysis").is_dir():
    CODE, A = ZIP / "code" / "src", ZIP / "locked_set_analysis"
    IDS_FILE, BASE_FILE = ZIP / "splits/holdout_ids.txt", ZIP / "comparators/tum_gorevler.tsv"
else:
    ROOT = Path("/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2")
    CODE, A = ROOT / "src", ROOT / "artifacts/20261124T2150Z_holdout_analiz"
    IDS_FILE, BASE_FILE = ROOT / "splits/holdout_ids.txt", ROOT / "baselines/bench_f/results/tum_gorevler.tsv"
sys.path.insert(0, str(CODE))
from kite2.eval import compare  # noqa: E402
from kite2.eval.baselines import load_rows, success_pb  # noqa: E402
from kite2.eval.kite2_rows import read_tsv  # noqa: E402

OUT = HERE / "veri"
OUT.mkdir(exist_ok=True)
SEEDS = (20261201, 20261202, 20261203)
TOL = 2e-5

ids = IDS_FILE.read_text(encoding="utf-8").split()
assert len(ids) == 1284
base = load_rows(BASE_FILE)
prim = {k: v[0] for k, v in read_tsv(A / "birincil/rows_kite2_v1.tsv").items()}  # (pdb, arm, seed) -> satır
rep = json.loads((A / "birincil/report.json").read_text(encoding="utf-8"))
havuz = json.loads((A / "havuz/havuz_report.json").read_text(encoding="utf-8"))
katman_ga = json.loads((A / "katman_ga.json").read_text(encoding="utf-8"))


def tsv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def write(name, rows, fields):
    with open(OUT / name, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(f"{name}: {len(rows)} satır")


def check(label, got, want):
    if abs(got - want) > TOL:
        sys.exit(f"E_DENETIM {label}: {got} != {want}")


vd = tsv(A / "birincil/vaka_degerleri.tsv")
assert [r["pdb_id"] for r in vd] == sorted(ids) or set(r["pdb_id"] for r in vd) == set(ids)
k2 = np.array([float(r["kite2"]) for r in vd])
vina = np.array([float(r["vina"]) for r in vd])
order = [r["pdb_id"] for r in vd]
strata = [r["katman"] for r in vd]

# ---------------- 1. yöntem oranları (vaka düzeyi, %95 bootstrap GA) ----------------
LABEL = {"kite2_v1": "KITE2", "vina": "AutoDock Vina", "gnina": "GNINA 1.3.3", "gnina_pool": "GNINA pool rescoring", "h2": "KITE-Judge (H2)", "h0": "KITE-GA (H0)"}
vec = {"kite2_v1": k2, "vina": vina}
for arm in ("gnina", "gnina_pool", "h2", "h0"):
    vec[arm] = compare.case_values(base, order, arm, success_pb, SEEDS)
WANT = {"kite2_v1": 0.46313603322949115, "vina": 0.4182242990654206, "gnina": 0.5301142263759087, "gnina_pool": 0.5495846313603323,
        "h2": 0.47845275181723773, "h0": 0.3263239875389408}
rows = []
for arm, v in vec.items():
    check("oran " + arm, float(v.mean()), WANT[arm])
    lo, hi = compare.boot_ci(v)
    rows.append({"yontem": LABEL[arm], "anahtar": arm, "oran": f"{v.mean():.6f}", "ga_alt": f"{lo:.6f}", "ga_ust": f"{hi:.6f}", "n_vaka": len(v)})
write("yontem_oranlari.csv", rows, ["yontem", "anahtar", "oran", "ga_alt", "ga_ust", "n_vaka"])

# ---------------- 2. eşleşik fark (KITE2 eksi rakip) ----------------
rows = []
RD = rep["betimleyici_karar_vermez"]["diger_rakipler_eslesik"]
for arm in ("vina", "gnina", "gnina_pool", "h2", "h0"):
    p = compare.paired_bootstrap(k2, vec[arm])
    want = rep["G_DOGRULUK"] if arm == "vina" else RD[arm]
    wd = want["fark"] if arm == "vina" else want["diff"]
    wl = want["ci95"][0]
    check("fark " + arm, p["diff"], wd)
    check("fark_alt " + arm, p["ci95"][0], wl)
    rows.append({"rakip": LABEL[arm], "anahtar": arm, "fark": f"{p['diff']:.6f}", "ga_alt": f"{p['ci95'][0]:.6f}", "ga_ust": f"{p['ci95'][1]:.6f}"})
write("eslesik_fark.csv", rows, ["rakip", "anahtar", "fark", "ga_alt", "ga_ust"])

# ---------------- 3. tohum başına oranlar ----------------
rows = []
TS = rep["betimleyici_karar_vermez"]["tohum_basina"]
for s in SEEDS:
    kk = compare.case_values(prim, order, "kite2_v1", success_pb, (s,))
    vv = compare.case_values(base, order, "vina", success_pb, (s,))
    check(f"tohum {s} kite2", float(kk.mean()), TS[str(s)]["kite2"])
    check(f"tohum {s} vina", float(vv.mean()), TS[str(s)]["vina"])
    rows.append({"tohum": s, "kite2": f"{kk.mean():.6f}", "vina": f"{vv.mean():.6f}", "kite2_basarili_vaka": int(kk.sum()), "vina_basarili_vaka": int(vv.sum())})
write("tohum_oranlari.csv", rows, ["tohum", "kite2", "vina", "kite2_basarili_vaka", "vina_basarili_vaka"])

# ---------------- 4. katmanlar ----------------
rows = []
for name in ("new_target", "known_target_new_ligand", "similar"):
    sel = [i for i, s in enumerate(strata) if s == name]
    g = katman_ga[name]
    kk, vv = k2[sel], vina[sel]
    check("katman n " + name, len(sel), g["n"])
    check("katman fark " + name, float((kk - vv).mean()), g["diff"])
    rows.append({"katman": name, "n": len(sel), "kite2": f"{kk.mean():.6f}", "vina": f"{vv.mean():.6f}", "fark": f"{g['diff']:.6f}",
                 "ga_alt": f"{g['ci95'][0]:.6f}", "ga_ust": f"{g['ci95'][1]:.6f}"})
write("katman.csv", rows, ["katman", "n", "kite2", "vina", "fark", "ga_alt", "ga_ust"])

# ---------------- 5. uyum matrisi (vaka değeri KITE2 karşı Vina) ----------------
from collections import Counter  # noqa: E402

cnt = Counter((round(a * 3), round(b * 3)) for a, b in zip(k2, vina))
rows = [{"kite2_basarili_tohum": a, "vina_basarili_tohum": b, "vaka": cnt.get((a, b), 0)} for a in range(4) for b in range(4)]
assert sum(r["vaka"] for r in rows) == 1284
write("uyum_matrisi.csv", rows, ["kite2_basarili_tohum", "vina_basarili_tohum", "vaka"])

# ---------------- 6. RMSD eşik eğrileri (yalnız RMSD ve RMSD+PB) ----------------
thr = [round(x, 2) for x in np.arange(0.25, 5.0001, 0.05)]
kite_rows = {(p, "kite2_v1", s): r for (p, _a, s), r in prim.items()}
rows = []
for arm in ("kite2_v1", "vina", "gnina", "h2", "h0", "gnina_pool"):
    src = kite_rows if arm == "kite2_v1" else base
    for t in thr:
        for crit, fn in (("RMSD", lambda r, t=t: r.status == "ok" and r.rmsd is not None and r.rmsd <= t),
                         ("RMSD+PB", lambda r, t=t: r.status == "ok" and r.rmsd is not None and r.rmsd <= t and r.pb_valid)):
            v = compare.case_values(src, order, arm, fn, SEEDS)
            rows.append({"yontem": LABEL[arm], "anahtar": arm, "olcut": crit, "esik_A": t, "oran": f"{v.mean():.6f}"})
            if t == 2.0 and crit == "RMSD+PB":
                check("egri 2A " + arm, float(v.mean()), WANT[arm])
write("rmsd_egri.csv", rows, ["yontem", "anahtar", "olcut", "esik_A", "oran"])

# ---------------- 7. görev sonuçları (3852) ----------------
tasks = tsv(A / "birincil/rows_kite2_v1.tsv")
c = Counter()
for r in tasks:
    if r["durum"] != "ok":
        c[r["durum"]] += 1
    elif r["basari_2A"] != "1":
        c["ok_rmsd_2A_ustu"] += 1
    elif r["pb_gecerli"] != "1":
        c["ok_rmsd_2A_icinde_PB_gecersiz"] += 1
    else:
        c["basari"] += 1
GD = rep["betimleyici_karar_vermez"]["gorev_ayrisimi"]
for k, v in c.items():
    check("gorev " + k, v, GD[k])
assert sum(c.values()) == 3852
rows = [{"sonuc": k, "gorev": c[k]} for k in ("basari", "ok_rmsd_2A_icinde_PB_gecersiz", "ok_rmsd_2A_ustu", "E_INPUT_MISSING", "E_NO_VALID_SAMPLE", "E_RES_NUMBERING")]
write("gorev_sonuc.csv", rows, ["sonuc", "gorev"])

# ---------------- 8. seçiciler (S1 ve S2) ve havuz kapsamı ----------------
hv = tsv(A / "havuz/havuz_vaka_degerleri.tsv")
assert [r["pdb_id"] for r in hv] == order
rules = [("C0", "C0 (default, ChemPLP top-1)"), ("C1", "C1 (highest mean CNN)"), ("C2", "C2 (best CNN in top-5 ChemPLP)"), ("C3", "C3 (rank sum)"), ("S2", "S2 (first PB-valid)")]
c0 = np.array([float(r["C0_pb"]) for r in hv])
rows = []
for key, lab in rules:
    v = np.array([float(r[key + "_pb"]) for r in hv])
    want = havuz["kural"]["pb"][key]
    check("secici " + key, float(v.mean()), want["vaka_degeri_orani"])
    lo, hi = compare.boot_ci(v)
    if key == "C0":
        d, dl, du = "", "", ""
    else:
        pd_ = compare.paired_bootstrap(v, c0)
        check("secici fark " + key, pd_["diff"], want["C0_a_gore_fark_ve_ga"]["diff"])
        d, dl, du = f"{pd_['diff']:.6f}", f"{pd_['ci95'][0]:.6f}", f"{pd_['ci95'][1]:.6f}"
    rows.append({"kural": key, "etiket": lab, "oran": f"{v.mean():.6f}", "ga_alt": f"{lo:.6f}", "ga_ust": f"{hi:.6f}", "fark_C0": d, "fark_ga_alt": dl, "fark_ga_ust": du})
cov = np.array([float(r["kapsam_pb"]) for r in hv])
check("kapsam", float(cov.mean()), havuz["kapsam_vaka_degeri"]["pb"])
lo, hi = compare.boot_ci(cov)
rows.append({"kural": "Pool", "etiket": "Ten-sample pool coverage (any pose RMSD<=2 A and PB-valid)", "oran": f"{cov.mean():.6f}", "ga_alt": f"{lo:.6f}", "ga_ust": f"{hi:.6f}", "fark_C0": "", "fark_ga_alt": "", "fark_ga_ust": ""})
write("secici.csv", rows, ["kural", "etiket", "oran", "ga_alt", "ga_ust", "fark_C0", "fark_ga_alt", "fark_ga_ust"])
print("TUM DENETIMLER GECTI")
