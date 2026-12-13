"""Shared 2x HD monster rigs: hulking humanoid, skeleton, short goblin, and 8-legged arachnid."""

from hd_models.common import DEFAULT_HD_PREVIEW_DIR, hd_spec
from hd_models.people.base_body import (
    ARM_X,
    BACK,
    DEFAULT_PERSON_PREVIEW_DIR,
    FACE,
    FRONT,
    HD_HUMANOID_RIG,
    HD_PERSON_HEIGHT_VOXELS,
    LEG_X,
    SKELETON,
    Outfit,
    build_body,
)
from voxelkit.animation import HUMANOID_DEFAULT_CLIPS, AnimationClip
from voxelkit.grid import Coord, VoxelGrid
from voxelkit.model import ModelSpec, Part, Vec3
from voxelkit.rig import RigSpec, goblin_rig, spider_rig

CATEGORY = "monsters"

GOBLIN_HEIGHT_VOXELS = 44
GOBLIN_RIG = goblin_rig()
SPIDER_RIG = spider_rig()
GOBLIN_SKELETON: dict[str, tuple[Vec3, str | None]] = {
    "torso": ((0.0, 0.0, 14.0), None),
    "head": ((0.0, 0.0, 31.0), "torso"),
    "upper_arm_R": ((-8.0, 0.0, 29.0), "torso"),
    "lower_arm_R": ((-8.0, 0.0, 21.0), "upper_arm_R"),
    "upper_arm_L": ((8.0, 0.0, 29.0), "torso"),
    "lower_arm_L": ((8.0, 0.0, 21.0), "upper_arm_L"),
    "upper_leg_R": ((-4.0, 0.0, 14.0), "torso"),
    "lower_leg_R": ((-4.0, 0.0, 7.0), "upper_leg_R"),
    "upper_leg_L": ((4.0, 0.0, 14.0), "torso"),
    "lower_leg_L": ((4.0, 0.0, 7.0), "upper_leg_L"),
}

SPIDER_HIP_Y = (-10, -7, -4, -1)
SPIDER_PARTS: tuple[str, ...] = (
    "cephalothorax",
    "abdomen",
    "leg_R1",
    "leg_R2",
    "leg_R3",
    "leg_R4",
    "leg_L1",
    "leg_L2",
    "leg_L3",
    "leg_L4",
)
SPIDER_SKELETON: dict[str, tuple[Vec3, str | None]] = {
    "cephalothorax": ((0.0, -4.0, 8.0), None),
    "abdomen": ((0.0, 3.0, 9.0), "cephalothorax"),
    "leg_R1": ((-8.0, -9.0, 8.5), "cephalothorax"),
    "leg_R2": ((-8.0, -6.0, 8.5), "cephalothorax"),
    "leg_R3": ((-8.0, -3.0, 8.5), "cephalothorax"),
    "leg_R4": ((-8.0, 0.0, 8.5), "cephalothorax"),
    "leg_L1": ((8.0, -9.0, 8.5), "cephalothorax"),
    "leg_L2": ((8.0, -6.0, 8.5), "cephalothorax"),
    "leg_L3": ((8.0, -3.0, 8.5), "cephalothorax"),
    "leg_L4": ((8.0, 0.0, 8.5), "cephalothorax"),
}


def mirror_x(x: int) -> int:
    """Return the X coordinate mirrored around center X=0 (``lo + hi + 1 == 0``)."""
    return -1 - x


def fill_mirror_x(grid: VoxelGrid, lo: Coord, hi: Coord, key: str) -> None:
    """Fill a box and its exact X-axis mirror."""
    grid.fill_box(lo, hi, key)
    grid.fill_box((mirror_x(hi[0]), lo[1], lo[2]), (mirror_x(lo[0]), hi[1], hi[2]), key)


def recolor_mirror_x(grid: VoxelGrid, lo: Coord, hi: Coord, key: str) -> None:
    """Recolor a box and its exact X-axis mirror."""
    grid.recolor_box(lo, hi, key)
    grid.recolor_box((mirror_x(hi[0]), lo[1], lo[2]), (mirror_x(lo[0]), hi[1], hi[2]), key)


def clear_mirror_x(grid: VoxelGrid, lo: Coord, hi: Coord) -> None:
    """Clear a box and its exact X-axis mirror."""
    grid.clear_box(lo, hi)
    grid.clear_box((mirror_x(hi[0]), lo[1], lo[2]), (mirror_x(lo[0]), hi[1], hi[2]))


