import bpy
import json


def rounded(values):
    return [round(float(value), 3) for value in values]


scene_report = {
    "collections": {},
    "objects": [],
}

for collection in bpy.data.collections:
    scene_report["collections"][collection.name] = [obj.name for obj in collection.objects]

for obj in bpy.context.scene.objects:
    scene_report["objects"].append(
        {
            "name": obj.name,
            "type": obj.type,
            "location": rounded(obj.location),
            "rotation": rounded(obj.rotation_euler),
            "scale": rounded(obj.scale),
            "collections": [collection.name for collection in obj.users_collection],
            "materials": [slot.material.name if slot.material else None for slot in obj.material_slots],
        }
    )

print("GRINDER_SCENE_REPORT_BEGIN")
print(json.dumps(scene_report, indent=2))
print("GRINDER_SCENE_REPORT_END")
