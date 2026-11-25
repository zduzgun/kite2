"""G-HIZ dizüstü ölçümü: holdout'tan girdisi olan 150 vakanın sabit tohumlu rastgele seçimi (yalnız kimlik, hiçbir sonuç okunmaz).

Girdisi olan = `data/bench_f/inputs/<KIMLIK>/docking_girdileri/query.sdf` dosyası var (kite2_run.py ile aynı ölçüt).
Seçim: `random.Random(20261125).sample(sorted(girdili_kimlikler), 150)`; sıra örnekleme sırasıdır (koşu bu sırayla yapılır).

  python3 hiz_sec.py --out hiz_ids.txt
"""
import argparse
import hashlib
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEED = 20261125
N = 150


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    ids = (ROOT / "splits/holdout_ids.txt").read_text(encoding="utf-8").split()
    if len(ids) != 1284 or len(set(ids)) != 1284:
        raise SystemExit(f"E_HOLDOUT_SAYISI: {len(ids)}")
    with_in = sorted(i for i in ids if (ROOT / "data/bench_f/inputs" / i / "docking_girdileri/query.sdf").is_file())
    print(f"holdout {len(ids)}, girdili {len(with_in)}, girdisiz {len(ids) - len(with_in)}")
    pick = random.Random(SEED).sample(with_in, N)
    Path(a.out).write_text("\n".join(pick) + "\n", encoding="utf-8")
    print(f"secilen {len(pick)}; sha256 {hashlib.sha256(Path(a.out).read_bytes()).hexdigest()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
