"""KITE2 Zenodo yükleme paketini (v5: v4 içeriği; Apache-2.0 ve CC BY 4.0 lisans belgeleri, NOTICE, puanlama parametre tabloları ve Ek Bilgi S11 lisans cümlesiyle) yerelde hazırlar (YÜKLEME YAPMAZ, ağ kullanmaz).

Çıktı: paket/kite2_supporting_data/ (kayıt klasörü), MANIFEST_SHA256.tsv, paket_ozet.json.
Kaynaklar, protokol dondurma dosyasındaki SHA256 değerleriyle karşılaştırılır; uyuşmazlıkta durur.
Dosyalar olduğu gibi kopyalanır (yol önekleri dahil); tek türetilmiş dosya benchmark/bench_f_complexes.tsv'dir.
"""
import csv
import hashlib
import json
import shutil
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = HERE / "paket" / "kite2_supporting_data"
FREEZE = ROOT / "artifacts/20261123T1900Z_final_freeze/donmus_protokol/protocol_freeze_final.json"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


frz = json.loads(FREEZE.read_text(encoding="utf-8"))
frozen = frz["frozen_sha256"]
secondary = frz["secondary_scripts_sha256"]

if OUT.exists():
    assert OUT.parent == HERE / "paket", OUT
    shutil.rmtree(OUT)
OUT.mkdir(parents=True)
log = []


def put(src, dst, check=None):
    src = ROOT / src
    dst = OUT / dst
    dst.parent.mkdir(parents=True, exist_ok=True)
    if check is not None:
        assert sha(src) == check, f"SHA256 uyuşmuyor: {src}"
    shutil.copy2(src, dst)
    log.append(str(dst.relative_to(OUT)).replace("\\", "/"))


def put_tree(srcdir, dstdir, skip=()):
    srcdir = ROOT / srcdir
    for p in sorted(srcdir.rglob("*")):
        if p.is_file() and not any(s in p.parts for s in skip):
            put(p.relative_to(ROOT), Path(dstdir) / p.relative_to(srcdir))


# 1. protokol
put(FREEZE.relative_to(ROOT), "protocol/protocol_freeze_final.json")

# 2. donmuş kod (src, tools, configs): her dosya dondurma SHA256'sıyla doğrulanır
for k, v in frozen.items():
    if k.startswith(("src/", "tools/", "configs/")):
        put(k, "code/" + k, v)
put("third_party/boltz-2.2.1/LICENSE", "code/third_party/boltz-2.2.1/LICENSE")
put("third_party/boltz-2.2.1/SOURCE.json", "code/third_party/boltz-2.2.1/SOURCE.json", frozen["third_party/boltz-2.2.1/SOURCE.json"])

# 2b. dondurma listesinde olmayan ama gerekli beş dosya (üç kod dosyası ve puanlamanın iki parametre tablosu): etiketli sürümden alınır (motor `from kite2 import __version__` ister;
#     bölme kuralı kodu)
import subprocess  # noqa: E402

for k in ("src/kite2/__init__.py", "src/kite2/split.py", "tools/make_split.py",
          "src/kite2/score/data/ad4_desolv_huey2007.json", "src/kite2/score/data/tripos52_torsions.json"):
    blob = subprocess.run(["git", "-C", str(ROOT), "show", f"kite2-v1-final-freeze:{k}"], check=True, capture_output=True).stdout
    dst = OUT / "code" / k
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(blob)
    assert hashlib.sha256(blob).hexdigest() == sha(ROOT / k), f"çalışma kopyası etiketten farklı: {k}"
    log.append(f"code/{k}")

# 2c. yeniden üretme kılavuzu ve betiği
for p in sorted((HERE / "kayit_belgeleri" / "reproduce").iterdir()):
    dst = OUT / "reproduce" / p.name
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(p, dst)
    log.append(f"reproduce/{p.name}")

# 3. bölmeler ve tasarım/karar kayıtları
for k in ("splits/dev_ids.txt", "splits/holdout_ids.txt", "splits/split_receipt.json"):
    put(k, k, frozen[k])
