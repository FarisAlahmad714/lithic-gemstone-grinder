from __future__ import annotations

import json
import math
from pathlib import Path

import bpy
from mathutils import Vector


PROJECT_DIR = Path(__file__).resolve().parent
RENDER_DIR = PROJECT_DIR / "renders"
BLEND_PATH = PROJECT_DIR / "gemstone_grinder_v1.blend"
REPORT_PATH = PROJECT_DIR / "grinder_v1_report.json"


CONFIG = {
    "outer_radius_mm": 31.5,
    "chamber_radius_mm": 28.0,
    "floor_to_floor_gap_mm": 11.0,
    "required_planar_clearance_mm": 1.5,
    "required_tip_to_floor_clearance_mm": 1.5,
    "required_rim_clearance_mm": 0.8,
    "rotation_samples": 720,
}


LID_STONES = [
    {
        "id": "A1",
        "gem": "Amethyst",
        "material": "Amethyst",
        "shape": "cluster",
        "r": 16.3,
        "theta": 10.0,
        "length": 13.2,
        "width": 5.0,
        "height": 9.0,
    },
    {
        "id": "A2",
        "gem": "Emerald",
        "material": "Emerald",
        "shape": "prism",
        "r": 16.7,
        "theta": 76.0,
        "length": 9.4,
        "width": 4.6,
        "height": 8.6,
    },
    {
        "id": "A3",
        "gem": "Ruby",
        "material": "Ruby",
        "shape": "spear",
        "r": 16.4,
        "theta": 141.0,
        "length": 11.0,
        "width": 4.8,
        "height": 8.2,
    },
    {
        "id": "A4",
        "gem": "Smoky Quartz",
        "material": "Smoky Quartz",
        "shape": "point",
        "r": 16.6,
        "theta": 207.0,
        "length": 7.4,
        "width": 4.2,
        "height": 7.4,
    },
    {
        "id": "A5",
        "gem": "Clear Quartz",
        "material": "Clear Quartz",
        "shape": "point",
        "r": 16.2,
        "theta": 276.0,
        "length": 10.2,
        "width": 4.6,
        "height": 8.3,
    },
    {
        "id": "A6",
        "gem": "Black Tourmaline",
        "material": "Black Tourmaline",
        "shape": "blade",
        "r": 16.5,
        "theta": 333.0,
        "length": 8.0,
        "width": 4.4,
        "height": 7.8,
    },
]


LOWER_STONES = [
    {
        "id": "B1",
        "gem": "Ruby",
        "material": "Ruby",
        "shape": "spear",
        "lane": "inner",
        "r": 7.2,
        "theta": 24.0,
        "length": 6.4,
        "width": 3.4,
        "height": 6.6,
    },
    {
        "id": "B2",
        "gem": "Clear Quartz",
        "material": "Clear Quartz",
        "shape": "point",
        "lane": "inner",
        "r": 7.7,
        "theta": 151.0,
        "length": 5.6,
        "width": 3.5,
        "height": 6.2,
    },
    {
        "id": "B3",
        "gem": "Citrine",
        "material": "Citrine",
        "shape": "point",
        "lane": "inner",
        "r": 7.4,
        "theta": 281.0,
        "length": 7.0,
        "width": 3.7,
        "height": 6.9,
    },
    {
        "id": "B4",
        "gem": "Emerald",
        "material": "Emerald",
        "shape": "prism",
        "lane": "outer",
        "r": 24.3,
        "theta": 48.0,
        "length": 9.4,
        "width": 3.6,
        "height": 8.5,
    },
    {
        "id": "B5",
        "gem": "Amethyst",
        "material": "Amethyst",
        "shape": "cluster",
        "lane": "outer",
        "r": 24.5,
        "theta": 137.0,
        "length": 11.2,
        "width": 3.6,
        "height": 9.0,
    },
    {
        "id": "B6",
        "gem": "Smoky Quartz",
        "material": "Smoky Quartz",
        "shape": "point",
        "lane": "outer",
        "r": 24.2,
        "theta": 224.0,
        "length": 8.2,
        "width": 3.4,
        "height": 7.9,
    },
    {
        "id": "B7",
        "gem": "Ruby",
        "material": "Ruby",
        "shape": "spear",
        "lane": "outer",
        "r": 24.4,
        "theta": 314.0,
        "length": 10.0,
        "width": 3.6,
        "height": 8.3,
    },
]


DROP_HOLES = [
    {"r": 16.5, "theta": 35.0, "length": 6.2, "width": 2.6},
    {"r": 16.6, "theta": 105.0, "length": 6.0, "width": 2.6},
    {"r": 16.4, "theta": 178.0, "length": 6.4, "width": 2.6},
    {"r": 16.6, "theta": 250.0, "length": 6.0, "width": 2.6},
    {"r": 16.5, "theta": 320.0, "length": 6.2, "width": 2.6},
]


def clear_scene() -> None:
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (
        bpy.data.meshes,
        bpy.data.curves,
        bpy.data.materials,
        bpy.data.cameras,
        bpy.data.lights,
    ):
        for datablock in list(datablocks):
            if datablock.users == 0:
                datablocks.remove(datablock)


def collection(name: str) -> bpy.types.Collection:
    existing = bpy.data.collections.get(name)
    if existing:
        return existing
    created = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(created)
    return created


