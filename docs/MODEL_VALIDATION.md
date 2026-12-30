# Vehicle model validation and catalog publishing

The vehicle model repository is the source of truth for GLB assets and their model configs. The catalog is generated from those committed files; SHA-256 values and file sizes must never be copied into the catalog by hand.

## Automatic publishing

Pushing a model or config change to `main` starts the **Publish vehicle catalog** workflow. It:

1. Checks out the exact source commit containing the model/config changes.
2. Reads every catalogued GLB and its matching config from the repository.
3. Validates the GLB header and config identity.
4. Calculates each GLB's byte length and SHA-256 directly from its bytes.
5. Pins both the GLB URL and config URL to the same full, immutable 40-character commit SHA.
6. Increments `catalogVersion` if generated metadata changed.
7. Runs the full catalog validator.
8. Commits the updated `catalog.json` only when it changed.

The workflow requires the repository's Actions setting **Workflow permissions: Read and write permissions** so its `GITHUB_TOKEN` can commit the generated catalog.

## Manual generation

Run from the repository root after committing the model and config files:

```bash
python tools/validate_catalog.py --write --ref "$(git rev-parse HEAD)"
python tools/validate_catalog.py
```

The first command regenerates checksums, file sizes and immutable URLs. The second command validates the result. Commit the changed `catalog.json` afterward.

For a dry validation without modifying files:

```bash
python tools/validate_catalog.py
```

## Validation rules

The standard-library-only validator checks:

- Catalog IDs are unique.
- Every asset/config URL points to a file in this repository.
- Published URLs use full immutable commit SHAs, not the moving `main` branch.
- The GLB and its config are pinned to the same commit and stored together.
- GLB headers, declared lengths, file sizes and SHA-256 checksums match.
- Each config targets the matching catalog ID and asset filename.
- Every configured material and node selector exists in the source GLB.
- Paint rules identify materials only; the user-selected paint color is not stored in a model config.
- Each vehicle has exactly four detached wheel definitions covering front/rear and left/right.

Warnings are intentionally non-fatal for conditions requiring human review: wheel transforms still marked `calibrationRequired`, and model redistribution licenses marked `UNVERIFIED`.

The validator does not claim that a model has been visually calibrated, performs well on a specific head unit, or is legally cleared for redistribution. Those checks require separate device, visual and licensing review.

## Important distinction

The Git blob SHA shown by GitHub is not the SHA-256 checksum of the file contents. The catalog's `sha256` is calculated over the exact raw GLB bytes using Python's `hashlib.sha256`. The app must continue to verify that checksum before accepting a downloaded model.