def mirror_grid_x(grid: VoxelGrid) -> VoxelGrid:
    """Return a copy of ``grid`` mirrored across X=0."""
    mirrored = VoxelGrid()
    for (x, y, z), key in grid.items():
        mirrored.set((mirror_x(x), y, z), key)
    return mirrored


def assemble_from_skeleton(
    name: str,
    grids: dict[str, VoxelGrid],
    skeleton: dict[str, tuple[Vec3, str | None]],
    *,
    preview_dir: Vec3 = DEFAULT_PERSON_PREVIEW_DIR,
    rig: RigSpec | None = None,
    animations: tuple[AnimationClip, ...] = (),
) -> ModelSpec:
    """Assemble named grids into a greedy-meshed monster ModelSpec using ``skeleton``."""
    parts = tuple(
        Part(name=part_name, grid=grids[part_name], pivot=pivot, parent=parent)
        for part_name, (pivot, parent) in skeleton.items()
    )
    return hd_spec(name, CATEGORY, parts, preview_dir=preview_dir, rig=rig, animations=animations)


def assemble_humanoid_monster(
    name: str,
    grids: dict[str, VoxelGrid],
    *,
    preview_dir: Vec3 = DEFAULT_PERSON_PREVIEW_DIR,
) -> ModelSpec:
    """Assemble a 64-voxel monster matching the shared humanoid SKELETON rig."""
    return assemble_from_skeleton(
        name,
        grids,
        SKELETON,
        preview_dir=preview_dir,
        rig=HD_HUMANOID_RIG,
        animations=HUMANOID_DEFAULT_CLIPS,
    )


def assemble_goblin(
    name: str,
    grids: dict[str, VoxelGrid],
    *,
    preview_dir: Vec3 = DEFAULT_PERSON_PREVIEW_DIR,
) -> ModelSpec:
    """Assemble a 44-voxel goblin monster matching GOBLIN_SKELETON."""
    return assemble_from_skeleton(
        name, grids, GOBLIN_SKELETON, preview_dir=preview_dir, rig=GOBLIN_RIG
    )


def assemble_spider(
    name: str,
    grids: dict[str, VoxelGrid],
    *,
    preview_dir: Vec3 = DEFAULT_HD_PREVIEW_DIR,
) -> ModelSpec:
    """Assemble a 10-part articulated spider matching SPIDER_SKELETON."""
    return assemble_from_skeleton(
        name, grids, SPIDER_SKELETON, preview_dir=preview_dir, rig=SPIDER_RIG
    )


