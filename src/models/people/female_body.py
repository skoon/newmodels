"""Feminine silhouette pass and hair shared by the female archetypes.

The skeleton's part boxes and pivots are fixed, so the read has to come from
what can change *inside* a box: bevelled waist corners, a bust and hip step in
front of the torso, limbs trimmed in depth, and hair mass added behind the
skull. Every edit stays inside its own part, so parts still cannot overlap and
the arm boxes are never widened into the torso.
"""

from models.people.base_body import BACK, FACE, FRONT, Outfit
from voxelkit.grid import VoxelGrid

WAIST_Z = (14, 15, 16)
BUST_Z = (19, 20)
HIP_Z = (11, 12)
HIP_FLARE_Z = (9, 10)


def feminize(grids: dict[str, VoxelGrid], outfit: Outfit) -> None:
    """Shape the shared body grids in place. Call after the archetype's details."""
    torso = grids["torso"]
    for z in WAIST_Z:
        for x in (-4, 3):
            torso.clear_box((x, FRONT, z), (x, FRONT, z))
            torso.clear_box((x, BACK, z), (x, BACK, z))

    # bust and hips step forward rather than sideways, where the arms would collide
    torso.fill_box((-2, FRONT - 1, BUST_Z[0]), (1, FRONT - 1, BUST_Z[1]), outfit.torso)
    torso.fill_box((-4, FRONT - 1, HIP_Z[0]), (3, FRONT - 1, HIP_Z[0]), outfit.legs)
    torso.fill_box((-4, FRONT - 1, HIP_Z[1]), (3, FRONT - 1, HIP_Z[1]), outfit.belt)

    for side, x0 in (("R", -7), ("L", 4)):
        grids[f"upper_arm_{side}"].clear_box((x0, BACK, 17), (x0 + 2, BACK, 22))
        grids[f"lower_arm_{side}"].clear_box((x0, BACK, 13), (x0 + 2, BACK, 16))
    for side, x0 in (("R", -4), ("L", 1)):
        grids[f"upper_leg_{side}"].clear_box((x0, BACK, 5), (x0 + 2, BACK, 10))

    _slim_head(grids)
    _flare_hips(grids)
    _add_heels(grids, outfit.boots)


def _slim_head(grids: dict[str, VoxelGrid]) -> None:
    """Drop the outer columns so the skull is six voxels wide instead of eight."""
    head = grids["head"]
    for x in (-4, 3):
        head.clear_box((x, FACE, 24), (x, BACK, 31))


def _flare_hips(grids: dict[str, VoxelGrid]) -> None:
    """Widen the thigh tops outward, keeping whatever colour the thigh already has."""
    for side, x0, flare_x in (("R", -4, -5), ("L", 3, 4)):
        leg = grids[f"upper_leg_{side}"]
        for z in HIP_FLARE_Z:
            for y in range(FRONT, BACK + 1):
                key = leg.get((x0, y, z))
                if key is not None:
                    leg.set((flare_x, y, z), key)


def _add_heels(grids: dict[str, VoxelGrid], boots: str) -> None:
    """Carve an arch under the boot and set a heel back down on the floor."""
    for side, x0 in (("R", -4), ("L", 1)):
        foot = grids[f"lower_leg_{side}"]
        foot.clear_box((x0, 0, 0), (x0 + 2, BACK, 1))
        foot.fill_box((x0, BACK, 0), (x0 + 2, BACK, 1), boots)


def long_hair(head: VoxelGrid, key: str, *, hem_z: int = 18) -> None:
    """Crown, one proud layer behind the skull and a fall down the back."""
    head.recolor_box((-4, FACE, 30), (3, 2, 30), key)
    head.recolor_box((-4, FACE, 29), (3, FACE, 29), key)
    head.fill_box((-4, 3, 24), (3, 3, 30), key)
    head.fill_box((-4, 2, hem_z), (3, 3, 23), key)
    head.fill_box((-4, 1, 24), (-4, 3, 28), key)
    head.fill_box((3, 1, 24), (3, 3, 28), key)


def ponytail(head: VoxelGrid, key: str, *, hem_z: int = 22, tie: str | None = None) -> None:
    """Swept-back hair with a tail hanging behind the neck."""
    head.recolor_box((-4, FACE, 30), (3, 2, 30), key)
    head.recolor_box((-4, 1, 26), (3, 2, 29), key)
    head.fill_box((-1, 3, 27), (1, 3, 29), key)
    head.fill_box((0, 3, hem_z), (1, 3, 27), key)
    if tie is not None:
        head.set((0, 3, 27), tie)


def crop(head: VoxelGrid, key: str) -> None:
    """Short hair, close to the skull."""
    head.recolor_box((-4, FACE, 30), (3, 2, 30), key)
    head.recolor_box((-4, 2, 27), (3, 2, 30), key)
    head.recolor_box((-4, FACE, 29), (3, FACE, 29), key)


def makeup(head: VoxelGrid, *, lips: str = "seat_red", shadow: str | None = None) -> None:
    head.recolor_box((-1, FACE, 25), (0, FACE, 25), lips)
    if shadow is not None:
        head.set((-3, FACE, 28), shadow)
        head.set((2, FACE, 28), shadow)


def earrings(head: VoxelGrid, key: str = "led_amber") -> None:
    head.set((-4, 0, 25), key)
    head.set((3, 0, 25), key)