def move_to_collection(obj: bpy.types.Object, target: bpy.types.Collection) -> None:
    for current in list(obj.users_collection):
        current.objects.unlink(obj)
    target.objects.link(obj)


def make_material(
    name: str,
    rgba: tuple[float, float, float, float],
    *,
    metallic: float = 0.0,
    roughness: float = 0.3,
    transmission: float = 0.0,
) -> bpy.types.Material:
    material = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    material.use_nodes = True
    material.diffuse_color = rgba
    shader = material.node_tree.nodes.get("Principled BSDF")
    if shader:
        if "Base Color" in shader.inputs:
            shader.inputs["Base Color"].default_value = rgba
        if "Metallic" in shader.inputs:
            shader.inputs["Metallic"].default_value = metallic
        if "Roughness" in shader.inputs:
            shader.inputs["Roughness"].default_value = roughness
        if "IOR" in shader.inputs:
            shader.inputs["IOR"].default_value = 1.54
        if "Transmission Weight" in shader.inputs:
            shader.inputs["Transmission Weight"].default_value = transmission
        elif "Transmission" in shader.inputs:
            shader.inputs["Transmission"].default_value = transmission
        if "Coat Weight" in shader.inputs:
            shader.inputs["Coat Weight"].default_value = 0.22
        if "Alpha" in shader.inputs:
            shader.inputs["Alpha"].default_value = rgba[3]
    if rgba[3] < 1.0:
        if hasattr(material, "surface_render_method"):
            material.surface_render_method = "DITHERED"
        elif hasattr(material, "blend_method"):
            material.blend_method = "BLEND"
    return material


def assign_material(obj: bpy.types.Object, material: bpy.types.Material) -> None:
    obj.data.materials.clear()
    obj.data.materials.append(material)


def mesh_object(
    name: str,
    vertices: list[tuple[float, float, float]],
    faces: list[tuple[int, ...]],
    target_collection: bpy.types.Collection,
) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    target_collection.objects.link(obj)
    return obj


def add_cylinder(
    name: str,
    radius: float,
    depth: float,
    z: float,
    target_collection: bpy.types.Collection,
    vertices: int = 96,
) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices,
        radius=radius,
        depth=depth,
        location=(0.0, 0.0, z),
    )
    obj = bpy.context.active_object
    obj.name = name
    move_to_collection(obj, target_collection)
    return obj


def ring_mesh(
    name: str,
    outer_radius: float,
    inner_radius: float,
    z_min: float,
    z_max: float,
    target_collection: bpy.types.Collection,
    segments: int = 128,
) -> bpy.types.Object:
    vertices: list[tuple[float, float, float]] = []
    faces: list[tuple[int, ...]] = []
    for z in (z_min, z_max):
        for radius in (outer_radius, inner_radius):
            for index in range(segments):
                angle = 2.0 * math.pi * index / segments
                vertices.append((radius * math.cos(angle), radius * math.sin(angle), z))

    outer_bottom = 0
    inner_bottom = segments
    outer_top = segments * 2
    inner_top = segments * 3
    for index in range(segments):
        next_index = (index + 1) % segments
        faces.append((outer_bottom + index, outer_bottom + next_index, outer_top + next_index, outer_top + index))
        faces.append((inner_bottom + next_index, inner_bottom + index, inner_top + index, inner_top + next_index))
        faces.append((outer_top + index, outer_top + next_index, inner_top + next_index, inner_top + index))
        faces.append((outer_bottom + next_index, outer_bottom + index, inner_bottom + index, inner_bottom + next_index))
    return mesh_object(name, vertices, faces, target_collection)


def add_bevel(obj: bpy.types.Object, width: float = 0.2, segments: int = 2) -> None:
    modifier = obj.modifiers.new("Edge Softening", "BEVEL")
    modifier.width = width
    modifier.segments = segments
    modifier.limit_method = "ANGLE"
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    obj.select_set(False)


def polygon_prism(
    name: str,
    polygon: list[tuple[float, float]],
    z_min: float,
    z_max: float,
    target_collection: bpy.types.Collection,
) -> bpy.types.Object:
    count = len(polygon)
    vertices = [(x, y, z_min) for x, y in polygon] + [(x, y, z_max) for x, y in polygon]
    faces: list[tuple[int, ...]] = [tuple(reversed(range(count))), tuple(range(count, count * 2))]
    for index in range(count):
        next_index = (index + 1) % count
        faces.append((index, next_index, count + next_index, count + index))
    return mesh_object(name, vertices, faces, target_collection)


def layered_polygon(
    name: str,
    polygon: list[tuple[float, float]],
    levels: list[tuple[float, float]],
    target_collection: bpy.types.Collection,
) -> bpy.types.Object:
    count = len(polygon)
    vertices: list[tuple[float, float, float]] = []
    faces: list[tuple[int, ...]] = []
    for z, scale in levels:
        vertices.extend((x * scale, y * scale, z) for x, y in polygon)
    faces.append(tuple(reversed(range(count))))
    last_start = (len(levels) - 1) * count
    faces.append(tuple(range(last_start, last_start + count)))
    for level_index in range(len(levels) - 1):
        start = level_index * count
        next_start = (level_index + 1) * count
        for index in range(count):
            next_index = (index + 1) % count
            faces.append((start + index, start + next_index, next_start + next_index, next_start + index))
    return mesh_object(name, vertices, faces, target_collection)


