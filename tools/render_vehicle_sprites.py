#!/usr/bin/env python3
"""Render layered rear-view vehicle sprites from a GLB using Blender.

Run with:
  blender --background --python tools/render_vehicle_sprites.py -- \
    --model models/brand/model/model.glb \
    --config models/brand/model/config.json \
    --output models/brand/model/render

The model config must contain renderAssets.camera with front/rear reference nodes,
upVector and framing values, plus renderAssets.layers material-key mappings.
Camera references and framing remain model-specific.
"""
from __future__ import annotations

import argparse
import json
import math
import hashlib
import os
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector, Quaternion


ANGLES = (-45, -30, -15, 0, 15, 30, 45)
LIGHT_COLORS = {
    "lowBeam": (0.92, 0.96, 1.0, 1.0),
    "highBeam": (1.0, 1.0, 0.92, 1.0),
    "tailLight": (1.0, 0.015, 0.01, 1.0),
    "brakeLight": (1.0, 0.0, 0.0, 1.0),
    "thirdBrakeLight": (1.0, 0.0, 0.0, 1.0),
    "indicatorLeft": (1.0, 0.28, 0.005, 1.0),
    "indicatorRight": (1.0, 0.28, 0.005, 1.0),
    "reverseLight": (0.92, 0.96, 1.0, 1.0),
    "fogLight": (1.0, 0.82, 0.55, 1.0),
}


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--resolution", type=int, default=1024, help="Render height in pixels")
    parser.add_argument("--aspect-ratio", type=float, default=1.25)
    parser.add_argument("--samples", type=int, default=32)
    return parser.parse_args(argv)


def read_config(path: Path):
    config = json.loads(path.read_text(encoding="utf-8"))
    render = config.get("renderAssets") or {}
    camera = render.get("camera") or {}
    required = ("frontReferenceNode", "rearReferenceNode", "upVector", "distance", "height", "orthoScale")
    missing = [key for key in required if key not in camera]
    if missing:
        raise ValueError(
            "renderAssets.camera needs calibrated model references and framing values: "
            + ", ".join(missing)
        )
    if render.get("defaultView", "rear") != "rear":
        raise ValueError("The first sprite pipeline only supports defaultView='rear'.")
    if tuple(render.get("yawAngles") or ()) != ANGLES:
        raise ValueError("renderAssets.yawAngles must match the seven supported rear angles.")
    if len(camera.get("upVector") or []) != 3:
        raise ValueError("renderAssets.camera.upVector must contain three coordinates.")
    if any(float(camera[key]) <= 0.0 for key in ("distance", "height", "orthoScale")):
        raise ValueError("Camera distance, height and orthoScale must be positive.")
    layers = render.get("layers") or {}
    if "bodyPaint" not in layers:
        raise ValueError("renderAssets.layers.bodyPaint must reference a paint material config key.")
    return config, render, camera, layers


def collect_material_names(config, layers):
    materials = config.get("materials") or {}
    result = {}
    for layer_name, config_keys in layers.items():
        if isinstance(config_keys, str):
            config_keys = [config_keys]
        names = set()
        for key in config_keys:
            entry = materials.get(key)
            if not entry:
                raise ValueError(f"Unknown materials config key '{key}' for layer '{layer_name}'.")
            names.update((entry.get("match") or {}).get("materialNames") or [])
        result[layer_name] = names
    return result


def import_model(model_path: Path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(model_path))
    meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    if not meshes:
        raise RuntimeError("The GLB import produced no mesh objects.")
    return meshes


