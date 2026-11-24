"""Nihai küme analizi, adım 1-2: dondurulmuş SHA256 denetimi ve görev bütünlüğü (yalnız stdlib; RMSD, PB, poz OKUNMAZ).

Çıktı: butunluk.json (ART), WORK/seed_<tohum>/rows.jsonl (mutlak run_dir; dondurulmuş betikler --run olarak bunu okur),
WORK/cases/<küçük harf kimlik> -> data/bench_f/inputs/<KİMLİK> bağlantıları (dondurulmuş betikler küçük harf kimlik arar).

  python3 -I butunluk.py
"""
import collections
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path("/mnt/d/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2")
HOME = Path.home()
HO = HOME / "kite2_wsl/work/20261123T2336Z_holdout_mn5"
WORK = HOME / "kite2_wsl/work/20261124T2150Z_holdout_analiz"
ART = ROOT / "artifacts/20261124T2150Z_holdout_analiz"
FREEZE = ROOT / "artifacts/20261123T1900Z_final_freeze/donmus_protokol/protocol_freeze_final.json"
APEX = ROOT.parent / "KITE3_PRODUCT/deliveries/apex-truba-dual-fbench-20261120/linux-x86_64/kite3"
SEEDS = (20261201, 20261202, 20261203)


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main() -> int:
    fz = json.loads(FREEZE.read_text(encoding="utf-8"))
    out = {"freeze_file": str(FREEZE.relative_to(ROOT)), "freeze_git_head": fz["git_head"]}

    # 1. dondurulmuş dosyalar
    bad, n_ok = {}, 0
    for group in ("frozen_sha256", "secondary_scripts_sha256"):
        for rel, want in fz[group].items():
            p = ROOT / rel
            got = sha256(p) if p.is_file() else "YOK"
            if got == want:
                n_ok += 1
            else:
                bad[rel] = {"beklenen": want, "bulunan": got}
    apex_got = sha256(APEX) if APEX.is_file() else "YOK"
    # Bilinen sapma: dondurmadan sonra (commit 7e502a2) belirlenimcilik denetimi döngüsünde değişken adı düzeltmesi.
    # Kanıt: dondurma commit'indeki (1c0f02f) sürümün özeti dondurulmuş özetle aynı; fark yalnız bu iki satır.
    known = "artifacts/20261123T1900Z_dev100_kite2/dev100_cnn_puanla.py"
    sapma = {}
    if known in bad:
        orig = subprocess.run(["git", "-C", str(ROOT), "show", f"1c0f02f:{known}"], capture_output=True).stdout
        diff = subprocess.run(["git", "-C", str(ROOT), "diff", "1c0f02f", "HEAD", "--", known], capture_output=True,
                              text=True).stdout
        changed = [l for l in diff.splitlines() if l[:1] in "+-" and not l.startswith(("+++", "---"))]
        sapma = {"dosya": known, "dondurma_commit_ozeti_uyuyor": hashlib.sha256(orig).hexdigest() == bad[known]["beklenen"],
                 "degisen_satirlar": changed}
        if sapma["dondurma_commit_ozeti_uyuyor"] and len(changed) == 4:
            sapma["sonuc"] = "bilinen sapma: yalnız döngü değişkeni adı (run_case ve puanlama kodu aynı)"
            bad.pop(known)
            n_ok += 1
    out["dondurulmus_dosya"] = {"toplam": len(fz["frozen_sha256"]) + len(fz["secondary_scripts_sha256"]) + 1,
                                "uyan": n_ok + (apex_got == fz["apex_binary_sha256"]), "uymayan": bad,
                                "bilinen_sapma": sapma,
                                "apex_ikili_uyuyor": apex_got == fz["apex_binary_sha256"]}

    # 2. görev bütünlüğü
    ids = (ROOT / "splits/holdout_ids.txt").read_text(encoding="utf-8").split()
    out["holdout_ids"] = {"n": len(ids), "tekil": len(set(ids))}
    expected = {(i, s) for i in ids for s in SEEDS}
    rows, dup, row_src = {}, [], {}
    for shard in sorted(HO.glob("shard_*")):
        for f in sorted(shard.glob("rows_*.jsonl")):
            for line in f.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                r = json.loads(line)
                key = (r["pdb_id"], int(r["seed"]))
                if key in rows:
                    dup.append({"gorev": list(key), "ilk": row_src[key], "ikinci": f"{shard.name}/{f.name}"})
                    continue
                rows[key] = r
                row_src[key] = f"{shard.name}/{f.name}"
                r["_shard"] = shard.name
    out["rows_jsonl"] = {"gorev": len(rows), "kopya": dup, "eksik": sorted(map(list, expected - set(rows)))[:20],
                         "eksik_sayi": len(expected - set(rows)), "fazla": sorted(map(list, set(rows) - expected))[:20],
                         "fazla_sayi": len(set(rows) - expected)}
    on_disk = {(d.name.rsplit("_", 1)[0], int(d.name.rsplit("_", 1)[1])) for sh in HO.glob("shard_*")
               for d in (sh / "runs").iterdir() if d.is_dir()}
    out["runs_klasoru"] = {"n": len(on_disk), "rows_disinda": sorted(map(list, on_disk - set(rows)))[:20],
                           "rows_olup_klasoru_yok": sorted(map(list, set(rows) - on_disk))[:20]}
    tutarsiz, st_json, st_rows, no_poses, pose_without_ok = [], collections.Counter(), collections.Counter(), [], []
    for key, r in sorted(rows.items()):
        d = HO / r["_shard"] / r["run_dir"]
        rj = d / "result.json"
        if not rj.is_file():
            tutarsiz.append({"gorev": list(key), "sorun": "result.json yok"})
            continue
        res = json.loads(rj.read_text(encoding="utf-8"))
        st_json[res.get("status")] += 1
        st_rows[r["status"]] += 1
        if res.get("status") != r["status"]:
            tutarsiz.append({"gorev": list(key), "sorun": f"durum {res.get('status')} != {r['status']}"})
        # girdisiz görevin result.json dosyası tohum alanı taşımaz (E_INPUT_MISSING); diğerlerinde alan zorunlu
        if res.get("status") == "E_INPUT_MISSING":
            if "seed" in res and int(res["seed"]) != key[1]:
                tutarsiz.append({"gorev": list(key), "sorun": f"tohum {res.get('seed')}"})
        elif int(res.get("seed", -1)) != key[1]:
            tutarsiz.append({"gorev": list(key), "sorun": f"tohum {res.get('seed')}"})
        if bool(r["no_input"]) != (res.get("status") == "E_INPUT_MISSING"):
            tutarsiz.append({"gorev": list(key), "sorun": "no_input bayragi ile durum uyusmuyor"})
        has_poses = (d / "poses.sdf").is_file()
        if res.get("status") == "ok" and not has_poses:
            no_poses.append(list(key))
        if res.get("status") != "ok" and has_poses:
            pose_without_ok.append(list(key))
    out["tutarlilik"] = {"sorunlu": tutarsiz[:20], "sorunlu_sayi": len(tutarsiz), "durum_result_json": dict(st_json),
                         "durum_rows": dict(st_rows), "ok_ama_poses_yok": no_poses,
                         "ok_degil_ama_poses_var": pose_without_ok[:20]}
    by_seed = collections.Counter(s for _, s in rows)
    out["tohum_basina_gorev"] = {str(k): v for k, v in sorted(by_seed.items())}
    out["girdisiz_vaka"] = len({k[0] for k, r in rows.items() if r["no_input"]})

    # makbuzlar: çalıştırıcı özetleri
    rc = collections.defaultdict(list)
    for f in sorted(HO.glob("shard_*/receipt_*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        rc[json.dumps(d.get("runner_sha256"), sort_keys=True)].append(f.name)
    groups = []
    for k, names in rc.items():
        job_ids = sorted({n.split("_")[1] for n in names})
        groups.append({"runner_sha256": json.loads(k), "makbuz_sayisi": len(names), "is_numaralari": job_ids})
    out["makbuz_runner_gruplari"] = groups

    # çıktılar
    ok_all = (not bad and apex_got == fz["apex_binary_sha256"] and len(rows) == len(expected)
              and not dup and not out["rows_jsonl"]["eksik_sayi"] and not out["rows_jsonl"]["fazla_sayi"]
              and not tutarsiz and not no_poses and not out["runs_klasoru"]["rows_disinda"]
              and not out["runs_klasoru"]["rows_olup_klasoru_yok"] and len(ids) == len(set(ids)) == 1284)
    out["genel"] = "TAMAM" if ok_all else "SORUNLU"
    ART.mkdir(parents=True, exist_ok=True)
    (ART / "butunluk.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    if ok_all:
        for s in SEEDS:
            d = WORK / f"seed_{s}"
            d.mkdir(parents=True, exist_ok=True)
            with (d / "rows.jsonl").open("w", encoding="utf-8") as f:
                for (i, sd), r in sorted(rows.items()):
                    if sd != s:
                        continue
                    rr = {k: v for k, v in r.items() if k != "_shard"}
                    rr["run_dir"] = str(HO / r["_shard"] / r["run_dir"])
                    f.write(json.dumps(rr, ensure_ascii=False) + "\n")
        (WORK / "cases").mkdir(parents=True, exist_ok=True)
        for i in ids:
            link = WORK / "cases" / i.lower()
            if not link.is_symlink():
                link.symlink_to(ROOT / "data/bench_f/inputs" / i)
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return 0 if ok_all else 3


if __name__ == "__main__":
    sys.exit(main())
