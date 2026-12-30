# Layered vehicle sprite pipeline

The first runtime target is a rear-facing vehicle sprite driving away along the dashboard road. The sprite package is generated offline from the source GLB; the head unit should not import Filament for models that have a complete package.

## Current implementation status

- tools/render_vehicle_sprites.py: Blender background renderer for seven rear yaw samples.
- Mazda 2 config: material selectors for body paint, left/right indicators, tail lamps, brake lamps, low beam, reverse lamps and fog lamps.
- SEAT Mii config: material selectors for body paint, low beam, headlamp layer, tail lamps, third brake lamp, left indicator, reverse lamps and fog lamps.
- Camera calibration and actual PNG output: pending. No generated sprite package is published yet.
- Runtime image downloader/renderer: pending in CarLauncher.

Do not mark a light as supported just because a material exists. A human visual review must confirm that the material represents the intended lamp and side in the rear view. For example, the SEAT source currently exposes a single seatmiie_signal_L material selector; the right indicator is not declared as supported until a separate right-side source is identified.

## Blender setup

Use Blender 4.2 or newer with glTF 2.0 import enabled. The script is designed for Blender's background mode and EEVEE Next.

Before rendering a model, calibrate its camera in that model's config.json:

~~~json
{
  "renderAssets": {
    "schemaVersion": 1,
    "defaultView": "rear",
    "yawAngles": [-45, -30, -15, 0, 15, 30, 45],
    "camera": {
      "position": [0.0, -6.0, 2.2],
      "target": [0.0, 0.0, 0.8],
      "upVector": [0.0, 0.0, 1.0],
      "yawAxis": [0.0, 0.0, 1.0],
      "orthoScale": 4.5
    },
    "layers": {
      "bodyPaint": ["body_paint"],
      "lowBeam": ["low_beam"],
      "tailLight": ["tail_lights"],
      "brakeLight": ["brake_lights"],
      "indicatorLeft": ["indicators_left"],
      "indicatorRight": ["indicators_right"]
    }
  }
}
~~~

The camera numbers above are an example only, not calibrated values for either published model. Coordinate system, rear direction, up vector, target and framing differ by source asset. Never copy these numbers into a real model config without checking the GLB in Blender.

The layer mapping values refer to keys under materials in the same model config. The generator resolves those keys to exact source material names and fails if a selector is missing from the GLB.

## Generate

From the repository root:

~~~powershell
blender --background --python tools/render_vehicle_sprites.py -- `
  --model models/mazda/mazda2_de_2007_2014/mazda2_de_2007_2014.glb `
  --config models/mazda/mazda2_de_2007_2014/config.json `
  --output models/mazda/mazda2_de_2007_2014/render
~~~

For SEAT, replace the three model/config/output paths accordingly.

The output layout is:

~~~text
render/
  manifest.json
  rear/
    -45/
      body.png
      paintMask.png
      lowBeam.png
      tailLight.png
      ...
    -30/
    -15/
    +00/
    +15/
    +30/
    +45/
~~~

Each PNG uses a transparent background. The body pass preserves original GLB materials and omits the separately rendered light materials. Light passes are emitted as isolated colored contributions. The paint mask is a white alpha mask for the user-selectable paint overlay.

## Quality review checklist

For every generated angle and layer:

1. Vehicle is fully inside the frame with consistent scale and transparent padding.
2. Rear view reads clearly as a vehicle driving away.
3. All seven yaw views have consistent camera elevation and framing.
4. Body pass has no baked-in active lamp glow.
5. Tail/brake/indicator layers contain only their intended lamp geometry.
6. Left and right indicators are correctly separated; do not mirror a single side unless the source geometry is verified symmetric.
7. Paint mask covers only configurable body paint, never badges, logos, glass, trim or lights.
8. No model-specific assumptions are added to CarLauncher source code.

## Runtime composition rules

The app draws the road/background first, optionally darkens that background when a supported exterior-light state is active, then draws body, paint overlay, and light layers. Indicator timing is shared across models and driven by vehicle state. Unknown vehicle-light state must remain unknown; it must not be presented as confirmed off.

Yaw is selected between the two adjacent rendered samples and cross-faded. The view angle is clamped to the available -45°..+45° range. A separate front view is a later optional view, not part of this package version.
