import bpy
import math
import os
import json
import random
import re
from mathutils import Vector


ROOT = r"C:\Users\Faris\gemstone-grinder-blender"
BASE_SCRIPT = os.path.join(ROOT, "build_grinder_v2_base_snapshot.py")
OUT = os.path.join(ROOT, "renders_v5")
os.makedirs(OUT, exist_ok=True)

# Reuse the validated core, materials, lighting helpers and face plates, but stop
# before V2 rendering. The incorrect V2 exterior and gemstone objects are then
# removed and rebuilt directly from the approved reference frames.
with open(BASE_SCRIPT, "r", encoding="utf-8") as fp:
    base_source = fp.read()
marker = "# Render configuration: Cycles CPU avoids the GPU shader failure encountered in V1."
if marker not in base_source:
    raise RuntimeError("Could not locate the V2 build/render boundary.")
exec(compile(base_source.split(marker, 1)[0], BASE_SCRIPT, "exec"), globals(), globals())

# The imported base declares its own output folder; restore this revision output.
OUT = os.path.join(ROOT, "renders_v5")
os.makedirs(OUT, exist_ok=True)

scene["revision"] = "V5 - restored V4.1 meteorite with deeper exterior bodies"


def remove_object(obj):
    bpy.data.objects.remove(obj, do_unlink=True)


# Delete every invented exterior from V2.
for obj in list(COL_EXT.objects):
    remove_object(obj)

# Delete all V2 cutter/mount objects while retaining the proven circular face
# plates, rims, central alignment features and drop openings.
gem_prefix = re.compile(r"^(A|Bi|Bo)\d+_")
for obj in list(COL_INT.objects):
    if gem_prefix.match(obj.name):
        remove_object(obj)

# Remove the tall lower alignment pin and replace it with the low concentric
# bearing/magnet detail visible in the approved reference.
for obj in list(COL_INT.objects):
    if obj.name.startswith("FaceB_Lower_AlignmentBoss") or obj.name.startswith("FaceB_Lower_MagnetCore"):
        remove_object(obj)
    elif "GoldCompressionLine" in obj.name or "SocketRing" in obj.name:
        obj.data.materials.clear()
        obj.data.materials.append(MAT["plate_edge"])


def new_flat_material(name, color, metallic=0.0, roughness=0.55):
    return principled_material(name, color, metallic=metallic, roughness=roughness, coat=0.08)


C_FACETS = [
    new_flat_material("C Geode facet charcoal", (0.010, 0.013, 0.016), 0.04, 0.76),
    new_flat_material("C Geode facet mid", (0.018, 0.022, 0.026), 0.04, 0.73),
    new_flat_material("C Geode facet light", (0.032, 0.037, 0.041), 0.03, 0.70),
    new_flat_material("C Geode facet deep", (0.004, 0.006, 0.008), 0.05, 0.80),
]
D_ROCK = [
    procedural_stone_material("D Meteorite dark", (0.00035, 0.00050, 0.00065), (0.0035, 0.0045, 0.0055), 0.0, 0.98, 3.0),
    procedural_stone_material("D Meteorite mid", (0.0010, 0.0014, 0.0018), (0.0070, 0.0085, 0.0100), 0.0, 0.96, 4.6),
]
D_CRATER = new_flat_material("D Meteorite crater shadow", (0.00015, 0.00020, 0.00025), 0.0, 1.0)
E_MONOLITH = [
    new_flat_material("E Monolith charcoal", (0.009, 0.012, 0.015), 0.08, 0.66),
    new_flat_material("E Monolith side", (0.015, 0.019, 0.023), 0.07, 0.63),
    new_flat_material("E Monolith edge", (0.026, 0.031, 0.035), 0.06, 0.60),
]

# The approved products are charcoal, not polished silver. Suppress broad white
# reflections on the shared face plates while retaining readable machining.
plate_bsdf = MAT["plate"].node_tree.nodes.get("Principled BSDF")
plate_bsdf.inputs["Base Color"].default_value = (0.004, 0.007, 0.010, 1.0)
plate_bsdf.inputs["Metallic"].default_value = 0.30
plate_bsdf.inputs["Roughness"].default_value = 0.43
edge_bsdf = MAT["plate_edge"].node_tree.nodes.get("Principled BSDF")
edge_bsdf.inputs["Base Color"].default_value = (0.010, 0.014, 0.018, 1.0)
edge_bsdf.inputs["Metallic"].default_value = 0.42
edge_bsdf.inputs["Roughness"].default_value = 0.38