def polygon_ring(
    name: str,
    polygon: list[tuple[float, float]],
    inner_scale: float,
    outer_scale: float,
    z_min: float,
    z_max: float,
    target_collection: bpy.types.Collection,
) -> bpy.types.Object:
    count = len(polygon)
    vertices: list[tuple[float, float, float]] = []
    for z in (z_min, z_max):
        vertices.extend((x * outer_scale, y * outer_scale, z) for x, y in polygon)
        vertices.extend((x * inner_scale, y * inner_scale, z) for x, y in polygon)

    outer_bottom = 0
    inner_bottom = count
    outer_top = count * 2
    inner_top = count * 3
    faces: list[tuple[int, ...]] = []
    for index in range(count):
        next_index = (index + 1) % count
        faces.append((outer_bottom + index, outer_bottom + next_index, outer_top + next_index, outer_top + index))
        faces.append((inner_bottom + next_index, inner_bottom + index, inner_top + index, inner_top + next_index))
        faces.append((outer_top + index, outer_top + next_index, inner_top + next_index, inner_top + index))
        faces.append((outer_bottom + next_index, outer_bottom + index, inner_bottom + index, inner_bottom + next_index))
    return mesh_object(name, vertices, faces, target_collection)


def apply_boolean_difference(target: bpy.types.Object, cutter: bpy.types.Object) -> None:
    modifier = target.modifiers.new(f"Cut_{cutter.name}", "BOOLEAN")
    modifier.operation = "DIFFERENCE"
    modifier.solver = "EXACT"
    modifier.object = cutter
    bpy.context.view_layer.objects.active = target
    target.select_set(True)
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    target.select_set(False)


def local_envelope(spec: dict[str, float]) -> list[tuple[float, float]]:
    length = float(spec["length"])
    width = float(spec["width"])
    half_length = length / 2.0
    half_width = width / 2.0
    return [
        (-half_length, 0.0),
        (-length * 0.27, -half_width),
        (length * 0.20, -half_width * 0.92),
        (half_length, 0.0),
        (length * 0.22, half_width * 0.90),
        (-length * 0.30, half_width),
    ]


def simple_gem_polygon(length: float, width: float) -> list[tuple[float, float]]:
    return [
        (-length / 2.0, 0.0),
        (-length * 0.24, -width / 2.0),
        (length * 0.22, -width * 0.46),
        (length / 2.0, 0.0),
        (length * 0.20, width * 0.45),
        (-length * 0.27, width / 2.0),
    ]


def radial_pose(spec: dict[str, float], extra_rotation_deg: float = 0.0) -> tuple[Vector, float]:
    radial_angle = math.radians(float(spec["theta"]) + extra_rotation_deg)
    center = Vector((float(spec["r"]) * math.cos(radial_angle), float(spec["r"]) * math.sin(radial_angle), 0.0))
    tangent_angle = radial_angle + math.pi / 2.0
    return center, tangent_angle


def set_pose(obj: bpy.types.Object, center: Vector, tangent_angle: float) -> None:
    obj.location = center
    obj.rotation_euler = (0.0, 0.0, tangent_angle)


def parent_object(obj: bpy.types.Object, root: bpy.types.Object) -> None:
    obj.parent = root


def create_bezel_and_root(
    spec: dict[str, float],
    direction: int,
    root: bpy.types.Object,
    target_collection: bpy.types.Collection,
    materials: dict[str, bpy.types.Material],
) -> list[bpy.types.Object]:
    polygon = local_envelope(spec)
    center, tangent_angle = radial_pose(spec)
    visible_z = 0.34 * direction
    bezel = polygon_ring(
        f"{spec['id']}_Contour_Bezel",
        polygon,
        inner_scale=1.015,
        outer_scale=1.085,
        z_min=min(0.0, visible_z),
        z_max=max(0.0, visible_z),
        target_collection=target_collection,
    )
    set_pose(bezel, center, tangent_angle)
    assign_material(bezel, materials["Bezel Metal"])
    parent_object(bezel, root)

    hidden_depth = -1.5 if direction > 0 else 1.5
    shoulder_mid = -0.55 if direction > 0 else 0.55
    crystal_root = layered_polygon(
        f"{spec['id']}_Captured_Root",
        polygon,
        [(0.0, 1.0), (shoulder_mid, 1.10), (hidden_depth, 1.10)],
        target_collection,
    )
    set_pose(crystal_root, center, tangent_angle)
    assign_material(crystal_root, materials[str(spec["material"])])
    parent_object(crystal_root, root)
    return [bezel, crystal_root]


