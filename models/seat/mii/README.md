# SEAT Mii

This directory contains the SEAT Mii Electric source model and its CarLauncher model configuration.

## Source model

- File: `seat_mii.glb`
- Title: Seat Mii Electric
- Creator shown on Sketchfab: KOElkast1007
- Sketchfab: https://sketchfab.com/3d-models/seat-mii-electric-6f3022328ab0487b845c2bbacbe293e8
- Published on Sketchfab: 2024-12-21
- The source page reports approximately 1.2M triangles and 598.5k vertices.
- The Sketchfab description states that the model was ripped from a BeamNG.drive mod and links to the ModLand listing below.

## CarLauncher configuration

- `config.json` — Vehicle Model Config v1.
- The config maps the body paint, frosted glass, tires, rims, metal/chrome, trim, interior, badges, mirrors, lighting and license-plate materials.
- Four wheel nodes are mapped independently. Their source transforms are preserved with zero additive offsets; wheel calibration remains required.
- The source model's GLB hierarchy already contains axis-correction transforms. The config therefore currently uses an identity source-to-scene matrix.
- `normalizationMaxExtent` is set to 3.572 m from the inspected model bounds. Verify the rendered scale and orientation in CarLauncher before treating this value as final.

## Mobile optimization status

The source GLB uses required `KHR_draco_mesh_compression` geometry compression and contains roughly 1.19M triangles. The GLB is already only about 3.43 MB, but the triangle count is high for a small dashboard visualization.

A true geometry optimization still needs a Draco-capable decoder and mesh simplifier. The current prepared config does not claim that the geometry has been reduced. Preserve this source file and produce a separately named mobile asset only after:
- decoding the Draco primitives,
- reducing the triangle count while retaining silhouette, wheels, lights and visible interior details,
- re-encoding and validating the resulting GLB,
- checking it on the target Android head unit.

## Original BeamNG mod source

- ModLand listing: https://www.modland.net/beamng.drive-mods/cars/seat-mii-electric.html
- Listing title: "Seat Mii Electric Release"
- Account shown as uploader: Robloxian490197208
- Credits on the listing: "TTN - TwoTwoNine"
- The listing's comments include a claim that the upload was reposted from TwoTwoNine / TTN's server. This is a user comment, not independent proof of authorship or permission.
- The listing provides an external Sharemods download named `TTNLQSeatMiiElectric.zip`.
- The listing does not show a clear license or redistribution grant for the 3D assets.

**Rights review required:** The Sketchfab description says the asset was ripped from a third-party BeamNG.drive mod, while the ModLand page appears to be a repost and credits TTN / TwoTwoNine. The Sketchfab “Free Standard” label and a creator credit do not, by themselves, establish a Creative Commons license or prove that the uploader may authorize redistribution outside BeamNG.drive. Do not describe the asset as CC-licensed unless the applicable license and rightsholder permission are verified.

## Remaining integration checklist

- [ ] Verify rights and the exact applicable license / attribution requirements.
- [ ] Complete Draco decode, mobile mesh simplification and GLB validation.
- [ ] Validate `config.json` against `schema/vehicle-model-config-v1.schema.json`.
- [ ] Calibrate all four wheel transforms in the CarLauncher renderer.
- [ ] Verify scale, axis orientation, material assignments and appearance on the target head unit.
- [ ] Calculate the final asset SHA-256 and file size.
- [ ] Add the model to the root `catalog.json` only after asset, config and rights checks are complete.

All model-specific material names, wheel node names and transforms in this directory are derived from this SEAT Mii asset; do not copy them from another vehicle.
