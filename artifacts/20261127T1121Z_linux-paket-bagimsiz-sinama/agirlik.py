"""Paketteki hizli yukleme onbellegi (state_dict.pt, hparams.pt) ile resmi boltz2_conf.ckpt agirliklarini tensor tensor karsilastirir.

Kullanim: python agirlik.py <orijinal boltz2_conf.ckpt> <paket models/boltz2_conf klasoru>
"""
import hashlib
import json
import sys
from pathlib import Path

import torch

ckpt_path, pkg = Path(sys.argv[1]), Path(sys.argv[2])
print("orijinal ckpt sha256:", hashlib.sha256(ckpt_path.read_bytes()).hexdigest())
print("paket receipt.json:", json.dumps(json.loads((pkg / "receipt.json").read_text(encoding="utf-8")), indent=1)[:700])
orig = torch.load(ckpt_path, map_location="cpu", weights_only=False)
sd_o = orig["state_dict"]
sd_p = torch.load(pkg / "state_dict.pt", map_location="cpu", weights_only=False)
print("anahtar sayisi orijinal/paket:", len(sd_o), len(sd_p))
only_o = sorted(set(sd_o) - set(sd_p))
only_p = sorted(set(sd_p) - set(sd_o))
neq = [k for k in sd_o if k in sd_p and (sd_o[k].dtype != sd_p[k].dtype or sd_o[k].shape != sd_p[k].shape or not torch.equal(sd_o[k], sd_p[k]))]
print("yalniz orijinalde:", only_o[:5], "| yalniz pakette:", only_p[:5], "| farkli tensor:", neq[:5], "| sayi:", len(neq))
hp_o = orig.get("hyper_parameters")
hp_p = torch.load(pkg / "hparams.pt", map_location="cpu", weights_only=False)
print("hparams tipleri:", type(hp_o).__name__, type(hp_p).__name__)
try:
    same_hp = (hp_o == hp_p)
except Exception as e:  # noqa: BLE001
    same_hp = f"karsilastirilamadi: {e}"
print("hparams esit:", same_hp)
ok = not only_o and not only_p and not neq and same_hp is True
print(json.dumps({"tensor_sayisi": len(sd_o), "tum_tensorler_esit": not only_o and not only_p and not neq, "hparams_esit": same_hp is True, "ESIT": ok}))
sys.exit(0 if ok else 1)
