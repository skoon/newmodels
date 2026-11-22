import pytest

from voxelkit.grid import VoxelGrid
from voxelkit.shapes import (
    fill_arch,
    fill_cylinder,
    fill_ramp,
    fill_sphere,
    hollow_grid,
    mirror_x,
    stamp,
)


def test_fill_cylinder_axes_and_bounds() -> None:
    gz = VoxelGrid()
    fill_cylinder(gz, (0.0, 0.0), 2, 6, 3.0, "steel", axis="z")
    assert gz.bounds() == ((-3, -3, 2), (3, 3, 6))
    assert (0, 0, 4) in gz
    assert (3, 3, 4) not in gz

    gy = VoxelGrid()
    fill_cylinder(gy, (1.0, 2.0), -2, 3, 2.0, "chrome", axis="y")
    assert gy.bounds() == ((-1, -2, 0), (3, 3, 4))

    gx = VoxelGrid()
    fill_cylinder(gx, (0.0, 0.0), 0, 4, 1.0, "pipe", axis="x")
    assert gx.bounds() == ((0, -1, -1), (4, 1, 1))


def test_fill_cylinder_rejects_invalid_args() -> None:
    g = VoxelGrid()
    with pytest.raises(ValueError):
        fill_cylinder(g, (0, 0), 0, 1, 1.0, "a", axis="w")
    with pytest.raises(ValueError):
        fill_cylinder(g, (0, 0), 5, 2, 1.0, "a")
    with pytest.raises(ValueError):
        fill_cylinder(g, (0, 0), 0, 2, -1.0, "a")


def test_fill_sphere_symmetry_and_radius() -> None:
    g = VoxelGrid()
    fill_sphere(g, (0.0, 0.0, 0.0), 3.0, "a")
    assert g.bounds() == ((-3, -3, -3), (3, 3, 3))
    assert (0, 0, 0) in g
    assert (3, 0, 0) in g
    assert (3, 3, 3) not in g
    with pytest.raises(ValueError):
        fill_sphere(g, (0, 0, 0), -0.5, "a")


def test_fill_ramp_ascending_and_descending() -> None:
    asc = VoxelGrid()
    fill_ramp(asc, (0, 0, 0), (4, 1, 4), "x", "a", ascending=True)
    assert asc.bounds() == ((0, 0, 0), (4, 1, 4))
    assert (0, 0, 0) in asc and (0, 0, 1) not in asc
    assert (4, 0, 4) in asc

    desc = VoxelGrid()
    fill_ramp(desc, (0, 0, 0), (1, 4, 4), "y", "a", ascending=False)
    assert (0, 0, 4) in desc
    assert (0, 4, 0) in desc and (0, 4, 1) not in desc


def test_fill_arch_carves_centered_opening_with_pillars() -> None:
    g = VoxelGrid()
    fill_arch(g, (0, 0, 0), (9, 1, 9), "x", "stone", thickness=2)
    assert g.bounds() == ((0, 0, 0), (9, 1, 9))
    # Both side pillars solid from bottom to top
    for z in range(10):
        assert (0, 0, z) in g and (1, 0, z) in g
        assert (8, 0, z) in g and (9, 0, z) in g
    # Top crown solid
    for x in range(10):
        assert (x, 0, 8) in g and (x, 0, 9) in g
    # Center bottom opening is empty
    assert (4, 0, 0) not in g and (5, 0, 0) not in g
    assert (4, 0, 4) not in g and (5, 0, 4) not in g


def test_hollow_grid_peels_interior_without_mutating_input() -> None:
    g = VoxelGrid()
    g.fill_box((0, 0, 0), (5, 5, 5), "a")
    assert len(g) == 216

    shell1 = hollow_grid(g, wall_thickness=1)
    assert len(g) == 216  # original unchanged
    assert len(shell1) == 216 - 4 * 4 * 4
    assert (2, 2, 2) not in shell1
    assert (0, 0, 0) in shell1

    shell2 = hollow_grid(g, wall_thickness=2)
    assert len(shell2) == 216 - 2 * 2 * 2
    assert (1, 1, 1) in shell2
    assert (2, 2, 2) not in shell2


def test_mirror_x_even_and_half_integer_axes() -> None:
    # Even-width centering across x = 0.0: x=0 mirrors to x=-1, x=3 mirrors to x=-4
    half = VoxelGrid()
    half.fill_box((0, 0, 0), (3, 1, 1), "a")
    full = mirror_x(half, axis_x=0.0)
    assert full.bounds() == ((-4, 0, 0), (3, 1, 1))
    assert len(full) == len(half) * 2

    # Odd-width centering across x = 0.5 (center of voxel x=0)
    odd = VoxelGrid()
    odd.set((0, 0, 0), "a")
    odd.set((2, 0, 0), "b")
    mirrored = mirror_x(odd, axis_x=0.5)
    assert (-2, 0, 0) in mirrored and mirrored.get((-2, 0, 0)) == "b"
    assert mirrored.bounds() == ((-2, 0, 0), (2, 0, 0))

    with pytest.raises(ValueError):
        mirror_x(odd, axis_x=0.25)


def test_stamp_with_and_without_overwrite() -> None:
    base = VoxelGrid()
    base.fill_box((0, 0, 0), (2, 2, 0), "base")

    patch = VoxelGrid()
    patch.fill_box((0, 0, 0), (1, 1, 0), "patch")

    kept = base.copy()
    stamp(kept, patch, offset=(1, 1, 0), overwrite=False)
    assert kept.get((1, 1, 0)) == "base"

    replaced = base.copy()
    stamp(replaced, patch, offset=(1, 1, 0), overwrite=True)
    assert replaced.get((1, 1, 0)) == "patch"
