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
