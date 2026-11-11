"""Stable fingerprint of a model's voxels, used to pin models against accidental change."""

import hashlib

from voxelkit.model import ModelSpec


def spec_digest(spec: ModelSpec) -> str:
    hasher = hashlib.sha256()
    for part in sorted(spec.parts, key=lambda p: p.name):
        hasher.update(repr((part.name, part.pivot, part.parent)).encode())
        hasher.update(repr(sorted(part.grid.items())).encode())
    return hasher.hexdigest()[:16]
