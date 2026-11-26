"""zenodo_metadata.json (v4): v3 taslağından; yalnız açıklama ifadesi ve ana zip bilgisi değişir (yükleme yapmaz)."""
import hashlib
import json
from pathlib import Path

H = Path(__file__).resolve().parent
old = json.loads((H / "zenodo_metadata.json").read_text(encoding="utf-8"))
z = H / "kite2_supporting_data_v1.0.0.zip"
b = z.read_bytes()
d = old["metadata"]["description"]


def once(text, a, b_):
    assert text.count(a) == 1, a
    return text.replace(a, b_)


d = once(d, "the stored task rows of the comparator methods, the analysis, figure, and timing scripts and records,",
         "the stored task rows of the comparators (AutoDock Vina, GNINA 1.3.3, and Boltz-2), the re-evaluation of the stored Boltz-2 poses on the locked set, "
         "the analysis, figure, and timing scripts and records,")
d = once(d, "Re-scoring the poses or re-running the engine additionally needs the prepared inputs and the Boltz-2 weights, which are not included.",
         "Re-scoring the poses, re-running the engine, or re-evaluating the stored Boltz-2 predictions additionally needs inputs that are not included "
         "(prepared receptors, the Boltz-2 weights, and the stored predictions).")
old["metadata"]["description"] = d
old["_not"] = ("TASLAK. Zenodo'ya gonderilmedi (v4 guncellemesi: KITE2 ChemPLP ve 3-CNN, Vina, GNINA, Boltz-2; 26.11.2026). "
               "Yazar bilgisi kullanicidan (25.11.2026), ORCID kamusal ORCID kaydiyla dogrulandi.")
old["upload"]["dosyalar"][0] = {"dosya": z.name, "sha256": hashlib.sha256(b).hexdigest(), "boyut_MB": round(len(b) / 1e6, 2),
                                "bayt": len(b), "md5": hashlib.md5(b).hexdigest()}
(H / "zenodo_metadata.json").write_text(json.dumps(old, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(old["upload"], indent=1))