def build_orc_body(
    outfit: Outfit,
    *,
    shadow_key: str = "orc_skin_shadow",
    tusk_key: str = "bone",
) -> dict[str, VoxelGrid]:
    """Build a hulking, broad-shouldered 64-voxel orc body on the humanoid SKELETON."""
    grids = build_body(outfit)

    # Thick barrel chest, broad waist, and heavy trapezius back hump (stays within x=-8..7).
    torso = grids["torso"]
    torso.fill_box((-8, FRONT - 1, 26), (7, BACK + 1, 43), outfit.torso)
    torso.fill_box((-8, FRONT - 1, 24), (7, BACK, 25), outfit.belt)
    torso.fill_box((-7, BACK + 1, 36), (6, BACK + 2, 44), outfit.skin)
    torso.fill_box((-6, FRONT - 1, 44), (5, BACK + 1, 45), outfit.skin)
    torso.recolor_box((-7, FRONT - 1, 37), (-1, FRONT - 1, 41), shadow_key)
    torso.recolor_box((0, FRONT - 1, 37), (6, FRONT - 1, 41), shadow_key)
    # Centerline sternum & ab grooves give sculptural muscle definition.
    torso.recolor_box((-1, FRONT - 1, 28), (0, FRONT - 1, 35), shadow_key)
    torso.recolor_box((-5, FRONT - 1, 31), (4, FRONT - 1, 31), shadow_key)
    torso.recolor_box((-5, FRONT - 1, 28), (4, FRONT - 1, 28), shadow_key)

    # Massive deltoids and thick muscular forearms (2 voxels wider on outer X).
    for side, sign in (("R", -1), ("L", 1)):
        x0 = ARM_X[side]
        outer = x0 - 2 if sign < 0 else x0 + 7
        inner = x0 + 5 if sign < 0 else x0
        ua_lo_x, ua_hi_x = min(outer, inner), max(outer, inner)
        u_key = outfit.upper_arm_R if side == "R" else outfit.upper_arm_L
        l_key = outfit.lower_arm_R if side == "R" else outfit.lower_arm_L
        h_key = outfit.hand_R if side == "R" else outfit.hand_L

        ua = grids[f"upper_arm_{side}"]
        ua.fill_box((ua_lo_x, FRONT - 1, 36), (ua_hi_x, BACK + 1, 45), u_key)
        ua.recolor_box((ua_lo_x, FRONT - 1, 36), (ua_hi_x, FRONT - 1, 37), shadow_key)

        la = grids[f"lower_arm_{side}"]
        la_outer = x0 - 1 if sign < 0 else x0 + 6
        la_lo_x, la_hi_x = min(la_outer, inner), max(la_outer, inner)
        la.fill_box((la_lo_x, FRONT, 26), (la_hi_x, BACK, 33), l_key)
        la.recolor_box((la_lo_x, FRONT, 26), (la_hi_x, FRONT, 27), shadow_key)
        # Meatier fists.
        la.fill_box((la_lo_x + (1 if sign < 0 else 0), FRONT, 22), (la_hi_x - (0 if sign < 0 else 1), 2, 25), h_key)

    # Muscular thighs.
    for side in ("R", "L"):
        lx0 = LEG_X[side]
        ul = grids[f"upper_leg_{side}"]
        if side == "R":
            ul.fill_box((lx0, FRONT - 1, 12), (lx0 + 6, BACK + 1, 21), outfit.legs)
        else:
            ul.fill_box((lx0 - 1, FRONT - 1, 12), (lx0 + 5, BACK + 1, 21), outfit.legs)

    # Heavy brow ridge, pointed orc ears, jutting jaw, and curved underbite tusks.
    head = grids["head"]
    head.fill_box((-6, FACE - 1, 56), (5, FACE - 1, 57), shadow_key)
    head.fill_box((-5, FACE - 1, 48), (4, FACE, 51), outfit.skin)
    # Recessed dark mouth interior behind tusks (exposed around mouth gaps).
    head.recolor_box((-3, FACE - 1, 51), (2, FACE - 1, 51), "eye_dark")
    # Curved lower tusks protruding upward at symmetrical columns.
    fill_mirror_x(head, (-4, FACE - 1, 50), (-4, FACE - 1, 53), tusk_key)
    # Pointed swept ears.
    fill_mirror_x(head, (-10, -1, 53), (-8, 1, 56), outfit.skin)
    fill_mirror_x(head, (-11, 0, 56), (-11, 1, 57), shadow_key)
    # Orc eyes sitting right under the heavy brow.
    recolor_mirror_x(head, (-4, FACE, 54), (-3, FACE, 55), "eye_dark")
    recolor_mirror_x(head, (-3, FACE, 55), (-3, FACE, 55), "potion_red")

    return grids


