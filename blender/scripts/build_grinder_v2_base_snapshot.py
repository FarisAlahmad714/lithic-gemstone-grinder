import bpy
import math
import random
import json
import os
from mathutils import Vector


# GEMSTONE GRINDER V2
# A visual product model built around the clearance lanes proven in V1.
# Units are millimetres; Blender unit scale is configured accordingly.

ROOT = r"C:\Users\Faris\gemstone-grinder-blender"
OUT = os.path.join(ROOT, "renders_v2")
os.makedirs(OUT, exist_ok=True)

random.seed(714)


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (
        bpy.data.meshes,
        bpy.data.curves,
        bpy.data.materials,
        bpy.data.cameras,
        bpy.data.lights,
    ):
        pass


clear_scene()

scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.length_unit = "MILLIMETERS"
scene.unit_settings.scale_length = 0.001


def new_collection(name):
    col = bpy.data.collections.new(name)
    scene.collection.children.link(col)
    return col


COL_EXT = new_collection("01_EXTERIOR_VARIANTS")
COL_INT = new_collection("02_GEMSTONE_MECHANISM")
COL_GUIDES = new_collection("03_ENGINEERING_GUIDES")
COL_ENV = new_collection("04_LIGHTING_AND_STAGE")


def move_to_collection(obj, col):
    for old in list(obj.users_collection):
        old.objects.unlink(obj)
    col.objects.link(obj)


