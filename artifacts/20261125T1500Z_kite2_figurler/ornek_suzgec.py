"""Kiralite ve bağlantı süzgecinden geçen örnek sayıları (nihai küme, MN5 koşusu; yalnız `result.json` sayaçları, poz ya da RMSD okunmaz).

Her görevde 10 örnek çekilir (`diffusion_samples` = 10); `n_valid` süzgeçten geçen örnek sayısıdır. Örnekleme aşamasına ulaşan görevler:
durum `ok` ve `E_NO_VALID_SAMPLE` (E_INPUT_MISSING ve E_RES_NUMBERING örneklemeden önce biter).

  ~/kite2_wsl/eval_venv/bin/python -I ornek_suzgec.py
"""
import collections
import glob
import json
from pathlib import Path

# Girdi: nihai küme ham çıktıları (shard_*/runs/*/result.json). Zenodo ham çıktı zip'i açılınca: python ornek_suzgec.py <açılan klasör>
import sys
WORK = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "kite2_wsl/work/20261123T2336Z_holdout_mn5"
OUT = Path(__file__).resolve().parent / "veri/ornek_suzgec.json"
c, dist, tot, n = collections.Counter(), collections.Counter(), 0, 0
for p in sorted(glob.glob(str(WORK / "shard_*/runs/*/result.json"))):
    d = json.loads(Path(p).read_text(encoding="utf-8"))
    c[d.get("status")] += 1
    if d.get("status") in ("ok", "E_NO_VALID_SAMPLE"):
        nv = d["n_valid"]
        dist[nv] += 1
        tot += nv
        n += 1
assert sum(c.values()) == 3852 and c["ok"] == 3460 and c["E_NO_VALID_SAMPLE"] == 77
res = {"gorev_sayisi_toplam": sum(c.values()), "durum": dict(c), "ornekleme_asamasina_ulasan_gorev": n,
       "cekilen_ornek": n * 10, "suzgeci_gecen_ornek": tot, "gecen_oran": round(tot / (n * 10), 4),
       "n_valid_dagilimi": {str(k): dist[k] for k in sorted(dist)}, "ondan_ondu_gecen_gorev": dist[10], "hic_gecmeyen_gorev": dist[0]}
OUT.write_text(json.dumps(res, indent=1), encoding="utf-8")
print(json.dumps(res))
