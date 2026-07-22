# LITHIC — Gemstone Grinder Lab

![LITHIC V5 collection and gemstone mechanism](design-assets/renders/v5/v5_depth_matched_display.png)

LITHIC is a product-design and engineering study for a grinder whose cutting geometry is built around irregular gemstone forms rather than conventional repeated metal teeth. This repository brings the interactive Three.js presentation, Blender source, browser-ready 3D exports, concept references, engineering reports, and the full render progression into one place.

**Live interactive prototype:** [lithic-gemstone-grinder.fwayne.chatgpt.site](https://lithic-gemstone-grinder.fwayne.chatgpt.site)

## The collection

| Model | Exterior direction | Character |
| --- | --- | --- |
| **C — Faceted Dome** | Low geode-like dome with broad facets | Sculptural and jewel-like |
| **D — Meteorite** | Eroded, cratered cylindrical shell | Raw and geological |
| **E — Monolith** | Tall architectural body with stepped reveals | Precise and monumental |

All three exterior families can reveal the same two-face gemstone mechanism. The interactive lab includes shell opening, exploded views, manual and automatic rotation, engineering-clearance overlays, gemstone labels, multiple palettes, and a studio lighting mode.

## Repository map

```text
app/                         Three.js / React experience
public/models/               Optimized GLB exports used by the site
blender/source/              Authoritative V5 Blender file
blender/source/archive/      V1–V4 source files and Blender backups
blender/scripts/             Geometry and render-generation scripts
blender/reports/             Mechanical clearance reports by iteration
design-assets/concept-references/  Original visual direction images
design-assets/renders/       Render progression from V1 through V5
scripts/                     Site tooling and Blender-to-GLB export
tests/                       Rendered-site verification
```

See [blender/README.md](blender/README.md) for the source-model history and [design-assets/README.md](design-assets/README.md) for the image archive.

## Run the interactive site

Node.js `>=22.13.0` is required.

```bash
npm install
npm run dev
```

Open `http://localhost:3000`.

## Validate

```bash
npm run lint
npm test
```

`npm test` produces a production build before running the rendered-page checks.

## Re-export the 3D models

The source of record is `blender/source/gemstone_grinder_depth_refined_v5.blend`. With Blender available on your command line, run this from the repository root:

```bash
blender --background blender/source/gemstone_grinder_depth_refined_v5.blend --python scripts/export_grinder_glb.py
```

The exporter refreshes the five browser assets and their manifest in `public/models/`:

- `c-geode.glb`
- `d-meteorite.glb`
- `e-monolith.glb`
- `mechanism-lid.glb`
- `mechanism-lower.glb`

## Engineering status

This is a visual and kinematic prototype, not a production-ready consumer product. The current work explores placement, counter-face interaction, clearance envelopes, shell proportion, and presentation. A physical design still requires material selection and testing for stone retention, fracture and chip containment, torque, wear, cleaning chemistry, fouling, pinch hazards, and plant-material flow.

## Ownership

Copyright © 2026 Faris Alahmad. All rights reserved. No license is granted for reproduction, manufacturing, distribution, or commercial use.
