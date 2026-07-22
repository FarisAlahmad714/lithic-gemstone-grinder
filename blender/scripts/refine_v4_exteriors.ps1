$ErrorActionPreference = 'Stop'

$source = 'C:\Users\Faris\gemstone-grinder-blender\build_grinder_v3_reference_matched.py'
$runner = 'C:\Users\Faris\gemstone-grinder-blender\build_grinder_v2.py'
$text = [System.IO.File]::ReadAllText($source).Replace("`r`n", "`n")

function Replace-Required([string]$body, [string]$old, [string]$new, [string]$label) {
    $old = $old.Replace("`r`n", "`n")
    $new = $new.Replace("`r`n", "`n")
    if (-not $body.Contains($old)) {
        throw "Required V4 patch block not found: $label"
    }
    return $body.Replace($old, $new)
}

$text = Replace-Required $text 'OUT = os.path.join(ROOT, "renders_v3")' 'OUT = os.path.join(ROOT, "renders_v4")' 'render directory'
$text = Replace-Required $text 'scene["revision"] = "V3 - direct match to approved C, D, E and sparse gemstone interior"' 'scene["revision"] = "V4 - exterior silhouette refinement against approved C, D and E board"' 'revision label'

$old = @'
D_ROCK = [
    procedural_stone_material("D Meteorite dark", (0.003, 0.004, 0.005), (0.020, 0.024, 0.027), 0.02, 0.92, 4.0),
    procedural_stone_material("D Meteorite mid", (0.006, 0.008, 0.010), (0.033, 0.038, 0.041), 0.02, 0.89, 6.0),
]
'@
$new = @'
D_ROCK = [
    procedural_stone_material("D Meteorite dark", (0.0015, 0.0020, 0.0025), (0.010, 0.013, 0.015), 0.01, 0.95, 3.4),
    procedural_stone_material("D Meteorite mid", (0.0030, 0.0040, 0.0050), (0.019, 0.023, 0.026), 0.01, 0.93, 5.2),
]
D_CRATER = new_flat_material("D Meteorite crater shadow", (0.0010, 0.0013, 0.0016), 0.0, 0.97)
'@
$text = Replace-Required $text $old $new 'meteorite materials'

$old = @'
    faceted_dome(
        "C_GEODE_faceted_dome", origin,
        [(31.0, 7.18), (31.4, 9.3), (28.7, 12.1), (23.0, 15.0), (13.5, 17.2)],
        12, C_FACETS, 302, radial_jitter=0.035, z_jitter=0.34,
        smooth=False, apex_offset=(-2.2, 1.4))


def carve_impact(target, name, location, radius, scale=(1.0, 1.0, 0.72)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=14, radius=radius, location=location)
    cutter = bpy.context.object
    cutter.name = name + "_cutter"
    cutter.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
'@
$new = @'
    faceted_dome(
        "C_GEODE_faceted_dome", origin,
        [(31.0, 7.18), (30.9, 10.0), (26.0, 14.1), (15.2, 17.2)],
        10, C_FACETS, 302, radial_jitter=0.052, z_jitter=0.42,
        smooth=False, apex_offset=(-2.4, 1.5))


def meteorite_boulder_lid(name, origin, materials, seed=402, segments=24):
    """Low, asymmetric boulder crown matching the approved Meteorite silhouette."""
    rng = random.Random(seed)
    ox, oy = origin
    phases = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(5)]
    rings = [
        # radius, mean z, outline noise, height noise, xy drift
        (31.0, 7.18, 0.072, 0.10, (0.0, 0.0)),
        (32.0, 9.35, 0.092, 0.38, (-0.7, 0.2)),
        (28.2, 12.55, 0.105, 0.58, (-1.4, 0.8)),
        (20.0, 14.65, 0.115, 0.70, (-2.2, 1.2)),
        (10.2, 15.35, 0.125, 0.72, (-2.8, 1.0)),
    ]
    verts = []
    starts = []
    for ring_i, (base_r, base_z, radial_noise, height_noise, drift) in enumerate(rings):
        starts.append(len(verts))
        offset = (ring_i % 2) * math.pi / segments
        for i in range(segments):
            a = 2.0 * math.pi * i / segments + offset
            broad = (0.52 * math.sin(2.0 * a + phases[0]) +
                     0.27 * math.sin(3.0 * a + phases[1]) +
                     0.15 * math.sin(5.0 * a + phases[2]) +
                     0.06 * math.sin(9.0 * a + phases[3]))
            local = rng.uniform(-0.16, 0.16)
            radius = base_r * (1.0 + radial_noise * (broad + local))
            broken_plane = (0.54 * math.sin(2.0 * a + phases[2]) +
                            0.31 * math.sin(4.0 * a + phases[4]) +
                            rng.uniform(-0.28, 0.28))
            z = base_z + height_noise * broken_plane
            verts.append((ox + drift[0] + radius * math.cos(a),
                          oy + drift[1] + radius * math.sin(a), z))

    crown = len(verts)
    verts.append((ox - 3.4, oy + 0.6, 15.25))
    bottom = len(verts)
    verts.append((ox, oy, 7.18))
    faces = []
    for i in range(segments):
        j = (i + 1) % segments
        faces.append((bottom, starts[0] + j, starts[0] + i))
    for ring_i in range(len(rings) - 1):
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
'@
$text = Replace-Required $text $old $new 'C facets and meteorite boulder function'

