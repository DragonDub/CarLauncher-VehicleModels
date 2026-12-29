# SEAT Mii

This directory is reserved for the SEAT Mii vehicle model used by CarLauncher.

## Expected files

- `<model-asset>.glb` — optimized binary glTF model.
- `config.json` — CarLauncher Vehicle Model Config v1.
- `ATTRIBUTION.txt` — original author, source URL, exact license and required attribution.
- Optional preview image.

## Integration checklist

- [ ] Add the purchased/source model and preserve its original license information.
- [ ] Confirm that the license permits redistribution from the public CarLauncher vehicle-model repository.
- [ ] Convert to GLB and optimize for mobile rendering.
- [ ] Inspect mesh and material names; map body paint, glass, tires, rims, badges and other fixed-finish parts in `config.json`.
- [ ] Identify wheel meshes and calibrate all four wheel transforms from the actual model.
- [ ] Measure the source model dimensions and set `model.normalizationMaxExtent`.
- [ ] Verify the source coordinate basis and set `model.sourceToSceneMatrix` only if required.
- [ ] Validate `config.json` against `schema/vehicle-model-config-v1.schema.json`.
- [ ] Calculate the exact GLB SHA-256 and file size.
- [ ] Add the model to the root `catalog.json` only after the asset and configuration are complete and validated.

Do not copy guessed material names, wheel offsets, dimensions or license details from another vehicle. All model-specific values must be derived from this exact SEAT Mii asset.
