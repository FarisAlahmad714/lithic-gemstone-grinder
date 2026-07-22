$ErrorActionPreference = 'Stop'

$source = 'C:\Users\Faris\gemstone-grinder-blender\build_grinder_v3_reference_matched.py'
$runner = 'C:\Users\Faris\gemstone-grinder-blender\build_grinder_v2.py'
$text = [System.IO.File]::ReadAllText($source).Replace("`r`n", "`n")

function Replace-Required([string]$body, [string]$old, [string]$new, [string]$label) {
    $old = $old.Replace("`r`n", "`n")
    $new = $new.Replace("`r`n", "`n")
    if (-not $body.Contains($old)) { throw "Required V5 patch block not found: $label" }
    return $body.Replace($old, $new)
}

# Restore the exact V4.1 Meteorite material response.
$old = @'
D_CRATER = new_flat_material("D Meteorite crater shadow", (0.00015, 0.00020, 0.00025), 0.0, 1.0)
for meteor_mat in D_ROCK:
    meteor_bsdf = meteor_mat.node_tree.nodes.get("Principled BSDF")
    if meteor_bsdf and "Specular IOR Level" in meteor_bsdf.inputs:
        meteor_bsdf.inputs["Specular IOR Level"].default_value = 0.16
'@
$new = 'D_CRATER = new_flat_material("D Meteorite crater shadow", (0.00015, 0.00020, 0.00025), 0.0, 1.0)'
$text = Replace-Required $text $old $new 'restore V4.1 material response'

$old = @'
            lobe = (0.45 * math.sin(2.0 * a + phases[0]) +
                    0.24 * math.sin(3.0 * a + phases[1]) +
                    0.19 * math.sin(4.0 * a + phases[2]) +
                    0.12 * math.sin(5.0 * a + phases[3]))
'@
$new = @'
            lobe = (0.58 * math.sin(2.0 * a + phases[0]) +
                    0.29 * math.sin(3.0 * a + phases[1]) +
                    0.13 * math.sin(5.0 * a + phases[2]))
'@
$text = Replace-Required $text $old $new 'restore V4.1 outline field'
$text = Replace-Required $text 'radial_strength = 0.195 - 0.100 * t' 'radial_strength = 0.155 - 0.075 * t' 'restore V4.1 radial strength'
$text = Replace-Required $text 'height_strength = 0.22 + 0.84 * t' 'height_strength = 0.16 + 0.72 * t' 'restore V4.1 surface relief'
$text = Replace-Required $text 'segments=24, radial_noise=0.165, top_noise=0.46,' 'segments=24, radial_noise=0.130, top_noise=0.38,' 'restore V4.1 lower outline'

$old = @'
        (-13.0, 4.2, 15.35, 4.45, (1.14, 0.86, 0.80), -0.30),
        (0.5, -9.5, 15.05, 3.85, (0.94, 1.15, 0.80), 0.40),
        (13.5, 7.0, 14.95, 3.25, (1.08, 0.84, 0.76), 0.16),
        (5.2, 0.8, 15.30, 2.75, (1.12, 0.86, 0.75), -0.55),
        (-20.5, -6.2, 13.55, 2.55, (0.90, 1.14, 0.72), 0.28),
        (-2.5, 12.0, 15.05, 2.10, (1.08, 0.84, 0.70), -0.20),
        (20.0, -3.5, 13.80, 1.90, (1.00, 0.90, 0.70), 0.52),
'@
$new = @'
        (-12.0, -7.5, 15.55, 4.60, (1.14, 0.86, 0.80), -0.35),
        (7.6, -8.6, 15.35, 4.05, (0.92, 1.16, 0.78), 0.42),
        (-16.0, 6.2, 15.35, 3.55, (1.10, 0.82, 0.76), 0.18),
        (2.8, 7.4, 15.55, 2.95, (1.12, 0.86, 0.74), -0.58),
        (17.0, 1.8, 14.45, 2.85, (0.88, 1.14, 0.72), 0.30),
        (-23.0, -0.8, 13.35, 2.35, (1.06, 0.82, 0.70), -0.22),
        (10.5, 10.2, 15.20, 1.95, (1.02, 0.88, 0.70), 0.55),
'@
$text = Replace-Required $text $old $new 'restore V4.1 crater arrangement'

$old = @'
build_c_geode((-74.0, 44.0))
build_d_meteorite((0.0, 44.0))
build_e_monolith((74.0, 44.0))
'@
$new = @'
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
'@
$text = Replace-Required $text $old $new 'vertical depth scaling'

$text = Replace-Required $text 'OUT = os.path.join(ROOT, "renders_v4")' 'OUT = os.path.join(ROOT, "renders_v5")' 'V5 render directory'
$text = $text.Replace('scene["revision"] = "V4.2 - darker asymmetrical meteorite matched to approved board"', 'scene["revision"] = "V5 - restored V4.1 meteorite with deeper exterior bodies"')
$text = $text.Replace('"model": "V4.2 darker asymmetrical meteorite refinement"', '"model": "V5 restored meteorite and increased vertical depth"')
$text = $text.Replace('"v4_reference_matched_display.png"', '"v5_depth_matched_display.png"')
$text = $text.Replace('"v4_exteriors_CDE.png"', '"v5_exteriors_CDE.png"')
$text = $text.Replace('"v4_sparse_gemstone_interior.png"', '"v5_sparse_gemstone_interior.png"')
$text = Replace-Required $text 'v3_path = os.path.join(ROOT, "gemstone_grinder_reference_matched_v4.blend")' 'v3_path = os.path.join(ROOT, "gemstone_grinder_depth_refined_v5.blend")' 'V5 blend output'
$text = Replace-Required $text 'with open(os.path.join(ROOT, "grinder_v3_reference_report.json"), "w", encoding="utf-8") as fp:' 'with open(os.path.join(ROOT, "grinder_v5_depth_report.json"), "w", encoding="utf-8") as fp:' 'V5 report output'

# Reframe the taller products without changing the interior-only inspection.
$text = $text.Replace('(0, -302, 232), (0, 4, 8.2), 50, True, True, (1440, 900)', '(0, -308, 244), (0, 4, 10.8), 50, True, True, (1440, 900)')
$text = $text.Replace('(0, -250, 198), (0, 44, 9.2), 48, True, False, (1320, 760)', '(0, -255, 207), (0, 44, 13.0), 48, True, False, (1320, 760)')
$text = $text.Replace('(0, -250, 198), (0, 44, 9.2), 48, True, False, (640, 370)', '(0, -255, 207), (0, 44, 13.0), 48, True, False, (640, 370)')
$text = $text.Replace('camera.location = (0, -302, 232)', 'camera.location = (0, -308, 244)')
$text = $text.Replace('look_at(camera, (0, 4, 8.2))', 'look_at(camera, (0, 4, 10.8))')

[System.IO.File]::WriteAllText($source, $text, [System.Text.UTF8Encoding]::new($false))
[System.IO.File]::Copy($source, $runner, $true)
Write-Output 'V5 restored-D and vertical-depth refinement applied.'