def build_skeleton_body(
    *,
    bone_key: str = "bone",
    shadow_key: str = "bone_shadow",
    eye_key: str = "eye_dark",
) -> dict[str, VoxelGrid]:
    """Build an anatomically slender 64-voxel skeleton with open ribcage and exposed spine."""
    grids = {name: VoxelGrid() for name in SKELETON}

    # --- Head (z = 48..63) ---
    head = grids["head"]
    # Upper cranium (z = 54..63), rounded by chamfering outer corners.
    head.fill_box((-6, -5, 54), (5, 3, 60), bone_key)
    for cx in (-6, 5):
        for cy in (-5, 3):
            head.clear_box((cx, cy, 54), (cx, cy, 60))
    head.fill_box((-5, -4, 61), (4, 2, 61), bone_key)
    head.fill_box((-4, -3, 62), (3, 1, 62), bone_key)
    head.fill_box((-3, -2, 63), (2, 0, 63), bone_key)
    # Cheekbones and brow arch (z = 52..57).
    head.fill_box((-5, -6, 52), (4, -4, 57), bone_key)
    # Deep hollow eye sockets (-4..-2 and 1..3) with dark backing at y = -4.
    fill_mirror_x(head, (-4, -4, 54), (-2, -4, 56), shadow_key)
    clear_mirror_x(head, (-4, -6, 54), (-2, -5, 56))
    recolor_mirror_x(head, (-3, -4, 55), (-3, -4, 55), eye_key)
    # Hollow nasal bridge gap.
    head.fill_box((-1, -4, 52), (0, -4, 53), shadow_key)
    head.clear_box((-1, -6, 52), (0, -5, 53))
    # Jawbone, ascending rami, and teeth at z = 48..51.
    head.fill_box((-4, -5, 48), (3, -2, 49), bone_key)
    head.fill_box((-5, -4, 50), (-4, -1, 52), bone_key)
    head.fill_box((3, -4, 50), (4, -1, 52), bone_key)
    head.fill_box((-3, -4, 48), (2, 1, 52), shadow_key)
    # Discrete tooth pillars at front of jaw/maxilla.
    for tx in (-3, -1, 0, 2):
        head.set((tx, -5, 50), bone_key)
        head.set((tx, -5, 51), bone_key)
    head.fill_box((-4, -5, 50), (-4, -5, 51), shadow_key)
    head.fill_box((3, -5, 50), (3, -5, 51), shadow_key)

    # --- Torso: Spine, Pelvis, Clavicles, Sternum, Open Ribs (z = 22..47) ---
    torso = grids["torso"]
    # Central vertebral column (z = 22..47).
    torso.fill_box((-2, 0, 22), (1, 2, 47), shadow_key)
    for sz in range(24, 47, 3):
        torso.fill_box((-1, 3, sz), (0, 3, sz + 1), bone_key)
    # Clavicles at top of ribcage (z = 43..44), bridging to arm sockets x=-8..7.
    torso.fill_box((-8, -2, 43), (7, 1, 44), bone_key)
    # Scapulae (shoulder blades) on upper back.
    fill_mirror_x(torso, (-7, 2, 37), (-3, 2, 42), bone_key)
    # Pelvis / iliac crest (z = 22..26).
    torso.fill_box((-7, -3, 22), (6, 2, 25), bone_key)
    torso.fill_box((-6, -3, 26), (-4, 0, 26), bone_key)
    torso.fill_box((3, -3, 26), (5, 0, 26), bone_key)
    clear_mirror_x(torso, (-5, -2, 23), (-3, -1, 24))
    torso.recolor_box((-3, -3, 22), (2, -2, 24), shadow_key)
    # Front sternum (z = 34..43).
    torso.fill_box((-2, -4, 34), (1, -3, 43), bone_key)
    # Horizontal arched ribs with clear air gaps between rungs (z = 32, 35, 38, 41).
    for rz in (32, 35, 38, 41):
        # Side & front rib hoops around a hollow chest cavity.
        torso.fill_box((-7, -3, rz), (-3, -2, rz + 1), bone_key)
        torso.fill_box((2, -3, rz), (6, -2, rz + 1), bone_key)
        torso.fill_box((-7, -2, rz), (-6, 1, rz + 1), bone_key)
        torso.fill_box((5, -2, rz), (6, 1, rz + 1), bone_key)
        torso.fill_box((-6, 1, rz), (5, 2, rz + 1), bone_key)

    # --- Arms: Slender humerus & forearm bones + skeletal claws ---
    for side in ("R", "L"):
        x0 = ARM_X[side]
        # Arm centerline columns inside (-14..-9) -> -12..-11, (8..13) -> 10..11.
        cx = x0 + 2
        ua = grids[f"upper_arm_{side}"]
        ua.fill_box((cx, -1, 34), (cx + 1, 0, 45), bone_key)
        ua.fill_box((cx - 1, -2, 43), (cx + 2, 1, 45), bone_key)
        ua.fill_box((cx - 1, -2, 34), (cx + 2, 1, 35), shadow_key)

        la = grids[f"lower_arm_{side}"]
        la.fill_box((cx, -1, 26), (cx + 1, 0, 33), bone_key)
        la.recolor_box((cx, 0, 28), (cx, 0, 31), shadow_key)
        # Bony palm & separated claw fingers.
        la.fill_box((cx - 1, -1, 24), (cx + 2, 0, 25), bone_key)
        la.fill_box((cx - 1, -2, 22), (cx - 1, -1, 24), bone_key)
        la.fill_box((cx + 1, -2, 22), (cx + 1, -1, 24), bone_key)
        la.fill_box((cx + (2 if side == "R" else -1), -3, 23), (cx + (2 if side == "R" else -1), -2, 24), shadow_key)

    # --- Legs: Slender femur, tibia & skeletal feet touching z=0 ---
    for side in ("R", "L"):
        lx0 = LEG_X[side]
        cx = lx0 + 2  # R: -6..-5, L: 4..5
        ul = grids[f"upper_leg_{side}"]
        ul.fill_box((cx, -1, 10), (cx + 1, 0, 21), bone_key)
        ul.fill_box((cx - 1, -2, 20), (cx + 2, 1, 21), bone_key)
        ul.fill_box((cx - 1, -2, 10), (cx + 2, 1, 11), shadow_key)

        ll = grids[f"lower_leg_{side}"]
        ll.fill_box((cx, -1, 2), (cx + 1, 0, 9), bone_key)
        ll.recolor_box((cx, 0, 3), (cx, 0, 7), shadow_key)
        # Skeletal ankle & splayed bony foot touching z=0.
        ll.fill_box((cx - 1, -3, 1), (cx + 2, 1, 2), bone_key)
        ll.fill_box((cx - 1, 0, 0), (cx + 2, 1, 1), shadow_key)
        ll.fill_box((cx - 1, -5, 0), (cx - 1, -3, 1), bone_key)
        ll.fill_box((cx + 2, -5, 0), (cx + 2, -3, 1), bone_key)

    return grids


