"""Build models across themes. Run with:

    blender --background --python-exit-code 1 --python scripts/build_all.py [--theme <theme>] [-- <prefixes...>]

Examples:
    # Build default cyberpunk models matching prefixes:
    blender ... scripts/build_all.py -- bar_stool kinetic_

    # Build fantasy models:
    blender ... scripts/build_all.py --theme fantasy -- knight broadsword
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from themes import get_theme, list_themes  # noqa: E402
from voxelkit.blender_build import build_and_export  # noqa: E402
from voxelkit.config import OUT_DIR  # noqa: E402
from voxelkit.model import ModelSpec  # noqa: E402
from voxelkit.palette import validate_palette  # noqa: E402


def _parse_args(argv: list[str]) -> tuple[str, list[str]]:
    after_dash = argv[argv.index("--") + 1 :] if "--" in argv else []
    theme_name = "cyberpunk"
    prefixes: list[str] = []

    # Check for theme flags in argv before or after "--"
    all_args = argv[1:]
    i = 0
    while i < len(all_args):
        arg = all_args[i]
        if arg in ("--theme", "-t") and i + 1 < len(all_args):
            theme_name = all_args[i + 1]
            i += 2
        elif arg.startswith("--theme="):
            theme_name = arg.split("=", 1)[1]
            i += 1
        elif arg == "--":
            # Remaining tokens after "--" are prefixes (unless they were theme flags)
            i += 1
            while i < len(all_args):
                p = all_args[i]
                if p in ("--theme", "-t") and i + 1 < len(all_args):
                    theme_name = all_args[i + 1]
                    i += 2
                elif p.startswith("--theme="):
                    theme_name = p.split("=", 1)[1]
                    i += 1
                else:
                    prefixes.append(p)
                    i += 1
            break
        else:
            i += 1

    return theme_name, prefixes


def _select(specs: list[ModelSpec], prefixes: list[str]) -> list[ModelSpec]:
    if not prefixes:
        return specs
    selected = [spec for spec in specs if spec.name.startswith(tuple(prefixes))]
    if not selected:
        raise SystemExit(f"no model name starts with any of {prefixes}")
    return selected


def main() -> None:
    theme_name, prefixes = _parse_args(sys.argv)
    theme = get_theme(theme_name)
    validate_palette(theme.palette)

    out_dir = OUT_DIR if theme_name == "cyberpunk" else OUT_DIR / theme_name
    specs = _select(theme.all_specs(), prefixes)

    for spec in specs:
        build_and_export(spec, out_dir, palette=theme.palette, preset=theme.render_preset)
        print(f"built [{theme.name}] {spec.category}/{spec.name}")


if __name__ == "__main__":
    main()
