$ErrorActionPreference = 'Stop'
$path = 'C:\Users\Faris\gemstone-grinder-blender\build_grinder_v2.py'
$text = [System.IO.File]::ReadAllText($path)

function Replace-Exact([string]$old, [string]$new) {
    if (-not $script:text.Contains($old)) {
        throw "Expected source block was not found: $($old.Substring(0, [Math]::Min(90, $old.Length)))"
    }
    $script:text = $script:text.Replace($old, $new)
}

Replace-Exact @'
    mini_gems = ["amethyst", "quartz", "amethyst", "emerald", "amethyst",
                 "quartz", "ruby", "amethyst", "citrine", "amethyst", "quartz"]
'@ @'
    mini_gems = ["amethyst", "quartz", "smoky", "amethyst", "quartz",
                 "emerald", "amethyst", "ruby", "quartz", "amethyst", "citrine"]
'@

Replace-Exact @'
        miniature_surface_crystal(
            f"GEODE_surface_crystal_{i+1}_{gem}", x + px, y + py,
            15.50, gem, random.uniform(3.8, 7.6),
            random.uniform(-0.5, 0.5), random.uniform(1.00, 1.62))
'@ @'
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
    geode_palette = ["amethyst", "quartz", "amethyst", "smoky", "quartz",
                     "amethyst", "emerald", "quartz", "amethyst", "ruby",
                     "amethyst", "quartz", "citrine", "amethyst", "smoky",
                     "quartz", "amethyst", "amethyst"]
    ring_angles = [-166, -146, -126, -105, -83, -61, -39, -18,
                   6, 31, 57, 83, 111, 135, 157, 181, 205, 229]
    for ci, (gem, deg) in enumerate(zip(geode_palette, ring_angles), 1):
        a = math.radians(deg - 8)
        rx = 14.6 + random.uniform(-1.3, 1.0)
        ry = 9.5 + random.uniform(-0.9, 0.9)
        gx = cavity_center[0] + rx * math.cos(a)
        gy = cavity_center[1] + ry * math.sin(a)
        miniature_surface_crystal(
            f"GEODE_cavity_crystal_{ci}_{gem}", gx, gy, 16.05, gem,
            random.uniform(4.2, 9.0), a + math.pi / 2 + random.uniform(-0.32, 0.32),
            random.uniform(0.95, 1.55))
'@

Replace-Exact @'
scene.render.engine = "BLENDER_WORKBENCH"
'@ @'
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
scene.view_settings.exposure = -0.45
'@

[System.IO.File]::WriteAllText($path, $text, [System.Text.UTF8Encoding]::new($false))
Write-Output 'Applied V2 stage-two geode and Cycles upgrade.'
