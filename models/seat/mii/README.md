# SEAT Mii

This directory is reserved for the SEAT Mii Electric vehicle model used by CarLauncher.

## Selected source model

- Title: Seat Mii Electric
- Creator shown on Sketchfab: KOElkast1007
- Sketchfab: https://sketchfab.com/3d-models/seat-mii-electric-6f3022328ab0487b845c2bbacbe293e8
- Published on Sketchfab: 2024-12-21
- Sketchfab page reports approximately 1.2M triangles and 598.5k vertices.
- The Sketchfab description states that the model was ripped from a BeamNG.drive mod and links to the ModLand listing below.

## Original BeamNG mod source

- ModLand listing: https://www.modland.net/beamng.drive-mods/cars/seat-mii-electric.html
- Listing title: "Seat Mii Electric Release"
- Account shown as uploader: Robloxian490197208
- Credits on the listing: "TTN - TwoTwoNine"
- The listing's comments include a claim that the upload was reposted from TwoTwoNine / TTN's server. This is a user comment, not independent proof of authorship or permission.
- The listing provides an external Sharemods download named `TTNLQSeatMiiElectric.zip`.
- The listing does not show a clear license or redistribution grant for the 3D assets.

**Rights review required:** The Sketchfab description says the asset was ripped from a third-party BeamNG.drive mod, while the ModLand page appears to be a repost and credits TTN / TwoTwoNine. Neither the Sketchfab “Free Standard” label nor the ModLand download link, by itself, proves that the Sketchfab uploader or ModLand uploader owns the underlying model rights or may authorize redistribution outside BeamNG.drive. Do not commit or redistribute the downloaded model in this public repository until the original creator/rightsholder and the applicable permissions have been verified, or explicit permission has been obtained from the relevant rights holder.

## Expected files

- `seat_mii_electric.glb` — optimized binary glTF model.
- `config.json` — CarLauncher Vehicle Model Config v1.
- `ATTRIBUTION.txt` — original author, source URL, exact applicable license and required attribution.
- Optional preview image.

## Integration checklist

- [ ] Identify and contact the original model creator / rights holder (the ModLand listing credits TTN - TwoTwoNine).
- [ ] Obtain or verify explicit permission for conversion to GLB and redistribution in the public CarLauncher vehicle-model repository.
- [ ] Record the exact license terms and required attribution.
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