def build_goblin_body(
    *,
    skin_key: str = "goblin_skin",
    shadow_key: str = "orc_skin_shadow",
    tunic_key: str = "leather_brown",
    belt_key: str = "leather_dark",
    eye_key: str = "gold_coin",
) -> dict[str, VoxelGrid]:
    """Build a short, hunched, large-headed 44-voxel goblin on GOBLIN_SKELETON."""
    grids = {name: VoxelGrid() for name in GOBLIN_SKELETON}

    # --- Torso (z = 14..30), strictly within x = -6..5 ---
    torso = grids["torso"]
    torso.fill_box((-6, -3, 14), (5, 2, 16), tunic_key)
    torso.fill_box((-6, -4, 17), (5, 3, 20), belt_key)
    torso.fill_box((-6, -3, 21), (5, 3, 28), tunic_key)
    torso.fill_box((-5, 3, 25), (4, 4, 29), shadow_key)  # Hunched upper back
    torso.fill_box((-3, -3, 29), (2, 1, 30), skin_key)    # Forward-craned neck
    torso.recolor_box((-2, -4, 17), (1, -4, 19), "aged_brass")

    # --- Head (z = 31..43): oversized skull, hooked nose, flared pointed ears ---
    head = grids["head"]
    head.fill_box((-5, -6, 31), (4, 1, 32), skin_key)
    head.fill_box((-6, -6, 33), (5, 3, 41), skin_key)
    for cx in (-6, 5):
        for cy in (-6, 3):
            head.clear_box((cx, cy, 33), (cx, cy, 41))
    head.fill_box((-5, -5, 42), (4, 2, 42), skin_key)
    head.fill_box((-4, -4, 43), (3, 1, 43), skin_key)
    # Hooked bulbous goblin nose & sunken brow.
    head.fill_box((-1, -8, 34), (0, -7, 36), shadow_key)
    head.fill_box((-1, -7, 37), (0, -7, 37), skin_key)
    # Glowing cunning eyes & wide toothy sneer.
    recolor_mirror_x(head, (-4, -6, 37), (-3, -6, 38), eye_key)
    recolor_mirror_x(head, (-4, -6, 32), (-2, -6, 33), "eye_dark")
    recolor_mirror_x(head, (-3, -6, 33), (-3, -6, 33), "bone")
    head.set((-1, -6, 32), "bone")
    head.set((0, -6, 32), "bone")
    # Huge pointed bat-like ears flaring sideways & slightly up.
    fill_mirror_x(head, (-11, -2, 35), (-6, 1, 38), skin_key)
    fill_mirror_x(head, (-13, 0, 37), (-11, 1, 39), shadow_key)

    # --- Long wiry arms (R: -10..-7, L: 6..9), strictly outside torso ---
    for side in ("R", "L"):
        lo_x = -10 if side == "R" else 6
        hi_x = lo_x + 3
        ua = grids[f"upper_arm_{side}"]
        ua.fill_box((lo_x, -2, 21), (hi_x, 1, 30), skin_key)
        ua.recolor_box((lo_x, -2, 21), (hi_x, 1, 22), shadow_key)

        la = grids[f"lower_arm_{side}"]
        la.fill_box((lo_x, -2, 15), (hi_x, 1, 20), skin_key)
        la.fill_box((lo_x, -2, 13), (hi_x, 1, 15), shadow_key)  # Long clawed hands

    # --- Short bent legs touching z = 0 (R: -6..-3, L: 2..5) ---
    for side in ("R", "L"):
        lo_x = -6 if side == "R" else 2
        hi_x = lo_x + 3
        ul = grids[f"upper_leg_{side}"]
        ul.fill_box((lo_x, -2, 7), (hi_x, 1, 13), tunic_key)

        ll = grids[f"lower_leg_{side}"]
        ll.fill_box((lo_x, -2, 3), (hi_x, 1, 6), skin_key)
        ll.fill_box((lo_x, -5, 0), (hi_x, 2, 2), belt_key)
        ll.fill_box((lo_x, -5, 0), (hi_x, -4, 0), shadow_key)

    return grids


