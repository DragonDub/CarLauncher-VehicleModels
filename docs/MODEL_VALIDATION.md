# Vehicle model validation

Run this check from the repository root before publishing model or catalog changes:

```bash
python tools/validate_catalog.py
```

The validator uses only the Python standard library. It checks:

- Catalog IDs are unique and every asset/config URL points to a local repository file.
- GLB headers, declared lengths, file sizes and SHA-256 checksums match the catalog.
- Each config targets the matching catalog ID.
- Every configured material and node selector exists in the source GLB.
- Paint rules identify materials only; the user-selected paint color is not stored in a model config.
- Each vehicle has four detached wheel definitions.

Warnings are intentionally non-fatal for two conditions that require human review rather than static inference: wheel transforms still marked `calibrationRequired`, and model redistribution licenses marked `UNVERIFIED`.

The validator does not claim that a model has been visually calibrated, performs well on a specific head unit, or is legally cleared for redistribution. Those checks require separate device, visual and licensing review.
