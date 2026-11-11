"""Build models. Run with:

    blender --background --python-exit-code 1 --python scripts/build_all.py

Add name prefixes after "--" to build only matching models, e.g.
"-- bar_stool kinetic_" builds every spec whose name starts with either.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from models.registry import all_specs  # noqa: E402
from voxelkit.blender_build import build_and_export  # noqa: E402
from voxelkit.config import OUT_DIR  # noqa: E402
from voxelkit.model import ModelSpec  # noqa: E402
from voxelkit.palette import PALETTE, validate_palette  # noqa: E402


def _requested_prefixes(argv: list[str]) -> list[str]:
    return argv[argv.index("--") + 1 :] if "--" in argv else []


def _select(specs: list[ModelSpec], prefixes: list[str]) -> list[ModelSpec]:
    if not prefixes:
        return specs
    selected = [spec for spec in specs if spec.name.startswith(tuple(prefixes))]
    if not selected:
        raise SystemExit(f"no model name starts with any of {prefixes}")
    return selected


def main() -> None:
    validate_palette(PALETTE)
    for spec in _select(all_specs(), _requested_prefixes(sys.argv)):
        build_and_export(spec, OUT_DIR)
        print(f"built {spec.category}/{spec.name}")


main()
