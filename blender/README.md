# Blender source archive

This directory preserves the complete 3D development trail behind the LITHIC collection.

## Source of record

`source/gemstone_grinder_depth_refined_v5.blend` is the current master scene. It contains the C / Faceted Dome, D / Meteorite, and E / Monolith exteriors plus the shared two-face gemstone mechanism used by the Three.js experience.

## Iteration history

| Stage | Main focus |
| --- | --- |
| **V1** | Shared internal core, broken circular gemstone placement, and sampled rotation clearances |
| **V2** | Full collection presentation and early exterior families |
| **V3** | Reference-matched C / D / E silhouettes and sparse gemstone layout |
| **V4** | Exterior refinement, especially the Meteorite surface language |
| **V5** | Restored Meteorite direction, increased vertical depth, and final presentation scene |

The `source/archive/` directory contains every retained `.blend` scene and `.blend1` automatic backup. Those backups are intentional historical artifacts, not disposable build output.

## Supporting files

- `scripts/` contains the Python scene builders and PowerShell refinement/render stages.
- `reports/` contains JSON measurements and sampled mechanical-clearance results.
- `v1-engineering-notes.md` records the initial mechanical assumptions and build command.
- `../design-assets/renders/` contains the visual output from each stage.
- `../public/models/` contains the optimized GLB files used by the website.

## Browser export

Run the repository-level exporter against the V5 master scene:

```bash
blender --background blender/source/gemstone_grinder_depth_refined_v5.blend --python scripts/export_grinder_glb.py
```

Some historical scripts retain the original local workstation paths because they are preserved as an exact record of the development process. The repository-level GLB exporter is portable.

## Prototype limits

Dimensions and clearances in these files are design hypotheses. Before fabrication, validate the complete rotation envelope and test retention, fracture behavior, chip containment, torque, wear, cleaning, and material flow with production-intent materials.
