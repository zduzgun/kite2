import json, sys, collections
o = sys.argv[1]; old = sys.argv[2]
rep = json.load(open(f"{o}/frame_scan_report.json", encoding="utf-8"))
bad = rep["bad"]
print("n_bad", len(bad))
for r in bad:
    print(r["id"], r["frame_dist"], r["n_overlap"], r["closest_res"], r["closest_mol_type"], r["n_fixed"])
print("mol_type", collections.Counter(r["closest_mol_type"] for r in bad))
print("over 6:", [r["id"] for r in bad if r["frame_dist"] > 6])
print("0<d<1:", [(r["id"], r["frame_dist"]) for r in bad if 0 < r["frame_dist"] < 1])
rows = {}
for line in open(f"{o}/frame_scan.tsv", encoding="utf-8").read().splitlines()[1:]:
    f = line.split("\t"); rows[f[0]] = float(f[1])
o2 = json.load(open(old, encoding="utf-8"))
diffs = [(r["id"], r["frame_dist"], rows[r["id"]]) for r in o2["rows"] if "frame_dist" in r]
mx = max(abs(a - b) for _, a, b in diffs)
print("eski denetimle karsilastirilan", len(diffs), "azami fark", mx)
print("eski kotu:", [(i, a, b) for i, a, b in diffs if not 1 <= a <= 6])