def resolve_rear_camera(meshes, camera_config):
    def resolve_node(name):
        direct = bpy.data.objects.get(name)
        if direct is not None:
            return direct
        candidates = [obj for obj in bpy.data.objects if obj.name.split(".")[0] == name]
        return candidates[0] if len(candidates) == 1 else None

    front = resolve_node(camera_config["frontReferenceNode"])
    rear = resolve_node(camera_config["rearReferenceNode"])
    if front is None or rear is None:
        raise ValueError(
            "Rear camera reference nodes were not found in the imported GLB: "
            + str(camera_config["frontReferenceNode"]) + " / "
            + str(camera_config["rearReferenceNode"])
        )

    up = Vector(camera_config["upVector"]).normalized()
    rear_direction = rear.matrix_world.translation - front.matrix_world.translation
    rear_direction -= up * rear_direction.dot(up)
    if rear_direction.length < 1e-4:
        raise ValueError("Front and rear camera reference nodes have no horizontal separation.")
    rear_direction.normalize()

    world_corners = [
        obj.matrix_world @ Vector(corner)
        for obj in meshes
        for corner in obj.bound_box
    ]
    minimum = Vector((
        min(point.x for point in world_corners),
        min(point.y for point in world_corners),
        min(point.z for point in world_corners),
    ))
    maximum = Vector((
        max(point.x for point in world_corners),
        max(point.y for point in world_corners),
        max(point.z for point in world_corners),
    ))
    target = (minimum + maximum) * 0.5 + up * float(camera_config.get("targetHeightOffset", 0.0))
    position = (
        target
        + rear_direction * float(camera_config["distance"])
        + up * float(camera_config["height"])
    )
    return position, target, up, up


def make_material(name, color, alpha=1.0, emission=False):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    nodes = material.node_tree.nodes
    nodes.clear()
    output = nodes.new("ShaderNodeOutputMaterial")
    if alpha <= 0.0:
        shader = nodes.new("ShaderNodeBsdfTransparent")
    elif emission:
        shader = nodes.new("ShaderNodeEmission")
        shader.inputs["Color"].default_value = color
        shader.inputs["Strength"].default_value = 1.0
    else:
        shader = nodes.new("ShaderNodeBsdfPrincipled")
        shader.inputs["Base Color"].default_value = color
        shader.inputs["Alpha"].default_value = alpha
        shader.inputs["Roughness"].default_value = 1.0
    material.node_tree.links.new(shader.outputs[0], output.inputs["Surface"])
    if alpha < 1.0:
        try:
            material.surface_render_method = "DITHERED"
        except Exception:
            pass
    return material


