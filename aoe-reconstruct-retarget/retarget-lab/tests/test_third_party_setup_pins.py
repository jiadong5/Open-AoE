from __future__ import annotations

import csv
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SETUP = ROOT / "scripts" / "setup_third_party.sh"
PINS = ROOT / "configs" / "THIRD_PARTY_PINS.tsv"
LOCAL_ENV = ROOT / "local_env.example.sh"


def _pins() -> dict[str, tuple[str, str]]:
    with PINS.open(encoding="utf-8", newline="") as handle:
        rows = csv.DictReader(handle, delimiter="\t")
        return {
            row["name"]: (row["url"], row["commit"])
            for row in rows
        }


def test_release_manifest_covers_runtime_dependencies() -> None:
    pins = _pins()
    assert set(pins) == {
        "EgoInfinity",
        "do-as-i-do",
        "SPIDER",
        "dinov2",
        "GeoCalib",
        "do-as-i-do/reconstruction/modules/sam3",
        "do-as-i-do/reconstruction/modules/sam-3d-objects",
        "do-as-i-do/reconstruction/modules/Fast-SAM3D",
    }
    for url, commit in pins.values():
        assert url.startswith("https://github.com/")
        assert re.fullmatch(r"[0-9a-f]{40}", commit)


def test_setup_defaults_to_the_release_pins() -> None:
    source = SETUP.read_text(encoding="utf-8")
    for name, (_, commit) in _pins().items():
        assert commit in source, f"{name} is not pinned by setup_third_party.sh"
    assert "EGOINFINITY_REF:-main" not in source
    assert "DO_AS_I_DO_REF:-main" not in source
    assert "SPIDER_REF:-main" not in source
    assert "DINOV2_REF:-main" not in source
    assert "GEOCALIB_REF:-main" not in source
    assert "submodule update --init --recursive" in source
    assert "verify_nested_repo" in source


def test_local_env_matches_do_as_i_do_module_layout() -> None:
    source = LOCAL_ENV.read_text(encoding="utf-8")
    assert 'DAI_RECON_ROOT="$AOE_RETARGET_LAB_ROOT/third_party/do-as-i-do/reconstruction"' in source
    assert 'SAM3_REPO="$DAI_RECON_ROOT/modules/sam3"' in source
    assert 'SAM3D_REPO="$DAI_RECON_ROOT/modules/sam-3d-objects"' in source
    assert 'FASTSAM3D_DIR="$DAI_RECON_ROOT/modules/Fast-SAM3D"' in source
