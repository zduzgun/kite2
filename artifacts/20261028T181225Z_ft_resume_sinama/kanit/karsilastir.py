"""A, A2 (düz) ve B (kes ve sür) koşularının günlük ve ağırlıklarını karşılaştırır."""
import json
import sys
from pathlib import Path

import torch

O, W = Path(sys.argv[1]), Path(sys.argv[2])


def log(name):
    return [json.loads(x) for x in (O / name / "train_log.jsonl").read_text(encoding="utf-8").splitlines()]


def weights(name):
    sd = torch.load(W / name / "weights/state_dict.pt", map_location="cpu", weights_only=True)
    return {k: v for k, v in sd.items() if k.startswith("structure_module.")}


def compare(x, y):
    lx, ly = log(x), log(y)
    same_seq = [(a["step"], a["id"], a["sigma_median"]) for a in lx] == [(b["step"], b["id"], b["sigma_median"]) for b in ly]
    dloss = max(abs(a["loss"] - b["loss"]) for a, b in zip(lx, ly))
    wx, wy = weights(x), weights(y)
    n_eq = sum(torch.equal(wx[k], wy[k]) for k in wx)
    dmax = max(float((wx[k].float() - wy[k].float()).abs().max()) for k in wx)
    base = max(float(wx[k].float().abs().max()) for k in wx)
    return dict(pair=f"{x}-{y}", steps=(len(lx), len(ly)), same_id_sigma_sequence=same_seq,
                max_abs_loss_diff=dloss, tensors_equal=f"{n_eq}/{len(wx)}", max_abs_weight_diff=dmax,
                max_abs_weight=base)


rep = dict(A_A2=compare("A", "A2"), A_B=compare("A", "B"), A_C=compare("A", "C") if (O / "C/train_report.json").exists() else None,
           B_resumed_at=json.loads((O / "B/train_report.json").read_text(encoding="utf-8"))["resumed_at"],
           C_resumed_at=json.loads((O / "C/train_report.json").read_text(encoding="utf-8"))["resumed_at"]
           if (O / "C/train_report.json").exists() else None)
print(json.dumps(rep, indent=1, ensure_ascii=False))
(O / "karsilastirma.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")
