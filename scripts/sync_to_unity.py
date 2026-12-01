"""Copy a theme's exported FBX models and manifests into a Unity project.

    uv run python scripts/sync_to_unity.py --theme retro
        --dest D:/source/isomodels/Assets/Art/Voxel [--dry-run]

Files land at <dest>/<act>/<category>/. Files that sync did not write, or that were edited since,
stop the run with a list of every such path; nothing is overwritten.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from voxelkit.config import HD_OUT_DIR  # noqa: E402
from voxelkit.palette_export import PALETTE_FILE  # noqa: E402
from voxelkit.unity_sync import (  # noqa: E402
    LEDGER_NAME,
    SyncConflict,
    apply_sync,
    plan_sync,
    read_ledger,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--theme", default="retro")
    parser.add_argument("--dest", type=Path, required=True)
    parser.add_argument("--src", type=Path, help="exported theme folder (default: out/hd/<theme>)")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    src_dir = args.src or HD_OUT_DIR / args.theme
    manifests = sorted(src_dir.glob("*/*.manifest.json"))
    if not manifests:
        raise SystemExit(f"no manifests under {src_dir}; build the theme first")
    palette = src_dir / PALETTE_FILE
    if not palette.exists():
        message = f"no {PALETTE_FILE} in {src_dir}; rebuild the theme with build_hd.py"
        print(message, file=sys.stderr)
        return 1
    extra = {palette: f"{args.theme}_palette.json"}
    ledger_path = args.dest / LEDGER_NAME
    try:
        actions = plan_sync(manifests, args.dest, read_ledger(ledger_path), extra=extra)
    except SyncConflict as conflict:
        print(conflict, file=sys.stderr)
        return 1

    for action in actions:
        print(f"{action.kind:4}  {action.dest.relative_to(args.dest).as_posix()}")
    copies = sum(a.kind == "copy" for a in actions)
    note = " (dry run, nothing written)" if args.dry_run else ""
    print(f"{copies} to copy, {len(actions) - copies} unchanged{note}")
    if not args.dry_run:
        apply_sync(actions, args.dest, ledger_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