def _step_6_connected(start: Coord, end: Coord) -> list[Coord]:
    """Generate a strictly 6-connected path of integer voxel centers from ``start`` to ``end``."""
    deltas = (end[0] - start[0], end[1] - start[1], end[2] - start[2])
    counts = [abs(d) for d in deltas]
    signs = [1 if d > 0 else (-1 if d < 0 else 0) for d in deltas]
    done = [0, 0, 0]
    cur = list(start)
    pts: list[Coord] = [start]
    while done[0] < counts[0] or done[1] < counts[1] or done[2] < counts[2]:
        best_axis = min(
            (i for i in range(3) if done[i] < counts[i]),
            key=lambda i: (done[i] + 0.5) / counts[i],
        )
        cur[best_axis] += signs[best_axis]
        done[best_axis] += 1
        pts.append((cur[0], cur[1], cur[2]))
    return pts


def _draw_spider_leg(
    waypoints: tuple[Coord, ...],
    *,
    femur_key: str,
    joint_key: str,
    claw_key: str,
    radius_profile: tuple[int, ...] = (1, 1, 0),
) -> VoxelGrid:
    """Rasterize a single 6-connected articulated spider leg from hip to floor tip."""
    leg = VoxelGrid()
    # Solid hip anchor encompassing pivot boundary on thorax (-9..-8).
    hx, hy, hz = waypoints[0]
    leg.fill_box((hx - 1, hy - 1, hz - 1), (hx + 1, hy + 1, hz + 1), joint_key)

    for seg_idx in range(len(waypoints) - 1):
        p0, p1 = waypoints[seg_idx], waypoints[seg_idx + 1]
        rad = radius_profile[min(seg_idx, len(radius_profile) - 1)]
        seg_key = femur_key if seg_idx < len(waypoints) - 2 else joint_key
        pts = _step_6_connected(p0, p1)
        for i, (px, py, pz) in enumerate(pts):
            # Keep every leg voxel strictly clear of carapace x >= -7 and floor z < 0.
            r = rad if not (seg_idx == 0 and i < 2) else 1
            x_lo = px - r
            z_lo = max(0, pz - r)
            z_hi = max(0, pz + r)
            x_clamp = -8 if (seg_idx == 0 and i < 3 and z_hi <= 9) else -9
            x_hi = min(px + r, x_clamp)
            if x_lo > x_hi:
                x_lo = x_hi
            key = claw_key if pz <= 2 and seg_idx == len(waypoints) - 2 else seg_key
            leg.fill_box((x_lo, py - r, z_lo), (x_hi, py + r, z_hi), key)

    # Sharp claw foot resting flush on z = 0.
    tx, ty, _ = waypoints[-1]
    leg.fill_box((tx - 1, ty, 0), (tx, ty + 1, 1), claw_key)
    leg.set((tx - 1, ty, 0), claw_key)
    return leg


