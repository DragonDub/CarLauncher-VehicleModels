# Mazda 2 DE model inspection notes

These notes describe the source GLB structure inspected for Vehicle Model Config v1.
They are diagnostic facts, not calibrated wheel placement values.

## Scene hierarchy

- Root: `Sketchfab_model`
- Scene group: `Collada visual scene group`
- Wheel group: `fmmazda2_wheels`
  - `am5eunew1_chrome-material`
  - `am5eunew1_raceparts-material`
  - `am5eunew1_grey2-material`
- Tire group: `fmmazda2_tires`
  - `tire_01a-material`
- Main body group: `fmmazda2_body`
  - Exterior paint mesh: `am5eunew1-material`
  - Glass mesh: `am5eunew1_glass-material`
  - Other children include underbody, trim, chrome, indicators and lights.

## Wheel source geometry

The GLB contains one wheel/tire assembly at the source origin; the four wheel positions are not represented as four separate transformed wheel nodes.

Tire mesh vertex bounds (meters, source GLB coordinates):

- X: -0.077449 to 0.145670
- Y: -0.306480 to 0.306479
- Z: -0.306480 to 0.306481

The tire geometry center is therefore approximately X=0.03411, Y=0, Z=0. The wheel/rim meshes are separate children of `fmmazda2_wheels`.

The inspected scene nodes do not provide explicit translation, rotation or scale values for the wheel groups. The wheel geometry is embedded in the vertex coordinates at the origin. CarLauncher therefore has to instance this assembly and apply calibrated per-corner offsets.

## Main body geometry

The main body paint mesh under `fmmazda2_body` has vertex bounds:

- X: -0.854097 to 0.854097
- Y: -1.819536 to 1.705684
- Z: 0.303894 to 1.567396

The model's visible geometry uses X as lateral, Y as longitudinal and Z as vertical in the source vertex data.

## Calibration status

The four wheel part entries in `config.json` deliberately have zero offsets and `calibrationRequired: true`. Do not treat these as final wheel positions. Exact wheel-center positions still need to be calibrated against the body wheel arches in the renderer's normalized coordinate space.

## Materials

- Body paint: `am5eunew1-material`
- Glass: `am5eunew1_glass-material`
- Tires: `tire_01a-material`
- Wheel/rim components: `am5eunew1_chrome-material`, `am5eunew1_raceparts-material`, `am5eunew1_grey2-material`
- Underbody: `am5eunew1_underbody-material`
