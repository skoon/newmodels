"""Massive dread Giant Spider on the 10-part articulated arachnid rig."""

from themes.fantasy.hd_models.monsters.rigs import (
    assemble_spider,
    build_spider_body,
    fill_mirror_x,
    mirror_grid_x,
    spider_knee_coords,
)
from voxelkit.model import ModelSpec


def build() -> list[ModelSpec]:
    grids = build_spider_body(
        carapace_key="chitin_dark",
        accent_key="leather_dark",
        joint_key="leather_dark",
        claw_key="bone_shadow",
        abdomen_size=(20, 22, 15),
        leg_span_x=26,
        knee_z=18,
    )

    # --- Cephalothorax: armored ridge, 8-eye cluster, serrated bloody fangs ---
    ceph = grids["cephalothorax"]
    ceph.fill_box((-2, -11, 14), (1, 0, 16), "leather_dark")
    ceph.recolor_box((-1, -10, 16), (0, -2, 16), "aged_iron")
    # 8-eye arachnid cluster on brow (-Y).
    fill_mirror_x(ceph, (-3, -14, 10), (-2, -14, 11), "hood_crimson")
    ceph.set((-2, -14, 11), "potion_red")
    ceph.set((1, -14, 11), "potion_red")
    fill_mirror_x(ceph, (-5, -13, 12), (-5, -13, 12), "potion_red")
    fill_mirror_x(ceph, (-6, -13, 9), (-6, -13, 9), "eye_dark")
    # Heavy articulated pedipalps and massive ivory fangs with dried blood tips.
    fill_mirror_x(ceph, (-5, -16, 7), (-4, -13, 8), "leather_dark")
    fill_mirror_x(ceph, (-3, -15, 5), (-2, -13, 8), "bone")
    fill_mirror_x(ceph, (-3, -15, 4), (-2, -14, 5), "blood_dried")

    # --- Abdomen: bulbous carapace with crimson dorsal chevron bands & spinnerets ---
    abd = grids["abdomen"]
    for cy in (7, 13, 19):
        abd.recolor_box((-5, cy, 20), (4, cy + 1, 21), "hood_crimson")
        abd.recolor_box((-8, cy + 1, 15), (-7, cy + 2, 19), "hood_crimson")
        abd.recolor_box((6, cy + 1, 15), (7, cy + 2, 19), "hood_crimson")
    abd.recolor_box((-2, 5, 20), (1, 20, 21), "leather_brown")
    abd.recolor_box((-3, 7, 21), (2, 8, 21), "hood_crimson")
    abd.recolor_box((-3, 13, 21), (2, 14, 21), "hood_crimson")
    abd.recolor_box((-3, 19, 21), (2, 20, 21), "hood_crimson")
    # Rear spinneret twin nozzles.
    fill_mirror_x(abd, (-3, 23, 9), (-2, 25, 11), "leather_dark")
    fill_mirror_x(abd, (-3, 25, 10), (-2, 25, 10), "bone_shadow")

    # --- Add chitinous dorsal knee spikes symmetrically to all 8 legs ---
    for idx, (r_name, (kx, ky, kz)) in enumerate(spider_knee_coords(18).items(), start=1):
        leg = grids[r_name]
        leg.fill_box((kx - 1, ky, kz + 2), (kx, ky, kz + 3), "bone_shadow")
        leg.set((kx, ky, kz + 3), "hood_crimson")
        grids[f"leg_L{idx}"] = mirror_grid_x(leg)

    return [assemble_spider("giant_spider", grids)]