def add_materials_and_random_faces(obj, materials, seed, smooth=False):
    rng = random.Random(seed)
    for mat in materials:
        obj.data.materials.append(mat)
    for poly in obj.data.polygons:
        poly.material_index = rng.randrange(len(materials))
        poly.use_smooth = smooth
    return obj


def faceted_dome(name, origin, rings, segments, materials, seed,
                 radial_jitter=0.035, z_jitter=0.22, smooth=False, apex_offset=(0.0, 0.0)):
    rng = random.Random(seed)
    ox, oy = origin
    verts = []
    ring_starts = []
    for ring_index, (base_radius, base_z) in enumerate(rings):
        ring_starts.append(len(verts))
        offset = (ring_index % 2) * math.pi / segments
        for i in range(segments):
            a = 2 * math.pi * i / segments + offset
            if ring_index == 0:
                radius = base_radius * (1 + rng.uniform(-radial_jitter * 0.25, radial_jitter * 0.25))
                z = base_z
            else:
                radius = base_radius * (1 + rng.uniform(-radial_jitter, radial_jitter))
                z = base_z + rng.uniform(-z_jitter, z_jitter)
            verts.append((ox + radius * math.cos(a), oy + radius * math.sin(a), z))

    apex_index = len(verts)
    apex_z = rings[-1][1] + max(1.2, (rings[-2][1] - rings[-1][1]) * -0.30 + 1.8)
    verts.append((ox + apex_offset[0], oy + apex_offset[1], apex_z))
    bottom_center = len(verts)
    verts.append((ox, oy, rings[0][1]))

    faces = []
    # Closed underside at the grinder seam.
    start = ring_starts[0]
    for i in range(segments):
        j = (i + 1) % segments
        faces.append((bottom_center, start + j, start + i))

    # Alternating triangle splits create the broad low-poly planes in C.
    for r in range(len(rings) - 1):
        a0 = ring_starts[r]
        b0 = ring_starts[r + 1]
        for i in range(segments):
            j = (i + 1) % segments
            if (i + r) % 2 == 0:
                faces.append((a0 + i, a0 + j, b0 + i))
                faces.append((a0 + j, b0 + j, b0 + i))
            else:
                faces.append((a0 + i, a0 + j, b0 + j))
                faces.append((a0 + i, b0 + j, b0 + i))

    top_start = ring_starts[-1]
    for i in range(segments):
        j = (i + 1) % segments
        faces.append((top_start + i, top_start + j, apex_index))

    mesh = bpy.data.meshes.new(name + "_mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    COL_EXT.objects.link(obj)
    add_materials_and_random_faces(obj, materials, seed + 91, smooth=smooth)
    return obj


def low_poly_body(name, origin, radius, depth, z, vertices, materials, seed, bevel=0.7):
    obj = cylinder(name, radius, depth, (origin[0], origin[1], z),
                   materials[0], vertices=vertices, bevel=bevel,
                   collection=COL_EXT, smooth=False)
    # cylinder() already attached the first material.
    for mat in materials[1:]:
        obj.data.materials.append(mat)
    rng = random.Random(seed)
    for poly in obj.data.polygons:
        poly.material_index = rng.randrange(len(materials))
        poly.use_smooth = False
    return obj


def dark_seam(name, origin, radius, z, segments):
    return annulus(name, radius - 1.0, radius + 0.15, z - 0.16, z + 0.16,
                   origin, MAT["socket"], COL_EXT, segments=segments)


def build_c_geode(origin):
    # Reference C: a triangulated geodesic dome over a restrained faceted base.
    low_poly_body("C_GEODE_lower", origin, 31.0, 7.0, 3.5, 12, C_FACETS, 301, bevel=0.75)
    dark_seam("C_GEODE_seam", origin, 31.0, 7.08, 12)
    faceted_dome(
        "C_GEODE_faceted_dome", origin,
        [(31.0, 7.18), (30.9, 10.0), (26.0, 14.1), (15.2, 17.2)],
        10, C_FACETS, 302, radial_jitter=0.052, z_jitter=0.42,
        smooth=False, apex_offset=(-2.4, 1.5))


def meteorite_boulder_lid(name, origin, materials, seed=402, segments=28, ring_count=8):
    """Steep-sided, flat-crowned impact boulder matching reference D."""
    rng = random.Random(seed)
    ox, oy = origin
    phases = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(7)]
    verts = []
    starts = []

    # A compressed upper hemisphere gives a rock-like shoulder and broad crown.
    # Independent low-frequency lobes keep the footprint visibly non-circular.
    for ring_i in range(ring_count):
        t = ring_i / ring_count
        elevation = (math.pi * 0.5) * t
        base_radius = 31.3 * math.cos(elevation)
        base_z = 7.18 + 8.35 * (math.sin(elevation) ** 0.58 if ring_i else 0.0)
        starts.append(len(verts))
        offset = (ring_i % 2) * math.pi / segments
        radial_strength = 0.155 - 0.075 * t
        height_strength = 0.16 + 0.72 * t
        drift_x = -3.2 * t
        drift_y = 1.4 * t
        for i in range(segments):
            a = 2.0 * math.pi * i / segments + offset
            lobe = (0.58 * math.sin(2.0 * a + phases[0]) +
                    0.29 * math.sin(3.0 * a + phases[1]) +
                    0.13 * math.sin(5.0 * a + phases[2]))
            fracture = (0.08 * math.sin(7.0 * a + phases[3]) +
                        rng.uniform(-0.11, 0.11))
            radius = base_radius * (1.0 + radial_strength * (lobe + fracture))
            broken_plane = (0.50 * math.sin(2.0 * a + phases[4]) +
                            0.28 * math.sin(4.0 * a + phases[5]) +
                            0.14 * math.sin(7.0 * a + phases[6]) +
                            rng.uniform(-0.26, 0.26))
            z = base_z + height_strength * broken_plane
            verts.append((ox + drift_x + 1.045 * radius * math.cos(a),
                          oy + drift_y + 0.965 * radius * math.sin(a), z))

    crown = len(verts)
    verts.append((ox - 3.7, oy + 1.0, 15.42))
    bottom = len(verts)
    verts.append((ox, oy, 7.18))
    faces = []
    for i in range(segments):
        j = (i + 1) % segments
        faces.append((bottom, starts[0] + j, starts[0] + i))
    for ring_i in range(ring_count - 1):
        a0 = starts[ring_i]
        b0 = starts[ring_i + 1]
        for i in range(segments):
            j = (i + 1) % segments
            if (i + ring_i) % 2:
                faces.append((a0 + i, a0 + j, b0 + j))
                faces.append((a0 + i, b0 + j, b0 + i))
            else:
                faces.append((a0 + i, a0 + j, b0 + i))
                faces.append((a0 + j, b0 + j, b0 + i))
    top = starts[-1]
    for i in range(segments):
        faces.append((top + i, top + (i + 1) % segments, crown))

    mesh = bpy.data.meshes.new(name + "_mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    COL_EXT.objects.link(obj)
    add_materials_and_random_faces(obj, materials, seed + 19, smooth=True)
    return obj
def carve_impact(target, name, location, radius, scale=(1.0, 1.0, 0.72), rotation=0.0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=radius, location=location)
    cutter = bpy.context.object
    cutter.name = name + "_cutter"
    cutter.scale = scale
    cutter.rotation_euler[2] = rotation
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    mod = target.modifiers.new(name, "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.solver = "EXACT"
    mod.object = cutter
    bpy.context.view_layer.objects.active = target
    target.select_set(True)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def build_d_meteorite(origin):
    # Reference D: one irregular boulder split by the functional grinder seam.
    ox, oy = origin
    lower = irregular_disc("D_METEORITE_lower", 30.7, 7.0,
                           (ox, oy, 3.5), D_ROCK[0], COL_EXT,
                           segments=24, radial_noise=0.130, top_noise=0.38,
                           seed=401, bevel=0.58)
    for v in lower.data.vertices:
        v.co.x = ox + (v.co.x - ox) * 1.040
        v.co.y = oy + (v.co.y - oy) * 0.970
    for p in lower.data.polygons:
        p.use_smooth = True

    seam = irregular_disc("D_METEORITE_seam", 31.0, 0.42,
                          (ox, oy, 7.03), D_CRATER, COL_EXT,
                          segments=24, radial_noise=0.115, top_noise=0.025,
                          seed=403, bevel=0.08)
    for v in seam.data.vertices:
        v.co.x = ox + (v.co.x - ox) * 1.040
        v.co.y = oy + (v.co.y - oy) * 0.970

    lid = meteorite_boulder_lid("D_METEORITE_eroded_lid", origin, D_ROCK)
    lid.data.materials.append(D_CRATER)
    impacts = [
        # dx, dy, cutter centre z, radius, elliptical scale, rotation
        (-12.0, -7.5, 15.55, 4.60, (1.14, 0.86, 0.80), -0.35),
        (7.6, -8.6, 15.35, 4.05, (0.92, 1.16, 0.78), 0.42),
        (-16.0, 6.2, 15.35, 3.55, (1.10, 0.82, 0.76), 0.18),
        (2.8, 7.4, 15.55, 2.95, (1.12, 0.86, 0.74), -0.58),
        (17.0, 1.8, 14.45, 2.85, (0.88, 1.14, 0.72), 0.30),
        (-23.0, -0.8, 13.35, 2.35, (1.06, 0.82, 0.70), -0.22),
        (10.5, 10.2, 15.20, 1.95, (1.02, 0.88, 0.70), 0.55),
    ]
    for i, (dx, dy, z, radius, scale, rotation) in enumerate(impacts, 1):
        carve_impact(lid, f"D_METEORITE_impact_{i}",
                     (ox + dx, oy + dy, z), radius, scale, rotation)

    # Explicitly darken all excavated polygons; this creates the deep bowls seen
    # in the approved image without adding fake decorative crater rings.
    crater_index = len(lid.data.materials) - 1
    for p in lid.data.polygons:
        p.use_smooth = True
        cx, cy, cz = p.center
        for dx, dy, z, radius, scale, rotation in impacts:
            qx = cx - (ox + dx)
            qy = cy - (oy + dy)
            cr = math.cos(rotation)
            sr = math.sin(rotation)
            ex = cr * qx + sr * qy
            ey = -sr * qx + cr * qy
            ellipse = ((ex / (radius * scale[0] * 1.06)) ** 2 +
                       (ey / (radius * scale[1] * 1.06)) ** 2)
            if ellipse < 1.0 and cz < z + 0.30:
                p.material_index = crater_index
                break
def build_e_monolith(origin):
    # Reference E: monochrome stepped decagonal architecture, deliberately free
    # of gemstones, gold seams or decorative inlays.
    low_poly_body("E_MONOLITH_base", origin, 31.5, 4.35, 2.18, 10, E_MONOLITH, 501, bevel=0.58)
    dark_seam("E_MONOLITH_lower_reveal", origin, 30.9, 4.42, 10)
    low_poly_body("E_MONOLITH_middle", origin, 30.2, 4.05, 6.55, 10, E_MONOLITH, 503, bevel=0.44)
    dark_seam("E_MONOLITH_lid_reveal", origin, 29.7, 8.68, 10)
    low_poly_body("E_MONOLITH_lid", origin, 29.0, 4.70, 11.08, 10, E_MONOLITH, 504, bevel=0.62)


build_c_geode((-74.0, 44.0))
build_d_meteorite((0.0, 44.0))
build_e_monolith((74.0, 44.0))


# The approved concept board has substantially deeper closed bodies than the
# earlier Blender pass. Scale about the z=0 mat plane so seams, lids and bases
# retain their relationship while the engineered gemstone faces stay untouched.
EXTERIOR_DEPTH_SCALE = {
    "C_GEODE": 1.25,
    "D_METEORITE": 1.40,
    "E_MONOLITH": 1.65,
}
for exterior_obj in COL_EXT.objects:
    for exterior_prefix, depth_factor in EXTERIOR_DEPTH_SCALE.items():
        if exterior_obj.name.startswith(exterior_prefix):
            exterior_obj.location.z *= depth_factor
            exterior_obj.scale.z *= depth_factor
            exterior_obj["vertical_depth_scale"] = depth_factor
            break
scene["exterior_depth_scale"] = dict(EXTERIOR_DEPTH_SCALE)


# Rebuild the final sparse internal reference: six large lid specimens and eight
# lower specimens divided into inner and outer working lanes.
FLOOR = 5.48


def embedded_socket(name, center, floor_z, radial, tangent, rotation):
    elliptic_mount_piece(name + "_undercut_root",
                         (center[0], center[1], floor_z - 0.48),
                         radial * 1.18, tangent * 1.12, 1.55, rotation,
                         MAT["socket"], COL_INT, bevel=0.16, vertices=10)
    elliptic_mount_piece(name + "_flush_recess",
                         (center[0], center[1], floor_z + 0.05),
                         radial * 1.10, tangent * 1.06, 0.26, rotation,
                         MAT["plate_edge"], COL_INT, bevel=0.08, vertices=10)


def reference_crystal(name, center, rotation, radial, tangent, height,
                      gem, style="point", sides=6, lean=(0.0, 0.0)):
    return crystal_mesh(name, (center[0], center[1], FLOOR + 0.26),
                        radial, tangent, height, sides, rotation,
                        gem, style, lean, COL_INT)


def reference_cluster(name, center, rotation, radial, tangent, height,
                      gem, count=4, lean=(0.0, 0.0)):
    # Irregular mineral matrix plus individually scaled, leaning crystal growths.
    elliptic_mount_piece(name + "_raw_matrix",
                         (center[0], center[1], FLOOR + 0.30),
                         radial * 0.98, tangent * 0.95, 0.88, rotation,
                         GEM_MATS[gem][0], COL_INT, bevel=0.10, vertices=7)
    rng = random.Random(sum(ord(c) for c in name) + 900)
    patterns = [
        (0.00, 0.02, 0.66, 0.62, 1.00),
        (-0.39, 0.17, 0.46, 0.42, 0.78),
        (0.38, -0.13, 0.43, 0.40, 0.70),
        (-0.13, -0.29, 0.36, 0.33, 0.62),
        (0.19, 0.30, 0.32, 0.29, 0.56),
    ]
    for i, (tx, ry, ts, rs, hs) in enumerate(patterns[:count], 1):
        lx = tangent * tx
        ly = radial * ry
        wx, wy = local_to_world(center, rotation, lx, ly)
        reference_crystal(
            f"{name}_growth_{i}", (wx, wy),
            rotation + rng.uniform(-0.22, 0.22),
            radial * rs, tangent * ts, height * hs,
            gem, "point", 6,
            (lean[0] + rng.uniform(-0.22, 0.22),
             lean[1] + rng.uniform(-0.18, 0.18)))


def place_reference_spec(face, spec):
    center, angle = polar_center(face["origin"], spec["r"], spec["angle"])
    rotation = angle - math.pi / 2 + spec.get("skew", 0.0)
    name = f"V3_{face['name']}_{spec['label']}_{spec['gem']}"
    embedded_socket(name, center, FLOOR, spec["radial"], spec["tangent"], rotation)
    form = spec["form"]
    if form.startswith("cluster"):
        count = int(form[-1])
        reference_cluster(name, center, rotation, spec["radial"], spec["tangent"],
                          spec["height"], spec["gem"], count=count,
                          lean=spec.get("lean", (0.0, 0.0)))
    else:
        style = "cut" if form in {"hex_cut", "tourmaline", "small_cut"} else "point"
        sides = 9 if form == "tourmaline" else (8 if spec["gem"] == "garnet" else 6)
        reference_crystal(name + "_specimen", center, rotation,
                          spec["radial"], spec["tangent"], spec["height"],
                          spec["gem"], style, sides,
                          spec.get("lean", (0.0, 0.0)))


FACE_A = {"name": "LID", "origin": LID_ORIGIN}
FACE_B = {"name": "LOWER", "origin": LOWER_ORIGIN}

A_SPECS = [
    {"label": "01", "gem": "emerald", "form": "hex_cut", "r": 17.0, "angle": 158,
     "radial": 1.82, "tangent": 3.55, "height": 9.0, "skew": 0.08, "lean": (0.12, 0.08)},
    {"label": "02", "gem": "amethyst", "form": "cluster5", "r": 16.8, "angle": 91,
     "radial": 2.25, "tangent": 5.00, "height": 9.6, "skew": -0.10, "lean": (0.18, -0.08)},
    {"label": "03", "gem": "ruby", "form": "blade", "r": 17.2, "angle": 18,
     "radial": 1.62, "tangent": 4.05, "height": 9.0, "skew": 0.13, "lean": (-0.18, 0.26)},
    {"label": "04", "gem": "smoky", "form": "cluster4", "r": 16.9, "angle": 224,
     "radial": 2.12, "tangent": 4.45, "height": 8.6, "skew": -0.15, "lean": (0.30, 0.10)},
    {"label": "05", "gem": "quartz", "form": "cluster3", "r": 16.6, "angle": 274,
     "radial": 1.88, "tangent": 3.55, "height": 8.4, "skew": 0.12, "lean": (0.22, -0.14)},
    {"label": "06", "gem": "tourmaline", "form": "tourmaline", "r": 17.2, "angle": 320,
     "radial": 1.62, "tangent": 3.90, "height": 8.6, "skew": -0.08, "lean": (-0.10, 0.24)},
]

B_SPECS = [
    # Outer lane: large specimens close to the rim, as in the approved image.
    {"label": "01", "gem": "tourmaline", "form": "tourmaline", "r": 24.7, "angle": 145,
     "radial": 1.58, "tangent": 3.90, "height": 8.4, "skew": 0.08, "lean": (0.10, 0.18)},
    {"label": "02", "gem": "amethyst", "form": "cluster5", "r": 24.6, "angle": 94,
     "radial": 2.08, "tangent": 4.75, "height": 9.2, "skew": -0.06, "lean": (0.20, -0.10)},
    {"label": "03", "gem": "smoky", "form": "cluster3", "r": 24.7, "angle": 40,
     "radial": 1.78, "tangent": 4.18, "height": 8.8, "skew": 0.12, "lean": (0.32, 0.12)},
    {"label": "04", "gem": "ruby", "form": "blade", "r": 24.7, "angle": 222,
     "radial": 1.50, "tangent": 3.60, "height": 7.9, "skew": -0.10, "lean": (-0.16, 0.20)},
    {"label": "05", "gem": "emerald", "form": "hex_cut", "r": 24.7, "angle": 320,
     "radial": 1.55, "tangent": 3.65, "height": 8.6, "skew": 0.09, "lean": (0.14, 0.10)},
    # Inner lane: smaller accent cutters surrounding the central bearing.
    {"label": "06", "gem": "quartz", "form": "cluster3", "r": 7.8, "angle": 166,
     "radial": 1.28, "tangent": 2.25, "height": 6.7, "skew": 0.10, "lean": (0.15, -0.12)},
    {"label": "07", "gem": "citrine", "form": "small_cut", "r": 7.5, "angle": 24,
     "radial": 1.12, "tangent": 1.90, "height": 6.0, "skew": -0.08, "lean": (-0.08, 0.12)},
    {"label": "08", "gem": "smoky", "form": "blade", "r": 7.8, "angle": 282,
     "radial": 1.20, "tangent": 2.30, "height": 6.8, "skew": 0.12, "lean": (0.18, 0.10)},
]

for spec in A_SPECS:
    place_reference_spec(FACE_A, spec)
for spec in B_SPECS:
    place_reference_spec(FACE_B, spec)

# Low concentric centre bearing on Face B.
cylinder("V3_Lower_bearing_outer", 3.20, 0.42,
         (LOWER_ORIGIN[0], LOWER_ORIGIN[1], FLOOR + 0.22),
         MAT["silver"], vertices=64, bevel=0.15, collection=COL_INT)
cylinder("V3_Lower_bearing_recess", 1.88, 0.48,
         (LOWER_ORIGIN[0], LOWER_ORIGIN[1], FLOOR + 0.28),
         MAT["socket"], vertices=64, bevel=0.12, collection=COL_INT)


def oriented_band(specs, factor=1.27):
    bounds = []
    for s in specs:
        skew = s.get("skew", 0.0)
        half = math.sqrt((s["radial"] * math.cos(skew)) ** 2 +
                         (s["tangent"] * math.sin(skew)) ** 2) * factor
        bounds.append((s["r"] - half, s["r"] + half))
    return min(x[0] for x in bounds), max(x[1] for x in bounds)


A_BAND = oriented_band(A_SPECS)
B_INNER = oriented_band(B_SPECS[5:])
B_OUTER = oriented_band(B_SPECS[:5])
clearances = {
    "lower_inner_to_lid": A_BAND[0] - B_INNER[1],
    "lid_to_lower_outer": B_OUTER[0] - A_BAND[1],
}
minimum_clearance = min(clearances.values())
required_clearance = 1.50
max_a_height = max(s["height"] for s in A_SPECS) + 0.26
max_b_height = max(s["height"] for s in B_SPECS) + 0.26
floor_gap = 12.0

v3_report = {
    "status": "PASS" if minimum_clearance >= required_clearance else "FAIL",
    "model": "V5 restored meteorite and increased vertical depth",
    "approved_exteriors": {
        "C": "faceted geodesic dome",
        "D": "organic cratered meteorite",
        "E": "stepped monochrome monolith",
    },
    "gemstone_counts": {"lid": len(A_SPECS), "lower": len(B_SPECS)},
    "radial_envelopes_mm": {
        "lid_middle": A_BAND,
        "lower_inner": B_INNER,
        "lower_outer": B_OUTER,
    },
    "clearances_mm": clearances,
    "minimum_clearance_mm": minimum_clearance,
    "required_clearance_mm": required_clearance,
    "axial_overlap_mm": max_a_height + max_b_height - floor_gap,
    "notes": [
        "Envelope includes each elongated footprint's mounting skew and a 27 percent irregular growth allowance.",
        "Physical testing remains required for torque, resin fouling, insert fracture, retention and plant flow.",
    ],
}
with open(os.path.join(ROOT, "grinder_v5_depth_report.json"), "w", encoding="utf-8") as fp:
    json.dump(v3_report, fp, indent=2)
print(json.dumps(v3_report, indent=2))


# Cycles product render.
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 24
scene.cycles.use_denoising = True
scene.cycles.preview_samples = 8
scene.render.image_settings.file_format = "PNG"
scene.world.use_nodes = True
world_bg = scene.world.node_tree.nodes.get("Background")
world_bg.inputs["Color"].default_value = (0.003, 0.005, 0.009, 1.0)
world_bg.inputs["Strength"].default_value = 0.14
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = -0.72


def render_v3(path, camera_location, target, lens, show_ext, show_int, resolution):
    COL_EXT.hide_render = not show_ext
    COL_INT.hide_render = not show_int
    for obj in COL_ENV.objects:
        if obj.name.startswith("Exterior_plinth"):
            obj.hide_render = not show_ext
    camera.location = camera_location
    camera.data.lens = lens
    look_at(camera, target)
    scene.render.resolution_x, scene.render.resolution_y = resolution
    scene.render.resolution_percentage = 100
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


render_v3(os.path.join(OUT, "v5_depth_matched_display.png"),
          (0, -308, 244), (0, 4, 10.8), 50, True, True, (1440, 900))
render_v3(os.path.join(OUT, "v5_exteriors_CDE.png"),
          (0, -255, 207), (0, 44, 13.0), 48, True, False, (1320, 760))
render_v3(os.path.join(OUT, "v5_sparse_gemstone_interior.png"),
          (0, -205, 126), (0, -38, 6.4), 52, False, True, (1180, 800))

# Compact QA views use the existing inspection paths.
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 74
render_v3(r"C:\tmp\open_faces_thumb.jpg",
          (0, -255, 207), (0, 44, 13.0), 48, True, False, (640, 370))
render_v3(r"C:\tmp\interaction_overlay_thumb.jpg",
          (0, -205, 126), (0, -38, 6.4), 52, False, True, (480, 325))
scene.render.image_settings.file_format = "PNG"

# Opening state shows the corrected combined display.
COL_EXT.hide_render = False
COL_EXT.hide_viewport = False
COL_INT.hide_render = False
COL_INT.hide_viewport = False
COL_GUIDES.hide_render = True
COL_GUIDES.hide_viewport = True
camera.location = (0, -308, 244)
camera.data.lens = 50
look_at(camera, (0, 4, 10.8))
scene.render.resolution_x = 1440
scene.render.resolution_y = 900
scene.render.filepath = os.path.join(OUT, "v5_depth_matched_display.png")

v3_path = os.path.join(ROOT, "gemstone_grinder_depth_refined_v5.blend")
compat_path = os.path.join(ROOT, "gemstone_grinder_collection_v2.blend")
bpy.ops.wm.save_as_mainfile(filepath=v3_path)
# Keep the previously approved launch path synchronized with V3.
bpy.ops.wm.save_as_mainfile(filepath=compat_path)
print("Saved", v3_path)
