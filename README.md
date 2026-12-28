# CarLauncher Vehicle Models

Public model catalog and downloadable 3D vehicle assets for [CarLauncher](https://github.com/DragonDub/CarLauncher).

## Structure

- `catalog.json` — versioned catalog consumed by CarLauncher.
- `models/<brand>/<model>/` — GLB asset, mandatory `config.json`, and per-model attribution/license files.
- `schema/vehicle-model-config-v1.schema.json` — JSON Schema for the versioned model configuration.

## Publishing a model

1. Confirm that the model license permits redistribution.
2. Convert the model to glTF Binary (`.glb`) and optimize it for mobile use.
3. Add a preview image and an attribution file where required.
4. Calculate the SHA-256 checksum of the exact GLB file.
5. Add or update its entry in `catalog.json`.
6. Commit the model and catalog together.

CarLauncher downloads a model only when the user selects it for the first time, verifies its SHA-256 checksum, downloads and validates the matching `config.json`, and caches both for offline use.

## Catalog format

The catalog uses schema version 1. Each model entry contains a stable ID, display metadata, version, relative asset URLs, byte size, SHA-256 checksum, and license/attribution information.

Each model directory must contain:
- the GLB asset referenced by the catalog,
- `config.json` following the Vehicle Model Config v1 schema,
- the original license and attribution file.

The configuration has the top-level sections `model`, `materials`, `parts`, `transforms`, `rendering`, and `camera`. Positions use meters in the source GLB coordinate system, rotations use degrees, and scale is multiplicative. Every model must declare `model.normalizationMaxExtent`, the largest source-space dimension in meters, so detached part instances use exactly the same normalization as the body model. If the GLB coordinate basis differs from the renderer, declare a 3×3 `model.sourceToSceneMatrix` containing only axis permutations and sign changes (a right-handed signed permutation matrix); the renderer must not contain model-specific axis conversions. Material rules own their match names, color source (`user`, `fixed`, or `original`), base color, opacity, roughness, metallic value, and enabled state. Part rules declare their generic role (for example `wheel`), optional side/axle metadata, match names, and transform. Set `detached: true` when a part must be rendered as an independent instance; the renderer creates exactly the required number of instances without knowing whether the parts are wheels, mirrors, or another component. Per-part transforms default to `offset`: the configured correction is composed with the GLB root transform, including its rotation and scale. `replace` deliberately replaces that root transform. The model-level `transforms.defaultMode` is used when a part omits its own mode. Vehicle paint is controlled by CarLauncher, not by model configuration. Mark body-paint materials with the semantic role `vehicle_paint`; the model config only identifies which GLB materials receive the user's currently selected paint color. Do not store a user paint color or `colorSource: "user"` in a vehicle model config. Fixed colors remain appropriate for model-specific details such as tires.\n\nGlass defaults to `frosted`; models may override it per material by assigning a semantic material `role` such as `glass` and an explicit `mode`. The `transparent` mode sets the configured base-color alpha, but the GLB source material must already use glTF `alphaMode: "BLEND"`; the app logs a warning when a transparent rule is configured because it cannot safely convert an opaque GLB shader at runtime. Optional camera settings are expressed in the same source coordinate system and meters as the model: `position` is required when the camera section is configured, and either `target` or `rotation` can define its orientation. `fieldOfView` controls the vertical field of view; `near` and `far` are source-space meter distances and are normalized with the model. Do not guess part offsets: mark uncalibrated parts with `calibrationRequired: true` until their geometry has been inspected.

Do not add models unless their redistribution terms have been checked. Keep the original license and attribution with each asset.
