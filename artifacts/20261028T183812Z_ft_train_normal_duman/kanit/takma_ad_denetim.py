"""structure_module: state_dict girdileri ile eğitilen parametreler arasındaki fark (paylaşılan parametre mi, tampon mu)."""
import json
import sys
from pathlib import Path

import torch

sys.path.insert(0, "tools")
import ft_cache as fc  # noqa: E402
from kite2.engine.config import load_config  # noqa: E402

model = fc.load_model(load_config(fc.CONFIG))
sm = model.structure_module
sd_keys = set(sm.state_dict().keys())
uniq = {n for n, _ in sm.named_parameters()}
alias = {n for n, _ in sm.named_parameters(remove_duplicate=False)} - uniq
buffers = {n for n, _ in sm.named_buffers(remove_duplicate=False)}
rest = sd_keys - uniq - alias - buffers
print(json.dumps(dict(state_dict=len(sd_keys), unique_params=len(uniq), alias_params=len(alias), buffers=len(buffers),
                      unexplained=len(rest), buffer_examples=sorted(buffers)[:5], alias_examples=sorted(alias)[:5]),
                 indent=1))
