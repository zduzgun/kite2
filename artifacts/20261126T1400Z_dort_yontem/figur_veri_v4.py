"""KITE2 makale şekilleri için tidy veri tabloları, dört yöntemli karşılaştırma (eval_venv; dondurulmuş değerlendirme koduyla).

Yöntemler: KITE2 (ChemPLP seçimi, birincil), KITE2 (üç CNN seçimi, C1, ön kayıtlı ikincil), AutoDock Vina, GNINA 1.3.3, Boltz-2.
Yeni docking ve yeni tahmin YOKTUR. Kaynaklar:
  - artifacts/20261124T2150Z_holdout_analiz/: birincil/rows_kite2_v1.tsv, birincil/report.json, havuz/*, s1_secimler/*, katman_ga.json
  - girdi/havuz_done.jsonl: C1 ile seçilen pozların RMSD ve PB kayıtları (havuz.py çıktısı, 20261124T2150Z)
  - baselines/bench_f/results/tum_gorevler.tsv: Vina ve GNINA satırları (dondurulmuş)
  - artifacts/20261126T1230Z_boltz2_kilitli/rows_boltz2_kilitli.tsv: Boltz-2 pozlarının KITE2 değerlendiricisiyle yeniden değerlendirmesi
    (ON KAYIT.md; PoseBusters hazırlanmış reseptöre karşı)
  - baselines/bench_f/results/KAYIT24_SONRADAN_DUZELTME/rows_boltz2_kayit24.jsonl: arşivlenmiş Boltz-2 RMSD (PB'siz), çapraz denetim
Bootstrap: kite2.eval.compare (10000 tekrar, tohum 20261004, vaka yeniden örnekleme; birincil analizle aynı).
Her tablo kayıtlı sonuçlara karşı DENETLENİR (tolerans 2e-5): uyuşmazlıkta durur.

  ~/kite2_wsl/eval_venv/bin/python -I figur_veri_v4.py
"""
import csv
import json
import os
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ZIP = HERE.parent
if (ZIP / "locked_set_analysis").is_dir():  # Zenodo arşivi
    CODE, A = ZIP / "code" / "src", ZIP / "locked_set_analysis"
    IDS_FILE, BASE_FILE = ZIP / "splits/holdout_ids.txt", ZIP / "comparators/tum_gorevler_vina_gnina_boltz2.tsv"
    B2 = ZIP / "boltz2_locked_set/rows_boltz2_kilitli.tsv"
    K24 = ZIP / "comparators/rows_boltz2_kayit24.jsonl"
    HD = HERE / "girdi/havuz_done.jsonl"
else:
    ROOT = Path("/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2")
    CODE, A = ROOT / "src", ROOT / "artifacts/20261124T2150Z_holdout_analiz"
    IDS_FILE, BASE_FILE = ROOT / "splits/holdout_ids.txt", ROOT / "baselines/bench_f/results/tum_gorevler.tsv"
    B2 = ROOT / "artifacts/20261126T1230Z_boltz2_kilitli/rows_boltz2_kilitli.tsv"
    K24 = ROOT / "baselines/bench_f/results/KAYIT24_SONRADAN_DUZELTME/rows_boltz2_kayit24.jsonl"
    HD = HERE / "girdi/havuz_done.jsonl"
sys.path.insert(0, str(CODE))
from kite2.eval import compare  # noqa: E402
from kite2.eval.baselines import BaselineRow, load_rows, success_pb  # noqa: E402
from kite2.eval.kite2_rows import read_tsv  # noqa: E402

# KITE2_VERI_OUT ve KITE2_B2_TSV yalniz yerlesim denemeleri icindir (gecici, sonuc degildir); varsayilanlar gercek yollardir
OUT = Path(os.environ.get("KITE2_VERI_OUT", HERE / "veri"))
OUT.mkdir(exist_ok=True, parents=True)
if os.environ.get("KITE2_B2_TSV"):
    B2 = Path(os.environ["KITE2_B2_TSV"])
