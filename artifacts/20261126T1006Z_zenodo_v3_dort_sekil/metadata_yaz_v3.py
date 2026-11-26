"""zenodo_metadata.json (v3): v2 taslagindan; yalniz sekil listesi ifadesi ve ana zip bilgisi degisir."""
import hashlib
import json
from pathlib import Path

H = Path(__file__).resolve().parent
old = json.loads((H / "zenodo_metadata.json").read_text(encoding="utf-8"))
z = H / "kite2_supporting_data_v1.0.0.zip"
b = z.read_bytes()
d = old["metadata"]["description"]
a1 = "Figures 1 to 6, S1, and S2 can be regenerated"
assert d.count(a1) == 1
d = d.replace(a1, "Figures 1 to 4 and S1 to S4 can be regenerated")
old["metadata"]["description"] = d
old["_not"] = ("TASLAK. Zenodo'ya gonderilmedi (v3 guncellemesi: dort ana sekil ve S1-S4, 26.11.2026). "
               "Yazar bilgisi kullanicidan (25.11.2026), ORCID kamusal ORCID kaydiyla dogrulandi.")
old["upload"]["dosyalar"][0] = {"dosya": z.name, "sha256": hashlib.sha256(b).hexdigest(), "boyut_MB": round(len(b) / 1e6, 2),
                                "bayt": len(b), "md5": hashlib.md5(b).hexdigest()}
(H / "zenodo_metadata.json").write_text(json.dumps(old, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(old["upload"], indent=1))