def create_single_crystal(
    name: str,
    length: float,
    width: float,
    height: float,
    direction: int,
    center: Vector,
    tangent_angle: float,
    root: bpy.types.Object,
    target_collection: bpy.types.Collection,
    material: bpy.types.Material,
    shape: str,
) -> bpy.types.Object:
    polygon = simple_gem_polygon(length, width)
    middle_scale = 0.70 if shape in {"prism", "blade"} else 0.58
    upper_scale = 0.54 if shape == "prism" else 0.40
    levels = [
        (0.06 * direction, 0.985),
        (0.45 * direction, 0.94),
        (height * 0.66 * direction, middle_scale),
        (height * 0.86 * direction, upper_scale),
        (height * direction, 0.035),
    ]
    crystal = layered_polygon(name, polygon, levels, target_collection)
    set_pose(crystal, center, tangent_angle)
    assign_material(crystal, material)
    parent_object(crystal, root)
    add_bevel(crystal, width=0.055, segments=1)
    return crystal


def create_visible_crystal(
    spec: dict[str, float],
    direction: int,
    root: bpy.types.Object,
    target_collection: bpy.types.Collection,
    materials: dict[str, bpy.types.Material],
) -> list[bpy.types.Object]:
    center, tangent_angle = radial_pose(spec)
    material = materials[str(spec["material"])]
    created: list[bpy.types.Object] = []

    if spec["shape"] == "cluster":
        components = [
            (-0.26, -0.05, 0.48, 0.82, -0.07),
            (0.12, 0.02, 0.55, 1.00, 0.04),
            (0.34, 0.08, 0.34, 0.72, 0.10),
        ]
        for index, (x_fraction, y_fraction, size_fraction, height_fraction, angle_offset) in enumerate(components, start=1):
            local_offset = Vector((float(spec["length"]) * x_fraction, float(spec["width"]) * y_fraction, 0.0))
            rotation = tangent_angle
            cos_r = math.cos(rotation)
            sin_r = math.sin(rotation)
            world_offset = Vector((
                local_offset.x * cos_r - local_offset.y * sin_r,
                local_offset.x * sin_r + local_offset.y * cos_r,
                0.0,
            ))
            created.append(
                create_single_crystal(
                    f"{spec['id']}_Cluster_Point_{index}",
                    float(spec["length"]) * size_fraction,
                    float(spec["width"]) * min(0.82, size_fraction + 0.18),
                    float(spec["height"]) * height_fraction,
                    direction,
                    center + world_offset,
                    tangent_angle + angle_offset,
                    root,
                    target_collection,
                    material,
                    "point",
                )
            )
    else:
        created.append(
            create_single_crystal(
                f"{spec['id']}_{spec['gem'].replace(' ', '_')}",
                float(spec["length"]),
                float(spec["width"]),
                float(spec["height"]),
                direction,
                center,
                tangent_angle,
                root,
                target_collection,
                material,
                str(spec["shape"]),
            )
        )
    return created


def create_collision_proxy(
    spec: dict[str, float],
    direction: int,
    root: bpy.types.Object,
    target_collection: bpy.types.Collection,
) -> bpy.types.Object:
    polygon = local_envelope(spec)
    height = float(spec["height"])
    proxy = polygon_prism(
        f"{spec['id']}_COLLISION_ENVELOPE",
        polygon,
        min(0.0, direction * height),
        max(0.0, direction * height),
        target_collection,
    )
    center, tangent_angle = radial_pose(spec)
    set_pose(proxy, center, tangent_angle)
    proxy.display_type = "WIRE"
    proxy.display.show_shadows = False
    proxy.hide_render = True
    proxy.color = (0.8, 0.1, 0.1, 1.0)
    parent_object(proxy, root)
    return proxy


def make_mount_cutters(
    spec: dict[str, float],
    face: str,
    cutters_collection: bpy.types.Collection,
) -> tuple[bpy.types.Object, bpy.types.Object]:
    polygon = local_envelope(spec)
    neck_polygon = [(x * 1.025, y * 1.025) for x, y in polygon]
    pocket_polygon = [(x * 1.16, y * 1.16) for x, y in polygon]
    if face == "lower":
        neck_bounds = (-1.0, 0.2)
        pocket_bounds = (-2.25, -0.65)
    else:
        neck_bounds = (-0.2, 1.0)
        pocket_bounds = (0.65, 2.25)
    neck = polygon_prism(f"{spec['id']}_Neck_Cutter", neck_polygon, *neck_bounds, cutters_collection)
    pocket = polygon_prism(f"{spec['id']}_Pocket_Cutter", pocket_polygon, *pocket_bounds, cutters_collection)
    center, tangent_angle = radial_pose(spec)
    set_pose(neck, center, tangent_angle)
    set_pose(pocket, center, tangent_angle)
    return neck, pocket


def make_drop_cutter(
    index: int,
    hole: dict[str, float],
    cutters_collection: bpy.types.Collection,
) -> bpy.types.Object:
    angle = math.radians(float(hole["theta"]))
    location = (
        float(hole["r"]) * math.cos(angle),
        float(hole["r"]) * math.sin(angle),
        -1.5,
    )
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1.0, depth=4.2, location=location)
    cutter = bpy.context.active_object
    cutter.name = f"Drop_Hole_{index:02d}_Cutter"
    move_to_collection(cutter, cutters_collection)
    cutter.scale = (float(hole["length"]) / 2.0, float(hole["width"]) / 2.0, 1.0)
    cutter.rotation_euler.z = angle + math.pi / 2.0
    bpy.context.view_layer.objects.active = cutter
    cutter.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    cutter.select_set(False)
    return cutter


