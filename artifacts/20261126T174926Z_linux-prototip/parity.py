"""Compare independent frozen KITE2 v1 reference and relocated prototype runs."""

from hashlib import sha256
import json
from pathlib import Path
import sys

work = Path(sys.argv[1])


def read_json(path):
    return json.loads(path.read_text())


def hash_file(path):
    with path.open("rb") as stream:
        import hashlib
        return hashlib.file_digest(stream, "sha256").hexdigest()


def science(path):
    result = read_json(path)
    inputs = result.pop("inputs")
    result["input_presence"] = {key: value != "None" for key, value in inputs.items()}
    for field in ("timings_s", "wall_s_in_process"):
        result.pop(field)
    rescore = result.get("rescore", {})
    for field in ("setup_s", "total_s"):
        rescore.pop(field, None)
    return result


def compare_case(relative):
    reference, candidate = (work / side / relative for side in ("reference", "candidate"))
    first, second = (science(folder / "result.json") for folder in (reference, candidate))
    difference = sorted(key for key in first.keys() | second.keys() if first.get(key) != second.get(key))
    assert not difference, (relative, difference)
    assert first["status"] == "ok", (relative, first["status"])
    a, b = (folder.joinpath("poses.sdf").read_bytes() for folder in (reference, candidate))
    assert a == b, (relative, "SDF differs")
    poses = a.splitlines().count(b"$$$$")
    assert poses > 0, relative
    return {
        "case": relative,
        "status": first["status"],
        "sdf_sha256": sha256(a).hexdigest(),
        "poses": poses,
        "top1_sample": first["top1_sample"],
        "config_sha": first["config_sha"],
        "scientific_json_equal": True,
    }


def read_screen(side):
    rows = [
        json.loads(line)
        for line in (work / side / "screen/screen_summary.jsonl").read_text().splitlines()
    ]
    for row in rows:
        if row.get("event") == "start":
            for key in ("receptor", "box", "ligands"):
                row.pop(key, None)
        for key in ("setup_s", "wall_s", "total_s"):
            row.pop(key, None)
    return rows


for relative, case in (("dock-10QH", "10QH"), ("dock-9PSQ", "9PSQ"), ("screen", "10QH")):
    staged = work / "candidate" / relative / ".kite2-inputs"
    fixture = work / "inputs" / case
    assert hash_file(staged / "config.txt") == hash_file(fixture / "config.txt")
    assert read_json(staged / "box.json") == read_json(fixture / "box.json")
    assert hash_file(staged / "receptor.pdbqt") == hash_file(fixture / "receptor.pdbqt")

a, b = read_screen("reference"), read_screen("candidate")
assert a == b, (a, b)
assert [item["event"] for item in a] == ["start", "ligand", "ligand", "end"], a
assert a[-1]["ligands"] == 2, a[-1]
for row in a[1:-1]:
    name = row["name"]
    query_hash = hash_file(work / "inputs/screen-ligands" / f"{name}.sdf")
    assert all(hash_file(work / side / "screen" / name / "query.sdf") == query_hash
               for side in ("reference", "candidate"))

fixtures = ["dock-10QH", "dock-9PSQ", *(f"screen/{row['name']}" for row in a[1:-1])]
rows = [compare_case(case) for case in fixtures]
summary = {
    "passed": True, "frozen_commit": "1c0f02fc6f3fa5c226f60d5c89f1ecdaed4ab6c8",
    "seed": 20261201, "cases": rows, "poses": sum(row["poses"] for row in rows),
    "screen_summary_equal": True,
    "candidate_diagnostics": read_json(work / "candidate/doctor.json"),
    "candidate_isolation": (work / "candidate/isolation.txt").read_text().splitlines(),
    "reference_network": (work / "reference/network.txt").read_text().strip(),
    "launcher_bytes": (work / "KITE2 Linux/kite2").stat().st_size,
    "launcher_sha256": hash_file(work / "KITE2 Linux/kite2"),
    "excluded_result_fields": [
        "inputs (paths only, presence equals)", "timings_s", "wall_s_in_process",
        "rescore.setup_s", "rescore.total_s",
    ],
}
print(json.dumps(summary, indent=2))
