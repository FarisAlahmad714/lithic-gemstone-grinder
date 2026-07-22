# Lithic — Gemstone Grinder Lab

An interactive Three.js presentation layer for the V5 gemstone grinder study. The app uses the exact Blender geometry for the three exterior concepts and the two-piece gemstone mechanism.

## What is included

- C / Faceted Dome, D / Meteorite, and E / Monolith exterior selectors
- Separate browser-optimized GLB files exported from the V5 Blender model
- Exterior shell separation and open/closed mechanism animation
- Manual and automatic grinding rotation
- Exploded-view control
- Three live gemstone palettes and projected gemstone labels
- Engineering clearance-lane overlay
- Responsive black-mineral studio presentation

## Run locally

Node.js `>=22.13.0` is required.

```bash
npm install
npm run dev
```

Open `http://localhost:3000`.

## Validate

```bash
npm run lint
npm run build
npm test
```

## Source geometry

The GLB assets in `public/models/` were exported from `gemstone_grinder_depth_refined_v5.blend`. Re-run `scripts/export_grinder_glb.py` through Blender whenever the source geometry changes.

This remains a visual and kinematic prototype. Physical testing is still required for cutter retention, fracture, cleaning, fouling, torque, and plant-material flow.
