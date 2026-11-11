"""Re-import exported .glb files and print hierarchy, size and emissive materials. Run with:

    blender --background --python-exit-code 1 --python scripts/verify_glb.py -- out/people/netrunner.glb
"""

import sys

import bpy


def _report(path: str) -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    print(f"== {path}")
    for obj in sorted(bpy.data.objects, key=lambda o: o.name):
        parent = obj.parent.name if obj.parent else "-"
        world = tuple(round(v, 3) for v in obj.matrix_world.translation)
        dims = tuple(round(v, 3) for v in obj.dimensions)
        tris = sum(len(p.vertices) - 2 for p in obj.data.polygons) if obj.type == "MESH" else 0
        print(f"OBJ {obj.name} type={obj.type} parent={parent} world={world} dims={dims} tris={tris}")
    for material in sorted(bpy.data.materials, key=lambda m: m.name):
        shader = material.node_tree.nodes["Principled BSDF"]
        strength = shader.inputs["Emission Strength"].default_value
        color = tuple(round(v, 2) for v in shader.inputs["Emission Color"].default_value[:3])
        if strength > 0 and any(color):
            print(f"EMISSIVE {material.name} strength={round(strength, 2)} color={color}")


for glb_path in sys.argv[sys.argv.index("--") + 1 :]:
    _report(glb_path)
