"""Shared cargo-crate builder: planked wood inset in a raised rusty frame, braces and a stencil band."""

from voxelkit.grid import VoxelGrid

FRAME = 2


class _Box:
    """Crate extents for a cube of ``size`` voxels centred on x/y, resting on z = 0."""

    def __init__(self, size: int) -> None:
        if size < 12:
            raise ValueError(f"crate size must be >= 12, got {size}")
        self.lo = -(size // 2)
        self.hi = size // 2 - 1
        self.top = size - 1
        self.band_lo = round(size * 2 / 3)

    def on_edge(self, x: int, y: int, z: int) -> bool:
        near = [
            x - self.lo < FRAME or self.hi - x < FRAME,
            y - self.lo < FRAME or self.hi - y < FRAME,
            z < FRAME or self.top - z < FRAME,
        ]
        return sum(near) >= 2


def _frame(grid: VoxelGrid, b: _Box) -> None:
    for x in range(b.lo, b.hi + 1):
        for y in range(b.lo, b.hi + 1):
            for z in range(0, b.top + 1):
                if b.on_edge(x, y, z):
                    grid.set((x, y, z), "rust_dark")


def _planks(grid: VoxelGrid, b: _Box) -> None:
    grid.fill_box((b.lo + 1, b.lo + 1, 1), (b.hi - 1, b.hi - 1, b.top - 1), "crate_wood")
    for z in range(FRAME + 3, b.top - 1, 5):
        grid.recolor_box((b.lo + 1, b.lo + 1, z), (b.hi - 1, b.hi - 1, z), "rust_dark")


def _braces(grid: VoxelGrid, b: _Box) -> None:
    """Raised diagonal braces on the four side faces, below the stencil band."""
    span = b.hi - b.lo - 2 * FRAME
    rise = b.band_lo - FRAME - 2
    for z in range(FRAME, b.band_lo - 1):
        u = b.lo + FRAME + (z - FRAME) * span // rise
        for du in (0, 1):
            for face in (b.lo, b.hi):
                grid.set((u + du, face, z), "rust_dark")
                grid.set((face, u + du, z), "rust_dark")


def _stencil(grid: VoxelGrid, b: _Box) -> None:
    """A dark raised band with a blocky yellow ID mark on the front and back."""
    z0 = b.band_lo
    for face_y in (b.lo, b.hi):
        grid.fill_box((b.lo + FRAME, face_y, z0), (b.hi - FRAME, face_y, z0 + 4), "hull_dark")
        for x in (-6, -5, -2, -1, 0, 3, 4):
            grid.set((x, face_y, z0 + 2), "hazard_yellow")
        for x in (-6, -1, 3):
            grid.set((x, face_y, z0 + 1), "hazard_yellow")
            grid.set((x, face_y, z0 + 3), "hazard_yellow")


def build_crate(size: int) -> VoxelGrid:
    """A ``size``-voxel cube crate centred on x/y with its base at z = 0."""
    b = _Box(size)
    grid = VoxelGrid()
    _planks(grid, b)
    _frame(grid, b)
    _braces(grid, b)
    _stencil(grid, b)
    grid.fill_box((b.lo + FRAME, b.lo + FRAME, b.top), (b.hi - FRAME, b.hi - FRAME, b.top), "crate_wood")
    return grid