SEEDS = (20261201, 20261202, 20261203)
TOL = 2e-5

LABEL = {"kite2_v1": "KITE2 (ChemPLP)", "kite2_c1": "KITE2 (3-CNN)", "vina": "AutoDock Vina", "gnina": "GNINA 1.3.3", "boltz2": "Boltz-2"}
ORDER = ("kite2_v1", "kite2_c1", "vina", "gnina", "boltz2")
WANT = {"kite2_v1": 0.46313603322949115, "kite2_c1": 0.49558670820353057, "vina": 0.4182242990654206, "gnina": 0.5301142263759087}

ids = IDS_FILE.read_text(encoding="utf-8").split()
assert len(ids) == 1284
base = load_rows(BASE_FILE)
prim = {k: v[0] for k, v in read_tsv(A / "birincil/rows_kite2_v1.tsv").items()}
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


# ------------------------------------------------------------ satır kümesi: tüm yöntemler (pdb, yöntem, tohum)
vd = tsv(A / "birincil/vaka_degerleri.tsv")
order = [r["pdb_id"] for r in vd]
assert set(order) == set(ids) and len(order) == 1284
strata = {r["pdb_id"]: r["katman"] for r in vd}
ALL = {}
for (p, _a, s), r in prim.items():
    ALL[(p, "kite2_v1", s)] = r
for arm in ("vina", "gnina"):
    for (p, a, s), r in base.items():
        if a == arm:
            ALL[(p, arm, s)] = r

# ---- Boltz-2 (kilitli küme yeniden değerlendirmesi)
b2 = tsv(B2)
assert len(b2) == 3852, len(b2)
b2_by = {}
borderline = []
for r in b2:
    p, s = r["pdb_id"], int(r["tohum"])
    ok = r["sym_durum"] == "ok"
    rm = float(r["sym_rmsd"]) if ok and r["sym_rmsd"] else None
    if rm is not None and abs(rm - 2.0) < 1.5e-4:
        borderline.append((p, s, rm))
    b2_by[(p, s)] = r
    ALL[(p, "boltz2", s)] = BaselineRow(pdb_id=p, arm="boltz2", seed=s, status=r["sym_durum"], rmsd=rm,
                                        success_2a=bool(rm is not None and rm <= 2.0), pb_valid=bool(int(r["sym_pb_hazirlanmis"])),
                                        stratum=r["katman"], primary_1478=r["birincil_1478"] == "1", producer="Boltz-2")
if borderline:
    sys.exit(f"E_SINIR_RMSD (4 ondalıkla 2,0 Å'a çok yakın, tam duyarlıkla yeniden hesaplanmalı): {borderline}")
assert len(b2_by) == 3852 and {p for p, _ in b2_by} == set(ids)

# ---- C1 (üç CNN seçimi): havuz.py ile aynı kural; poz kayıtları havuz_done.jsonl'de
sel = {}
for s in SEEDS:
    sel[s] = json.loads((A / f"s1_secimler/seed_{s}/secimler.json").read_text(encoding="utf-8"))["cases"]
done = {}
for line in HD.read_text(encoding="utf-8").splitlines():
    if line.strip():
        d = json.loads(line)
        done[tuple(d["key"])] = d["res"]
c1_n_diff = 0
for p in ids:
    cid = p.lower()
    for s in SEEDS:
        pool = done.get(("havuz", cid, s, -1))
        if not pool:
            continue
        i = sel[s][cid]["C1"]
        c1_n_diff += int(i != 0)
        rec = pool[0] if i == 0 else (done.get(("rafine", cid, s, i)) or [None])[0]
        if rec is None or rec["rmsd"] is None:
            continue
        ALL[(p, "kite2_c1", s)] = BaselineRow(pdb_id=p, arm="kite2_c1", seed=s, status="ok", rmsd=float(rec["rmsd"]),
                                              success_2a=float(rec["rmsd"]) <= 2.0, pb_valid=bool(rec["pb"]),
                                              stratum=strata[p], primary_1478=True, producer="KITE2")
