"""Unit conventions shared by every retro model (HD voxels of 2.75 cm)."""

LEVEL_CELL_VOXELS = 64
HALF_CELL = LEVEL_CELL_VOXELS // 2
WALL_HEIGHT_VOXELS = 96
ELEVATION_STEP_VOXELS = 32
CHARACTER_HEIGHT_VOXELS = 64
FLOOR_Z: tuple[int, int] = (-4, -1)
