"""zenodo_metadata.json (v5): v4 taslağından; lisans alanı (Apache-2.0 ve CC BY 4.0), açıklamaya lisans paragrafı ve ana zip bilgisi değişir (yükleme yapmaz)."""
import hashlib
import json
from pathlib import Path

H = Path(__file__).resolve().parent
old = json.loads((H / "zenodo_metadata.json").read_text(encoding="utf-8"))
z = H / "kite2_supporting_data_v1.0.0.zip"
b = z.read_bytes()
d = old["metadata"]["description"]
assert "Licenses:" not in d
d = d + ("<p>Licenses: the software (all .py, .sh, and .R files and the engine configuration files) is licensed under the Apache License 2.0. "
         "The data, results, figures, and documents, and the companion archive of raw outputs, are licensed under CC BY 4.0. "
         "Code that derives from Boltz keeps the MIT license of Boltz. See LICENSE.md, LICENSE-Apache-2.0.txt, and NOTICE in the main archive.</p>")
old["metadata"]["description"] = d
old["metadata"]["license"] = ["cc-by-4.0", "apache-2.0"]
old["_not"] = ("TASLAK. Zenodo'ya gonderilmedi (v5 guncellemesi: v4 icerigi; lisans Apache-2.0 ve CC BY 4.0; 26.11.2026). "
               "Yazar bilgisi kullanicidan (25.11.2026), ORCID kamusal ORCID kaydiyla dogrulandi.")
old["upload"]["dosyalar"][0] = {"dosya": z.name, "sha256": hashlib.sha256(b).hexdigest(), "boyut_MB": round(len(b) / 1e6, 2),
                                "bayt": len(b), "md5": hashlib.md5(b).hexdigest()}
(H / "zenodo_metadata.json").write_text(json.dumps(old, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(old["upload"], indent=1), old["metadata"]["license"])