check("C1 farklı seçilen görev", c1_n_diff, havuz["secim_kaydi_0dan_farkli_gorev"]["C1"])

# ------------------------------------------------------------ vaka vektörleri
vec = {arm: compare.case_values(ALL, order, arm, success_pb, SEEDS) for arm in ORDER}
for arm, want in WANT.items():
    check("oran " + arm, float(vec[arm].mean()), want)
hv = tsv(A / "havuz/havuz_vaka_degerleri.tsv")
assert [r["pdb_id"] for r in hv] == order
c1_rec = np.array([float(r["C1_pb"]) for r in hv])
# havuz_vaka_degerleri.tsv 6 ondalığa yuvarlı yazılmıştır
assert float(np.max(np.abs(vec["kite2_c1"] - c1_rec))) < 1e-6, "C1 yeniden kurulumu havuz raporuyla vaka vaka uyuşmuyor"
print("C1 vaka vektörü havuz raporuyla birebir aynı")

# ------------------------------------------------------------ 1. yöntem oranları
rows = []
for arm in ORDER:
    lo, hi = compare.boot_ci(vec[arm])
    rows.append({"yontem": LABEL[arm], "anahtar": arm, "oran": f"{vec[arm].mean():.6f}", "ga_alt": f"{lo:.6f}", "ga_ust": f"{hi:.6f}", "n_vaka": len(vec[arm])})
write("yontem_oranlari.csv", rows, ["yontem", "anahtar", "oran", "ga_alt", "ga_ust", "n_vaka"])

# ------------------------------------------------------------ 2. eşleşik fark (KITE2 varyantı eksi satırdaki yöntem)
rows = []
for ref in ("kite2_v1", "kite2_c1"):
    for arm in ORDER:
        if arm == ref:
            continue
        p = compare.paired_bootstrap(vec[ref], vec[arm])
        rows.append({"ref_anahtar": ref, "ref": LABEL[ref], "anahtar": arm, "rakip": LABEL[arm], "fark": f"{p['diff']:.6f}",
                     "ga_alt": f"{p['ci95'][0]:.6f}", "ga_ust": f"{p['ci95'][1]:.6f}"})
        if (ref, arm) == ("kite2_v1", "vina"):
            check("G_DOGRULUK fark", p["diff"], rep["G_DOGRULUK"]["fark"])
            check("G_DOGRULUK alt", p["ci95"][0], rep["G_DOGRULUK"]["ci95"][0])
            check("G_DOGRULUK ust", p["ci95"][1], rep["G_DOGRULUK"]["ci95"][1])
        if (ref, arm) == ("kite2_c1", "kite2_v1"):
            w = havuz["kural"]["pb"]["C1"]["C0_a_gore_fark_ve_ga"]
            check("C1-C0 fark", p["diff"], w["diff"])
        if (ref, arm) == ("kite2_c1", "vina"):
            w = havuz["kural"]["pb"]["C1"]["vina_ya_gore_fark_ve_ga"]
            check("C1-Vina fark", p["diff"], w["diff"])
            check("C1-Vina alt", p["ci95"][0], w["ci95"][0])
        if (ref, arm) == ("kite2_v1", "gnina"):
            w = rep["betimleyici_karar_vermez"]["diger_rakipler_eslesik"]["gnina"]
            check("fark GNINA", p["diff"], w["diff"])
            check("fark GNINA alt", p["ci95"][0], w["ci95"][0])
write("eslesik_fark.csv", rows, ["ref_anahtar", "ref", "anahtar", "rakip", "fark", "ga_alt", "ga_ust"])

# ------------------------------------------------------------ 3. tohum başına oranlar (tüm yöntemler)
rows = []
TS = rep["betimleyici_karar_vermez"]["tohum_basina"]
for s in SEEDS:
    for arm in ORDER:
        v = compare.case_values(ALL, order, arm, success_pb, (s,))
        rows.append({"tohum": s, "anahtar": arm, "yontem": LABEL[arm], "oran": f"{v.mean():.6f}", "basarili_gorev": int(v.sum())})
        if arm in ("kite2_v1", "vina"):
            check(f"tohum {s} {arm}", float(v.mean()), TS[str(s)]["kite2" if arm == "kite2_v1" else "vina"])
