"""Iki koşu klasorunu karsilastirir: poses.sdf bayt esligi ve result.json bilimsel alanlari.

Kullanim: python karsilastir.py <referans klasor> <aday klasor> [etiket]
Cikis: 0 hepsi esit, 1 fark var. Yol ve sure alanlari (anahtar adi _s ile biten, 'inputs', 'timings_s') disarida tutulur.
"""
import hashlib
import json
import sys
from pathlib import Path

VOLATILE = {"inputs", "timings_s", "wall_s_in_process", "polish_workers", "traceback", "cuequivariance_warning"}


def clean(o):
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items() if k not in VOLATILE and not k.endswith("_s")}
    if isinstance(o, list):
        return [clean(x) for x in o]
    return o


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def diff_paths(a, b, pre=""):
    out = []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append(f"{pre}/{k}: yalniz {'aday' if k not in a else 'referans'}")
            else:
                out += diff_paths(a[k], b[k], f"{pre}/{k}")
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            out += diff_paths(x, y, f"{pre}[{i}]")
    elif a != b:
        out.append(f"{pre}: {str(a)[:60]} != {str(b)[:60]}")
    return out


def compare_dir(ref, cand):
    res = {"poses_sdf_ayni": None, "result_json_ayni": None, "farklar": []}
    pr, pc = Path(ref) / "poses.sdf", Path(cand) / "poses.sdf"
    if not pr.is_file() or not pc.is_file():
        res["farklar"].append("poses.sdf eksik")
        return res
    res["poses_sdf_ayni"] = sha(pr) == sha(pc)
    res["poses_sha256"] = sha(pc)[:16]
    jr = clean(json.loads((Path(ref) / "result.json").read_text(encoding="utf-8")))
    jc = clean(json.loads((Path(cand) / "result.json").read_text(encoding="utf-8")))
    d = diff_paths(jr, jc)
    res["result_json_ayni"] = not d
    res["farklar"] += d[:15]
    return res


if __name__ == "__main__":
    ref, cand = Path(sys.argv[1]), Path(sys.argv[2])
    label = sys.argv[3] if len(sys.argv) > 3 else cand.name
    if (ref / "screen_summary.jsonl").is_file():
        # tarama: ozet satirlari ve ligand klasorleri
        def row_clean(line):
            d = json.loads(line)
            if d.get("event") == "start":  # baslangic olayindaki yol alanlari (girdi klasoru) kosuya ozgudur
                for k in ("receptor", "box", "ligands"):
                    d.pop(k, None)
            return clean(d)

        sr = [row_clean(l) for l in (ref / "screen_summary.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
        sc = [row_clean(l) for l in (cand / "screen_summary.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
        d = diff_paths(sr, sc)
        per = {}
        for sub in sorted(p.name for p in ref.iterdir() if p.is_dir()):
            if (cand / sub).is_dir():
                per[sub] = compare_dir(ref / sub, cand / sub)
        ok = (not d) and per and all(v["poses_sdf_ayni"] and v["result_json_ayni"] for v in per.values())
        print(json.dumps({"etiket": label, "tur": "screen", "ozet_ayni": not d, "ozet_farklari": d[:10], "ligandlar": per, "ESIT": bool(ok)}, ensure_ascii=False))
        sys.exit(0 if ok else 1)
    r = compare_dir(ref, cand)
    r["etiket"] = label
    r["ESIT"] = bool(r["poses_sdf_ayni"] and r["result_json_ayni"])
    print(json.dumps(r, ensure_ascii=False))
    sys.exit(0 if r["ESIT"] else 1)
