# Gemstone Grinder — Blender Mechanical Prototype V1

This project builds the shared internal grinder core before adapting it to the Geode, Meteorite, and Monolith exteriors.

## What V1 validates

- Face A (lid): six rotating crystal envelopes in a broken middle sweep band.
- Face B (lower plate): three inner-band and four outer-band crystal envelopes.
- Full 360-degree planar clearance sampled at 0.5-degree increments.
- Tip-to-opposite-floor clearance.
- Crystal-to-rim clearance.
- Flush contour bezels, captured hidden roots, backing pockets, and lower-face collection openings.

The stone geometry is deliberately simplified. Detailed gemstone meshes must remain inside the validated collision envelopes.

## Build

```powershell
& 'C:\Program Files\Blender Foundation\Blender 4.3\blender.exe' --background --python 'C:\Users\Faris\gemstone-grinder-blender\build_grinder_v1.py'
```

Outputs:

- `gemstone_grinder_v1.blend`
- `grinder_v1_report.json`
- `renders/open_faces.png`
- `renders/interaction_overlay.png`

## Starting dimensions

- Outer diameter: 63 mm
- Inner chamber diameter: 56 mm
- Floor-to-floor gap: 11 mm
- Required stone-to-stone planar clearance: 1.5 mm
- Required tip-to-opposite-floor clearance: 1.5 mm

These are prototype hypotheses, not production dimensions. Physical testing is still required for torque, plant flow, buildup, cleaning, fracture, and wear.
