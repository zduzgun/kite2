"""KITE2 nihai küme protokol dondurması (DESIGN bölüm 6 ve 7 aşama 6; ADR-K2-24; eval_venv).

Dondurulan: motor `kite2_v1` (yapılandırma, kod, ağırlık makbuzu), değerlendirme kodu, bölmeler, rakip satırları, kapılar ve önceden bildirilen
ikincil analizler. Nihai küme (`splits/holdout_ids.txt`) bu dondurmadan sonra ve YALNIZ bir kez, tohumlar 20261201/02/03 ile koşulur.
Rakip (Vina vb.) satırlarının nihai kümedeki oranı KITE2 sonucu değildir ve burada, KITE2 koşusundan önce, sayı olarak yazılır.

  final_freeze.py --out DIR
"""
import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from kite2.eval import compare  # noqa: E402
from kite2.eval.baselines import load_rows, success_pb  # noqa: E402

BASELINE = ROOT / "baselines/bench_f/results/tum_gorevler.tsv"
HOLDOUT = ROOT / "splits/holdout_ids.txt"
WEIGHTS_RECEIPT = Path.home() / "kite2_wsl/cache/kite2/boltz2_conf/receipt.json"
APEX_BIN = ROOT.parent / "KITE3_PRODUCT/deliveries/apex-truba-dual-fbench-20261120/linux-x86_64/kite3"


LIST_PKGS = "import importlib.metadata as m; print(chr(10).join(sorted(f\"{d.metadata['Name']}=={d.version}\" for d in m.distributions())))"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def tree(patterns):
    out = {}
    for pat in patterns:
        for p in sorted(ROOT.glob(pat)):
            if p.is_file() and "__pycache__" not in p.parts:
                out[str(p.relative_to(ROOT)).replace("\\", "/")] = sha256(p)
    return out


