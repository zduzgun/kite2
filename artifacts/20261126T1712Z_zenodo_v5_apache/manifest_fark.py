import csv
import sys

base = r"D:\BULUT_DEPO\PROJE\2026\DOCKING_ALGORITHM_PROJECT\KITE_project\KITE2\artifacts"
a = {r["path"]: r["sha256"] for r in csv.DictReader(open(base + r"\20261126T1405Z_zenodo_v4_dort_yontem\paket\kite2_supporting_data\MANIFEST_SHA256.tsv", encoding="utf-8"), delimiter="\t")}
b = {r["path"]: r["sha256"] for r in csv.DictReader(open(base + sys.argv[1] + r"\paket\kite2_supporting_data\MANIFEST_SHA256.tsv", encoding="utf-8"), delimiter="\t")}
print("v4:", len(a), "v5:", len(b))
print("eklenen :", sorted(set(b) - set(a)))
print("silinen :", sorted(set(a) - set(b)))
print("degisen :", sorted(k for k in a if k in b and a[k] != b[k]))
