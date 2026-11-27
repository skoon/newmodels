"""Seeded per-voxel shade variation: ramped palette keys become mottled blotches."""

from collections.abc import Mapping

from voxelkit.grid import VoxelGrid
from voxelkit.palette import PaletteEntry

_MASK32 = 0xFFFFFFFF
_FINE_SALT = 0x9E3779B9


def _fmix32(h: int) -> int:
    h &= _MASK32
    h ^= h >> 16
    h = (h * 0x85EBCA6B) & _MASK32
    h ^= h >> 13
    h = (h * 0xC2B2AE35) & _MASK32
    h ^= h >> 16
    return h


def _hash01(x: int, y: int, z: int, seed: int) -> float:
    h = _fmix32(seed)
    for value in (x, y, z):
        h = _fmix32(h ^ (value & _MASK32))
    return h / 2**32


def apply_shade_noise(
    grid: VoxelGrid,
    ramps: Mapping[str, tuple[str, ...]],
    seed: int,
    *,
    blotch_size: int = 3,
    contrast: float = 1.0,
) -> VoxelGrid:
    """Return a copy with every ramped key replaced by a position-hashed shade of its ramp.

    ``contrast`` in (0, 1] squeezes the noise toward the ramp's middle, so low values use
    only the central shades (a cleaner, less mottled finish).
    """
    if blotch_size < 1:
        raise ValueError(f"blotch_size must be >= 1, got {blotch_size}")
    if not 0.0 < contrast <= 1.0:
        raise ValueError(f"contrast must be in (0, 1], got {contrast}")
    out = grid.copy()
    b = blotch_size
    for (x, y, z), key in grid.items():
        ramp = ramps.get(key)
        if ramp is None:
            continue
        v = 0.7 * _hash01(x // b, y // b, z // b, seed) + 0.3 * _hash01(x, y, z, seed ^ _FINE_SALT)
        v = 0.5 + (v - 0.5) * contrast
        out.set((x, y, z), ramp[min(int(v * len(ramp)), len(ramp) - 1)])
    return out


def validate_shade_ramps(
    ramps: Mapping[str, tuple[str, ...]],
    palette: Mapping[str, PaletteEntry],
) -> None:
    """Raise ValueError unless every ramp is non-empty and made of non-emissive palette keys."""
    for base, ramp in ramps.items():
        if not ramp:
            raise ValueError(f"shade ramp {base!r} is empty")
        for shade in ramp:
            entry = palette.get(shade)
            if entry is None:
                raise ValueError(f"shade ramp {base!r} uses {shade!r}, which is not in the palette")
            if entry.emission > 0:
                raise ValueError(f"shade ramp {base!r} uses emissive key {shade!r}")
