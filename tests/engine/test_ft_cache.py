"""Plan 5 Görev 1: `tools/ft_cache.py` sözleşmesi (GPU yok; gövde üretimi ve eşdeğerlik ayrı koşuda doğrulandı,
`artifacts/20261028T135659Z_ft_cache_esdegerlik`)."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import ft_cache as fc  # noqa: E402
import ft_data as fd  # noqa: E402


def test_cached_keys_are_the_b1_set():
    """B1 kararı: koşullama çıktısı ve rel_pos saklanmaz; yalnız bu üçü saklanır."""
    assert fc.KEYS == ("s_inputs", "s_trunk", "z_trunk")
    assert "rel_pos" not in fc.KEYS and "conditioning" not in fc.KEYS


def test_cache_path_shards_by_prefix(tmp_path):
    p = fc.cache_path(tmp_path, "1abc")
    assert p == tmp_path / "1a" / "1abc.pt"
    assert fc.cache_path(tmp_path, "9zzz").parent.name == "9z"


def test_build_seed_matches_ft_data():
    """Öznitelikler eğitimde yeniden üretilecek; tohum hedeflerle aynı olmalı."""
    assert fc.BUILD_SEED == fd.BUILD_SEED


def test_config_is_v1_and_exists():
    assert fc.CONFIG.name == "kite2_v1.json" and fc.CONFIG.is_file()


def test_case_inputs_uses_prepared_layout(tmp_path):
    """Girdi yolları BENCH_F vaka düzeniyle aynı olmalı (eğitim vakaları da bu düzende hazırlandı)."""
    d = tmp_path / "docking_girdileri"
    d.mkdir(parents=True)
    for f in ("box.json", "query.sdf", "query.pdbqt", "receptor.pdbqt"):
        (d / f).write_text("{}", encoding="utf-8")
    (tmp_path / "reseptor_hazirlanmis.pdb").write_text("", encoding="utf-8")
    ci = fc.case_inputs(tmp_path)
    assert ci.receptor_pdb == tmp_path / "reseptor_hazirlanmis.pdb"
    assert ci.box_json == d / "box.json" and ci.query_sdf == d / "query.sdf"