def run(cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=60).stdout.strip()
    except Exception as e:  # noqa: BLE001
        return f"hata: {e}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    ids = HOLDOUT.read_text(encoding="utf-8").split()
    rows = load_rows(BASELINE)
    rates = {arm: float(compare.case_values(rows, ids, arm, success_pb).mean()) for arm in ("vina", "gnina", "gnina_pool", "h2", "h0")}
    frozen = tree(["configs/kite2_v1.json", "src/kite2/engine/*.py", "src/kite2/eval/*.py", "src/legacy_eval/*.py", "src/kite2/score/*.py",
                   "tools/kite2_run.py", "tools/pilot_report.py", "tools/dev_gate.py", "tools/boltz_profile.py",
                   "splits/dev_ids.txt", "splits/holdout_ids.txt", "splits/split_receipt.json",
                   "baselines/bench_f/results/tum_gorevler.tsv", "docs/DESIGN.md", "AGENTS.md",
                   "third_party/boltz-2.2.1/SOURCE.json"])
    secondary_scripts = tree(["artifacts/20261123T1235Z_n30_cnn_hakem/cnn_*.py", "artifacts/20261123T1900Z_dev100_kite2/dev100_*.py"])
    doc = {
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "git_head": run(["git", "-C", str(ROOT), "rev-parse", "HEAD"]),
        "adr": "docs/decisions/DECISIONS.md ADR-K2-24",
        "design_ref": "docs/DESIGN.md bölüm 6 (nihai kapılar) ve bölüm 7 aşama 6",
        "engine": {"name": "kite2_v1", "config": "configs/kite2_v1.json",
                   "settings": "n=10 örnek, 30 adım, geri dönüş 1, fiziksel yönlendirme, cep koşullandırması, inpaint, çekirdekler açık, ChemPLP cilası ve çevirme, ChemPLP top-1, çakışma giderici",
                   "weights_receipt_sha256": sha256(WEIGHTS_RECEIPT) if WEIGHTS_RECEIPT.is_file() else None,
                   "note": "TF32 (matmul_precision) ve skip_confidence varsayılan kapalıdır ve nihai koşuda kapalı kalır (ADR-K2-23: TF32 benimsenmedi). Paralel cila varsayılan açıktır; çıktısı seri cilayla bayt düzeyinde aynıdır (ADR-K2-22)."},
        "final_set": {"ids_file": "splits/holdout_ids.txt", "n_cases": len(ids), "run_rule": "bir kez, tohumlar 20261201, 20261202, 20261203; sonuca bakılarak hiçbir şey değiştirilmez"},
        "success": "status ok, RMSD <= 2.0 A (kite2.eval mapped_rmsd, ağır atom, reseptör çerçevesi, fit yok), PoseBusters geçerli; çöken, zaman aşımı, eşlenemeyen ya da girdisi olmayan görev başarısız ve paydada; vaka değeri üç tohumun ortalaması",
        "gates": {
            "G_DOGRULUK": "KITE2 eksi Vina, başarı (<= 2 A ve PB) eşleşik farkının %95 bootstrap GA alt sınırı > 0 (10000 tekrar, tohum 20261004, yüzde 95 yüzdelik)",
            "G_HIZ": "görev başına uçtan uca süre ortancası < 30 s; yalnız dizüstü, görev başına bir süreç, GPU'da tek işçi, başka iş eşzamanlı koşmaz (adil hız v2)",
            "yorum": "olumsuz sonuç 'fark yok' değil 'ayırt edilemedi' diye yazılır (güç notu, DESIGN bölüm 6); üstünlük iddiası yalnız G_DOGRULUK geçerse"},
        "baseline_holdout_rates": {"vina_pb_success": rates["vina"], "descriptive": {k: v for k, v in rates.items() if k != "vina"},
                                   "note": "rakip satırları (tum_gorevler.tsv); KITE2 sonucu değildir"},
        "secondary_analyses_pre_declared": {
            "karar_vermez": True,
            "S1_uc_cnn_secimi": "kite2_v1 havuzunda (poses.sdf kayıtları) üç GNINA CNN ortalaması: C1 (en yüksek CNN), C2 (ilk beş ChemPLP içinde CNN), C3 (ChemPLP sırası + CNN sırası); seçilen kayıt 0 değilse motorun son adımı uygulanır; C0 birincil sonuçtur. Betikler ve ikili: secondary_scripts_sha256, apex_binary_sha256",
            "S2_pb_duyarli_secim": "ilk 10 pozda ilk PB geçerli poz (22.11.2026 P1 kuralı)",
            "kapsam_disi": "n=30 modu, TF32, öğrenilmiş sıralayıcı ve herhangi bir yeni ayar: nihai koşuya girmez"},
        "dev_evidence_summary": {"dev_gate_kite2_v1": "331/684 (üç tohum), Vina ile berabere; ara kapı (a) 'kesin büyük' sağlanmadı, kullanıcı kararıyla devam (ADR-K2-24)",
                                 "dev_look_counter": "4/12 (23.11.2026)"},
        "frozen_sha256": frozen,
        "secondary_scripts_sha256": secondary_scripts,
        "apex_binary_sha256": sha256(APEX_BIN) if APEX_BIN.is_file() else None,
        "environment": {"nvidia_smi": run(["nvidia-smi", "--query-gpu=name,driver_version,memory.total", "--format=csv,noheader"]),
                        "boltz_venv_packages": sorted(run([str(Path.home() / "kite2_wsl/boltz_venv/bin/python"), "-c", LIST_PKGS]).splitlines()),
                        "eval_venv_packages": sorted(run([sys.executable, "-c", LIST_PKGS]).splitlines())},
    }
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=False)
    (out / "protocol_freeze_final.json").write_text(json.dumps(doc, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"dondurma yazildi: {out / 'protocol_freeze_final.json'}; holdout vaka {len(ids)}; Vina holdout orani {rates['vina']:.5f}; dosya {len(frozen)}")


if __name__ == "__main__":
    main()
