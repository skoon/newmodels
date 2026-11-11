"""Every model spec the build produces."""

from models.furniture import (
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
from models.people import bouncer, corp_guard, netrunner, noodle_vendor, street_merc
from models.weapons import kinetic_pistol, kinetic_smg, pulse_pistol, scrap_pistol
from voxelkit.model import ModelSpec

PEOPLE = (street_merc, netrunner, corp_guard, noodle_vendor, bouncer)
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
WEAPONS = (kinetic_pistol, scrap_pistol, pulse_pistol, kinetic_smg)


def all_specs() -> list[ModelSpec]:
    return [spec for module in (*PEOPLE, *FURNITURE, *WEAPONS) for spec in module.build()]
