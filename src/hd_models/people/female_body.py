"""2x HD feminine silhouette pass and hairstyles for HD female archetypes.

Preserves all 10 part names, pivots, and non-overlap invariants while sculpting
an hourglass waist taper, bust and hip steps, slimmer limbs and jawline, high
heeled boots with an open arch, and high-detail hair styles.
"""

from hd_models.people.base_body import ARM_X, BACK, FACE, FRONT, HEAD_BACK, LEG_X, Outfit
from voxelkit.grid import VoxelGrid

WAIST_Z = range(28, 34)
BUST_Z = (37, 41)
HIP_Z = (22, 25)
HIP_FLARE_Z = range(17, 22)


def feminize(grids: dict[str, VoxelGrid], outfit: Outfit) -> None:
    """Shape the 2x HD body grids in place. Call after archetype details."""
    torso = grids["torso"]
    # Taper waist corners inward
    for z in WAIST_Z:
        for x in (-8, -7, 6, 7):
            torso.clear_box((x, FRONT, z), (x, FRONT + 1, z))
            torso.clear_box((x, BACK - 1, z), (x, BACK, z))
        if z in (30, 31, 32):
            for x in (-8, 7):
                torso.clear_box((x, FRONT, z), (x, BACK, z))

    # Sculpted bust step (2 voxels forward at center, bevelled edges)
    torso.fill_box((-5, FRONT - 1, BUST_Z[0]), (4, FRONT - 1, BUST_Z[1]), outfit.torso)
    torso.fill_box((-4, FRONT - 2, BUST_Z[0] + 1), (-1, FRONT - 2, BUST_Z[1] - 1), outfit.torso)
    torso.fill_box((0, FRONT - 2, BUST_Z[0] + 1), (3, FRONT - 2, BUST_Z[1] - 1), outfit.torso)

    # Hip & belt step in front
    torso.fill_box((-8, FRONT - 1, 22), (7, FRONT - 1, 23), outfit.legs)
    torso.fill_box((-8, FRONT - 1, 24), (7, FRONT - 1, 25), outfit.belt)

    # Trim limb depth from the back plane for a sleeker profile
    for side, x0 in ARM_X.items():
        grids[f"upper_arm_{side}"].clear_box((x0, BACK - 1, 34), (x0 + 5, BACK, 44))
        grids[f"lower_arm_{side}"].clear_box((x0, BACK - 1, 26), (x0 + 5, BACK, 33))
    for side, x0 in LEG_X.items():
        grids[f"upper_leg_{side}"].clear_box((x0, BACK - 1, 10), (x0 + 5, BACK, 21))

    _slim_head(grids)
    _flare_hips(grids)
    _add_heels(grids, outfit.boots)


def _slim_head(grids: dict[str, VoxelGrid]) -> None:
    """Narrow the skull by 2 outer columns on each side (12 voxels wide instead of 16)."""
    head = grids["head"]
    for x in (-8, -7, 6, 7):
        head.clear_box((x, FACE, 48), (x, HEAD_BACK, 63))


def _flare_hips(grids: dict[str, VoxelGrid]) -> None:
    """Flare the upper thigh outer contours outward by 2 columns."""
    for side, src_x, flare_cols in (("R", -8, (-10, -9)), ("L", 7, (8, 9))):
        leg = grids[f"upper_leg_{side}"]
        for z in HIP_FLARE_Z:
            for y in range(FRONT, BACK - 1):
                key = leg.get((src_x, y, z))
                if key is not None:
                    leg.set((flare_cols[1], y, z), key)
                    if z >= 19:
                        leg.set((flare_cols[0], y, z), key)


def _add_heels(grids: dict[str, VoxelGrid], boots: str) -> None:
    """Carve an open arch under each boot (y=0..1, z=0..2) with a rear stiletto/block heel."""
    for side, x0 in LEG_X.items():
        foot = grids[f"lower_leg_{side}"]
        foot.clear_box((x0, -1, 0), (x0 + 5, BACK, 2))
        foot.fill_box((x0 + 1, BACK - 1, 0), (x0 + 4, BACK, 2), boots)


def long_hair(head: VoxelGrid, key: str, *, hem_z: int = 36, streak_key: str | None = None) -> None:
    """Full 2x HD hair crown, side locks, and flowing back hair."""
    head.recolor_box((-6, FACE, 60), (5, HEAD_BACK, 63), key)
    head.recolor_box((-6, FACE, 58), (5, FACE, 59), key)
    # Flowing hair behind skull (y=6..7) and draped down back behind torso (y=4..7, z=hem_z..47)
    head.fill_box((-6, HEAD_BACK + 1, 48), (5, HEAD_BACK + 2, 61), key)
    head.fill_box((-6, BACK + 1, hem_z), (5, HEAD_BACK + 2, 47), key)
    # Framing side locks (stay within head z >= 48)
    head.fill_box((-7, 0, 48), (-6, HEAD_BACK + 1, 59), key)
    head.fill_box((5, 0, 48), (6, HEAD_BACK + 1, 59), key)
    if streak_key is not None:
        head.recolor_box((-6, FACE, 58), (-4, FACE, 61), streak_key)
        head.recolor_box((3, HEAD_BACK + 2, hem_z + 2), (4, HEAD_BACK + 2, 58), streak_key)


def ponytail(head: VoxelGrid, key: str, *, hem_z: int = 42, tie: str = "neon_magenta") -> None:
    """Sleek swept-back hair with a high cyber-ponytail behind the skull."""
    head.recolor_box((-6, FACE, 60), (5, HEAD_BACK, 63), key)
    head.recolor_box((-6, 0, 52), (5, HEAD_BACK, 59), key)
    head.fill_box((-2, HEAD_BACK + 1, 54), (1, HEAD_BACK + 2, 59), key)
    head.fill_box((-1, HEAD_BACK + 1, 55), (0, HEAD_BACK + 2, 56), tie)
    head.fill_box((-2, HEAD_BACK + 2, hem_z), (1, HEAD_BACK + 3, 54), key)


def asymmetric_bob(head: VoxelGrid, key: str, *, accent_key: str | None = None) -> None:
    """Sharp cyberpunk bob haircut with longer side sweep."""
    head.recolor_box((-6, FACE, 60), (5, HEAD_BACK, 63), key)
    head.recolor_box((-6, FACE, 58), (5, FACE, 59), key)
    head.fill_box((-6, HEAD_BACK + 1, 49), (5, HEAD_BACK + 1, 61), key)
    head.fill_box((-7, -3, 48), (-6, HEAD_BACK, 59), key)
    head.fill_box((5, -1, 50), (6, HEAD_BACK, 59), key)
    if accent_key is not None:
        head.recolor_box((-7, -3, 48), (-6, -2, 56), accent_key)


def makeup(head: VoxelGrid, *, lips: str = "seat_red", shadow: str | None = None) -> None:
    head.recolor_box((-2, FACE, 50), (1, FACE, 50), lips)
    if shadow is not None:
        head.recolor_box((-6, FACE, 56), (-3, FACE, 56), shadow)
        head.recolor_box((2, FACE, 56), (5, FACE, 56), shadow)


def earrings(head: VoxelGrid, key: str = "led_amber") -> None:
    head.fill_box((-7, -1, 50), (-7, 0, 51), key)
    head.fill_box((6, -1, 50), (6, 0, 51), key)
