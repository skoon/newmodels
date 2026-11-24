"""Registry of parallel high-detail / large-scale models (default cyberpunk theme)."""

from hd_models.furniture import (
    bar_counter,
    bar_stool,
    bathtub,
    bench,
    coffee_table,
    floor_lamp,
    fridge,
    hacker_desk,
    locker,
    mirror_cabinet,
    neon_sign,
    noodle_stand,
    server_rack,
    shower_stall,
    sink,
    sofa,
    storage_crate,
    street_terminal,
    stuffed_chair,
    toilet,
    towel_rack,
    vending_machine,
)
from hd_models.people import (
    bouncer,
    bouncer_female,
    corp_director,
    corp_director_female,
    corp_exec,
    corp_fixer,
    corp_fixer_female,
    corp_guard,
    corp_guard_female,
    cyber_hawker,
    cyber_hawker_female,
    deep_diver,
    deep_diver_female,
    drone_rigger,
    drone_rigger_female,
    hooker,
    netrunner,
    netrunner_female,
    noodle_vendor,
    noodle_vendor_female,
    street_merc,
    street_merc_female,
    synth_bartender,
    synth_bartender_female,
)
from hd_models.props import (
    capsule_bed,
    cyber_fridge_pantry,
    cyber_lounge_sofa,
    exec_desk,
    holo_billboard,
    holo_entertainment_wall,
    med_pod,
    office_server_cred,
    smart_kitchen_island,
    smart_wardrobe,
)
from hd_models.structures import cyber_kiosk, neon_arcade
from hd_models.vehicles import car, limo, motorcycle, truck, van
from hd_models.weapons import kinetic_pistol, kinetic_smg, pulse_pistol, scrap_pistol
from voxelkit.model import ModelSpec

STRUCTURES = (
    cyber_kiosk,
    neon_arcade,
)
PROPS = (
    holo_billboard,
    med_pod,
    capsule_bed,
    smart_wardrobe,
    exec_desk,
    office_server_cred,
    cyber_lounge_sofa,
    holo_entertainment_wall,
    smart_kitchen_island,
    cyber_fridge_pantry,
)
FURNITURE = (
    vending_machine,
    street_terminal,
    noodle_stand,
    bar_counter,
    bar_stool,
    server_rack,
    hacker_desk,
    stuffed_chair,
    bench,
    fridge,
    toilet,
    sink,
    shower_stall,
    bathtub,
    mirror_cabinet,
    towel_rack,
    sofa,
    coffee_table,
    floor_lamp,
    locker,
    storage_crate,
    neon_sign,
)
VEHICLES = (car, truck, van, limo, motorcycle)
PEOPLE = (
    street_merc,
    netrunner,
    corp_guard,
    noodle_vendor,
    bouncer,
    corp_exec,
    hooker,
    street_merc_female,
    netrunner_female,
    corp_guard_female,
    noodle_vendor_female,
    bouncer_female,
    cyber_hawker,
    cyber_hawker_female,
    synth_bartender,
    synth_bartender_female,
    deep_diver,
    deep_diver_female,
    drone_rigger,
    drone_rigger_female,
    corp_director,
    corp_director_female,
    corp_fixer,
    corp_fixer_female,
)
WEAPONS = (kinetic_pistol, scrap_pistol, pulse_pistol, kinetic_smg)


def all_specs() -> list[ModelSpec]:
    return [
        spec
        for module in (*STRUCTURES, *PROPS, *FURNITURE, *VEHICLES, *PEOPLE, *WEAPONS)
        for spec in module.build()
    ]
