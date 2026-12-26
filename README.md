# CarLauncher Vehicle Models

Public model catalog and downloadable 3D vehicle assets for [CarLauncher](https://github.com/DragonDub/CarLauncher).

## Structure

- `catalog.json` — versioned catalog consumed by CarLauncher.
- `models/<brand>/<model>/` — model assets and per-model attribution/license files.

## Publishing a model

1. Confirm that the model license permits redistribution.
2. Convert the model to glTF Binary (`.glb`) and optimize it for mobile use.
3. Add a preview image and an attribution file where required.
4. Calculate the SHA-256 checksum of the exact GLB file.
5. Add or update its entry in `catalog.json`.
6. Commit the model and catalog together.

CarLauncher downloads a model only when the user selects it for the first time, verifies its SHA-256 checksum, and caches it for offline use.

## Catalog format

The catalog uses schema version 1. Each model entry contains a stable ID, display metadata, version, relative asset URLs, byte size, SHA-256 checksum, and license/attribution information.

Do not add models unless their redistribution terms have been checked. Keep the original license and attribution with each asset.