def build_face(
    face: str,
    specs: list[dict[str, float]],
    root: bpy.types.Object,
    face_collection: bpy.types.Collection,
    stones_collection: bpy.types.Collection,
    mounts_collection: bpy.types.Collection,
    proxies_collection: bpy.types.Collection,
    cutters_collection: bpy.types.Collection,
    materials: dict[str, bpy.types.Material],
) -> dict[str, list[bpy.types.Object] | bpy.types.Object]:
    if face == "lower":
        direction = 1
        skin = add_cylinder("Face_B_Lower_Skin", CONFIG["chamber_radius_mm"], 0.8, -0.4, face_collection)
        backing = add_cylinder("Face_B_Lower_Backing", CONFIG["chamber_radius_mm"], 2.2, -1.9, face_collection)
        housing = ring_mesh(
            "Face_B_Lower_Housing",
            CONFIG["outer_radius_mm"],
            CONFIG["chamber_radius_mm"],
            -6.0,
            0.8,
            face_collection,
        )
    else:
        direction = -1
        skin = add_cylinder("Face_A_Lid_Skin", CONFIG["chamber_radius_mm"], 0.8, 0.4, face_collection)
        backing = add_cylinder("Face_A_Lid_Backing", CONFIG["chamber_radius_mm"], 2.2, 1.9, face_collection)
        housing = ring_mesh(
            "Face_A_Lid_Housing",
            CONFIG["outer_radius_mm"],
            CONFIG["chamber_radius_mm"],
            -0.8,
            6.0,
            face_collection,
        )

    for obj in (skin, backing, housing):
        assign_material(obj, materials["Graphite Metal"])

    all_stones: list[bpy.types.Object] = []
    all_mounts: list[bpy.types.Object] = []
    all_proxies: list[bpy.types.Object] = []

    for spec in specs:
        neck_cutter, pocket_cutter = make_mount_cutters(spec, face, cutters_collection)
        apply_boolean_difference(skin, neck_cutter)
        apply_boolean_difference(backing, pocket_cutter)
        bpy.data.objects.remove(neck_cutter, do_unlink=True)
        bpy.data.objects.remove(pocket_cutter, do_unlink=True)

        all_mounts.extend(create_bezel_and_root(spec, direction, root, mounts_collection, materials))
        all_stones.extend(create_visible_crystal(spec, direction, root, stones_collection, materials))
        all_proxies.append(create_collision_proxy(spec, direction, root, proxies_collection))

    if face == "lower":
        for index, hole in enumerate(DROP_HOLES, start=1):
            cutter = make_drop_cutter(index, hole, cutters_collection)
            apply_boolean_difference(skin, cutter)
            apply_boolean_difference(backing, cutter)
            bpy.data.objects.remove(cutter, do_unlink=True)

    add_bevel(skin, 0.12, 2)
    add_bevel(backing, 0.14, 2)
    add_bevel(housing, 0.20, 2)
    for obj in (skin, backing, housing):
        parent_object(obj, root)

    return {
        "skin": skin,
        "backing": backing,
        "housing": housing,
        "stones": all_stones,
        "mounts": all_mounts,
        "proxies": all_proxies,
    }


def create_alignment_system(
    lower_root: bpy.types.Object,
    lid_root: bpy.types.Object,
    target_collection: bpy.types.Collection,
    materials: dict[str, bpy.types.Material],
) -> list[bpy.types.Object]:
    socket = ring_mesh("Face_B_PTFE_Socket", 4.5, 2.72, 0.0, 2.2, target_collection, segments=64)
    assign_material(socket, materials["PTFE"])
    parent_object(socket, lower_root)

    boss = add_cylinder("Face_A_Alignment_Boss", 2.5, 9.4, -4.7, target_collection, vertices=64)
    assign_material(boss, materials["Bezel Metal"])
    add_bevel(boss, 0.12, 2)
    parent_object(boss, lid_root)
    return [socket, boss]


def transform_polygon(spec: dict[str, float], rotation_deg: float = 0.0) -> list[tuple[float, float]]:
    radial_angle = math.radians(float(spec["theta"]) + rotation_deg)
    tangent_angle = radial_angle + math.pi / 2.0
    cos_t = math.cos(tangent_angle)
    sin_t = math.sin(tangent_angle)
    center_x = float(spec["r"]) * math.cos(radial_angle)
    center_y = float(spec["r"]) * math.sin(radial_angle)
    return [
        (
            center_x + x * cos_t - y * sin_t,
            center_y + x * sin_t + y * cos_t,
        )
        for x, y in local_envelope(spec)
    ]


def project_polygon(polygon: list[tuple[float, float]], axis: tuple[float, float]) -> tuple[float, float]:
    values = [x * axis[0] + y * axis[1] for x, y in polygon]
    return min(values), max(values)


def polygons_intersect(a: list[tuple[float, float]], b: list[tuple[float, float]]) -> bool:
    for polygon in (a, b):
        for index, start in enumerate(polygon):
            end = polygon[(index + 1) % len(polygon)]
            edge_x = end[0] - start[0]
            edge_y = end[1] - start[1]
            length = math.hypot(edge_x, edge_y) or 1.0
            axis = (-edge_y / length, edge_x / length)
            min_a, max_a = project_polygon(a, axis)
            min_b, max_b = project_polygon(b, axis)
            if max_a < min_b or max_b < min_a:
                return False
    return True


