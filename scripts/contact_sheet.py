"""Write an HTML contact sheet of a theme's HD previews next to the reference images.

    uv run python scripts/contact_sheet.py [--theme retro] [--refs DIR]
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from voxelkit.config import HD_OUT_DIR  # noqa: E402
from voxelkit.contact_sheet import render_contact_sheet  # noqa: E402

DEFAULT_REFS = Path("D:/source/isomodels/docs/design/reference")


def _groups(theme_dir: Path) -> dict[str, list[Path]]:
    groups: dict[str, list[Path]] = {}
    for manifest in sorted(theme_dir.glob("*/*.manifest.json")):
        data = json.loads(manifest.read_text(encoding="utf-8"))
        preview = theme_dir / "previews" / f"{data['id']}.png"
        if not preview.exists():
            raise SystemExit(f"manifest {manifest.name} has no preview at {preview}")
        groups.setdefault(data["category"], []).append(preview)
    if not groups:
        raise SystemExit(f"no manifests under {theme_dir}; build the theme first")
    return groups


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--theme", default="retro")
    parser.add_argument("--refs", type=Path, default=DEFAULT_REFS)
    args = parser.parse_args()

    theme_dir = HD_OUT_DIR / args.theme
    references = sorted(args.refs.glob("*.jpg")) + sorted(args.refs.glob("*.png"))
    html = render_contact_sheet(_groups(theme_dir), references, f"{args.theme} contact sheet")
    out = theme_dir / "contact_sheet.html"
    out.write_text(html, encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
