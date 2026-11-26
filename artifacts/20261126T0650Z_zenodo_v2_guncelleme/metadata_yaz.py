"""zenodo_metadata.json (v2): eski taslaktan; yalniz aciklama (sekil listesi, Ek Bilgi) ve ana zip bilgisi degisir."""
import hashlib, json
from pathlib import Path

H = Path(__file__).resolve().parent
old = json.loads((H.parent / "20261125T1556Z_zenodo_hazirlik" / "zenodo_metadata.json").read_text(encoding="utf-8"))
z = H / "kite2_supporting_data_v1.0.0.zip"
b = z.read_bytes()
d = old["metadata"]["description"]
a1 = "the analysis, figure, and timing scripts and records,"
a2 = "the analysis, figure, and timing scripts and records, the Supporting Information of the manuscript (PDF),"
assert d.count(a1) == 1
d = d.replace(a1, a2)
b1 = "Figures 1 to 6 and S1 can be regenerated"
assert d.count(b1) == 1
d = d.replace(b1, "Figures 1 to 6, S1, and S2 can be regenerated")
old["metadata"]["description"] = d
old["_not"] = "TASLAK. Zenodo'ya gonderilmedi (v2 guncellemesi: sekiller ve Ek Bilgi). Yazar bilgisi kullanicidan (25.11.2026), ORCID kamusal ORCID kaydiyla dogrulandi."
old["upload"]["dosyalar"][0] = {"dosya": z.name, "sha256": hashlib.sha256(b).hexdigest(), "boyut_MB": round(len(b) / 1e6, 2), "bayt": len(b), "md5": hashlib.md5(b).hexdigest()}
(H / "zenodo_metadata.json").write_text(json.dumps(old, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(old["upload"], indent=1))