def point_segment_distance(
    point: tuple[float, float],
    start: tuple[float, float],
    end: tuple[float, float],
) -> float:
    vx = end[0] - start[0]
    vy = end[1] - start[1]
    denominator = vx * vx + vy * vy
    if denominator == 0.0:
        return math.hypot(point[0] - start[0], point[1] - start[1])
    raw_t = ((point[0] - start[0]) * vx + (point[1] - start[1]) * vy) / denominator
    t = max(0.0, min(1.0, raw_t))
    nearest = (start[0] + vx * t, start[1] + vy * t)
    return math.hypot(point[0] - nearest[0], point[1] - nearest[1])


def polygon_distance(a: list[tuple[float, float]], b: list[tuple[float, float]]) -> float:
    if polygons_intersect(a, b):
        return 0.0
    best = math.inf
    for point in a:
        for index, start in enumerate(b):
            best = min(best, point_segment_distance(point, start, b[(index + 1) % len(b)]))
    for point in b:
        for index, start in enumerate(a):
            best = min(best, point_segment_distance(point, start, a[(index + 1) % len(a)]))
    return best


def radial_interval(specs: list[dict[str, float]]) -> tuple[float, float]:
    radii = [math.hypot(x, y) for spec in specs for x, y in transform_polygon(spec)]
    return min(radii), max(radii)


def validate_geometry() -> dict[str, object]:
    best = {"distance_mm": math.inf, "angle_deg": None, "lid_stone": None, "lower_stone": None}
    sample_count = int(CONFIG["rotation_samples"])
    for sample in range(sample_count):
        angle = 360.0 * sample / sample_count
        lid_polygons = [(spec, transform_polygon(spec, angle)) for spec in LID_STONES]
        lower_polygons = [(spec, transform_polygon(spec)) for spec in LOWER_STONES]
        for lid_spec, lid_polygon in lid_polygons:
            for lower_spec, lower_polygon in lower_polygons:
                distance = polygon_distance(lid_polygon, lower_polygon)
                if distance < float(best["distance_mm"]):
                    best = {
                        "distance_mm": distance,
                        "angle_deg": angle,
                        "lid_stone": lid_spec["id"],
                        "lower_stone": lower_spec["id"],
                    }

    lid_interval = radial_interval(LID_STONES)
    lower_inner_interval = radial_interval([spec for spec in LOWER_STONES if spec["lane"] == "inner"])
    lower_outer_interval = radial_interval([spec for spec in LOWER_STONES if spec["lane"] == "outer"])
    lid_tip_clearance = CONFIG["floor_to_floor_gap_mm"] - max(float(spec["height"]) for spec in LID_STONES)
    lower_tip_clearance = CONFIG["floor_to_floor_gap_mm"] - max(float(spec["height"]) for spec in LOWER_STONES)
    all_intervals = [radial_interval(LID_STONES), radial_interval(LOWER_STONES)]
    maximum_radius = max(interval[1] for interval in all_intervals)
    rim_clearance = CONFIG["chamber_radius_mm"] - maximum_radius

    passed = (
        float(best["distance_mm"]) >= CONFIG["required_planar_clearance_mm"]
        and lid_tip_clearance >= CONFIG["required_tip_to_floor_clearance_mm"]
        and lower_tip_clearance >= CONFIG["required_tip_to_floor_clearance_mm"]
        and rim_clearance >= CONFIG["required_rim_clearance_mm"]
    )
    return {
        "status": "PASS" if passed else "FAIL",
        "config": CONFIG,
        "minimum_face_to_face_planar_clearance": best,
        "lid_middle_band_mm": {"inner": lid_interval[0], "outer": lid_interval[1]},
        "lower_inner_band_mm": {"inner": lower_inner_interval[0], "outer": lower_inner_interval[1]},
        "lower_outer_band_mm": {"inner": lower_outer_interval[0], "outer": lower_outer_interval[1]},
        "lid_tip_to_opposite_floor_clearance_mm": lid_tip_clearance,
        "lower_tip_to_opposite_floor_clearance_mm": lower_tip_clearance,
        "minimum_rim_clearance_mm": rim_clearance,
        "notes": [
            "Planar test uses conservative full-footprint envelopes at every overlapping height.",
            "Stone roots, bezels, and same-face mounts are excluded because they do not share the axial overlap zone.",
            "Physical testing is still required for plant flow, resin buildup, fracture, wear, and torque.",
        ],
    }


def lane_ring(
    name: str,
    interval: tuple[float, float],
    z: float,
    material: bpy.types.Material,
    guides_collection: bpy.types.Collection,
) -> bpy.types.Object:
    center_radius = (interval[0] + interval[1]) / 2.0
    obj = ring_mesh(name, center_radius + 0.14, center_radius - 0.14, z - 0.045, z + 0.045, guides_collection)
    assign_material(obj, material)
    return obj


