"""TF32 ön kaydı, aşama 1 (hız kapısı; kristal ligand, RMSD ve PB OKUNMAZ). eval_venv, GPU yok.

Aynı oturumda koşulan iki koşuyu karşılaştırır: B' (configs/kite2_v1_hizli.json, TF32 yok) ve T (configs/kite2_v1_hizli_tf32.json).
Hız kapısı (ONKAYIT.md): T'nin `predict` ortancası B'nin 0,92 katından küçük ya da eşit VE B'den en az 1,0 s kısa. Uçtan uca süre betimleyicidir
(cila adımı TF32'den etkilenmez ve koşudan koşuya 1-2 s oynar; kapıya girmez).
Betimleyici (kristalsız): birinci poz (poses.sdf kayıt 0) T ve B' arasında bayt düzeyinde aynı mı, ağır atom RMSD'si (aynı atom sırası, aynı çerçeve, hizalamasız).

  tf32_asama1.py --b RUN_B --t RUN_T [--out FILE]
"""
import argparse
import json
import statistics as st
from pathlib import Path

import numpy as np
from rdkit import Chem, RDLogger

RDLogger.DisableLog("rdApp.*")
RATIO = 0.92
SAVE_S = 1.0


def rows(run):
    out = {}
    for l in (Path(run) / "rows.jsonl").read_text(encoding="utf-8").splitlines():
        if l.strip():
            r = json.loads(l)
            out[r["pdb_id"]] = r
    return out


def top1(r):
    sdf = Path(r["run_dir"]) / "poses.sdf"
    m = next(iter(Chem.SDMolSupplier(str(sdf), removeHs=False)))
    return m.GetConformer().GetPositions(), (m.GetProp("KITE2_SAMPLE") if m.HasProp("KITE2_SAMPLE") else None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--b", required=True)
    ap.add_argument("--t", required=True)
    ap.add_argument("--out")
    a = ap.parse_args()
    B, T = rows(a.b), rows(a.t)
    ids = sorted(i for i in B if i in T and B[i]["status"] == "ok" and T[i]["status"] == "ok")
    res = {"vaka": len(ids), "durum_b": {i: B[i]["status"] for i in B if B[i]["status"] != "ok"},
           "durum_t": {i: T[i]["status"] for i in T if T[i]["status"] != "ok"}}
    med = lambda d, k: st.median(d[i]["timings_s"][k] for i in ids)  # noqa: E731
    stage = {}
    for lab, d in (("B", B), ("T", T)):
        stage[lab] = {k: round(med(d, k), 2) for k in ("load_model", "predict", "rescore")}
        stage[lab]["wall"] = round(st.median(d[i]["wall_s"] for i in ids), 2)
    res["asama_ortancalari_s"] = stage
    pred_ratio = stage["T"]["predict"] / stage["B"]["predict"]
    wall_save = stage["B"]["wall"] - stage["T"]["wall"]
    pred_save = stage["B"]["predict"] - stage["T"]["predict"]
    res["predict_orani"] = round(pred_ratio, 4)
    res["uctan_uca_kazanc_s"] = round(wall_save, 2)
    res["predict_kazanc_s"] = round(pred_save, 2)
    res["hiz_kapisi_gecti"] = bool(pred_ratio <= RATIO and pred_save >= SAVE_S)
    diff = [t["wall_s"] - b["wall_s"] for b, t in ((B[i], T[i]) for i in ids)]
    res["eslesik_uctan_uca_fark_s"] = {"ortalama": round(st.mean(diff), 2), "ortanca": round(st.median(diff), 2),
                                       "daha_hizli_vaka": sum(1 for x in diff if x < 0)}
    same, rms = 0, []
    for i in ids:
        pb, sb = top1(B[i])
        pt, sT = top1(T[i])
        d = float(np.abs(pb - pt).max())
        same += int(d == 0.0)
        rms.append(float(np.sqrt(((pb - pt) ** 2).sum(-1).mean())))
    res["birinci_poz_farki"] = {"bayt_ayni_vaka": same, "agir_atom_rmsd_ortanca_A": round(st.median(rms), 4),
                                "agir_atom_rmsd_en_buyuk_A": round(max(rms), 4), "rmsd_gt_2A": sum(1 for x in rms if x > 2.0)}
    print(f"vaka {len(ids)}; ortanca (s) B {stage['B']} T {stage['T']}")
    print(f"predict orani {pred_ratio:.3f} (kapi <= {RATIO}); predict kazanc {pred_save:.2f} s (kapi >= {SAVE_S}); uctan uca kazanc {wall_save:.2f} s (betimleyici); eslesik {res['eslesik_uctan_uca_fark_s']}")
    print(f"HIZ KAPISI: {'GECTI' if res['hiz_kapisi_gecti'] else 'GECMEDI'}")
    print("birinci poz T karsi B:", res["birinci_poz_farki"])
    if a.out:
        Path(a.out).write_text(json.dumps(res, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
