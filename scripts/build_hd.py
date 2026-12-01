"""Build high-detail / large-scale voxel models across themes. Run with:

    blender --background --python-exit-code 1 --python scripts/build_hd.py -- [--theme <theme>] [--res <px>] [prefixes...]

Examples:
    # Build all cyberpunk HD models:
    blender --background --python-exit-code 1 --python scripts/build_hd.py

    # Build only cyber_kiosk at 1200px preview resolution:
    blender --background --python-exit-code 1 --python scripts/build_hd.py -- --res 1200 cyber_kiosk
"""

from dataclasses import replace
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from themes import get_theme, list_themes  # noqa: E402
from voxelkit.blender_build import build_and_export  # noqa: E402
from voxelkit.config import HD_OUT_DIR, HD_PREVIEW_RESOLUTION_PX  # noqa: E402
from voxelkit.manifest import manifest_path, write_manifest  # noqa: E402
from voxelkit.mesher import build_mesh  # noqa: E402
from voxelkit.palette_export import PALETTE_FILE, write_palette_json  # noqa: E402
from voxelkit.model import ModelSpec  # noqa: E402
from voxelkit.palette import validate_palette  # noqa: E402


def _parse_args(argv: list[str]) -> tuple[str, int, list[str]]:
    theme_name = "cyberpunk"
    resolution = HD_PREVIEW_RESOLUTION_PX
    prefixes: list[str] = []

    tokens = argv[argv.index("--") + 1 :] if "--" in argv else []
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        if tok in ("--theme", "-t") and i + 1 < len(tokens):
            theme_name = tokens[i + 1]
            i += 2
        elif tok.startswith("--theme="):
            theme_name = tok.split("=", 1)[1]
            i += 1
        elif tok == "--res" and i + 1 < len(tokens):
            resolution = int(tokens[i + 1])
            i += 2
        elif tok.startswith("--res="):
            resolution = int(tok.split("=", 1)[1])
            i += 1
        else:
            prefixes.append(tok)
            i += 1

    return theme_name, resolution, prefixes


def _select(specs: list[ModelSpec], prefixes: list[str]) -> list[ModelSpec]:
    if not prefixes:
        return specs
    selected = [spec for spec in specs if spec.name.startswith(tuple(prefixes))]
    if not selected:
        raise SystemExit(f"no HD model name starts with any of {prefixes}")
    return selected


def _mesh_stats(spec: ModelSpec) -> tuple[int, int, int]:
    voxels = sum(len(part.grid) for part in spec.parts)
    naive_faces = sum(
        sum(part.grid.exposed_face_count(pos) for pos, _ in part.grid.items())
        for part in spec.parts
    )
    greedy_faces = sum(
        len(build_mesh(part.grid, greedy=spec.greedy_mesh).faces)
        for part in spec.parts
    )
    return voxels, naive_faces, greedy_faces


def _build_theme(theme_name: str, resolution: int, prefixes: list[str]) -> None:
    theme = get_theme(theme_name)
    validate_palette(theme.palette)

    all_specs = theme.all_hd_specs()
    if not all_specs:
        raise SystemExit(f"theme {theme.name!r} has no HD models registered yet")

    out_dir = HD_OUT_DIR if theme_name == "cyberpunk" else HD_OUT_DIR / theme_name
    preset = replace(theme.render_preset, resolution_px=resolution)
    specs = _select(all_specs, prefixes)
    if theme.manifest_provider is not None:
        write_palette_json(out_dir / PALETTE_FILE, theme.palette)

    for spec in specs:
        voxels, naive_faces, built_faces = _mesh_stats(spec)
        build_and_export(spec, out_dir, palette=theme.palette, preset=preset)
        if theme.manifest_provider is not None:
            write_manifest(manifest_path(out_dir, spec), theme.manifest_provider(spec))
        reduction = (1.0 - built_faces / naive_faces) * 100.0 if naive_faces else 0.0
        mode = f"greedy -{reduction:.1f}%" if spec.greedy_mesh else "naive"
        print(
            f"built [hd:{theme.name}] {spec.category}/{spec.name} "
            f"({voxels:,} voxels, {built_faces:,}/{naive_faces:,} quads, {mode})"
        )


def main() -> None:
    theme_name, resolution, prefixes = _parse_args(sys.argv)
    if theme_name == "all":
        for name in list_themes():
            if get_theme(name).all_hd_specs():
                _build_theme(name, resolution, prefixes)
    else:
        _build_theme(theme_name, resolution, prefixes)


if __name__ == "__main__":
    main()