put("docs/DESIGN.md", "docs/DESIGN.md", frozen["docs/DESIGN.md"])
# Karar günlüğü: v4 paketindeki hâliyle (ADR-K2-29 sonu, commit 37fa968; bayt bayt aynı). Sonraki kayıtlar (ADR-K2-30 ve sonrası)
# kuruma ilişkin açık maddeler içerir ve kayda girmez.
import subprocess  # noqa: E402
_dec = subprocess.run(["git", "-C", str(ROOT), "show", "37fa968:docs/decisions/DECISIONS.md"], check=True, capture_output=True).stdout
assert hashlib.sha256(_dec).hexdigest() == "712c1e8a2d748532f3b7ae567190762ed716df091c162438f2c714691a4ed305", "docs/DECISIONS.md v4 ile aynı değil"
(OUT / "docs").mkdir(parents=True, exist_ok=True)
(OUT / "docs/DECISIONS.md").write_bytes(_dec)
log.append("docs/DECISIONS.md")

# 4. rakip satırları: dondurulmuş dosyadan yalnız Vina, GNINA ve Boltz-2 satırları (satırlar bayt düzeyinde değişmeden süzülür)
_src = ROOT / "baselines/bench_f/results/tum_gorevler.tsv"
assert sha(_src) == frozen["baselines/bench_f/results/tum_gorevler.tsv"], "dondurulmuş rakip dosyası değişmiş"
_lines = _src.read_bytes().split(b"\n")
_head, _body = _lines[0], [l for l in _lines[1:] if l]
_cols = _head.decode("utf-8").split("	")
_ik = _cols.index("kol")
_keep = [l for l in _body if l.decode("utf-8").split("	")[_ik] in ("vina", "gnina", "boltz2")]
assert len(_body) == 36288 and len(_keep) == 13608, (len(_body), len(_keep))
(OUT / "comparators").mkdir(parents=True, exist_ok=True)
(OUT / "comparators/tum_gorevler_vina_gnina_boltz2.tsv").write_bytes(b"\n".join([_head] + _keep) + b"\n")
log.append("comparators/tum_gorevler_vina_gnina_boltz2.tsv")
put("baselines/bench_f/results/KAYIT24_SONRADAN_DUZELTME/rows_boltz2_kayit24.jsonl", "comparators/rows_boltz2_kayit24.jsonl")
put("baselines/bench_f/results/KAYIT24_SONRADAN_DUZELTME/BENIOKU.md", "comparators/KAYIT24_BENIOKU.md")

# 5. BENCH_F kimlikleri, katmanlar, bölme (türetilmiş tablo)
dev = set((ROOT / "splits/dev_ids.txt").read_text(encoding="utf-8").split())
ho = set((ROOT / "splits/holdout_ids.txt").read_text(encoding="utf-8").split())
assert len(dev) == 228 and len(ho) == 1284 and not dev & ho
cols = ["pdb_id", "cluster_id", "stratum", "split", "release_date", "resolution", "R_free", "RSCC", "component_id", "SMILES_stereo", "max_identity", "max_Tanimoto"]
rows = []
for line in (ROOT / "data/bench_f/selection/selected.jsonl").read_text(encoding="utf-8").splitlines():
    d = json.loads(line)
    if d["pdb_id"] in dev | ho:
        rows.append({**{c: d.get(c, "") for c in cols}, "split": "development" if d["pdb_id"] in dev else "locked"})
