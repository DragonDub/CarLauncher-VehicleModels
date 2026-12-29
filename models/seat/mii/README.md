# SEAT Mii

This directory is reserved for the SEAT Mii Electric vehicle model used by CarLauncher.

## Selected source model

- Title: Seat Mii Electric
- Creator shown on Sketchfab: KOElkast1007
- Sketchfab: https://sketchfab.com/3d-models/seat-mii-electric-6f3022328ab0487b845c2bbacbe293e8
- Published: 2024-12-21
- Source page reports approximately 1.2M triangles and 598.5k vertices.
- The Sketchfab description states that the model was ripped from a BeamNG.drive mod and links to: https://www.modland.net/beamng.drive-mods/cars/seat-mii-electric.html
- Sketchfab currently displays the “Free Standard” license label.

**Rights review required:** The uploader's description says the asset was ripped from a third-party BeamNG.drive mod. The Sketchfab license label alone does not establish that the uploader owns the necessary rights or can authorize redistribution of the underlying mod-derived asset. Do not commit or redistribute the downloaded model in this public repository until the original mod's terms and the uploader's authority to license it have been verified, or explicit permission has been obtained from the relevant rights holder.

## Expected files

- `seat_mii_electric.glb` — optimized binary glTF model.
- `config.json` — CarLauncher Vehicle Model Config v1.
- `ATTRIBUTION.txt` — original author, source URL, exact applicable license and required attribution.
- Optional preview image.

## Integration checklist

- [ ] Resolve the redistribution rights issue described above.
- [ ] Add the authorized source model and preserve its original license information.
- [ ] Convert to GLB and optimize for mobile rendering.
- [ ] Inspect mesh and material names; map body paint, glass, tires, rims, badges and other fixed-finish parts in `config.json`.
- [ ] Identify wheel meshes and calibrate all four wheel transforms from the actual model.
- [ ] Measure the source model dimensions and set `model.normalizationMaxExtent`.
- [ ] Verify the source coordinate basis and set `model.sourceToSceneMatrix` only if required.
- [ ] Validate `config.json` against `schema/vehicle-model-config-v1.schema.json`.
- [ ] Calculate the exact GLB SHA-256 and file size.
- [ ] Add the model to the root `catalog.json` only after the asset and configuration are complete and validated.

Do not copy guessed material names, wheel offsets, dimensions or license details from another vehicle. All model-specific values must be derived from this exact SEAT Mii asset.
