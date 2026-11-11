import pytest

from voxelkit.grid import VoxelGrid, merge_grids


def test_fill_box_is_inclusive() -> None:
    g = VoxelGrid()
    g.fill_box((0, 0, 0), (1, 2, 3), "a")
    assert len(g) == 2 * 3 * 4
    assert g.size() == (2, 3, 4)
    assert g.bounds() == ((0, 0, 0), (1, 2, 3))


def test_fill_box_rejects_inverted_box() -> None:
    with pytest.raises(ValueError):
        VoxelGrid().fill_box((1, 0, 0), (0, 0, 0), "a")


def test_recolor_box_only_touches_existing_voxels() -> None:
    g = VoxelGrid()
    g.set((0, 0, 0), "a")
    g.recolor_box((0, 0, 0), (1, 0, 0), "b")
    assert g.get((0, 0, 0)) == "b"
    assert (1, 0, 0) not in g


def test_clear_box_removes_voxels_and_ignores_gaps() -> None:
    g = VoxelGrid()
    g.fill_box((0, 0, 0), (2, 0, 0), "a")
    g.clear_box((1, 0, 0), (5, 0, 0))
    assert len(g) == 1
    assert (0, 0, 0) in g


def test_bounds_of_empty_grid_raises() -> None:
    with pytest.raises(ValueError):
        VoxelGrid().bounds()


def test_exposed_face_count() -> None:
    g = VoxelGrid()
    g.fill_box((0, 0, 0), (2, 2, 2), "a")
    assert g.exposed_face_count((1, 1, 1)) == 0
    assert g.exposed_face_count((0, 0, 0)) == 3
    assert g.exposed_face_count((1, 0, 0)) == 2
    assert g.exposed_face_count((1, 1, 0)) == 1


def test_copy_is_independent() -> None:
    g = VoxelGrid()
    g.set((0, 0, 0), "a")
    clone = g.copy()
    clone.set((0, 0, 0), "b")
    assert g.get((0, 0, 0)) == "a"


def test_merge_grids_later_grid_wins() -> None:
    first, second = VoxelGrid(), VoxelGrid()
    first.fill_box((0, 0, 0), (1, 0, 0), "a")
    second.set((1, 0, 0), "b")
    merged = merge_grids([first, second])
    assert merged.get((0, 0, 0)) == "a"
    assert merged.get((1, 0, 0)) == "b"
    assert merged.keys_used() == {"a", "b"}
