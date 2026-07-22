import bpy
import json
import os


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "public", "models")
os.makedirs(OUTPUT_DIR, exist_ok=True)


def export_named(filename, predicate):
    bpy.ops.object.select_all(action="DESELECT")
    selected = []

    for obj in bpy.context.scene.objects:
        if obj.type == "MESH" and predicate(obj.name):
            obj.hide_set(False)
            obj.hide_render = False
            obj.select_set(True)
            selected.append(obj)

    if not selected:
        raise RuntimeError(f"No mesh objects matched {filename}")

    bpy.context.view_layer.objects.active = selected[0]
    output_path = os.path.join(OUTPUT_DIR, filename)
    bpy.ops.export_scene.gltf(
        filepath=output_path,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_yup=True,
        export_cameras=False,
        export_lights=False,
        export_extras=True,
        export_materials="EXPORT",
    )

    return {
        "file": filename,
        "object_count": len(selected),
        "objects": [obj.name for obj in selected],
        "bytes": os.path.getsize(output_path),
    }


exports = [
    export_named("c-geode.glb", lambda name: name.startswith("C_GEODE")),
    export_named("d-meteorite.glb", lambda name: name.startswith("D_METEORITE")),
    export_named("e-monolith.glb", lambda name: name.startswith("E_MONOLITH")),
    export_named(
        "mechanism-lid.glb",
        lambda name: name.startswith("FaceA_") or name.startswith("V3_LID_"),
    ),
    export_named(
        "mechanism-lower.glb",
        lambda name: (
            name.startswith("FaceB_")
            or name.startswith("V3_LOWER_")
            or name.startswith("V3_Lower_")
            or name.startswith("DropHole_")
        ),
    ),
]

manifest_path = os.path.join(OUTPUT_DIR, "manifest.json")
source_path = os.path.relpath(bpy.data.filepath, PROJECT_ROOT).replace(os.sep, "/")
with open(manifest_path, "w", encoding="utf-8") as manifest_file:
    json.dump({"source": source_path, "exports": exports}, manifest_file, indent=2)

print("GRINDER_GLTF_EXPORT_BEGIN")
print(json.dumps(exports, indent=2))
print("GRINDER_GLTF_EXPORT_END")
