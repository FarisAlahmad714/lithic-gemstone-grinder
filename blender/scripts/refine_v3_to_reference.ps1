$ErrorActionPreference = 'Stop'
$paths = @(
    'C:\Users\Faris\gemstone-grinder-blender\build_grinder_v3_reference_matched.py',
    'C:\Users\Faris\gemstone-grinder-blender\build_grinder_v2.py'
)

function Replace-Exact([string]$text, [string]$old, [string]$new) {
    if (-not $text.Contains($old)) {
        throw "Expected source block missing: $($old.Substring(0, [Math]::Min(100, $old.Length)))"
    }
    return $text.Replace($old, $new)
}

foreach ($path in $paths) {
    $text = [System.IO.File]::ReadAllText($path)

    $text = Replace-Exact $text @'
C_FACETS = [
    new_flat_material("C Geode facet charcoal", (0.055, 0.060, 0.065), 0.10, 0.66),
    new_flat_material("C Geode facet mid", (0.085, 0.090, 0.095), 0.08, 0.64),
    new_flat_material("C Geode facet light", (0.125, 0.130, 0.132), 0.07, 0.62),
    new_flat_material("C Geode facet deep", (0.026, 0.030, 0.034), 0.12, 0.70),
]
D_ROCK = [
    procedural_stone_material("D Meteorite dark", (0.010, 0.012, 0.014), (0.050, 0.056, 0.060), 0.05, 0.88, 4.0),
    procedural_stone_material("D Meteorite mid", (0.018, 0.020, 0.022), (0.082, 0.088, 0.090), 0.06, 0.84, 6.0),
]
E_MONOLITH = [
    new_flat_material("E Monolith charcoal", (0.032, 0.037, 0.041), 0.18, 0.52),
    new_flat_material("E Monolith side", (0.052, 0.058, 0.062), 0.16, 0.50),
    new_flat_material("E Monolith edge", (0.075, 0.080, 0.084), 0.15, 0.48),
]
'@ @'
C_FACETS = [
    new_flat_material("C Geode facet charcoal", (0.010, 0.013, 0.016), 0.04, 0.76),
    new_flat_material("C Geode facet mid", (0.018, 0.022, 0.026), 0.04, 0.73),
    new_flat_material("C Geode facet light", (0.032, 0.037, 0.041), 0.03, 0.70),
    new_flat_material("C Geode facet deep", (0.004, 0.006, 0.008), 0.05, 0.80),
]
D_ROCK = [
    procedural_stone_material("D Meteorite dark", (0.003, 0.004, 0.005), (0.020, 0.024, 0.027), 0.02, 0.92, 4.0),
    procedural_stone_material("D Meteorite mid", (0.006, 0.008, 0.010), (0.033, 0.038, 0.041), 0.02, 0.89, 6.0),
]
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
'@

    $text = Replace-Exact $text '                         GEM_MATS[gem][2], COL_INT, bevel=0.10, vertices=7)' '                         GEM_MATS[gem][0], COL_INT, bevel=0.10, vertices=7)'

    $text = Replace-Exact $text @'
    patterns = [
        (0.00, 0.02, 0.52, 0.44, 1.00),
        (-0.40, 0.16, 0.34, 0.28, 0.72),
        (0.38, -0.12, 0.31, 0.30, 0.62),
        (-0.12, -0.30, 0.27, 0.24, 0.54),
        (0.18, 0.31, 0.25, 0.22, 0.48),
    ]
'@ @'
    patterns = [
        (0.00, 0.02, 0.66, 0.62, 1.00),
        (-0.39, 0.17, 0.46, 0.42, 0.78),
        (0.38, -0.13, 0.43, 0.40, 0.70),
        (-0.13, -0.29, 0.36, 0.33, 0.62),
        (0.19, 0.30, 0.32, 0.29, 0.56),
    ]
'@

    $text = Replace-Exact $text @'
    low_poly_body("E_MONOLITH_base", origin, 32.0, 4.0, 2.0, 10, E_MONOLITH, 501, bevel=0.90)
    low_poly_body("E_MONOLITH_lower_step", origin, 30.2, 2.2, 5.0, 10, E_MONOLITH, 502, bevel=0.72)
    dark_seam("E_MONOLITH_lower_reveal", origin, 29.8, 6.25, 10)
    low_poly_body("E_MONOLITH_middle", origin, 28.7, 3.5, 8.0, 10, E_MONOLITH, 503, bevel=0.78)
    dark_seam("E_MONOLITH_lid_reveal", origin, 28.2, 9.85, 10)
    low_poly_body("E_MONOLITH_lid", origin, 27.2, 4.2, 12.0, 10, E_MONOLITH, 504, bevel=0.95)
    low_poly_body("E_MONOLITH_top_plane", origin, 24.5, 0.85, 14.45, 10, E_MONOLITH, 505, bevel=0.42)
'@ @'
    low_poly_body("E_MONOLITH_base", origin, 31.6, 3.8, 1.9, 10, E_MONOLITH, 501, bevel=0.52)
    low_poly_body("E_MONOLITH_lower_step", origin, 30.6, 2.0, 4.8, 10, E_MONOLITH, 502, bevel=0.42)
    dark_seam("E_MONOLITH_lower_reveal", origin, 30.1, 5.95, 10)
    low_poly_body("E_MONOLITH_middle", origin, 29.7, 3.0, 7.4, 10, E_MONOLITH, 503, bevel=0.46)
    dark_seam("E_MONOLITH_lid_reveal", origin, 29.2, 9.02, 10)
    low_poly_body("E_MONOLITH_lid", origin, 28.8, 4.0, 11.1, 10, E_MONOLITH, 504, bevel=0.56)
    low_poly_body("E_MONOLITH_top_plane", origin, 27.0, 0.72, 13.42, 10, E_MONOLITH, 505, bevel=0.30)
'@

    $replacements = @(
        @('"radial": 1.65, "tangent": 3.25, "height": 8.8', '"radial": 1.82, "tangent": 3.55, "height": 9.0'),
        @('"radial": 2.15, "tangent": 4.75, "height": 9.3', '"radial": 2.25, "tangent": 5.00, "height": 9.6'),
        @('"radial": 1.48, "tangent": 3.85, "height": 8.7', '"radial": 1.62, "tangent": 4.05, "height": 9.0'),
        @('"radial": 1.95, "tangent": 4.10, "height": 8.0', '"radial": 2.12, "tangent": 4.45, "height": 8.6'),
        @('"radial": 1.70, "tangent": 3.20, "height": 7.8', '"radial": 1.88, "tangent": 3.55, "height": 8.4'),
        @('"radial": 1.42, "tangent": 3.45, "height": 8.0', '"radial": 1.62, "tangent": 3.90, "height": 8.6'),
        @('"radial": 1.38, "tangent": 3.50, "height": 7.8', '"radial": 1.58, "tangent": 3.90, "height": 8.4'),
        @('"radial": 1.82, "tangent": 4.25, "height": 8.8', '"radial": 2.08, "tangent": 4.75, "height": 9.2'),
        @('"radial": 1.55, "tangent": 3.75, "height": 8.2', '"radial": 1.78, "tangent": 4.18, "height": 8.8'),
        @('"radial": 1.35, "tangent": 3.30, "height": 7.4', '"radial": 1.50, "tangent": 3.60, "height": 7.9'),
        @('"radial": 1.38, "tangent": 3.35, "height": 8.2', '"radial": 1.55, "tangent": 3.65, "height": 8.6'),
        @('"radial": 1.18, "tangent": 2.05, "height": 6.2', '"radial": 1.28, "tangent": 2.25, "height": 6.7'),
        @('"radial": 1.05, "tangent": 1.72, "height": 5.6', '"radial": 1.12, "tangent": 1.90, "height": 6.0'),
        @('"radial": 1.10, "tangent": 2.12, "height": 6.4', '"radial": 1.20, "tangent": 2.30, "height": 6.8')
    )
    foreach ($pair in $replacements) {
        $text = Replace-Exact $text $pair[0] $pair[1]
    }

    $text = Replace-Exact $text 'scene.view_settings.exposure = -0.58' 'scene.view_settings.exposure = -0.72'
    [System.IO.File]::WriteAllText($path, $text, [System.Text.UTF8Encoding]::new($false))
}

Write-Output 'Refined V3 materials, cluster scale and monolith proportions against the original references.'
