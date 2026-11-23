"""DEV100 için kite2_run.py sarmalayıcısı (boltz_venv). Dondurulmuş koşucu `tools/kite2_run.py` DEĞİŞTİRİLMEDEN kullanılır;
yalnız iki modül sabiti bu süreçte yönlendirilir: vaka klasörü (`bp.INPUTS`) ve izinli kimlik listesi (`bp.dev_ids`).
DEV100, BENCH_F dev ya da holdout değildir (kesişim 0; ONKAYIT.md); holdout kimliği burada kabul edilmez.

  dev100_run.py --cases DIR --ids FILE --config C.json --seed S --out artifacts/<damga>_<ad>
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools")]


def main(argv):
    i = argv.index("--cases")
    cases = Path(argv[i + 1])
    rest = argv[:i] + argv[i + 2:]
    j = rest.index("--ids")
    ids = Path(rest[j + 1]).read_text(encoding="utf-8").split()
    holdout = {x.lower() for x in (ROOT / "splits/holdout_ids.txt").read_text(encoding="utf-8").split()}
    if {x.lower() for x in ids} & holdout:
        raise SystemExit("E_HOLDOUT: kimlik listesi kilitli nihai kümeden kimlik içeriyor")
    import boltz_profile as bp
    bp.INPUTS = cases
    bp.dev_ids = lambda: list(ids)
    import kite2_run
    return kite2_run.main(rest)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
