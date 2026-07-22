$ErrorActionPreference = 'Stop'
$path = 'C:\Users\Faris\gemstone-grinder-blender\build_grinder_v2.py'
$text = [System.IO.File]::ReadAllText($path)

function Replace-Exact([string]$old, [string]$new) {
    if (-not $script:text.Contains($old)) {
        throw "Expected source block was not found: $($old.Substring(0, [Math]::Min(90, $old.Length)))"
    }
    $script:text = $script:text.Replace($old, $new)
}

Replace-Exact '    metallic=0.02, roughness=0.80, scale=3.2)' '    metallic=0.02, roughness=0.80, scale=3.2)'
Replace-Exact '    "Geode basalt", (0.018, 0.020, 0.023), (0.125, 0.135, 0.142),' '    "Geode basalt", (0.008, 0.011, 0.014), (0.045, 0.055, 0.065),'
Replace-Exact '    "Meteorite iron", (0.025, 0.030, 0.035), (0.190, 0.205, 0.210),' '    "Meteorite iron", (0.012, 0.016, 0.020), (0.075, 0.090, 0.098),'
Replace-Exact 'MAT["plate"] = principled_material("Black titanium face", (0.035, 0.050, 0.058), 0.82, 0.25, coat=0.22)' 'MAT["plate"] = principled_material("Black titanium face", (0.010, 0.016, 0.022), 0.58, 0.34, coat=0.18)'
Replace-Exact 'MAT["plate_edge"] = principled_material("Machined edge", (0.105, 0.125, 0.135), 0.92, 0.19, coat=0.28)' 'MAT["plate_edge"] = principled_material("Machined edge", (0.032, 0.043, 0.050), 0.76, 0.27, coat=0.22)'
Replace-Exact '    data.energy = energy * 900.0' '    data.energy = energy * 360.0'
Replace-Exact 'scene.view_settings.exposure = -0.45' 'scene.view_settings.exposure = -0.62'

Replace-Exact @'
    else:
        apex_index = len(verts)
        verts.append((lean[0], lean[1], height))
        top_start = (rings - 1) * sides
        for i in range(sides):
            j = (i + 1) % sides
            faces.append((top_start + i, top_start + j, apex_index))
'@ @'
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
'@

Replace-Exact '    return crystal_mesh(name, (x, y, z), 0.75 * scale, 0.72 * scale,' '    return crystal_mesh(name, (x, y, z), 1.05 * scale, 1.00 * scale,'

Replace-Exact @'
    mini_gems = ["amethyst", "quartz", "smoky", "amethyst", "quartz",
                 "emerald", "amethyst", "ruby", "quartz", "amethyst", "citrine"]
'@ @'
    mini_gems = []  # superseded by the asymmetric cavity cluster below
'@

Replace-Exact @'
    geode_palette = ["amethyst", "quartz", "amethyst", "smoky", "quartz",
                     "amethyst", "emerald", "quartz", "amethyst", "ruby",
                     "amethyst", "quartz", "citrine", "amethyst", "smoky",
                     "quartz", "amethyst", "amethyst"]
    ring_angles = [-166, -146, -126, -105, -83, -61, -39, -18,
                   6, 31, 57, 83, 111, 135, 157, 181, 205, 229]
'@ @'
    geode_palette = ["amethyst", "quartz", "smoky", "amethyst", "emerald",
                     "quartz", "amethyst", "ruby", "amethyst", "quartz", "citrine"]
    ring_angles = [-166, -137, -105, -71, -34, 3, 43, 87, 132, 169, 207]
'@

Replace-Exact '            random.uniform(4.2, 9.0), a + math.pi / 2 + random.uniform(-0.32, 0.32),' '            random.uniform(4.8, 8.8), a + math.pi / 2 + random.uniform(-0.42, 0.42),'
Replace-Exact '            random.uniform(0.95, 1.55))' '            random.uniform(1.10, 1.72))'

Replace-Exact '(0, -275, 145), (0, 2, 8.0), 48, True, False, (1320, 760))' '(0, -282, 182), (0, 2, 8.5), 48, True, False, (1320, 760))'
Replace-Exact '(0, -275, 145), (0, 2, 8.0), 48, True, False, (520, 300))' '(0, -282, 182), (0, 2, 8.5), 48, True, False, (520, 300))'

[System.IO.File]::WriteAllText($path, $text, [System.Text.UTF8Encoding]::new($false))
Write-Output 'Applied darker materials, jagged stone peaks, and geode composition refinement.'