def setup_scene(camera_config, resolution, aspect_ratio, samples):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = int(round(resolution * aspect_ratio))
    scene.render.resolution_y = resolution
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = True
    scene.render.image_settings.color_depth = "8"
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.eevee.taa_render_samples = samples
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "Medium High Contrast"
    scene.render.filepath = "//sprite.png"

    camera_data = bpy.data.cameras.new("VehicleSpriteCamera")
    camera = bpy.data.objects.new("VehicleSpriteCamera", camera_data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera_data.type = "ORTHO"
    camera_data.ortho_scale = float(camera_config.get("orthoScale", 5.0))
    return scene, camera


def point_camera(camera, position, target, up):
    camera.location = position
    forward = (target - position).normalized()
    right = forward.cross(up).normalized()
    corrected_up = right.cross(forward).normalized()
    # Camera local axes are +X right, +Y up and -Z forward.
    rotation_matrix = Matrix((right, corrected_up, -forward)).transposed()
    camera.rotation_euler = rotation_matrix.to_euler()


def configure_lighting(scene):
    world = bpy.data.worlds.new("VehicleSpriteWorld")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.32, 0.36, 0.42, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.45
    scene.world = world
    light_data = bpy.data.lights.new("VehicleSpriteKey", "AREA")
    light_data.energy = 900
    light_data.shape = "DISK"
    light_data.size = 5
    light = bpy.data.objects.new("VehicleSpriteKey", light_data)
    scene.collection.objects.link(light)
    light.location = (4, -5, 6)
    light.rotation_euler = (math.radians(25), 0, math.radians(35))


def render_pass(scene, meshes, original_slots, material_lookup, selected_names,
                output_path, mode, color=(1, 1, 1, 1)):
    transparent = make_material("SpriteTransparent", (0, 0, 0, 0), alpha=0)
    selected = make_material(
        "SpriteLayer_" + mode,
        color,
        alpha=1,
        emission=(mode != "body"),
    )
    try:
        for obj in meshes:
            for index, original in enumerate(original_slots[obj.name]):
                source_name = original.name if original else ""
                keep = mode == "body" and source_name not in material_lookup["all_lights"]
                if mode == "paintMask":
                    keep = source_name in selected_names
                elif mode not in ("body", "paintMask"):
                    keep = source_name in selected_names
                if not keep:
                    obj.material_slots[index].material = transparent
                elif mode == "body":
                    obj.material_slots[index].material = original
                else:
                    obj.material_slots[index].material = selected
        scene.render.filepath = str(output_path)
        bpy.ops.render.render(write_still=True)
    finally:
        for obj in meshes:
            for index, original in enumerate(original_slots[obj.name]):
                obj.material_slots[index].material = original
        bpy.data.materials.remove(transparent)
        bpy.data.materials.remove(selected)


def main():
    args = parse_args()
    model_path = Path(args.model).resolve()
    config_path = Path(args.config).resolve()
    output_root = Path(args.output).resolve()
    config, render_config, camera_config, layer_config = read_config(config_path)
    layer_names = collect_material_names(config, layer_config)

    meshes = import_model(model_path)
    available = {
        slot.material.name
        for obj in meshes
        for slot in obj.material_slots
        if slot.material is not None
    }
    missing = {
        layer: sorted(names - available)
        for layer, names in layer_names.items()
        if names - available
    }
    if missing:
        raise ValueError("Configured sprite materials not found in GLB: " + json.dumps(missing))

    original_slots = {
        obj.name: [slot.material for slot in obj.material_slots]
        for obj in meshes
    }
    all_lights = set()
    for key, names in layer_names.items():
        if key not in ("bodyPaint",):
            all_lights.update(names)
    material_lookup = {"all_lights": all_lights}

    if args.aspect_ratio <= 0.0 or args.aspect_ratio > 3.0:
        raise ValueError("--aspect-ratio must be between 0 and 3.")
    scene, camera = setup_scene(camera_config, args.resolution, args.aspect_ratio, args.samples)
    configure_lighting(scene)
    base_position, target, up, yaw_axis = resolve_rear_camera(meshes, camera_config)
    yaw_axis.normalize()
    base_offset = base_position - target

    output_root.mkdir(parents=True, exist_ok=True)
    generated = []
    for angle in ANGLES:
        rotation = Quaternion(yaw_axis, math.radians(angle))
        position = target + rotation @ base_offset
        point_camera(camera, position, target, up)
        angle_dir = output_root / "rear" / f"{angle:+03d}"
        angle_dir.mkdir(parents=True, exist_ok=True)

        passes = [("body", all_names(layer_names))]
        for semantic, material_names in layer_names.items():
            if semantic == "bodyPaint" or not material_names:
                continue
            passes.append((semantic, material_names))
        for pass_name, names in passes:
            if pass_name == "body":
                selected = set(available) - all_lights
            else:
                selected = names
            render_pass(
                scene, meshes, original_slots, material_lookup, selected,
                angle_dir / f"{pass_name}.png",
                "body" if pass_name == "body" else pass_name,
                LIGHT_COLORS.get(pass_name, (1, 1, 1, 1)),
            )
            generated.append(str(angle_dir / f"{pass_name}.png"))

        # Paint mask is a dedicated white alpha layer, separate from the body pass.
        render_pass(
            scene, meshes, original_slots, material_lookup,
            layer_names["bodyPaint"], angle_dir / "paintMask.png",
            "paintMask",
        )
        generated.append(str(angle_dir / "paintMask.png"))

    asset_records = {}
    for asset_path in generated:
        file_path = Path(asset_path)
        relative_path = file_path.relative_to(output_root).as_posix()
        payload = file_path.read_bytes()
        asset_records[relative_path] = {
            "bytes": len(payload),
            "sha256": hashlib.sha256(payload).hexdigest(),
        }

    manifest = {
        "schemaVersion": 1,
        "defaultView": "rear",
        "cameraCalibrationStatus": camera_config.get("calibrationStatus", "provisional"),
        "yawAngles": list(ANGLES),
        "layers": sorted({Path(path).name.removesuffix(".png") for path in generated}),
        "assets": asset_records,
        "sourceModel": str(model_path.name),
        "generatedBy": "tools/render_vehicle_sprites.py",
    }
    (output_root / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Generated {len(generated)} PNG layers under {output_root}")


def all_names(layer_names):
    return set().union(*layer_names.values()) if layer_names else set()


if __name__ == "__main__":
    main()
