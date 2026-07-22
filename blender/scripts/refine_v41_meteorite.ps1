$ErrorActionPreference = 'Stop'

$source = 'C:\Users\Faris\gemstone-grinder-blender\build_grinder_v3_reference_matched.py'
$runner = 'C:\Users\Faris\gemstone-grinder-blender\build_grinder_v2.py'
$text = [System.IO.File]::ReadAllText($source).Replace("`r`n", "`n")

function Replace-Required([string]$body, [string]$old, [string]$new, [string]$label) {
    $old = $old.Replace("`r`n", "`n")
    $new = $new.Replace("`r`n", "`n")
    if (-not $body.Contains($old)) { throw "Required V4.1 patch block not found: $label" }
    return $body.Replace($old, $new)
}

$old = @'
D_ROCK = [
    procedural_stone_material("D Meteorite dark", (0.0015, 0.0020, 0.0025), (0.010, 0.013, 0.015), 0.01, 0.95, 3.4),
    procedural_stone_material("D Meteorite mid", (0.0030, 0.0040, 0.0050), (0.019, 0.023, 0.026), 0.01, 0.93, 5.2),
]
D_CRATER = new_flat_material("D Meteorite crater shadow", (0.0010, 0.0013, 0.0016), 0.0, 0.97)
'@
$new = @'
D_ROCK = [
    procedural_stone_material("D Meteorite dark", (0.00035, 0.00050, 0.00065), (0.0035, 0.0045, 0.0055), 0.0, 0.98, 3.0),
    procedural_stone_material("D Meteorite mid", (0.0010, 0.0014, 0.0018), (0.0070, 0.0085, 0.0100), 0.0, 0.96, 4.6),
]
D_CRATER = new_flat_material("D Meteorite crater shadow", (0.00015, 0.00020, 0.00025), 0.0, 1.0)
'@
$text = Replace-Required $text $old $new 'darker stone materials'

$start = $text.IndexOf('def meteorite_boulder_lid(')
$finish = $text.IndexOf("`ndef carve_impact(", $start)
if ($start -lt 0 -or $finish -lt 0) { throw 'Meteorite boulder function boundaries not found' }
$newBoulder = @'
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

'@
$text = $text.Substring(0, $start) + $newBoulder.Replace("`r`n", "`n") + $text.Substring($finish + 1)

$start = $text.IndexOf('def build_d_meteorite(origin):')
$finish = $text.IndexOf("`ndef build_e_monolith(origin):", $start)
if ($start -lt 0 -or $finish -lt 0) { throw 'Meteorite build boundaries not found' }
$newBuild = @'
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

'@
$text = $text.Substring(0, $start) + $newBuild.Replace("`r`n", "`n") + $text.Substring($finish + 1)

$old = @'
render_v3(r"C:\tmp\open_faces_thumb.jpg",
          (0, -302, 232), (0, 4, 8.2), 50, True, True, (520, 325))
'@
$new = @'
render_v3(r"C:\tmp\open_faces_thumb.jpg",
          (0, -250, 198), (0, 44, 9.2), 48, True, False, (640, 370))
'@
$text = Replace-Required $text $old $new 'exterior QA thumbnail'
$text = $text.Replace('scene["revision"] = "V4 - exterior silhouette refinement against approved C, D and E board"', 'scene["revision"] = "V4.1 - meteorite boulder and crater refinement against approved board"')
$text = $text.Replace('"model": "V4 exterior silhouette refinement"', '"model": "V4.1 meteorite-focused exterior refinement"')

[System.IO.File]::WriteAllText($source, $text, [System.Text.UTF8Encoding]::new($false))
[System.IO.File]::Copy($source, $runner, $true)
Write-Output 'V4.1 meteorite refinement applied to source and approved runner.'
