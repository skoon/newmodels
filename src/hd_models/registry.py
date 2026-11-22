"""Registry of parallel high-detail / large-scale models (default cyberpunk theme)."""

from hd_models.structures import cyber_kiosk
from voxelkit.model import ModelSpec

STRUCTURES = (cyber_kiosk,)
PROPS = ()
VEHICLES = ()
PEOPLE = ()


def all_specs() -> list[ModelSpec]:
    return [
        spec
        for module in (*STRUCTURES, *PROPS, *VEHICLES, *PEOPLE)
        for spec in module.build()
    ]