def build_spider_body(
    *,
    carapace_key: str = "chitin_dark",
    accent_key: str = "leather_dark",
    joint_key: str = "leather_dark",
    claw_key: str = "bone_shadow",
    abdomen_size: tuple[int, int, int] = (20, 22, 15),
    leg_span_x: int = 26,
    knee_z: int = 18,
) -> dict[str, VoxelGrid]:
    """Build a 10-part arachnid base body with symmetric articulated 6-connected legs."""
    grids = {name: VoxelGrid() for name in SPIDER_PARTS}

    # --- Cephalothorax (x = -7..6 on hip zone z = 6..9, upper armored shell z = 10..15) ---
    ceph = grids["cephalothorax"]
    ceph.fill_box((-7, -12, 6), (6, 2, 12), carapace_key)
    ceph.fill_box((-8, -10, 10), (7, 1, 14), carapace_key)
    ceph.fill_box((-6, -11, 14), (5, 0, 15), accent_key)
    ceph.fill_box((-5, -13, 7), (4, -12, 12), carapace_key)
    # Recessed underbelly sternum plate.
    ceph.recolor_box((-5, -10, 6), (4, 1, 6), accent_key)

    # --- Abdomen (y >= 3, parented behind pedicel at y = 3..3+length) ---
    abd = grids["abdomen"]
    aw, al, ah = abdomen_size
    ax_lo = -(aw // 2)
    ax_hi = aw // 2 - 1
    az_lo = 6
    az_hi = az_lo + ah - 1
    ay_lo = 3
    ay_hi = ay_lo + al - 1
    abd.fill_box((ax_lo, ay_lo + 1, az_lo), (ax_hi, ay_hi - 1, az_hi), carapace_key)
    # Tapered front pedicel junction & rear spinneret tail.
    abd.fill_box((-4, ay_lo, az_lo + 2), (3, ay_lo + 1, az_hi - 3), accent_key)
    abd.fill_box((ax_lo + 2, ay_lo + 2, az_hi), (ax_hi - 2, ay_hi - 3, az_hi + 1), accent_key)
    # Chamfer outer front & rear vertical corners for rounded organic abdomen.
    for cx in (ax_lo, ax_hi):
        for cy in (ay_lo + 1, ay_hi - 1):
            abd.clear_box((cx, cy, az_lo), (cx, cy, az_hi))
    abd.clear_box((ax_lo, ay_lo + 1, az_lo), (ax_lo, ay_hi - 1, az_lo + 1))
    abd.clear_box((ax_hi, ay_lo + 1, az_lo), (ax_hi, ay_hi - 1, az_lo + 1))

    # --- 4 Right Legs (R1..R4), then exact X-mirror for L1..L4 ---
    # Each leg starts at coxa x=-9 (adjacent to cephalothorax x=-7..6 with pivot at x=-8)
    # and sweeps to distinct Y lanes so adjacent legs never touch.
    leg_routes: dict[str, tuple[Coord, ...]] = {
        "leg_R1": (
            (-9, -10, 8),
            (-16, -18, knee_z),
            (-22, -23, 8),
            (-(leg_span_x - 3), -25, 0),
        ),
        "leg_R2": (
            (-9, -7, 8),
            (-19, -8, knee_z + 1),
            (-25, -9, 8),
            (-leg_span_x, -9, 0),
        ),
        "leg_R3": (
            (-9, -4, 8),
            (-19, -3, knee_z + 1),
            (-25, -1, 8),
            (-leg_span_x, 0, 0),
        ),
        "leg_R4": (
            (-9, -1, 8),
            (-14, 2, knee_z - 3),
            (-19, 10, knee_z),
            (-(leg_span_x - 3), 19, 0),
        ),
    }
    for idx, (r_name, waypoints) in enumerate(leg_routes.items(), start=1):
        r_leg = _draw_spider_leg(
            waypoints,
            femur_key=carapace_key,
            joint_key=joint_key,
            claw_key=claw_key,
        )
        grids[r_name] = r_leg
        grids[f"leg_L{idx}"] = mirror_grid_x(r_leg)

    return grids


def spider_knee_coords(knee_z: int) -> dict[str, Coord]:
    """Return right-side knee apex voxel coordinates for ``knee_z``."""
    return {
        "leg_R1": (-16, -18, knee_z),
        "leg_R2": (-19, -8, knee_z + 1),
        "leg_R3": (-19, -3, knee_z + 1),
        "leg_R4": (-19, 10, knee_z),
    }
