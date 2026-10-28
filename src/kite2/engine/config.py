"""Motor yapılandırması. Her alan geliştirme diliminde seçilir (`# DEV_TUNED`); varsayılanlar kaynak değerleridir."""
import hashlib
import json
from dataclasses import asdict, dataclass, fields
from pathlib import Path

from kite2.engine.driver import EngineError, InferenceSettings

E_CONFIG = "E_CONFIG"
MODES = ("inpaint", "free_kabsch")
GUIDANCE = ("none", "chiral", "physical")
REFINE = ("none", "clash")
RANK_BY = ("confidence_score", "iptm", "ligand_iptm", "complex_plddt", "ligand_plddt")
RESCORE = ("none", "chemplp_flip", "learned")
RANKER_FIELDS = ("ranker_model", "ranker_sha256")
HEX = "0123456789abcdef"


@dataclass(frozen=True)
class EngineConfig:
    mode: str = "inpaint"  # DEV_TUNED: mode
    # Kırpma: kaynak `AffinityCropper` değerleri (`boltz/data/crop/affinity.py:16-17`,
    # `boltz/data/module/inferencev2.py:240-244`).
    crop_neighborhood: int = 10  # DEV_TUNED: crop_neighborhood
    crop_max_tokens: int = 256  # DEV_TUNED: crop_max_tokens
    crop_max_tokens_protein: int = 200  # DEV_TUNED: crop_max_tokens_protein
    crop_max_atoms: int = 2048  # DEV_TUNED: crop_max_atoms
    pocket_condition: bool = False  # DEV_TUNED: pocket_condition
    # Çıkarım: Boltz-2 CLI varsayılanları (`boltz/main.py:852-888`).
    recycling_steps: int = 3  # DEV_TUNED: recycling_steps
    sampling_steps: int = 200  # DEV_TUNED: sampling_steps
    diffusion_samples: int = 1  # DEV_TUNED: diffusion_samples
    max_parallel_samples: int = 5  # DEV_TUNED: max_parallel_samples
    step_scale: float = 1.5  # DEV_TUNED: step_scale
    guidance: str = "none"  # DEV_TUNED: guidance
    rank_by: str = "confidence_score"  # DEV_TUNED: rank_by
    refine: str = "none"  # DEV_TUNED: refine (Plan 3 Görev 2)
    use_kernels: bool = False  # DEV_TUNED: use_kernels (Plan 3 Görev 3)
    # "chemplp_flip": Plan 3B F2c (ChemPLP cilası + ters çevirme adayları, seçilene çakışma gidericisi).
    # "learned": Plan 4 öğrenilmiş sıralayıcı (aynı F2c havuzu, seçimi model yapar; `kite2.engine.ranker`).
    rescore: str = "none"  # DEV_TUNED: rescore (Plan 3B, Plan 4)
    # Plan 4: yalnız rescore="learned" ile; model demeti (depo köküne göre yol) ve SHA256'sı. Boşken config_sha'ya
    # girmez (eski yapılandırmaların özeti ve `poses.sdf` dosyaları değişmesin).
    ranker_model: str = ""  # DEV_TUNED: ranker_model (Plan 4 Görev 5)
    ranker_sha256: str = ""  # DEV_TUNED: ranker_sha256 (Plan 4 Görev 5)

    def __post_init__(self):
        if self.rescore not in RESCORE:
            raise EngineError(f"{E_CONFIG}: rescore {self.rescore}")
        if self.rescore == "learned":
            if not self.ranker_model or len(self.ranker_sha256) != 64 or set(self.ranker_sha256) - set(HEX):
                raise EngineError(f"{E_CONFIG}: rescore=learned ranker_model ve 64 haneli ranker_sha256 ister")
        elif self.ranker_model or self.ranker_sha256:
            raise EngineError(f"{E_CONFIG}: ranker_model yalnız rescore=learned ile")
        if self.mode not in MODES:
            raise EngineError(f"{E_CONFIG}: mode {self.mode}")
        if self.guidance not in GUIDANCE:
            raise EngineError(f"{E_CONFIG}: guidance {self.guidance}")
        if self.refine not in REFINE:
            raise EngineError(f"{E_CONFIG}: refine {self.refine}")
        if self.rank_by not in RANK_BY:
            raise EngineError(f"{E_CONFIG}: rank_by {self.rank_by}")
        ints = (self.crop_neighborhood, self.crop_max_tokens, self.crop_max_tokens_protein, self.crop_max_atoms,
                self.sampling_steps, self.diffusion_samples, self.max_parallel_samples)
        if min(ints) < 1 or self.recycling_steps < 0 or not self.step_scale > 0:
            raise EngineError(f"{E_CONFIG}: geçersiz sayı")

    def inference_settings(self) -> InferenceSettings:
        return InferenceSettings(recycling_steps=self.recycling_steps, sampling_steps=self.sampling_steps,
                                 diffusion_samples=self.diffusion_samples,
                                 max_parallel_samples=self.max_parallel_samples, step_scale=self.step_scale)


def load_config(path: Path) -> EngineConfig:
    try:
        doc = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise EngineError(f"{E_CONFIG}: {path}: {e}") from e
    known = {f.name for f in fields(EngineConfig)}
    unknown = sorted(set(doc) - known)
    if unknown:
        raise EngineError(f"{E_CONFIG}: bilinmeyen alan {unknown}")
    return EngineConfig(**doc)


def config_sha(cfg: EngineConfig) -> str:
    doc = asdict(cfg)
    for k in RANKER_FIELDS:  # Plan 4 öncesi yapılandırmaların özeti aynı kalır
        if not doc[k]:
            del doc[k]
    return hashlib.sha256(json.dumps(doc, sort_keys=True).encode()).hexdigest()