assert len(rows) == 1512 and len({r["pdb_id"] for r in rows}) == 1512
assert Counter(r["stratum"] for r in rows) == {"new_target": 640, "known_target_new_ligand": 590, "similar": 282}
(OUT / "benchmark").mkdir()
with open(OUT / "benchmark/bench_f_complexes.tsv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols, delimiter="\t", lineterminator="\n")
    w.writeheader()
    w.writerows(sorted(rows, key=lambda r: r["pdb_id"]))
log.append("benchmark/bench_f_complexes.tsv")

# 6. nihai küme analizi (betikler ve çıktılar) ve S1 ikincil betikleri
put_tree("artifacts/20261124T2150Z_holdout_analiz", "locked_set_analysis", skip=("__pycache__",))
for k in secondary:
    if "n30_cnn_hakem/cnn_" in k:
        put(k, "locked_set_analysis/secondary_scripts/" + Path(k).name, secondary[k])

# 7. şekiller (v4: beş yöntem, dört ana şekil ve S1-S4): veri üreticileri ve tabloları, R betiği, çıktılar, alt yazılar
FIG_OLD = "artifacts/20261125T1500Z_kite2_figurler"
FIG_NEW = "artifacts/20261126T1400Z_dort_yontem"
put(f"{FIG_OLD}/ornek_suzgec.py", "figures/ornek_suzgec.py")
put(f"{FIG_NEW}/figur_veri_v4.py", "figures/figur_veri_v4.py")
put_tree(f"{FIG_NEW}/veri", "figures/veri", skip=("__pycache__",))
put(f"{FIG_NEW}/girdi/havuz_done.jsonl", "figures/girdi/havuz_done.jsonl")
put_tree(f"{FIG_NEW}/cikti", "figures/cikti", skip=("preview", "__pycache__"))
assert sum(1 for p in (OUT / "figures/cikti").iterdir()) == 32, "8 şekil x 4 biçim bekleniyordu"
for src, dst in (("yayin/2-KITE2/v3/FIGURE_LEGENDS_v3.md", "figures/LEGENDS.md"),
                 ("yayin/2-KITE2/v3/SI_FIGURE_LEGENDS_v3.md", "figures/SI_LEGENDS.md")):
    put(src, dst)
put(f"{FIG_NEW}/figurler_v4.R", "figures/figurler_v4.R")
shutil.copy2(HERE / "kayit_belgeleri" / "SOURCE_MAP.md", OUT / "figures/SOURCE_MAP.md")
log.append("figures/SOURCE_MAP.md")

# 7b. Ek Bilgi (yalniz PDF: Word dosyasi Zotero alan kodlari tasir)
put("yayin/2-KITE2/v3/KITE2_SI_v3_Zotero.pdf", "supporting_information/KITE2_Supporting_Information.pdf")

# 7c. Boltz-2 pozlarinin kilitli kumede yeniden degerlendirilmesi (on kayit, betik, girdi ozetleri, satirlar) ve kullanilan araclar
B2D = "artifacts/20261126T1230Z_boltz2_kilitli"
for name in ("ONKAYIT.md", "DENEME_KAYDI.md", "boltz2_kilitli.py", "calistir.sh", "calistir_log.txt", "girdi_sha256.txt", "rows_boltz2_kilitli.tsv"):
    put(f"{B2D}/{name}", f"boltz2_locked_set/{name}")
for name in ("boltz2_reeval.py", "boltz_api_eval.py", "kayit24_rmsd.py"):
    put(f"tools/{name}", f"boltz2_locked_set/code/tools/{name}")

# 8. dizüstü süre ölçümü
put_tree("artifacts/20261125T0510Z_g_hiz_dizustu", "speed_laptop", skip=("__pycache__",))

# 9. kayıt belgeleri
for name in ("README.md", "LICENSE.md", "LICENSE-Apache-2.0.txt", "NOTICE"):
    src = HERE / "kayit_belgeleri" / name
    shutil.copy2(src, OUT / name)
    log.append(name)

# 10. manifest
man = []
for p in sorted(OUT.rglob("*")):
    if p.is_file() and p.name not in ("MANIFEST_SHA256.tsv", "SHA256SUMS"):
        man.append((sha(p), p.stat().st_size, str(p.relative_to(OUT)).replace("\\", "/")))
with open(OUT / "MANIFEST_SHA256.tsv", "w", encoding="utf-8", newline="") as f:
    f.write("sha256\tbytes\tpath\n")
    for h, n, pth in man:
        f.write(f"{h}\t{n}\t{pth}\n")
with open(OUT / "SHA256SUMS", "w", encoding="utf-8", newline="") as f:
    for h, n, pth in man:
        f.write(f"{h}  {pth}\n")
tot = sum(n for _, n, _ in man)
top = Counter(m[2].split("/")[0] for m in man)
ozet = {"dosya": len(man), "toplam_bayt": tot, "klasorler": dict(top)}
(HERE / "paket_ozet.json").write_text(json.dumps(ozet, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(ozet, ensure_ascii=False))
sys.exit(0)