$start = $text.IndexOf('def build_d_meteorite(origin):')
$finish = $text.IndexOf("`ndef build_e_monolith(origin):", $start)
if ($start -lt 0 -or $finish -lt 0) { throw 'Meteorite function boundaries not found' }
$newMeteorite = @'
def build_d_meteorite(origin):
    # Reference D is a low, asymmetric boulder rather than a rounded dome.
    lower = irregular_disc("D_METEORITE_lower", 30.7, 7.0,
                           (origin[0], origin[1], 3.5), D_ROCK[0], COL_EXT,
                           segments=24, radial_noise=0.095, top_noise=0.34,
                           seed=401, bevel=0.62)
    for p in lower.data.polygons:
        p.use_smooth = True
    dark_seam("D_METEORITE_seam", origin, 31.1, 7.03, 24)
    lid = meteorite_boulder_lid("D_METEORITE_eroded_lid", origin, D_ROCK)
    lid.data.materials.append(D_CRATER)
    ox, oy = origin
    impacts = [
        # dx, dy, cutter centre z, radius, elliptical scale, rotation
        (-11.8, -7.5, 16.45, 4.35, (1.12, 0.86, 0.72), -0.35),
        (7.8, -8.8, 16.35, 3.75, (0.92, 1.15, 0.72), 0.42),
        (-16.0, 6.5, 16.05, 3.35, (1.08, 0.82, 0.70), 0.18),
        (3.0, 7.6, 16.55, 2.75, (1.10, 0.86, 0.68), -0.58),
        (17.2, 2.0, 15.15, 2.65, (0.88, 1.12, 0.66), 0.30),
        (-23.0, -0.8, 13.85, 2.20, (1.05, 0.82, 0.64), -0.22),
        (10.8, 10.5, 15.55, 1.85, (1.00, 0.88, 0.64), 0.55),
    ]
    for i, (dx, dy, z, radius, scale, rotation) in enumerate(impacts, 1):
        carve_impact(lid, f"D_METEORITE_impact_{i}",
                     (ox + dx, oy + dy, z), radius, scale, rotation)
    for p in lid.data.polygons:
        p.use_smooth = True

'@
$text = $text.Substring(0, $start) + $newMeteorite.Replace("`r`n", "`n") + $text.Substring($finish + 1)

$old = @'
    low_poly_body("E_MONOLITH_base", origin, 31.6, 3.8, 1.9, 10, E_MONOLITH, 501, bevel=0.52)
    low_poly_body("E_MONOLITH_lower_step", origin, 30.6, 2.0, 4.8, 10, E_MONOLITH, 502, bevel=0.42)
    dark_seam("E_MONOLITH_lower_reveal", origin, 30.1, 5.95, 10)
    low_poly_body("E_MONOLITH_middle", origin, 29.7, 3.0, 7.4, 10, E_MONOLITH, 503, bevel=0.46)
    dark_seam("E_MONOLITH_lid_reveal", origin, 29.2, 9.02, 10)
    low_poly_body("E_MONOLITH_lid", origin, 28.8, 4.0, 11.1, 10, E_MONOLITH, 504, bevel=0.56)
    low_poly_body("E_MONOLITH_top_plane", origin, 27.0, 0.72, 13.42, 10, E_MONOLITH, 505, bevel=0.30)
'@
$new = @'
    low_poly_body("E_MONOLITH_base", origin, 31.5, 4.35, 2.18, 10, E_MONOLITH, 501, bevel=0.58)
    dark_seam("E_MONOLITH_lower_reveal", origin, 30.9, 4.42, 10)
    low_poly_body("E_MONOLITH_middle", origin, 30.2, 4.05, 6.55, 10, E_MONOLITH, 503, bevel=0.44)
    dark_seam("E_MONOLITH_lid_reveal", origin, 29.7, 8.68, 10)
    low_poly_body("E_MONOLITH_lid", origin, 29.0, 4.70, 11.08, 10, E_MONOLITH, 504, bevel=0.62)
'@
$text = Replace-Required $text $old $new 'Monolith tier proportions'

$text = Replace-Required $text '"model": "V3 direct reference match"' '"model": "V4 exterior silhouette refinement"' 'report model'
$text = $text.Replace('"v3_reference_matched_display.png"', '"v4_reference_matched_display.png"')
$text = $text.Replace('"v3_exteriors_CDE.png"', '"v4_exteriors_CDE.png"')
$text = $text.Replace('"v3_sparse_gemstone_interior.png"', '"v4_sparse_gemstone_interior.png"')
$text = Replace-Required $text 'v3_path = os.path.join(ROOT, "gemstone_grinder_reference_matched_v3.blend")' 'v3_path = os.path.join(ROOT, "gemstone_grinder_reference_matched_v4.blend")' 'blend output'

[System.IO.File]::WriteAllText($source, $text, [System.Text.UTF8Encoding]::new($false))
[System.IO.File]::Copy($source, $runner, $true)

Write-Output 'V4 exterior refinement applied to source and approved runner.'
Write-Output ([System.IO.FileInfo]$source).Length
