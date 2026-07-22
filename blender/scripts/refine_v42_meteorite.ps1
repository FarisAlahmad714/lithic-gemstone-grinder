$ErrorActionPreference = 'Stop'

$source = 'C:\Users\Faris\gemstone-grinder-blender\build_grinder_v3_reference_matched.py'
$runner = 'C:\Users\Faris\gemstone-grinder-blender\build_grinder_v2.py'
$text = [System.IO.File]::ReadAllText($source).Replace("`r`n", "`n")

function Replace-Required([string]$body, [string]$old, [string]$new, [string]$label) {
    $old = $old.Replace("`r`n", "`n")
    $new = $new.Replace("`r`n", "`n")
    if (-not $body.Contains($old)) { throw "Required V4.2 patch block not found: $label" }
    return $body.Replace($old, $new)
}

$old = 'D_CRATER = new_flat_material("D Meteorite crater shadow", (0.00015, 0.00020, 0.00025), 0.0, 1.0)'
$new = @'
D_CRATER = new_flat_material("D Meteorite crater shadow", (0.00015, 0.00020, 0.00025), 0.0, 1.0)
for meteor_mat in D_ROCK:
    meteor_bsdf = meteor_mat.node_tree.nodes.get("Principled BSDF")
    if meteor_bsdf and "Specular IOR Level" in meteor_bsdf.inputs:
        meteor_bsdf.inputs["Specular IOR Level"].default_value = 0.16
'@
$text = Replace-Required $text $old $new 'meteorite low-specular response'

$old = @'
            lobe = (0.58 * math.sin(2.0 * a + phases[0]) +
                    0.29 * math.sin(3.0 * a + phases[1]) +
                    0.13 * math.sin(5.0 * a + phases[2]))
'@
$new = @'
            lobe = (0.45 * math.sin(2.0 * a + phases[0]) +
                    0.24 * math.sin(3.0 * a + phases[1]) +
                    0.19 * math.sin(4.0 * a + phases[2]) +
                    0.12 * math.sin(5.0 * a + phases[3]))
'@
$text = Replace-Required $text $old $new 'four-lobed outline'
$text = Replace-Required $text 'radial_strength = 0.155 - 0.075 * t' 'radial_strength = 0.195 - 0.100 * t' 'outline strength'
$text = Replace-Required $text 'height_strength = 0.16 + 0.72 * t' 'height_strength = 0.22 + 0.84 * t' 'surface relief'
$text = Replace-Required $text 'segments=24, radial_noise=0.130, top_noise=0.38,' 'segments=24, radial_noise=0.165, top_noise=0.46,' 'lower boulder outline'

$old = @'
        (-12.0, -7.5, 15.55, 4.60, (1.14, 0.86, 0.80), -0.35),
        (7.6, -8.6, 15.35, 4.05, (0.92, 1.16, 0.78), 0.42),
        (-16.0, 6.2, 15.35, 3.55, (1.10, 0.82, 0.76), 0.18),
        (2.8, 7.4, 15.55, 2.95, (1.12, 0.86, 0.74), -0.58),
        (17.0, 1.8, 14.45, 2.85, (0.88, 1.14, 0.72), 0.30),
        (-23.0, -0.8, 13.35, 2.35, (1.06, 0.82, 0.70), -0.22),
        (10.5, 10.2, 15.20, 1.95, (1.02, 0.88, 0.70), 0.55),
'@
$new = @'
        (-13.0, 4.2, 15.35, 4.45, (1.14, 0.86, 0.80), -0.30),
        (0.5, -9.5, 15.05, 3.85, (0.94, 1.15, 0.80), 0.40),
        (13.5, 7.0, 14.95, 3.25, (1.08, 0.84, 0.76), 0.16),
        (5.2, 0.8, 15.30, 2.75, (1.12, 0.86, 0.75), -0.55),
        (-20.5, -6.2, 13.55, 2.55, (0.90, 1.14, 0.72), 0.28),
        (-2.5, 12.0, 15.05, 2.10, (1.08, 0.84, 0.70), -0.20),
        (20.0, -3.5, 13.80, 1.90, (1.00, 0.90, 0.70), 0.52),
'@
$text = Replace-Required $text $old $new 'scattered crater field'
$text = $text.Replace('scene["revision"] = "V4.1 - meteorite boulder and crater refinement against approved board"', 'scene["revision"] = "V4.2 - darker asymmetrical meteorite matched to approved board"')
$text = $text.Replace('"model": "V4.1 meteorite-focused exterior refinement"', '"model": "V4.2 darker asymmetrical meteorite refinement"')

[System.IO.File]::WriteAllText($source, $text, [System.Text.UTF8Encoding]::new($false))
[System.IO.File]::Copy($source, $runner, $true)
Write-Output 'V4.2 meteorite refinement applied to source and approved runner.'
