"""G-HIZ değerlendirme (yalnız süre; stdlib): `rows.jsonl` ve `load_log.json` okunur, doğruluk bilgisi (poz, RMSD, PB) OKUNMAZ.

Birincil: girdili görevlerin `wall_s` ortancası (durumu ne olursa olsun; zaman aşımı dahil). Kapı: ortanca < 30 s VE ölçüm geçerli
(kirli örnek oranı <= %5; kirli örnek = `python` ve `ps` dışında bir sürecin >= %25 CPU kullandığı 30 s'lik örnek, tf32 ön kaydındaki tanım).
Betimleyici: bootstrap %95 GA (10000 tekrar, tohum 20261125), yalnız `ok` görevlerin ortancası, aşama ortancaları, ilk 10 görev
(soğuk önbellek) ile kalanın ortancası, GPU ısısı ve saat kısıtlaması.

  python3 hiz_degerlendir.py --run DIR [--out sonuc.json] [--expect N]
"""
import argparse
import json
import random
import statistics as st
from pathlib import Path

LIMIT_S = 30.0
DIRTY_MAX = 0.05
BOOT_N = 10000
BOOT_SEED = 20261125
IGNORED = {"python", "ps"}  # kendi süreç ağacı ve durum denetimi sayılmaz


def dirty_fraction(run: Path):
    p = run / "load_log.json"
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
    return (bad / len(log), len(log)) if log else None


def boot_median_ci(xs):
    rng = random.Random(BOOT_SEED)
    n = len(xs)
    meds = sorted(st.median(xs[rng.randrange(n)] for _ in range(n)) for _ in range(BOOT_N))
    return meds[int(0.025 * BOOT_N)], meds[int(0.975 * BOOT_N) - 1]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--run", required=True)
    ap.add_argument("--out")
    ap.add_argument("--expect", type=int, default=0, help="beklenen görev sayısı (0: denetleme)")
    a = ap.parse_args()
    run = Path(a.run)
    rows = [json.loads(l) for l in (run / "rows.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    if a.expect and len(rows) != a.expect:
        raise SystemExit(f"E_GOREV_SAYISI: {len(rows)} != {a.expect}")
    if len({r["pdb_id"] for r in rows}) != len(rows):
        raise SystemExit("E_KOPYA")
    timed = [r for r in rows if not r["no_input"]]
    walls = [r["wall_s"] for r in timed]
    oks = [r["wall_s"] for r in timed if r["status"] == "ok"]
    status = {}
    for r in rows:
        status[r["status"]] = status.get(r["status"], 0) + 1
    lo, hi = boot_median_ci(walls)
    med = st.median(walls)
    df = dirty_fraction(run)
    valid_prereg = df is not None and df[0] <= DIRTY_MAX
    # tekrar koşusu (Ek 1): süreç ağacına duyarlı sıkı ölçüm (python dahil yabancı yük); iki ölçümden KATI olan geçerliliği belirler
    log = json.loads((run / "load_log.json").read_text(encoding="utf-8")) if (run / "load_log.json").is_file() else []
    strict_entries = [e for e in log if "yabanci" in e]
    strict = (sum(1 for e in strict_entries if e["yabanci"]) / len(strict_entries)) if strict_entries else None
    valid = valid_prereg and (strict is None or strict <= DIRTY_MAX)
    waits = [r.get("bekleme_s", 0.0) for r in rows]
    wcpu = [r["win_cpu_oncesi"] for r in rows if r.get("win_cpu_oncesi") is not None]
    stage = {}
    for k in ("load_model", "build", "featurize", "predict", "rescore"):
        v = [r["timings_s"][k] for r in timed if r.get("timings_s") and k in r["timings_s"]]
        if v:
            stage[k] = round(st.median(v), 2)
    gpu = [r["gpu_after"] for r in rows if isinstance(r.get("gpu_after"), dict) and "temperature.gpu" in r["gpu_after"]]
    temps = [float(g["temperature.gpu"]) for g in gpu]
    thr = [g["clocks_throttle_reasons.active"] for g in gpu]
    res = {"n_gorev": len(rows), "n_girdili_sureli": len(timed), "durum": status,
           "ortanca_wall_s": round(med, 3), "ortanca_ga95": [round(lo, 3), round(hi, 3)], "ortalama_wall_s": round(st.mean(walls), 3),
           "p90_wall_s": round(sorted(walls)[int(0.9 * len(walls)) - 1], 3), "min": round(min(walls), 3), "max": round(max(walls), 3),
           "ok_gorevlerin_ortancasi": round(st.median(oks), 3) if oks else None,
           "ilk10_ortanca": round(st.median(walls[:10]), 3), "kalan_ortanca": round(st.median(walls[10:]), 3) if len(walls) > 10 else None,
           "ilk_gorev_s": walls[0], "asama_ortancalari_s": stage,
           "kirli_ornek": {"oran": None if df is None else round(df[0], 4), "ornek_sayisi": None if df is None else df[1]},
           "olcum_gecerli": valid, "olcum_gecerli_onkayitli_tanim": valid_prereg,
           "yabanci_yuk_sik_olcum": {"oran": None if strict is None else round(strict, 4), "ornek_sayisi": len(strict_entries)},
           "bekleme": {"toplam_s": round(sum(waits), 1), "bekleyen_gorev": sum(1 for x in waits if x > 0)},
           "windows_cpu_gorev_oncesi": {"ortanca": st.median(wcpu), "max": max(wcpu)} if wcpu else None,
           "gpu_isi_max": max(temps) if temps else None,
           "gpu_kisitlama_kodlari_gorev_sonrasi": {c: thr.count(c) for c in sorted(set(thr))},
           "gpu_sm_saati_min_mhz": min((float(g["clocks.sm"]) for g in gpu if g.get("clocks.sm", "").replace(".", "").isdigit()), default=None),
           "zaman_asimi": sum(1 for r in timed if r.get("timed_out")), "limit_s": LIMIT_S}
    res["g_hiz_ortanca_30_alti"] = med < LIMIT_S
    res["sinif"] = ("G-HIZ SAGLANDI" if valid and med < LIMIT_S else "G-HIZ SAGLANMADI" if valid
                    else "OLCUM GECERSIZ (kirli > %5): sonuc kapi sayilmaz, kirlilik nedeni giderilip yeni klasorde yeniden kosulur")
    if a.out:
        Path(a.out).write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
