"""Agile glowing Venom Spider on the 10-part articulated arachnid rig."""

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
        accent_key="forest_green",
        joint_key="forest_green",
        claw_key="steel_blade",
        abdomen_size=(16, 20, 13),
        leg_span_x=29,
        knee_z=20,
    )

    # --- Cephalothorax: emerald venom eyes, armored crest, dripping poison fangs ---
    ceph = grids["cephalothorax"]
    ceph.recolor_box((-4, -10, 14), (3, -1, 15), "forest_green")
    ceph.fill_box((-1, -8, 15), (0, -2, 16), "chitin_dark")
    # Glowing 6-eye venom cluster.
    fill_mirror_x(ceph, (-3, -14, 10), (-2, -14, 11), "potion_green")
    fill_mirror_x(ceph, (-5, -13, 12), (-5, -13, 12), "potion_green")
    # Pedipalps & bone fangs dripping luminescent acid-green venom.
    fill_mirror_x(ceph, (-5, -15, 7), (-4, -13, 8), "forest_green")
    fill_mirror_x(ceph, (-3, -15, 5), (-2, -13, 8), "bone")
    fill_mirror_x(ceph, (-3, -15, 4), (-2, -14, 5), "potion_green")

    # --- Abdomen: sleek viper teardrop with glowing venom hourglass & stinger ---
    abd = grids["abdomen"]
    abd.recolor_box((-5, 6, 17), (4, 19, 19), "forest_green")
    # Glowing hourglass + twin dorsal toxin sacs.
    abd.fill_box((-2, 7, 19), (1, 10, 20), "potion_green")
    abd.fill_box((-1, 11, 19), (0, 12, 20), "potion_green")
    abd.fill_box((-2, 13, 19), (1, 16, 20), "potion_green")
    fill_mirror_x(abd, (-6, 10, 14), (-6, 14, 16), "potion_green")
    # Pointed toxic tail spinneret.
    abd.fill_box((-1, 21, 11), (0, 24, 12), "forest_green")
    abd.set((-1, 24, 11), "potion_green")
    abd.set((0, 24, 11), "potion_green")

    # --- Toxic green knee glands & needle spines on every leg ---
    for idx, (r_name, (kx, ky, kz)) in enumerate(spider_knee_coords(20).items(), start=1):
        leg = grids[r_name]
        leg.set((kx, ky, kz + 2), "potion_green")
        leg.set((kx - 1, ky, kz + 2), "forest_green")
        grids[f"leg_L{idx}"] = mirror_grid_x(leg)

    return [assemble_spider("venom_spider", grids)]
