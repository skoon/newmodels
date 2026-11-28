"""Copy exported models into a Unity project without clobbering files someone else changed.

Each sync records the sha256 of every file it wrote in a ledger. A destination file that the
ledger does not know, or whose hash no longer matches, was put there or edited by hand, so the
sync stops and lists every such file instead of overwriting it. A destination already identical
to its source is skipped either way, since nothing would be overwritten.
"""

import hashlib
import json
import shutil
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

LEDGER_NAME = ".voxel_sync.json"


@dataclass(frozen=True)
class SyncAction:
    kind: Literal["copy", "skip"]
    src: Path
    dest: Path


class SyncConflict(Exception):
    def __init__(self, paths: list[Path]) -> None:
        self.paths = paths
        listing = "\n".join(f"  {p}" for p in paths)
        super().__init__(f"{len(paths)} destination file(s) were not written by sync:\n{listing}")


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _ledger_key(dest: Path, dest_root: Path) -> str:
    return dest.relative_to(dest_root).as_posix()


def _sources(manifest_path: Path) -> list[Path]:
    name = manifest_path.name.removesuffix(".manifest.json")
    fbx = manifest_path.with_name(f"{name}.fbx")
    if not fbx.exists():
        raise FileNotFoundError(f"{manifest_path} has no exported model at {fbx}")
    return [fbx, manifest_path]


def _decide(src: Path, dest: Path, dest_root: Path, ledger: Mapping[str, str]) -> SyncAction | None:
    """Return the action for one file, or None when the destination is foreign (a conflict)."""
    if not dest.exists():
        return SyncAction("copy", src, dest)
    current = _sha256(dest)
    if _sha256(src) == current:
        return SyncAction("skip", src, dest)
    if ledger.get(_ledger_key(dest, dest_root)) != current:
        return None
    return SyncAction("copy", src, dest)


def plan_sync(
    manifest_paths: list[Path],
    dest_root: Path,
    ledger: Mapping[str, str],
    *,
    extra: Mapping[Path, str] | None = None,
) -> list[SyncAction]:
    """Decide, per exported file, whether to copy or skip; raise if any destination is foreign.

    ``extra`` maps further source files to POSIX paths relative to ``dest_root``.
    """
    pairs: list[tuple[Path, Path]] = []
    for manifest_path in manifest_paths:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        dest_dir = dest_root / data["act"] / data["category"]
        pairs.extend((src, dest_dir / src.name) for src in _sources(manifest_path))
    for src, rel in (extra or {}).items():
        if not src.exists():
            raise FileNotFoundError(f"extra sync file {src} does not exist")
        pairs.append((src, dest_root / rel))

    actions: list[SyncAction] = []
    conflicts: list[Path] = []
    for src, dest in pairs:
        action = _decide(src, dest, dest_root, ledger)
        if action is None:
            conflicts.append(dest)
        else:
            actions.append(action)
    if conflicts:
        raise SyncConflict(conflicts)
    return actions


def read_ledger(ledger_path: Path) -> dict[str, str]:
    if not ledger_path.exists():
        return {}
    return json.loads(ledger_path.read_text(encoding="utf-8"))


def apply_sync(actions: list[SyncAction], dest_root: Path, ledger_path: Path) -> None:
    """Copy every ``copy`` action and record what was written; other ledger entries are kept."""
    ledger = read_ledger(ledger_path)
    try:
        for action in actions:
            if action.kind == "copy":
                action.dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(action.src, action.dest)
            ledger[_ledger_key(action.dest, dest_root)] = _sha256(action.dest)
    finally:  # record what was written even when a copy fails partway
        ledger_path.parent.mkdir(parents=True, exist_ok=True)
        text = json.dumps(dict(sorted(ledger.items())), indent=2) + "\n"
        ledger_path.write_text(text, encoding="utf-8")