write("tohum_oranlari.csv", rows, ["tohum", "anahtar", "yontem", "oran", "basarili_gorev"])

# ------------------------------------------------------------ 4. katmanlar: oranlar ve eşleşik farklar (post hoc, betimleyici)
rows, rows_f = [], []
for name in ("new_target", "known_target_new_ligand", "similar"):
    sel_i = [i for i, p in enumerate(order) if strata[p] == name]
    g = katman_ga[name]
    check("katman n " + name, len(sel_i), g["n"])
    for arm in ORDER:
        rows.append({"katman": name, "n": len(sel_i), "anahtar": arm, "yontem": LABEL[arm], "oran": f"{vec[arm][sel_i].mean():.6f}"})
    for ref in ("kite2_v1", "kite2_c1"):
        for arm in ORDER:
            if arm == ref:
                continue
            p = compare.paired_bootstrap(vec[ref][sel_i], vec[arm][sel_i])
            rows_f.append({"katman": name, "n": len(sel_i), "ref_anahtar": ref, "anahtar": arm, "fark": f"{p['diff']:.6f}",
                           "ga_alt": f"{p['ci95'][0]:.6f}", "ga_ust": f"{p['ci95'][1]:.6f}"})
            if (ref, arm) == ("kite2_v1", "vina"):
                check("katman fark " + name, p["diff"], g["diff"])
                check("katman fark alt " + name, p["ci95"][0], g["ci95"][0])
write("katman_oranlari.csv", rows, ["katman", "n", "anahtar", "yontem", "oran"])
write("katman_fark.csv", rows_f, ["katman", "n", "ref_anahtar", "anahtar", "fark", "ga_alt", "ga_ust"])

# ------------------------------------------------------------ 5. uyum matrisi (KITE2 ChemPLP karşı Vina; değişmedi)
cnt = Counter((round(a * 3), round(b * 3)) for a, b in zip(vec["kite2_v1"], vec["vina"]))
rows = [{"kite2_basarili_tohum": a, "vina_basarili_tohum": b, "vaka": cnt.get((a, b), 0)} for a in range(4) for b in range(4)]
assert sum(r["vaka"] for r in rows) == 1284
write("uyum_matrisi.csv", rows, ["kite2_basarili_tohum", "vina_basarili_tohum", "vaka"])

# ------------------------------------------------------------ 6. RMSD eşik eğrileri
thr = [round(x, 2) for x in np.arange(0.25, 5.0001, 0.05)]
rows = []
for arm in ORDER:
    for t in thr:
        for crit, fn in (("RMSD", lambda r, t=t: r.status == "ok" and r.rmsd is not None and r.rmsd <= t),
                         ("RMSD+PB", lambda r, t=t: r.status == "ok" and r.rmsd is not None and r.rmsd <= t and r.pb_valid)):
            v = compare.case_values(ALL, order, arm, fn, SEEDS)
            rows.append({"yontem": LABEL[arm], "anahtar": arm, "olcut": crit, "esik_A": t, "oran": f"{v.mean():.6f}"})
            if t == 2.0 and crit == "RMSD+PB":
                # BENCH_F'de basari_2A bayrağı tam duyarlıklı RMSD'den; eğri ile birincil oran 4 ondalıklı RMSD'ye dayanır
                check("egri 2A " + arm, float(v.mean()), float(vec[arm].mean()))
write("rmsd_egri.csv", rows, ["yontem", "anahtar", "olcut", "esik_A", "oran"])

# ------------------------------------------------------------ 7. KITE2 görev sonuçları (3852; değişmedi)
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

# ------------------------------------------------------------ 8. seçiciler (S1 ve S2) ve havuz kapsamı (değişmedi)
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

