#!/usr/bin/env python3
"""Generate and validate the vehicle catalog from repository assets.

Validate:
    python tools/validate_catalog.py

Regenerate checksums, sizes and immutable URLs:
    python tools/validate_catalog.py --write --ref <40-character-commit-sha>

Only the Python standard library is required.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "catalog.json"
RAW_BASE = "https://raw.githubusercontent.com/DragonDub/CarLauncher-VehicleModels"


def fail(message: str) -> None:
    raise ValueError(message)


def parse_asset_url(url: str) -> tuple[str, Path]:
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.netloc != "raw.githubusercontent.com":
        fail(f"Expected a raw.githubusercontent.com HTTPS URL: {url}")
    parts = parsed.path.lstrip("/").split("/", 3)
    if len(parts) != 4 or parts[0] != "DragonDub" or parts[1] != "CarLauncher-VehicleModels":
        fail(f"URL does not point to this repository: {url}")
    ref, relative = parts[2], unquote(parts[3])
    if ref != "main" and not re.fullmatch(r"[0-9a-f]{40}", ref):
        fail(f"URL must use 'main' or a full immutable commit SHA: {url}")
    path = (ROOT / relative).resolve()
    if ROOT.resolve() not in path.parents:
        fail(f"URL path escapes repository root: {url}")
    return ref, path


def pinned_url(path: Path, ref: str) -> str:
    relative = path.resolve().relative_to(ROOT.resolve()).as_posix()
    return f"{RAW_BASE}/{ref}/{relative}"


def read_glb(path: Path) -> dict:
    data = path.read_bytes()
    if len(data) < 20:
        fail(f"{path}: GLB is too short")
    magic, version, declared_length = struct.unpack_from("<4sII", data, 0)
    if magic != b"glTF" or version != 2 or declared_length != len(data):
        fail(f"{path}: invalid GLB header or declared length")
    offset = 12
    while offset + 8 <= len(data):
        chunk_length, chunk_type = struct.unpack_from("<II", data, offset)
        offset += 8
        end = offset + chunk_length
        if end > len(data):
            fail(f"{path}: GLB chunk exceeds file length")
        if chunk_type == 0x4E4F534A:
            return json.loads(data[offset:end].decode("utf-8").rstrip(" \\t\\r\\n\\0"))
        offset = end
    fail(f"{path}: JSON chunk not found")


def names_from_match(value: dict, key: str) -> set[str]:
    match = value.get("match") or {}
    return set(match.get(key) or [])


def refresh_catalog(catalog: dict, ref: str) -> bool:
    if not re.fullmatch(r"[0-9a-f]{40}", ref):
        fail("--ref must be a full 40-character commit SHA")
    changed = False
    for entry in catalog.get("models") or []:
        asset_ref, asset_path = parse_asset_url(entry["url"])
        config_ref, config_path = parse_asset_url(entry["configUrl"])
        if not asset_path.is_file():
            fail(f"{entry['id']}: GLB not found: {asset_path}")
        if not config_path.is_file():
            fail(f"{entry['id']}: config not found: {config_path}")
        if asset_path.parent != config_path.parent:
            fail(f"{entry['id']}: GLB and config must be stored together")
        data = asset_path.read_bytes()
        read_glb(asset_path)
        config = json.loads(config_path.read_text(encoding="utf-8"))
        if config.get("model", {}).get("asset") != asset_path.name:
            fail(f"{entry['id']}: config model.asset does not match catalog GLB")
        if config.get("model", {}).get("catalogId") != entry["id"]:
            fail(f"{entry['id']}: config catalogId does not match catalog entry")
        updates = {
            "url": pinned_url(asset_path, ref),
            "configUrl": pinned_url(config_path, ref),
            "fileSizeBytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        }
        for key, value in updates.items():
            if entry.get(key) != value:
                entry[key] = value
                changed = True
    if changed:
        catalog["catalogVersion"] = int(catalog.get("catalogVersion", 0)) + 1
    return changed


def validate_model(entry: dict) -> list[str]:
    model_id = entry["id"]
    asset_ref, asset_path = parse_asset_url(entry["url"])
    config_ref, config_path = parse_asset_url(entry["configUrl"])
    if not re.fullmatch(r"[0-9a-f]{40}", asset_ref) or not re.fullmatch(r"[0-9a-f]{40}", config_ref):
        fail(f"{model_id}: published asset and config URLs must use immutable commit SHAs")
    if asset_ref != config_ref:
        fail(f"{model_id}: GLB and config must be pinned to the same commit")
    if not asset_path.is_file():
        fail(f"{model_id}: GLB not found: {asset_path.relative_to(ROOT)}")
    if not config_path.is_file():
        fail(f"{model_id}: config not found: {config_path.relative_to(ROOT)}")

    data = asset_path.read_bytes()
    if len(data) != int(entry["fileSizeBytes"]):
        fail(f"{model_id}: fileSizeBytes mismatch ({len(data)} != {entry['fileSizeBytes']})")
    digest = hashlib.sha256(data).hexdigest()
    if digest != entry["sha256"].lower():
        fail(f"{model_id}: SHA-256 mismatch (catalog={entry['sha256']}, actual={digest})")

    glb = read_glb(asset_path)
    if asset_path.parent != config_path.parent:
        fail(f"{model_id}: GLB and config must be stored together")
    config = json.loads(config_path.read_text(encoding="utf-8"))
    if config.get("model", {}).get("asset") != asset_path.name:
        fail(f"{model_id}: config model.asset does not match the catalog GLB")
    if config.get("schemaVersion") != 1:
        fail(f"{model_id}: unsupported config schema")
    if config.get("model", {}).get("catalogId") != model_id:
        fail(f"{model_id}: config catalogId does not match catalog entry")

    material_names = {item.get("name") for item in glb.get("materials", []) if item.get("name")}
    node_names = {item.get("name") for item in glb.get("nodes", []) if item.get("name")}
    missing_materials: set[str] = set()
    missing_nodes: set[str] = set()

    for rule_name, rule in (config.get("materials") or {}).items():
        selectors = names_from_match(rule, "materialNames")
        missing_materials.update(selectors - material_names)
        missing_nodes.update(names_from_match(rule, "nodeNames") - node_names)
        missing_nodes.update(names_from_match(rule, "parentNodeNames") - node_names)
        if rule.get("role") == "vehicle_paint":
            match = rule.get("match") or {}
            if not selectors or match.get("nodeNames") or match.get("parentNodeNames"):
                fail(f"{model_id}: paint rule '{rule_name}' must use materialNames only")
            if "baseColor" in rule or "colorSource" in rule:
                fail(f"{model_id}: paint color must remain user-controlled in the app")

    for part_name, part in (config.get("parts") or {}).items():
        missing_materials.update(names_from_match(part, "materialNames") - material_names)
        missing_nodes.update(names_from_match(part, "nodeNames") - node_names)
        missing_nodes.update(names_from_match(part, "parentNodeNames") - node_names)

    if missing_materials:
        fail(f"{model_id}: unknown GLB material selectors: {', '.join(sorted(missing_materials))}")
    if missing_nodes:
        fail(f"{model_id}: unknown GLB node selectors: {', '.join(sorted(missing_nodes))}")

    wheels = {
        name: part
        for name, part in (config.get("parts") or {}).items()
        if part.get("detached") and part.get("role") == "wheel"
    }
    if len(wheels) != 4:
        fail(f"{model_id}: expected four detached wheel parts, found {len(wheels)}")
    wheel_positions = {(part.get("axle"), part.get("side")) for part in wheels.values()}
    expected_wheel_positions = {
        ("front", "left"), ("front", "right"),
        ("rear", "left"), ("rear", "right"),
    }
    if wheel_positions != expected_wheel_positions:
        fail(f"{model_id}: detached wheel definitions must cover front/rear and left/right exactly once")

    warnings = []
    pending = sorted(name for name, part in wheels.items() if part.get("calibrationRequired"))
    if pending:
        warnings.append(f"{model_id}: wheel calibration still pending for {', '.join(pending)}")
    if (entry.get("license") or {}).get("id") == "UNVERIFIED":
        warnings.append(f"{model_id}: redistribution license is not verified")
    print(f"OK  {model_id}: {len(material_names)} GLB materials, {len(node_names)} nodes, "
          f"{len(wheels)} detached wheels, {len(data):,} bytes, SHA-256 {digest}")
    return warnings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="regenerate hashes, sizes and pinned URLs")
    parser.add_argument("--ref", help="full commit SHA containing the model/config files (required with --write)")
    args = parser.parse_args()
    if args.write and not args.ref:
        parser.error("--write requires --ref <full-commit-sha>")

    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    if catalog.get("schemaVersion") != 1:
        fail("Unsupported catalog schema")
    entries = catalog.get("models") or []
    ids = [entry.get("id") for entry in entries]
    if len(ids) != len(set(ids)):
        fail("Catalog contains duplicate model IDs")

    if args.write:
        if refresh_catalog(catalog, args.ref):
            CATALOG.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
            print(f"Updated catalog.json to catalogVersion {catalog['catalogVersion']}")
        else:
            print("catalog.json already matches all local model assets")

    warnings = []
    for entry in entries:
        warnings.extend(validate_model(entry))
    for warning in warnings:
        print(f"WARN {warning}")
    print(f"Validated {len(entries)} vehicle model(s).")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, KeyError, TypeError, ValueError, json.JSONDecodeError) as error:
        print(f"ERROR {error}", file=sys.stderr)
        raise SystemExit(1)
