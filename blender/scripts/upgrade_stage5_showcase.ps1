$ErrorActionPreference = 'Stop'
$path = 'C:\Users\Faris\gemstone-grinder-blender\build_grinder_v2.py'
$text = [System.IO.File]::ReadAllText($path)

function Replace-Exact([string]$old, [string]$new) {
    if (-not $script:text.Contains($old)) {
        throw "Expected source block was not found: $($old.Substring(0, [Math]::Min(100, $old.Length)))"
    }
    $script:text = $script:text.Replace($old, $new)
}

Replace-Exact @'
MAT["ground"] = principled_material("Studio ground", (0.012, 0.016, 0.022), 0.05, 0.60)
'@ @'
MAT["ground"] = principled_material("Studio ground", (0.012, 0.016, 0.022), 0.05, 0.60)
MAT["mat"] = procedural_stone_material(
    "Black mineral display mat", (0.0015, 0.0020, 0.0030),
    (0.010, 0.013, 0.017), metallic=0.0, roughness=0.93, scale=32.0)
'@

Replace-Exact @'
    # Broad shoulders and several unequal facet tiers keep the cutters closer
    # to raw mineral specimens than conventional conical grinder teeth.
    ring_defs = [(-0.62, 0.78), (0.10, 1.10), (height * 0.34, 1.02),
                 (height * 0.62, 0.88)]
    if style in ("cut", "tablet"):
        ring_defs += [(height * 0.83, 0.69), (height, 0.47)]
    else:
        ring_defs += [(height * 0.79, 0.66)]

    jitter = [rng.uniform(0.88, 1.10) for _ in range(sides)]
    phase = rng.uniform(-0.15, 0.15)
    verts = []
    for z, scale in ring_defs:
        z_ratio = max(0.0, z / max(height, 0.001))
        for i in range(sides):
            a = 2 * math.pi * i / sides + phase
            x = math.cos(a) * tangential * scale * jitter[i] + lean[0] * z_ratio
            y = math.sin(a) * radial * scale * jitter[i] + lean[1] * z_ratio
            verts.append((x, y, z))
'@ @'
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
'@

Replace-Exact '    add_bevel(obj, 0.055, 1)' '    add_bevel(obj, 0.016, 1)'
Replace-Exact '        poly.material_index = (idx + (idx // max(1, sides))) % 3' '        poly.material_index = rng.randrange(3)'

Replace-Exact 'LID_ORIGIN = (-36.0, 0.0)' 'LID_ORIGIN = (-36.0, -38.0)'
Replace-Exact 'LOWER_ORIGIN = (36.0, 0.0)' 'LOWER_ORIGIN = (36.0, -38.0)'

Replace-Exact 'geode_exterior((-74.0, 0.0))' 'geode_exterior((-74.0, 44.0))'
Replace-Exact 'meteorite_exterior((0.0, 0.0))' 'meteorite_exterior((0.0, 44.0))'
Replace-Exact 'monolith_exterior((74.0, 0.0))' 'monolith_exterior((74.0, 44.0))'

Replace-Exact @'
cylinder("Exterior_plinth_left", 35.0, 1.0, (-74, 0, -0.55),
         MAT["ground"], vertices=96, bevel=0.4, collection=COL_ENV)
cylinder("Exterior_plinth_middle", 35.0, 1.0, (0, 0, -0.55),
         MAT["ground"], vertices=96, bevel=0.4, collection=COL_ENV)
cylinder("Exterior_plinth_right", 35.0, 1.0, (74, 0, -0.55),
         MAT["ground"], vertices=96, bevel=0.4, collection=COL_ENV)
cube("StudioFloor", (330, 240, 1.0), (0, 15, -1.2), MAT["ground"], COL_ENV, bevel=0)
'@ @'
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
'@

Replace-Exact '(0, -282, 182), (0, 2, 8.5)' '(0, -250, 185), (0, 44, 8.5)'
Replace-Exact '(0, -172, 122), (0, 0, 6.2)' '(0, -205, 122), (0, -38, 6.2)'
Replace-Exact '(0, -0.01, 165), (0, 0, 5.6)' '(0, -38.01, 165), (0, -38, 5.6)'

Replace-Exact @'
# Compact QA views use the established temporary inspection paths.
'@ @'
# The requested unified display: open mechanism in front, three closed products
# on the back edge of the same black mat.
render_view(
    os.path.join(OUT, "v21_full_display.png"),
    (0, -292, 225), (0, 5, 7.0), 50, True, True, (1440, 900))

# Compact QA views use the established temporary inspection paths.
'@

Replace-Exact @'
def radial_bounds(specs, bezel_factor=1.22):
    inner = min(s[0] - s[2] * bezel_factor for s in specs)
    outer = max(s[0] + s[2] * bezel_factor for s in specs)
    return inner, outer
'@ @'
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
'@

Replace-Exact '    "model": "Gemstone Grinder V2 visual product model",' '    "model": "Gemstone Grinder V2.1 mineral-specific showcase",'
Replace-Exact '        "Radial envelope separation is rotation-independent and conservative.",' '        "Oriented radial envelopes include tangential projection, mounting skew, and irregular growth allowance.",'

Replace-Exact @'
COL_EXT.hide_render = True
COL_EXT.hide_viewport = True
COL_INT.hide_render = False
COL_INT.hide_viewport = False
camera.location = (0, -172, 122)
camera.data.lens = 52
look_at(camera, (0, 0, 6.2))
scene.render.resolution_x = 1180
scene.render.resolution_y = 800
scene.render.filepath = os.path.join(OUT, "v2_internal_open.png")
'@ @'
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
'@

[System.IO.File]::WriteAllText($path, $text, [System.Text.UTF8Encoding]::new($false))
Write-Output 'Applied V2.1 gemstone randomization and unified mat showcase.'