# ------------------------------------------------------------ 9. Boltz-2 görev dökümü (3852)
cb = Counter()
for (p, s), r in b2_by.items():
    st = r["sym_durum"]
    pb_ok = bool(int(r["sym_pb_hazirlanmis"]))
    rm = float(r["sym_rmsd"]) if st == "ok" else None
    if st == "ok":
        if rm > 2.0:
            cb["ok_rmsd_2A_ustu"] += 1
        elif not pb_ok:
            cb["ok_rmsd_2A_icinde_PB_gecersiz"] += 1
        else:
            cb["basari"] += 1
    elif st in ("E_NOT_RUN_BIG",) or r["dondurulmus_durum"] == "E_NOT_RUN_BIG":
        cb["calistirilmadi_buyuk"] += 1
    elif r["dondurulmus_durum"] == "E_OOM":
        cb["bellek_yetersiz"] += 1
    elif st == "E_NO_BOLTZ_INPUT":
        cb["girdi_yok"] += 1
    else:
        cb["diger_hata:" + st] += 1
assert sum(cb.values()) == 3852
rows = [{"sonuc": k, "gorev": v} for k, v in sorted(cb.items(), key=lambda kv: -kv[1])]
write("boltz2_gorev_sonuc.csv", rows, ["sonuc", "gorev"])

# ------------------------------------------------------------ 10. Boltz-2 değerlendirme duyarlılıkları ve arşiv çapraz denetimi
def rate(fn):
    return float(np.mean([np.mean([bool(fn(b2_by[(p, s)])) for s in SEEDS]) for p in ids]))


def ok(r):
    return r["sym_durum"] == "ok"


k2_rmsd_only = compare.case_values(ALL, order, "kite2_v1", lambda r: r.status == "ok" and r.success_2a, SEEDS)
b2_rmsd_only_v = compare.case_values(ALL, order, "boltz2", lambda r: r.status == "ok" and r.success_2a, SEEDS)
# arşivlenmiş Kayıt 24 (PB'siz) kilitli kümede
k24 = {}
for line in K24.read_text(encoding="utf-8").splitlines():
    if line.strip():
        d = json.loads(line)
        k24[(d["pdb_id"], int(d["seed"]))] = d
idset = set(ids)
k24_rows = {(p, "k24", s): BaselineRow(pdb_id=p, arm="k24", seed=s, status=d["status"], rmsd=d["rmsd"],
                                       success_2a=bool(d["rmsd"] is not None and d["rmsd"] <= 2.0), pb_valid=True,
                                       stratum="", primary_1478=True, producer="Boltz-2")
            for (p, s), d in k24.items() if p in idset}
