from voxelkit.grid import VoxelGrid
from voxelkit.mesher import MeshData, build_mesh


def _face_normal(mesh: MeshData, face_index: int) -> tuple[int, int, int]:
    a, b, c, _ = (mesh.vertices[i] for i in mesh.faces[face_index])
    u = tuple(q - p for p, q in zip(a, b))
    v = tuple(q - p for p, q in zip(b, c))
    return (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )


def test_single_voxel_is_a_cube() -> None:
    g = VoxelGrid()
    g.set((0, 0, 0), "a")
    mesh = build_mesh(g)
    assert len(mesh.vertices) == 8
    assert len(mesh.faces) == 6
    assert set(mesh.face_keys) == {"a"}


def test_shared_face_is_culled_even_between_colors() -> None:
    g = VoxelGrid()
    g.set((0, 0, 0), "a")
    g.set((1, 0, 0), "b")
    mesh = build_mesh(g)
    assert len(mesh.faces) == 10
    assert len(mesh.vertices) == 12
    assert mesh.face_keys.count("a") == 5
    assert mesh.face_keys.count("b") == 5


def test_solid_box_has_only_surface_faces() -> None:
    g = VoxelGrid()
    g.fill_box((0, 0, 0), (2, 3, 4), "a")
    mesh = build_mesh(g)
    assert len(mesh.faces) == 2 * (3 * 4 + 3 * 5 + 4 * 5)


def test_normals_point_outward() -> None:
    g = VoxelGrid()
    g.set((0, 0, 0), "a")
    mesh = build_mesh(g)
    for index, face in enumerate(mesh.faces):
        normal = _face_normal(mesh, index)
        centre = [sum(mesh.vertices[i][axis] for i in face) / 4 - 0.5 for axis in range(3)]
        assert sum(n * c for n, c in zip(normal, centre)) > 0


def test_mesh_is_deterministic() -> None:
    g = VoxelGrid()
    g.fill_box((0, 0, 0), (3, 1, 2), "a")
    g.set((5, 5, 5), "b")
    assert build_mesh(g) == build_mesh(g.copy())


def _mesh_area_by_key(mesh: MeshData) -> dict[str, int]:
    """Sum integer quad areas grouped by palette key (quads are axis-aligned)."""
    areas: dict[str, int] = {}
    for index, key in enumerate(mesh.face_keys):
        nx, ny, nz = _face_normal(mesh, index)
        area = abs(nx) + abs(ny) + abs(nz)
        areas[key] = areas.get(key, 0) + area
    return areas


def _mesh_bounds(mesh: MeshData) -> tuple[tuple[int, int, int], tuple[int, int, int]]:
    axes = list(zip(*mesh.vertices))
    return (
        (min(axes[0]), min(axes[1]), min(axes[2])),
        (max(axes[0]), max(axes[1]), max(axes[2])),
    )


def test_greedy_solid_box_collapses_to_six_quads() -> None:
    g = VoxelGrid()
    g.fill_box((0, 0, 0), (9, 7, 5), "a")
    naive = build_mesh(g, greedy=False)
    greedy = build_mesh(g, greedy=True)

    assert len(greedy.faces) == 6
    assert len(greedy.vertices) == 8
    assert _mesh_area_by_key(greedy) == _mesh_area_by_key(naive)
    assert _mesh_bounds(greedy) == _mesh_bounds(naive)


def test_greedy_normals_point_outward() -> None:
    g = VoxelGrid()
    g.fill_box((-2, -3, 0), (4, 2, 5), "a")
    mesh = build_mesh(g, greedy=True)
    box_centre = (1.5, 0.0, 3.0)
    for index, face in enumerate(mesh.faces):
        normal = _face_normal(mesh, index)
        face_centre = [sum(mesh.vertices[i][axis] for i in face) / 4 for axis in range(3)]
        outward = [fc - bc for fc, bc in zip(face_centre, box_centre)]
        assert sum(n * o for n, o in zip(normal, outward)) > 0


def test_greedy_preserves_material_boundaries_and_area() -> None:
    g = VoxelGrid()
    g.fill_box((0, 0, 0), (5, 5, 3), "a")
    g.recolor_box((2, 0, 1), (4, 0, 2), "b")
    g.clear_box((2, 2, 1), (3, 3, 2))
    # Add an L-shaped protruding feature
    g.fill_box((6, 0, 0), (7, 2, 1), "c")

    naive = build_mesh(g, greedy=False)
    greedy = build_mesh(g, greedy=True)

    assert len(greedy.faces) < len(naive.faces)
    assert _mesh_area_by_key(greedy) == _mesh_area_by_key(naive)
    assert _mesh_bounds(greedy) == _mesh_bounds(naive)


def test_greedy_checkerboard_does_not_merge_mismatched_keys() -> None:
    g = VoxelGrid()
    for x in range(4):
        for y in range(4):
            g.set((x, y, 0), "a" if (x + y) % 2 == 0 else "b")
    naive = build_mesh(g, greedy=False)
    greedy = build_mesh(g, greedy=True)

    assert _mesh_area_by_key(greedy) == _mesh_area_by_key(naive)
    # Top and bottom each have 16 alternating squares, so at least 32 faces remain
    assert len(greedy.faces) >= 32


def test_greedy_mesh_is_deterministic() -> None:
    g = VoxelGrid()
    g.fill_box((0, 0, 0), (5, 4, 3), "a")
    g.recolor_box((1, 0, 1), (3, 0, 2), "b")
    assert build_mesh(g, greedy=True) == build_mesh(g.copy(), greedy=True)