def create_lane_guides(
    materials: dict[str, bpy.types.Material],
    guides_collection: bpy.types.Collection,
) -> list[bpy.types.Object]:
    lid_interval = radial_interval(LID_STONES)
    inner_interval = radial_interval([spec for spec in LOWER_STONES if spec["lane"] == "inner"])
    outer_interval = radial_interval([spec for spec in LOWER_STONES if spec["lane"] == "outer"])
    return [
        lane_ring("GUIDE_Lid_Middle_Sweep", lid_interval, 5.7, materials["Lid Guide"], guides_collection),
        lane_ring("GUIDE_Lower_Inner_Sweep", inner_interval, 5.4, materials["Lower Guide"], guides_collection),
        lane_ring("GUIDE_Lower_Outer_Sweep", outer_interval, 5.4, materials["Lower Guide"], guides_collection),
    ]


def add_empty(name: str, target_collection: bpy.types.Collection) -> bpy.types.Object:
    obj = bpy.data.objects.new(name, None)
    target_collection.objects.link(obj)
    obj.empty_display_type = "PLAIN_AXES"
    obj.empty_display_size = 4.0
    return obj


def look_at(obj: bpy.types.Object, target: tuple[float, float, float]) -> None:
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def add_camera_and_lights(
    scene: bpy.types.Scene,
    render_collection: bpy.types.Collection,
) -> tuple[bpy.types.Object, list[bpy.types.Object]]:
    camera_data = bpy.data.cameras.new("Engineering_Camera")
    camera = bpy.data.objects.new("Engineering_Camera", camera_data)
    render_collection.objects.link(camera)
    camera.data.lens = 56
    scene.camera = camera

    lights: list[bpy.types.Object] = []
    for name, location, energy, size in [
        ("Key_Light", (-55.0, -60.0, 95.0), 4200.0, 48.0),
        ("Fill_Light", (65.0, -20.0, 55.0), 2800.0, 38.0),
        ("Rim_Light", (0.0, 70.0, 80.0), 3400.0, 32.0),
    ]:
        light_data = bpy.data.lights.new(name, "AREA")
        light_data.energy = energy
        light_data.shape = "DISK"
        light_data.size = size
        light = bpy.data.objects.new(name, light_data)
        light.location = location
        render_collection.objects.link(light)
        look_at(light, (0.0, 0.0, 2.0))
        lights.append(light)
    return camera, lights


def set_render_visibility(objects: list[bpy.types.Object], hidden: bool) -> None:
    for obj in objects:
        obj.hide_render = hidden


def render_scene(scene: bpy.types.Scene, filepath: Path) -> None:
    scene.render.filepath = str(filepath)
    bpy.ops.render.render(write_still=True)


def animate_lid(lid_root: bpy.types.Object, scene: bpy.types.Scene) -> None:
    scene.frame_start = 1
    scene.frame_end = 121
    lid_root.rotation_mode = "XYZ"
    lid_root.rotation_euler = (0.0, 0.0, 0.0)
    lid_root.keyframe_insert(data_path="rotation_euler", index=2, frame=1)
    lid_root.rotation_euler.z = math.tau
    lid_root.keyframe_insert(data_path="rotation_euler", index=2, frame=121)
    if lid_root.animation_data and lid_root.animation_data.action:
        for fcurve in lid_root.animation_data.action.fcurves:
            if fcurve.data_path == "rotation_euler" and fcurve.array_index == 2:
                for keyframe in fcurve.keyframe_points:
                    keyframe.interpolation = "LINEAR"
                fcurve.modifiers.new("CYCLES")
    scene.frame_set(1)


def configure_scene(scene: bpy.types.Scene) -> None:
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.length_unit = "MILLIMETERS"
    scene.unit_settings.scale_length = 0.001
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_shadows = True
    scene.display.shading.show_cavity = True
    scene.display.shading.cavity_type = "WORLD"
    scene.display.shading.show_specular_highlight = True
    scene.display.shading.background_type = "VIEWPORT"
    scene.display.shading.background_color = (0.075, 0.065, 0.06)
    scene.render.resolution_x = 1100
    scene.render.resolution_y = 760
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.resolution_percentage = 100
    scene.render.fps = 30
    scene.render.filepath = str(RENDER_DIR / "preview.png")
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 1.35
    world = scene.world or bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    background = world.node_tree.nodes.get("Background")
    if background:
        background.inputs["Color"].default_value = (0.16, 0.13, 0.11, 1.0)
        background.inputs["Strength"].default_value = 0.55