k24_v = compare.case_values(k24_rows, order, "k24", lambda r: r.status == "ok" and r.success_2a, SEEDS)
frozen_v = compare.case_values(base, order, "boltz2", lambda r: r.status == "ok" and r.success_2a, SEEDS)
both_ok = [(p, s) for (p, s) in b2_by if ok(b2_by[(p, s)]) and k24.get((p, s), {}).get("status") == "ok"]
dd = np.array([float(b2_by[k]["sym_rmsd"]) - k24[k]["rmsd"] for k in both_ok])
agree_cls = sum((float(b2_by[k]["sym_rmsd"]) <= 2.0) == (k24[k]["rmsd"] <= 2.0) for k in both_ok)
only_new = sum(1 for k in b2_by if ok(b2_by[k]) and k24.get(k, {}).get("status") != "ok")
only_k24 = sum(1 for k in b2_by if k24.get(k, {}).get("status") == "ok" and not ok(b2_by[k]))
sens = [
    ("Primary: RMSD ≤ 2 Å and PoseBusters on the prepared receptor, permutation-aware chain matching", float(vec["boltz2"].mean())),
    ("RMSD ≤ 2 Å only (no PoseBusters), same poses", float(b2_rmsd_only_v.mean())),
    ("RMSD ≤ 2 Å and PoseBusters on the protein predicted by Boltz-2 itself", rate(lambda r: ok(r) and float(r["sym_rmsd"]) <= 2.0 and int(r["sym_pb_tahmin"]))),
    ("RMSD ≤ 2 Å and PoseBusters on the prepared receptor, single fixed chain matching", rate(lambda r: r["fixed_durum"] == "ok" and float(r["fixed_rmsd"]) <= 2.0 and int(r["fixed_pb_hazirlanmis"]))),
    ("Archived record 24 (RMSD ≤ 2 Å only, no PoseBusters), locked set", float(k24_v.mean())),
    ("Frozen BENCH_F rows (RMSD ≤ 2 Å only, before the symmetry correction), locked set", float(frozen_v.mean())),
]
write("boltz2_duyarlilik.csv", [{"tanim": a, "oran": f"{b:.6f}"} for a, b in sens], ["tanim", "oran"])
uyum = {"ortak_ok_gorev": len(both_ok), "ort_fark_yeni_eksi_k24_A": float(dd.mean()), "medyan_mutlak_fark_A": float(np.median(np.abs(dd))),
        "fark_ustu_0_01_A": int((np.abs(dd) > 0.01).sum()), "yeni_daha_kucuk_0_01": int((dd < -0.01).sum()), "yeni_daha_buyuk_0_01": int((dd > 0.01).sum()),
        "basari_sinifi_ayni": int(agree_cls), "yalniz_yeni_ok": only_new, "yalniz_k24_ok": only_k24,
        "kilitli_kume_k24_gorev": len(k24_rows)}
(OUT / "boltz2_k24_uyum.json").write_text(json.dumps(uyum, indent=1, ensure_ascii=False), encoding="utf-8")
print("Boltz-2 / Kayıt 24 uyum:", json.dumps(uyum, ensure_ascii=False))
print("KITE2 RMSD-only:", float(k2_rmsd_only.mean()), "Boltz-2 RMSD-only:", float(b2_rmsd_only_v.mean()))

# ------------------------------------------------------------ 11. kısıtlı payda duyarlılığı: hazırlık girdisi olan ve Boltz-2'nin koşturulduğu vakalar
keep = []
for i, p in enumerate(order):
    stats_p = {b2_by[(p, s)]["dondurulmus_durum"] for s in SEEDS}
    no_input = any(ALL[(p, "kite2_v1", s)].status == "E_INPUT_MISSING" for s in SEEDS)
    if no_input or stats_p & {"E_NOT_RUN_BIG", "E_OOM"}:
        continue
    keep.append(i)
rows = []
for arm in ORDER:
    v = vec[arm][keep]
    lo, hi = compare.boot_ci(v)
    rows.append({"kume": "girdili_ve_boltz2_kosulan", "n_vaka": len(keep), "anahtar": arm, "yontem": LABEL[arm], "oran": f"{v.mean():.6f}",
                 "ga_alt": f"{lo:.6f}", "ga_ust": f"{hi:.6f}", "ref_anahtar": "", "fark": "", "fark_ga_alt": "", "fark_ga_ust": ""})
for ref in ("kite2_v1", "kite2_c1"):
    for arm in ORDER:
        if arm == ref:
            continue
        p = compare.paired_bootstrap(vec[ref][keep], vec[arm][keep])
        rows.append({"kume": "girdili_ve_boltz2_kosulan", "n_vaka": len(keep), "anahtar": arm, "yontem": LABEL[arm], "oran": "", "ga_alt": "", "ga_ust": "",
                     "ref_anahtar": ref, "fark": f"{p['diff']:.6f}", "fark_ga_alt": f"{p['ci95'][0]:.6f}", "fark_ga_ust": f"{p['ci95'][1]:.6f}"})
write("duyarlilik_kisitli.csv", rows, ["kume", "n_vaka", "anahtar", "yontem", "oran", "ga_alt", "ga_ust", "ref_anahtar", "fark", "fark_ga_alt", "fark_ga_ust"])
print("TUM DENETIMLER GECTI")