def principled_material(name, color, metallic=0.0, roughness=0.35,
                        transmission=0.0, coat=0.0, alpha=1.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (*color[:3], alpha)
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color[:3], 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if "Coat Roughness" in bsdf.inputs:
        bsdf.inputs["Coat Roughness"].default_value = max(0.04, roughness * 0.45)
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = 1.52
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        mat.surface_render_method = "DITHERED"
    return mat


def procedural_stone_material(name, dark, light, metallic=0.0, roughness=0.72, scale=4.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    for n in list(nodes):
        nodes.remove(n)
    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    noise = nodes.new("ShaderNodeTexNoise")
    ramp = nodes.new("ShaderNodeValToRGB")
    bump = nodes.new("ShaderNodeBump")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 7.0
    noise.inputs["Roughness"].default_value = 0.72
    ramp.color_ramp.elements[0].color = (*dark, 1.0)
    ramp.color_ramp.elements[1].color = (*light, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    bump.inputs["Strength"].default_value = 0.24
    bump.inputs["Distance"].default_value = 0.35
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mat.diffuse_color = (*light, 1.0)
    return mat


MAT = {}
MAT["obsidian"] = procedural_stone_material(
    "Obsidian charcoal", (0.010, 0.014, 0.018), (0.055, 0.072, 0.085),
    metallic=0.20, roughness=0.38, scale=5.5)
MAT["geode"] = procedural_stone_material(
    "Geode basalt", (0.008, 0.011, 0.014), (0.045, 0.055, 0.065),
    metallic=0.02, roughness=0.80, scale=3.2)
MAT["meteor"] = procedural_stone_material(
    "Meteorite iron", (0.012, 0.016, 0.020), (0.075, 0.090, 0.098),
    metallic=0.78, roughness=0.52, scale=7.5)
MAT["plate"] = principled_material("Black titanium face", (0.010, 0.016, 0.022), 0.58, 0.34, coat=0.18)
MAT["plate_edge"] = principled_material("Machined edge", (0.032, 0.043, 0.050), 0.76, 0.27, coat=0.22)
MAT["gold"] = principled_material("Antique gold bezel", (0.63, 0.30, 0.055), 0.94, 0.22, coat=0.18)
MAT["gold_dark"] = principled_material("Dark gold seam", (0.25, 0.085, 0.018), 0.92, 0.34)
MAT["silver"] = principled_material("Alignment steel", (0.45, 0.52, 0.55), 0.93, 0.15, coat=0.30)
MAT["socket"] = principled_material("Gem socket", (0.010, 0.014, 0.016), 0.74, 0.29)
MAT["hole"] = principled_material("Deep opening", (0.002, 0.003, 0.004), 0.05, 0.90)
MAT["plum"] = principled_material("Geode cavity", (0.052, 0.008, 0.072), 0.16, 0.62)
MAT["guide_a"] = principled_material("Lid lane guide", (0.23, 0.60, 0.90), 0.22, 0.35, alpha=0.25)
MAT["guide_b"] = principled_material("Lower lane guide", (0.95, 0.35, 0.12), 0.22, 0.35, alpha=0.25)
MAT["ground"] = principled_material("Studio ground", (0.012, 0.016, 0.022), 0.05, 0.60)
MAT["mat"] = procedural_stone_material(
    "Black mineral display mat", (0.0015, 0.0020, 0.0030),
    (0.010, 0.013, 0.017), metallic=0.0, roughness=0.93, scale=32.0)


GEM_COLORS = {
    "emerald": ((0.006, 0.38, 0.115), (0.025, 0.78, 0.31), (0.003, 0.105, 0.045)),
    "amethyst": ((0.24, 0.025, 0.48), (0.62, 0.18, 0.93), (0.095, 0.008, 0.22)),
    "ruby": ((0.46, 0.005, 0.025), (0.98, 0.025, 0.09), (0.19, 0.001, 0.012)),
    "citrine": ((0.66, 0.24, 0.012), (1.00, 0.62, 0.035), (0.28, 0.065, 0.002)),
    "smoky": ((0.16, 0.085, 0.040), (0.47, 0.285, 0.13), (0.055, 0.025, 0.012)),
    "quartz": ((0.44, 0.52, 0.59), (0.93, 0.97, 1.0), (0.18, 0.25, 0.31)),
    "tourmaline": ((0.008, 0.012, 0.020), (0.055, 0.085, 0.11), (0.001, 0.002, 0.004)),
    "aquamarine": ((0.02, 0.40, 0.54), (0.12, 0.82, 0.88), (0.004, 0.15, 0.22)),
    "rose": ((0.51, 0.10, 0.20), (0.98, 0.42, 0.58), (0.18, 0.025, 0.055)),
    "garnet": ((0.28, 0.004, 0.012), (0.70, 0.025, 0.055), (0.09, 0.001, 0.004)),
}


GEM_MATS = {}
for gem_name, colors in GEM_COLORS.items():
    mats = []
    for suffix, color, rough in (
        ("deep", colors[0], 0.20),
        ("bright", colors[1], 0.12),
        ("shadow", colors[2], 0.25),
    ):
        mats.append(principled_material(
            f"{gem_name.title()} {suffix}", color, metallic=0.04,
            roughness=rough, transmission=0.12 if gem_name != "tourmaline" else 0.0,
            coat=0.42))
    GEM_MATS[gem_name] = mats


def add_bevel(obj, width=0.35, segments=3):
    mod = obj.modifiers.new("Precision bevel", "BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    return mod


def shade_smooth(obj):
    if hasattr(obj.data, "polygons"):
        for p in obj.data.polygons:
            p.use_smooth = True


def cylinder(name, radius, depth, location, material, vertices=96,
             bevel=0.35, collection=COL_INT, rotation=(0, 0, 0), scale=(1, 1, 1), smooth=True):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices, radius=radius, depth=depth,
        location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(material)
    if bevel > 0:
        add_bevel(obj, bevel, 3)
    if smooth:
        shade_smooth(obj)
    move_to_collection(obj, collection)
    return obj


def cube(name, dimensions, location, material, collection, rotation=(0, 0, 0), bevel=0.25):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(material)
    if bevel:
        add_bevel(obj, bevel, 3)
    move_to_collection(obj, collection)
    return obj


def uv_sphere(name, radius, location, material, collection, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=radius, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(material)
    shade_smooth(obj)
    move_to_collection(obj, collection)
    return obj


def annulus(name, inner, outer, bottom, top, location_xy, material, collection, segments=96):
    verts = []
    faces = []
    x0, y0 = location_xy
    for z in (bottom, top):
        for r in (inner, outer):
            for i in range(segments):
                a = 2 * math.pi * i / segments
                verts.append((x0 + r * math.cos(a), y0 + r * math.sin(a), z))
    # layer indices: bottom inner, bottom outer, top inner, top outer
    bi, bo, ti, to = 0, segments, 2 * segments, 3 * segments
    for i in range(segments):
        j = (i + 1) % segments
        faces += [
            (bo + i, bo + j, to + j, to + i),
            (bi + j, bi + i, ti + i, ti + j),
            (ti + i, to + i, to + j, ti + j),
            (bi + i, bi + j, bo + j, bo + i),
        ]
    mesh = bpy.data.meshes.new(name + "_mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.data.materials.append(material)
    add_bevel(obj, 0.16, 2)
    return obj


def irregular_disc(name, radius, depth, location, material, collection,
                   segments=64, radial_noise=0.02, top_noise=0.10, seed=1, bevel=0.5):
    rng = random.Random(seed)
    cx, cy, cz = location
    bottom = cz - depth / 2
    top = cz + depth / 2
    radii = []
    phases = [rng.uniform(0, 2 * math.pi) for _ in range(3)]
    for i in range(segments):
        a = 2 * math.pi * i / segments
        wave = (0.48 * math.sin(3 * a + phases[0]) +
                0.30 * math.sin(7 * a + phases[1]) +
                0.22 * math.sin(11 * a + phases[2]))
        radii.append(radius * (1 + radial_noise * wave + rng.uniform(-radial_noise * 0.18, radial_noise * 0.18)))
    verts = [(cx, cy, bottom), (cx, cy, top)]
    for i, r in enumerate(radii):
        a = 2 * math.pi * i / segments
        verts.append((cx + r * math.cos(a), cy + r * math.sin(a), bottom))
    for i, r in enumerate(radii):
        a = 2 * math.pi * i / segments
        tz = top + top_noise * (0.45 * math.sin(5 * a + phases[1]) + rng.uniform(-0.35, 0.35))
        verts.append((cx + r * math.cos(a), cy + r * math.sin(a), tz))
    faces = []
    b0, t0 = 2, 2 + segments
    for i in range(segments):
        j = (i + 1) % segments
        faces.append((0, b0 + j, b0 + i))
        faces.append((1, t0 + i, t0 + j))
        faces.append((b0 + i, b0 + j, t0 + j, t0 + i))
    mesh = bpy.data.meshes.new(name + "_mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.data.materials.append(material)
    if bevel:
        add_bevel(obj, bevel, 2)
    return obj


def ribbon(name, points, width, z, material, collection, bevel=0.10):
    verts = []
    n = len(points)
    for i, (x, y) in enumerate(points):
        if i == 0:
            tangent = Vector((points[1][0] - x, points[1][1] - y))
        elif i == n - 1:
            tangent = Vector((x - points[i - 1][0], y - points[i - 1][1]))
        else:
            tangent = Vector((points[i + 1][0] - points[i - 1][0], points[i + 1][1] - points[i - 1][1]))
        tangent.normalize()
        normal = Vector((-tangent.y, tangent.x))
        verts.append((x + normal.x * width / 2, y + normal.y * width / 2, z))
        verts.append((x - normal.x * width / 2, y - normal.y * width / 2, z))
    faces = []
    for i in range(n - 1):
        faces.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    mesh = bpy.data.meshes.new(name + "_mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.data.materials.append(material)
    sol = obj.modifiers.new("Inset depth", "SOLIDIFY")
    sol.thickness = max(0.12, bevel)
    add_bevel(obj, bevel, 2)
    return obj


def curve_line(name, points, material, collection, bevel_depth=0.20):
    curve = bpy.data.curves.new(name + "_curve", type="CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = bevel_depth
    curve.bevel_resolution = 3
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for bp, p in zip(spline.bezier_points, points):
        bp.co = p
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, curve)
    collection.objects.link(obj)
    obj.data.materials.append(material)
    return obj


def crystal_mesh(name, location, radial, tangential, height, sides, rotation,
                 gem_type, style="point", lean=(0.0, 0.0), collection=COL_INT):
    rng = random.Random(sum(ord(c) for c in name) + 714)
    # Actual mineral families grow differently. The profiles below deliberately
    # avoid one shared cone silhouette while remaining inside each cutter's
    # conservative mounting envelope.
    quartz_family = {"amethyst", "citrine", "smoky", "quartz", "rose"}
    if gem_type in quartz_family:
        sides = 6
        ring_defs = [(-0.70, 0.74), (0.06, 1.11), (height * 0.38, 1.03),
                     (height * 0.66, 0.91)]
    elif gem_type in {"emerald", "aquamarine"}:
        sides = 6
        ring_defs = [(-0.68, 0.82), (0.10, 1.08), (height * 0.27, 1.02),
                     (height * 0.64, 0.97)]
    elif gem_type == "ruby":
        sides = 6
        ring_defs = [(-0.64, 0.70), (0.08, 1.13), (height * 0.30, 1.06),
                     (height * 0.61, 0.83)]
    elif gem_type == "garnet":
        sides = 8
        ring_defs = [(-0.62, 0.76), (0.12, 1.12), (height * 0.42, 1.01),
                     (height * 0.69, 0.80)]
    elif gem_type == "tourmaline":
        sides = 9
        ring_defs = [(-0.72, 0.77), (0.04, 1.06), (height * 0.24, 1.02),
                     (height * 0.70, 0.96)]
    else:
        ring_defs = [(-0.64, 0.78), (0.08, 1.10), (height * 0.34, 1.02),
                     (height * 0.63, 0.88)]

    if style in ("cut", "tablet"):
        ring_defs += [(height * 0.82, 0.67), (height, 0.46)]
    else:
        ring_defs += [(height * rng.uniform(0.76, 0.82), rng.uniform(0.61, 0.72))]

    wildness = {
        "emerald": 0.09, "aquamarine": 0.10, "ruby": 0.15,
        "garnet": 0.13, "tourmaline": 0.10, "amethyst": 0.15,
        "citrine": 0.14, "smoky": 0.17, "quartz": 0.14,
        "rose": 0.18,
    }.get(gem_type, 0.13)
    jitter = [rng.uniform(1.0 - wildness, 1.0 + wildness) for _ in range(sides)]
    phase = rng.uniform(-0.22, 0.22)
    layer_twist = rng.uniform(-0.14, 0.14)
    drift_x = rng.uniform(-tangential * 0.11, tangential * 0.11)
    drift_y = rng.uniform(-radial * 0.10, radial * 0.10)
    verts = []
    for layer_index, (z, scale) in enumerate(ring_defs):
        z_ratio = max(0.0, z / max(height, 0.001))
        layer_scale = scale * rng.uniform(0.955, 1.045)
        twist = phase + layer_twist * z_ratio
        for i in range(sides):
            a = 2 * math.pi * i / sides + twist
            chip = rng.uniform(0.965, 1.035)
            x = (math.cos(a) * tangential * layer_scale * jitter[i] * chip +
                 lean[0] * z_ratio + drift_x * z_ratio)
            y = (math.sin(a) * radial * layer_scale * jitter[i] * chip +
                 lean[1] * z_ratio + drift_y * z_ratio)
            z_chip = z + (rng.uniform(-0.045, 0.045) * height if layer_index > 0 else 0.0)
            verts.append((x, y, z_chip))

    faces = []
    rings = len(ring_defs)
    for layer in range(rings - 1):
        for i in range(sides):
            j = (i + 1) % sides
            faces.append((layer * sides + i, layer * sides + j,
                          (layer + 1) * sides + j, (layer + 1) * sides + i))
    faces.append(tuple(reversed(range(sides))))
    if style in ("cut", "tablet"):
        top_start = (rings - 1) * sides
        faces.append(tuple(top_start + i for i in range(sides)))
    else:
        # Two unequal terminal peaks form a chipped mineral ridge instead of a
        # perfect manufactured cone. Transition quads close the ridge cleanly.
        apex_a = len(verts)
        apex_b = apex_a + 1
        verts.append((-tangential * 0.16 + lean[0], radial * 0.06 + lean[1], height))
        verts.append((tangential * 0.22 + lean[0] * 0.86,
                      -radial * 0.10 + lean[1] * 0.90, height * 0.84))
        top_start = (rings - 1) * sides
        split = max(2, sides // 2)
        for i in range(sides):
            j = (i + 1) % sides
            ai = apex_a if i < split else apex_b
            aj = apex_a if j < split else apex_b
            if ai == aj:
                faces.append((top_start + i, top_start + j, ai))
            else:
                faces.append((top_start + i, top_start + j, aj, ai))

    mesh = bpy.data.meshes.new(name + "_mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler[2] = rotation
    for mat in GEM_MATS[gem_type]:
        obj.data.materials.append(mat)
    for idx, poly in enumerate(obj.data.polygons):
        poly.material_index = rng.randrange(3)
        poly.use_smooth = False
    add_bevel(obj, 0.016, 1)
    obj["gem_type"] = gem_type
    obj["replaceable_insert"] = True
    return obj


def elliptic_mount_piece(name, location, radial, tangential, depth, rotation,
                         material, collection, bevel=0.16, vertices=12):
    return cylinder(
        name, 1.0, depth, location, material, vertices=vertices, bevel=bevel,
        collection=collection, rotation=(0, 0, rotation),
        scale=(tangential, radial, 1), smooth=False)


def local_to_world(center, rotation, local_x, local_y):
    c, s = math.cos(rotation), math.sin(rotation)
    return (center[0] + c * local_x - s * local_y,
            center[1] + s * local_x + c * local_y)


def gem_mount(face, index, center, floor_z, radial, tangential, height,
              gem_type, style, rotation, sides=7, lean=(0.0, 0.0), collection=COL_INT):
    prefix = f"{face}{index}_{gem_type.title()}"
    elliptic_mount_piece(
        prefix + "_HiddenFlaredRoot", (center[0], center[1], floor_z - 0.50),
        radial * 1.27, tangential * 1.20, 1.65, rotation,
        MAT["socket"], collection, bevel=0.18)
    # Flush dark contour sockets make the stones read as embedded structural
    # inserts. Gold is limited to the four small retention prongs.
    elliptic_mount_piece(
        prefix + "_ContourBezel", (center[0], center[1], floor_z + 0.08),
        radial * 1.19, tangential * 1.12, 0.50, rotation,
        MAT["plate_edge"], collection, bevel=0.13)
    elliptic_mount_piece(
        prefix + "_DarkInset", (center[0], center[1], floor_z + 0.31),
        radial * 1.02, tangential * 0.96, 0.32, rotation,
        MAT["socket"], collection, bevel=0.08)

    root_z = floor_z + 0.34
    if style == "cluster":
        crystal_mesh(prefix + "_Main", (center[0], center[1], root_z),
                     radial * 0.78, tangential * 0.52, height, max(6, sides),
                     rotation, gem_type, "point", lean, collection)
        satellites = [
            (-tangential * 0.43, radial * 0.22, 0.58, 0.66, -0.18),
            (tangential * 0.42, -radial * 0.18, 0.54, 0.73, 0.16),
        ]
        for sidx, (lx, ly, sr, sh, da) in enumerate(satellites, 1):
            wx, wy = local_to_world(center, rotation, lx, ly)
            crystal_mesh(prefix + f"_Satellite{sidx}", (wx, wy, root_z),
                         radial * sr, tangential * 0.30,
                         height * sh, 6, rotation + da, gem_type, "point",
                         (lean[0] * 0.6, lean[1] * 0.6), collection)
    else:
        crystal_mesh(prefix + "_Stone", (center[0], center[1], root_z),
                     radial, tangential, height, sides, rotation,
                     gem_type, style, lean, collection)

    # Four small mechanical prongs visually tie the insert into the bezel.
    for pidx, (lx, ly) in enumerate(((tangential * 0.88, 0), (-tangential * 0.88, 0),
                                     (0, radial * 0.92), (0, -radial * 0.92)), 1):
        wx, wy = local_to_world(center, rotation, lx, ly)
        uv_sphere(prefix + f"_Prong{pidx}", 0.30, (wx, wy, floor_z + 0.58),
                  MAT["gold"], collection, scale=(1.0, 1.0, 1.45))


def polar_center(origin, radius, angle_deg):
    a = math.radians(angle_deg)
    return (origin[0] + radius * math.cos(a), origin[1] + radius * math.sin(a)), a


def capsule_recess(name, center, floor_z, rotation, length, width, collection):
    elliptic_mount_piece(name + "_Opening", (center[0], center[1], floor_z + 0.08),
                         width / 2, length / 2, 0.34, rotation,
                         MAT["hole"], collection, bevel=0.22, vertices=20)
    # Fine machined lip around each opening.
    elliptic_mount_piece(name + "_Lip", (center[0], center[1], floor_z - 0.03),
                         width * 0.60, length * 0.57, 0.17, rotation,
                         MAT["plate_edge"], collection, bevel=0.10, vertices=20)
    elliptic_mount_piece(name + "_OpeningTop", (center[0], center[1], floor_z + 0.11),
                         width * 0.48, length * 0.49, 0.20, rotation,
                         MAT["hole"], collection, bevel=0.08, vertices=20)


def open_half(name, origin, is_lower):
    x, y = origin
    irregular_disc(name + "_GeodeShell", 31.5, 5.2, (x, y, 2.6),
                   MAT["geode"], COL_INT, segments=72, radial_noise=0.018,
                   top_noise=0.08, seed=30 if is_lower else 31, bevel=0.48)
    face = cylinder(name + "_TitaniumFace", 28.2, 0.82, (x, y, 5.05),
                    MAT["plate"], vertices=128, bevel=0.26, collection=COL_INT)
    annulus(name + "_RaisedRim", 27.9, 31.2, 5.25, 7.05, origin,
            MAT["plate_edge"], COL_INT, segments=112)
    annulus(name + "_GoldCompressionLine", 30.15, 30.48, 6.34, 6.62, origin,
            MAT["gold_dark"], COL_INT, segments=112)
    if is_lower:
        for i, (r, a_deg, rot_offset) in enumerate((
            (14.4, 8, 0.35), (15.7, 79, -0.18), (14.8, 151, 0.22),
            (15.5, 225, -0.32), (14.2, 300, 0.12)), 1):
            c, a = polar_center(origin, r, a_deg)
            capsule_recess(f"DropHole_{i}", c, 5.48, a + math.pi / 2 + rot_offset,
                           6.6, 2.8, COL_INT)
        cylinder(name + "_AlignmentBoss", 2.65, 2.15, (x, y, 6.40),
                 MAT["silver"], vertices=64, bevel=0.32, collection=COL_INT)
        cylinder(name + "_MagnetCore", 1.28, 0.24, (x, y, 7.52),
                 MAT["obsidian"], vertices=48, bevel=0.10, collection=COL_INT)
    else:
        cylinder(name + "_MagneticSocket", 3.25, 0.32, (x, y, 5.51),
                 MAT["socket"], vertices=64, bevel=0.14, collection=COL_INT)
        annulus(name + "_SocketRing", 2.25, 3.10, 5.56, 5.78, origin,
                MAT["gold_dark"], COL_INT, segments=64)
    return face


# Interior: two open halves. The lid uses a broken middle lane. The lower half
# uses inner and outer lanes. Their radial envelopes cannot intersect.
LID_ORIGIN = (-36.0, -38.0)
LOWER_ORIGIN = (36.0, -38.0)
FLOOR_Z = 5.48
open_half("FaceA_Lid", LID_ORIGIN, False)
open_half("FaceB_Lower", LOWER_ORIGIN, True)


LID_SPECS = [
    # radius, angle, radial extent, tangential extent, height, gem, style, sides, skew, lean
    (17.0, 12, 1.88, 4.55, 7.4, "emerald", "cut", 7, 0.10, (0.30, 0.18)),
    (16.6, 76, 2.00, 4.45, 9.0, "amethyst", "cluster", 7, -0.12, (0.42, -0.26)),
    (17.3, 143, 1.78, 4.85, 8.6, "ruby", "point", 6, 0.16, (-0.26, 0.42)),
    (16.8, 210, 1.92, 4.10, 8.2, "smoky", "point", 7, -0.20, (0.58, 0.15)),
    (17.2, 276, 1.75, 4.25, 9.2, "tourmaline", "cluster", 6, 0.12, (-0.22, 0.48)),
    (16.7, 332, 1.88, 4.15, 8.5, "quartz", "cluster", 7, -0.08, (0.42, -0.22)),
]

LOWER_INNER_SPECS = [
    (7.1, 28, 1.60, 3.15, 7.9, "aquamarine", "point", 7, 0.15, (0.28, 0.24)),
    (6.8, 157, 1.68, 3.35, 8.5, "ruby", "cut", 7, -0.13, (-0.30, 0.28)),
    (7.2, 273, 1.62, 3.25, 8.2, "citrine", "cluster", 6, 0.10, (0.30, -0.24)),
]

LOWER_OUTER_SPECS = [
    (24.2, 62, 1.48, 4.15, 8.7, "emerald", "point", 7, 0.13, (0.48, 0.18)),
    (24.0, 153, 1.52, 4.05, 8.1, "garnet", "cut", 7, -0.16, (-0.26, 0.34)),
    (24.3, 239, 1.46, 4.20, 9.0, "amethyst", "cluster", 6, 0.11, (0.38, -0.28)),
    (24.1, 334, 1.50, 4.00, 8.4, "rose", "point", 7, -0.10, (-0.36, 0.26)),
]


def install_specs(face, origin, specs):
    for idx, spec in enumerate(specs, 1):
        r, angle_deg, radial, tangent, height, gem, style, sides, skew, lean = spec
        center, angle = polar_center(origin, r, angle_deg)
        rotation = angle - math.pi / 2 + skew
        gem_mount(face, idx, center, FLOOR_Z, radial, tangent, height,
                  gem, style, rotation, sides=sides, lean=lean, collection=COL_INT)


install_specs("A", LID_ORIGIN, LID_SPECS)
install_specs("Bi", LOWER_ORIGIN, LOWER_INNER_SPECS)
install_specs("Bo", LOWER_ORIGIN, LOWER_OUTER_SPECS)


# Thin guides live in a separate collection and are hidden by default.
for name, origin, radius, mat in (
    ("Lid_middle_path", LID_ORIGIN, 16.9, MAT["guide_a"]),
    ("Lower_inner_path", LOWER_ORIGIN, 7.0, MAT["guide_b"]),
    ("Lower_outer_path", LOWER_ORIGIN, 24.1, MAT["guide_b"]),
):
    annulus(name, radius - 0.12, radius + 0.12, 5.70, 5.82, origin,
            mat, COL_GUIDES, segments=96)
COL_GUIDES.hide_render = True
COL_GUIDES.hide_viewport = True


def miniature_surface_crystal(name, x, y, z, gem, height, rotation, scale=1.0):
    return crystal_mesh(name, (x, y, z), 1.05 * scale, 1.00 * scale,
                        height, 6, rotation, gem, "point",
                        (0.12, -0.08), COL_EXT)


def geode_exterior(origin):
    x, y = origin
    irregular_disc("GEODE_lower_shell", 31.7, 7.0, (x, y, 3.5),
                   MAT["geode"], COL_EXT, segments=72, radial_noise=0.025,
                   top_noise=0.12, seed=101, bevel=0.55)
    irregular_disc("GEODE_lid_shell", 31.7, 7.8, (x, y, 11.0),
                   MAT["geode"], COL_EXT, segments=72, radial_noise=0.027,
                   top_noise=0.18, seed=102, bevel=0.55)
    annulus("GEODE_gold_seam", 30.9, 31.55, 7.02, 7.35, origin,
            MAT["gold_dark"], COL_EXT, segments=96)
    path_local = [(-22, -2), (-16, 0), (-10, -1.6), (-4, 1.0),
                  (2, 0.2), (8, 3.2), (14, 2.0), (21, 5.2)]
    pts = [(x + px, y + py) for px, py in path_local]
    ribbon("GEODE_rough_fissure", pts, 10.5, 15.15, MAT["obsidian"], COL_EXT, 0.26)
    ribbon("GEODE_gold_fissure_edge", pts, 8.2, 15.30, MAT["gold_dark"], COL_EXT, 0.17)
    ribbon("GEODE_crystal_cavity", pts, 6.6, 15.42, MAT["plum"], COL_EXT, 0.15)
    mini_gems = []  # superseded by the asymmetric cavity cluster below
    for i, gem in enumerate(mini_gems):
        t = i / (len(mini_gems) - 1)
        px = -20 + 40 * t
        py = 1.5 + 2.4 * math.sin(t * math.pi * 2.1) + random.uniform(-1.0, 1.0)
        miniature_surface_crystal(
            f"GEODE_surface_crystal_{i+1}_{gem}", x + px, y + py,
            15.50, gem, random.uniform(3.8, 7.6),
            random.uniform(-0.5, 0.5), random.uniform(1.00, 1.62))

    # The hero geode feature is an asymmetric mineral cavity, not a neat row
    # of decorative spikes. Layered stone/gold/plum beds create the cross-
    # section, and an incomplete ring of mixed raw crystals grows from it.
    cavity_center = (x - 3.5, y + 0.8)
    elliptic_mount_piece("GEODE_cavity_rock_bed", (cavity_center[0], cavity_center[1], 15.36),
                         13.8, 20.0, 0.62, math.radians(-8),
                         MAT["obsidian"], COL_EXT, bevel=0.45, vertices=22)
    elliptic_mount_piece("GEODE_cavity_gold_band", (cavity_center[0], cavity_center[1], 15.70),
                         11.9, 17.8, 0.38, math.radians(-8),
                         MAT["gold_dark"], COL_EXT, bevel=0.30, vertices=22)
    elliptic_mount_piece("GEODE_cavity_core", (cavity_center[0], cavity_center[1], 15.94),
                         10.2, 15.8, 0.34, math.radians(-8),
                         MAT["plum"], COL_EXT, bevel=0.25, vertices=22)
    geode_palette = ["amethyst", "quartz", "smoky", "amethyst", "emerald",
                     "quartz", "amethyst", "ruby", "amethyst", "quartz", "citrine"]
    ring_angles = [-166, -137, -105, -71, -34, 3, 43, 87, 132, 169, 207]
    for ci, (gem, deg) in enumerate(zip(geode_palette, ring_angles), 1):
        a = math.radians(deg - 8)
        rx = 14.6 + random.uniform(-1.3, 1.0)
        ry = 9.5 + random.uniform(-0.9, 0.9)
        gx = cavity_center[0] + rx * math.cos(a)
        gy = cavity_center[1] + ry * math.sin(a)
        miniature_surface_crystal(
            f"GEODE_cavity_crystal_{ci}_{gem}", gx, gy, 16.05, gem,
            random.uniform(4.8, 8.8), a + math.pi / 2 + random.uniform(-0.42, 0.42),
            random.uniform(1.10, 1.72))


def carve_crater(target, name, location, radius, scale_xy):
    # True concave impact geometry, not a decorative circle laid on the lid.
    bpy.context.view_layer.objects.active = target
    target.select_set(True)
    for existing in list(target.modifiers):
        bpy.ops.object.modifier_apply(modifier=existing.name)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16,
        radius=radius, location=location)
    cutter = bpy.context.object
    cutter.name = name + "_cutter"
    cutter.scale = (scale_xy[0], scale_xy[1], 0.72)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    mod = target.modifiers.new(name, "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.solver = "EXACT"
    mod.object = cutter
    bpy.context.view_layer.objects.active = target
    target.select_set(True)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def meteorite_exterior(origin):
    x, y = origin
    irregular_disc("METEORITE_lower_shell", 31.8, 7.1, (x, y, 3.55),
                   MAT["meteor"], COL_EXT, segments=20, radial_noise=0.042,
                   top_noise=0.17, seed=201, bevel=0.70)
    meteor_lid = irregular_disc("METEORITE_lid_shell", 31.8, 7.8, (x, y, 11.0),
                   MAT["meteor"], COL_EXT, segments=22, radial_noise=0.047,
                   top_noise=0.24, seed=202, bevel=0.72)
    for ci, (dx, dy, radius, sx, sy) in enumerate((
        (-12, -6, 5.9, 1.05, 0.82), (11, 7, 4.7, 1.12, 0.76),
        (4, -13, 3.4, 0.95, 0.78), (-4, 12, 2.9, 1.08, 0.83)), 1):
        carve_crater(meteor_lid, f"METEORITE_true_crater_{ci}",
                     (x + dx, y + dy, 18.2), radius, (sx, sy))
    annulus("METEORITE_dark_seam", 30.8, 31.5, 7.05, 7.38, origin,
            MAT["obsidian"], COL_EXT, segments=42)
    craters = [(-12, -6, 5.4, 1.0), (11, 7, 4.3, 0.8),
               (4, -13, 2.9, 0.65), (-4, 12, 2.4, 0.55), (17, -5, 1.8, 0.42)]
    for i, (dx, dy, rr, tube) in enumerate(craters, 1):
        cylinder(f"METEORITE_crater_depth_{i}", rr * 0.78, 0.28,
                 (x + dx, y + dy, 15.05), MAT["hole"], vertices=32,
                 bevel=0.18, collection=COL_EXT, smooth=True)
        bpy.ops.mesh.primitive_torus_add(
            major_radius=rr, minor_radius=tube, major_segments=40,
            minor_segments=10, location=(x + dx, y + dy, 15.30))
        tor = bpy.context.object
        tor.name = f"METEORITE_crater_rim_{i}"
        tor.scale.y = 0.78 + 0.10 * (i % 2)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        tor.data.materials.append(MAT["meteor"])
        move_to_collection(tor, COL_EXT)
    fractures = [
        [(-25, -14), (-12, -8), (-2, -9), (7, -3)],
        [(-18, 17), (-9, 9), (-2, 4), (3, -5)],
        [(22, 14), (15, 8), (10, 2), (4, -2)],
    ]
    for i, line in enumerate(fractures, 1):
        curve_line(f"METEORITE_fracture_{i}",
                   [(x + px, y + py, 15.48) for px, py in line],
                   MAT["gold_dark"] if i == 2 else MAT["hole"],
                   COL_EXT, bevel_depth=0.22 if i == 2 else 0.15)


def monolith_exterior(origin):
    x, y = origin
    cylinder("MONOLITH_lower_octagon", 32.0, 7.0, (x, y, 3.5),
             MAT["obsidian"], vertices=8, bevel=1.10, collection=COL_EXT, smooth=False,
             rotation=(0, 0, math.radians(22.5)))
    cylinder("MONOLITH_lid_octagon", 32.0, 7.8, (x, y, 11.0),
             MAT["obsidian"], vertices=8, bevel=1.10, collection=COL_EXT, smooth=False,
             rotation=(0, 0, math.radians(22.5)))
    for i in range(8):
        a = math.radians(22.5 + i * 45)
        cube(f"MONOLITH_vertical_grip_{i+1}", (5.0, 0.85, 9.4),
             (x + 29.6 * math.cos(a), y + 29.6 * math.sin(a), 8.2),
             MAT["gold_dark"], COL_EXT, rotation=(0, 0, a + math.pi / 2), bevel=0.18)
    annulus("MONOLITH_gold_seam", 30.7, 31.55, 7.03, 7.36, origin,
            MAT["gold"], COL_EXT, segments=8)
    cylinder("MONOLITH_top_step", 26.5, 0.72, (x, y, 15.20),
             MAT["plate"], vertices=8, bevel=0.55, collection=COL_EXT,
             rotation=(0, 0, math.radians(22.5)), smooth=False)
    cylinder("MONOLITH_inner_step", 18.5, 0.52, (x, y, 15.68),
             MAT["obsidian"], vertices=8, bevel=0.42, collection=COL_EXT,
             rotation=(0, 0, math.radians(22.5)), smooth=False)
    # A recessed emerald monolith is decorative but low enough to remain pocketable.
    elliptic_mount_piece("MONOLITH_emerald_inlay_bezel", (x, y, 16.02),
                         4.8, 12.0, 0.38, math.radians(18),
                         MAT["gold"], COL_EXT, bevel=0.28, vertices=8)
    crystal_mesh("MONOLITH_emerald_inlay", (x, y, 16.18),
                 3.8, 10.8, 1.35, 8, math.radians(18),
                 "emerald", "tablet", (0, 0), COL_EXT)
    angular_paths = [
        [(-25, -9), (-14, -4), (-8, 2), (-3, 5)],
        [(24, 10), (15, 5), (9, -1), (4, -4)],
    ]
    for i, line in enumerate(angular_paths, 1):
        curve_line(f"MONOLITH_gold_channel_{i}",
                   [(x + px, y + py, 15.75) for px, py in line],
                   MAT["gold_dark"], COL_EXT, bevel_depth=0.28)


# Three distinct products using one internal cartridge architecture.
geode_exterior((-74.0, 44.0))
meteorite_exterior((0.0, 44.0))
monolith_exterior((74.0, 44.0))


# Ground and lighting.
cylinder("Exterior_plinth_left", 35.0, 0.7, (-74, 44, -0.35),
         MAT["mat"], vertices=96, bevel=0.4, collection=COL_ENV)
cylinder("Exterior_plinth_middle", 35.0, 0.7, (0, 44, -0.35),
         MAT["mat"], vertices=96, bevel=0.4, collection=COL_ENV)
cylinder("Exterior_plinth_right", 35.0, 0.7, (74, 44, -0.35),
         MAT["mat"], vertices=96, bevel=0.4, collection=COL_ENV)
cube("BlackDisplayMat", (270, 170, 1.6), (0, 5, -0.80),
     MAT["mat"], COL_ENV, bevel=6.5)
cube("StudioFloor", (380, 300, 1.0), (0, 15, -1.70),
     MAT["ground"], COL_ENV, bevel=0)


def add_area_light(name, location, energy, size, color):
    data = bpy.data.lights.new(name, type="AREA")
    # Geometry is authored numerically in millimetres, so Cycles sees a scene
    # roughly 1000x larger than a conventional metre-scale product setup.
    data.energy = energy * 360.0
    data.shape = "DISK"
    data.size = size
    data.color = color
    obj = bpy.data.objects.new(name, data)
    obj.location = location
    COL_ENV.objects.link(obj)
    return obj


def look_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


key = add_area_light("Key softbox", (-70, -75, 125), 1450, 70, (1.0, 0.82, 0.67))
look_at(key, (0, 0, 6))
fill = add_area_light("Fill softbox", (90, -25, 85), 1050, 55, (0.55, 0.72, 1.0))
look_at(fill, (0, 0, 7))
rim = add_area_light("Gem rim light", (0, 95, 100), 1750, 50, (0.62, 0.82, 1.0))
look_at(rim, (0, 0, 10))
top = add_area_light("Top sparkle", (0, 0, 155), 1250, 42, (1.0, 0.93, 0.80))
look_at(top, (0, 0, 0))


camera_data = bpy.data.cameras.new("Product camera")
camera = bpy.data.objects.new("Product camera", camera_data)
COL_ENV.objects.link(camera)
scene.camera = camera
camera_data.lens = 58


# Pack the six original concept renders into the .blend for direct reference.
reference_dir = os.path.join(
    r"C:\Users\Faris\.codex\generated_images",
    "019f82e9-e641-7ad2-85b9-4af257ec1037")
if os.path.isdir(reference_dir):
    ref_files = sorted(
        os.path.join(reference_dir, f) for f in os.listdir(reference_dir)
        if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp")))
    for i, path in enumerate(ref_files, 1):
        try:
            img = bpy.data.images.load(path, check_existing=True)
            img.name = f"APPROVED_REFERENCE_{i:02d}"
            img.pack()
            scene[f"approved_reference_{i:02d}"] = os.path.basename(path)
        except Exception as exc:
            print("Reference pack warning:", path, exc)


def radial_bounds(specs, profile_factor=1.35):
    # Includes the radial projection of each tangentially elongated footprint
    # at its deliberate mounting skew, plus irregular facet growth allowance.
    half_extents = []
    for s in specs:
        radial, tangent, skew = s[2], s[3], s[8]
        projected = math.sqrt((radial * math.cos(skew)) ** 2 +
                              (tangent * math.sin(skew)) ** 2)
        half_extents.append(projected * profile_factor)
    inner = min(s[0] - half for s, half in zip(specs, half_extents))
    outer = max(s[0] + half for s, half in zip(specs, half_extents))
    return inner, outer


lid_band = radial_bounds(LID_SPECS)
inner_band = radial_bounds(LOWER_INNER_SPECS)
outer_band = radial_bounds(LOWER_OUTER_SPECS)
lane_clearances = {
    "lower_inner_to_lid": lid_band[0] - inner_band[1],
    "lid_to_lower_outer": outer_band[0] - lid_band[1],
}
minimum_lane_clearance = min(lane_clearances.values())
required_clearance = 1.5
floor_to_floor_gap = 12.0
lid_max_height = max(s[4] for s in LID_SPECS) + 0.40
lower_max_height = max(s[4] for s in LOWER_INNER_SPECS + LOWER_OUTER_SPECS) + 0.40

report = {
    "status": "PASS" if minimum_lane_clearance >= required_clearance else "FAIL",
    "model": "Gemstone Grinder V2.1 mineral-specific showcase",
    "units": "millimetres",
    "shared_core": {
        "outer_diameter": 63.0,
        "active_face_diameter": 56.4,
        "floor_to_floor_gap": floor_to_floor_gap,
        "required_lane_clearance": required_clearance,
    },
    "radial_envelopes": {
        "lid_middle_band": {"inner": lid_band[0], "outer": lid_band[1]},
        "lower_inner_band": {"inner": inner_band[0], "outer": inner_band[1]},
        "lower_outer_band": {"inner": outer_band[0], "outer": outer_band[1]},
    },
    "lane_clearances": lane_clearances,
    "minimum_lane_clearance": minimum_lane_clearance,
    "maximum_axial_overlap": lid_max_height + lower_max_height - floor_to_floor_gap,
    "exterior_variants": ["Geode", "Meteorite", "Monolith"],
    "notes": [
        "Oriented radial envelopes include tangential projection, mounting skew, and irregular growth allowance.",
        "Tangentially elongated gems create larger visual cutters without consuming radial clearance.",
        "Physical prototypes remain necessary for torque, herb flow, resin fouling, mount fatigue, and gemstone fracture.",
    ],
}
with open(os.path.join(ROOT, "grinder_v2_report.json"), "w", encoding="utf-8") as fp:
    json.dump(report, fp, indent=2)
print(json.dumps(report, indent=2))


# Render configuration: Cycles CPU avoids the GPU shader failure encountered in V1.
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 20
scene.cycles.use_denoising = True
scene.cycles.preview_samples = 8
scene.render.image_settings.color_mode = "RGBA"
scene.world.use_nodes = True
world_bg = scene.world.node_tree.nodes.get("Background")
world_bg.inputs["Color"].default_value = (0.004, 0.007, 0.012, 1.0)
world_bg.inputs["Strength"].default_value = 0.16
scene.view_settings.exposure = -0.62
scene.render.resolution_x = 1200
scene.render.resolution_y = 760
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False
scene.display.shading.light = "STUDIO"
scene.display.shading.studio_light = "paint.sl"
scene.display.shading.color_type = "MATERIAL"
scene.display.shading.show_shadows = True
scene.display.shading.show_cavity = True
scene.display.shading.cavity_type = "WORLD"
scene.display.shading.curvature_ridge_factor = 1.55
scene.display.shading.curvature_valley_factor = 1.20
scene.display.shading.show_specular_highlight = True
scene.display.shading.background_type = "VIEWPORT"
scene.display.shading.background_color = (0.014, 0.019, 0.027)
scene.view_settings.look = "AgX - Medium High Contrast"


def render_view(path, camera_location, target, lens, show_ext, show_int, resolution=(1200, 760)):
    COL_EXT.hide_render = not show_ext
    COL_INT.hide_render = not show_int
    # Exterior plinths are hidden in the internal view to keep focus on the two faces.
    for obj in COL_ENV.objects:
        if obj.name.startswith("Exterior_plinth"):
            obj.hide_render = not show_ext
    camera.location = camera_location
    camera.data.lens = lens
    look_at(camera, target)
    scene.render.resolution_x, scene.render.resolution_y = resolution
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


render_view(
    os.path.join(OUT, "v2_exterior_collection.png"),
    (0, -250, 185), (0, 44, 8.5), 48, True, False, (1320, 760))
render_view(
    os.path.join(OUT, "v2_internal_open.png"),
    (0, -205, 122), (0, -38, 6.2), 52, False, True, (1180, 800))
render_view(
    os.path.join(OUT, "v2_internal_top.png"),
    (0, -38.01, 165), (0, -38, 5.6), 52, False, True, (1180, 720))

# The requested unified display: open mechanism in front, three closed products
# on the back edge of the same black mat.
render_view(
    os.path.join(OUT, "v21_full_display.png"),
    (0, -292, 225), (0, 5, 7.0), 50, True, True, (1440, 900))

# Compact QA views use the established temporary inspection paths.
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 74
render_view(r"C:\tmp\interaction_overlay_thumb.jpg",
    (0, -250, 185), (0, 44, 8.5), 48, True, False, (520, 300))
render_view(r"C:\tmp\open_faces_thumb.jpg",
    (0, -205, 122), (0, -38, 6.2), 52, False, True, (480, 325))
scene.render.image_settings.file_format = "PNG"


# Save opening state focused on the gemstone mechanism; all three exterior
# variants remain one collection toggle away.
COL_EXT.hide_render = False
COL_EXT.hide_viewport = False
COL_INT.hide_render = False
COL_INT.hide_viewport = False
camera.location = (0, -292, 225)
camera.data.lens = 50
look_at(camera, (0, 5, 7.0))
scene.render.resolution_x = 1440
scene.render.resolution_y = 900
scene.render.filepath = os.path.join(OUT, "v21_full_display.png")
scene["revision"] = "V2.1 - mineral-specific unified showcase"

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "gemstone_grinder_collection_v2.blend"))
print("Saved", os.path.join(ROOT, "gemstone_grinder_collection_v2.blend"))