def main() -> None:
    RENDER_DIR.mkdir(parents=True, exist_ok=True)
    clear_scene()
    scene = bpy.context.scene
    configure_scene(scene)

    collections = {
        "roots": collection("00_ROOTS"),
        "faces": collection("01_FACE_PLATES"),
        "stones": collection("02_GEMSTONE_PROXIES"),
        "mounts": collection("03_CAPTURE_MOUNTS"),
        "collision": collection("04_COLLISION_ENVELOPES"),
        "guides": collection("05_SWEPT_LANE_GUIDES"),
        "cutters": collection("99_BOOLEAN_CUTTERS"),
        "render": collection("90_RENDER_SETUP"),
    }

    materials = {
        "Graphite Metal": make_material("Graphite Metal", (0.10, 0.12, 0.15, 1.0), metallic=0.72, roughness=0.28),
        "Bezel Metal": make_material("Bezel Metal", (0.34, 0.38, 0.43, 1.0), metallic=0.86, roughness=0.20),
        "PTFE": make_material("PTFE", (0.72, 0.74, 0.76, 1.0), metallic=0.0, roughness=0.34),
        "Emerald": make_material("Emerald", (0.01, 0.62, 0.19, 1.0), roughness=0.15, transmission=0.06),
        "Amethyst": make_material("Amethyst", (0.44, 0.045, 0.74, 1.0), roughness=0.17, transmission=0.06),
        "Ruby": make_material("Ruby", (0.76, 0.012, 0.055, 1.0), roughness=0.14, transmission=0.05),
        "Smoky Quartz": make_material("Smoky Quartz", (0.31, 0.17, 0.075, 1.0), roughness=0.20, transmission=0.08),
        "Clear Quartz": make_material("Clear Quartz", (0.70, 0.82, 0.96, 1.0), roughness=0.13, transmission=0.10),
        "Black Tourmaline": make_material("Black Tourmaline", (0.025, 0.03, 0.04, 1.0), roughness=0.22, transmission=0.0),
        "Citrine": make_material("Citrine", (0.92, 0.39, 0.025, 1.0), roughness=0.15, transmission=0.05),
        "Lid Guide": make_material("Lid Guide", (0.20, 0.42, 0.95, 0.18), roughness=0.35),
        "Lower Guide": make_material("Lower Guide", (0.95, 0.38, 0.12, 0.15), roughness=0.35),
    }

    lower_root = add_empty("FACE_B_LOWER_ROOT", collections["roots"])
    lid_root = add_empty("FACE_A_LID_ROTATING_ROOT", collections["roots"])

    lower = build_face(
        "lower",
        LOWER_STONES,
        lower_root,
        collections["faces"],
        collections["stones"],
        collections["mounts"],
        collections["collision"],
        collections["cutters"],
        materials,
    )
    lid = build_face(
        "lid",
        LID_STONES,
        lid_root,
        collections["faces"],
        collections["stones"],
        collections["mounts"],
        collections["collision"],
        collections["cutters"],
        materials,
    )
    alignment = create_alignment_system(lower_root, lid_root, collections["mounts"], materials)
    guides = create_lane_guides(materials, collections["guides"])

    report = validate_geometry()
    REPORT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("GRINDER_VALIDATION_REPORT")
    print(json.dumps(report, indent=2))

    for key, value in {
        "prototype_status": report["status"],
        "outer_diameter_mm": CONFIG["outer_radius_mm"] * 2.0,
        "floor_to_floor_gap_mm": CONFIG["floor_to_floor_gap_mm"],
        "required_planar_clearance_mm": CONFIG["required_planar_clearance_mm"],
        "minimum_planar_clearance_mm": report["minimum_face_to_face_planar_clearance"]["distance_mm"],
        "lid_stone_count": len(LID_STONES),
        "lower_stone_count": len(LOWER_STONES),
    }.items():
        scene[key] = value

    lid_root.location = (0.0, 0.0, CONFIG["floor_to_floor_gap_mm"])
    lower_root.location = (0.0, 0.0, 0.0)
    animate_lid(lid_root, scene)

    camera, _lights = add_camera_and_lights(scene, collections["render"])

    # Open-face render: both functional faces visible, with swept guides hidden.
    set_render_visibility(guides, True)
    lower_root.location = (35.0, 0.0, 0.0)
    lower_root.rotation_euler = (0.0, 0.0, 0.0)
    lid_root.location = (-35.0, 0.0, 0.0)
    lid_root.rotation_euler = (math.pi, 0.0, 0.0)
    camera.data.type = "PERSP"
    camera.data.lens = 50
    camera.location = (0.0, -135.0, 115.0)
    look_at(camera, (0.0, 0.0, 1.0))
    render_scene(scene, RENDER_DIR / "open_faces.png")

    # Closed interaction render: hide plates and housings to expose both moving stone fields.
    lower_root.location = (0.0, 0.0, 0.0)
    lower_root.rotation_euler = (0.0, 0.0, 0.0)
    lid_root.location = (0.0, 0.0, CONFIG["floor_to_floor_gap_mm"])
    lid_root.rotation_euler = (0.0, 0.0, math.radians(23.0))
    set_render_visibility(guides, False)
    hidden_for_overlay = [
        lower["skin"],
        lower["backing"],
        lower["housing"],
        lid["skin"],
        lid["backing"],
        lid["housing"],
    ]
    set_render_visibility(hidden_for_overlay, True)
    camera.location = (0.0, -71.0, 78.0)
    look_at(camera, (0.0, 0.0, 5.5))
    render_scene(scene, RENDER_DIR / "interaction_overlay.png")
    set_render_visibility(hidden_for_overlay, False)

    # Restore the saved file to the real closed, animated assembly state.
    set_render_visibility(guides, False)
    lower_root.location = (0.0, 0.0, 0.0)
    lower_root.rotation_euler = (0.0, 0.0, 0.0)
    lid_root.location = (0.0, 0.0, CONFIG["floor_to_floor_gap_mm"])
    lid_root.rotation_euler = (0.0, 0.0, 0.0)
    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))

    if report["status"] != "PASS":
        raise RuntimeError(f"Prototype geometry failed validation. See {REPORT_PATH}")


if __name__ == "__main__":
    main()
