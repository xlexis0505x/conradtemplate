"""
Export beveled hexagonal kaolin crystal platelet meshes (hex_clay.glb) for BioRelayScene.
Reuses make_hex_platelet_mesh from scripts/cinema_v2/mechanism/icons.py for consistent photoreal mineral geometry.
"""

import os
import sys
from pathlib import Path
import bpy

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.cinema_v2.mechanism.icons import make_hex_platelet_mesh

OUT_GLB = REPO_ROOT / "conrad.prototype" / "models" / "hex_clay.glb"


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)

    # Neutral matte mineral placeholder material (Three.js overrides per-instance colors across 5 kaolin tones)
    mat = bpy.data.materials.new(name="Mat_HexKaolin")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.58, 0.45, 0.30, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.48
    bsdf.inputs["Metallic"].default_value = 0.0

    m_flat = make_hex_platelet_mesh("HexClay_Flat_Mesh", radius=0.072, height=0.022, mat=mat, stacked=False)
    o_flat = bpy.data.objects.new("HexClay_Flat", m_flat)
    bpy.context.scene.collection.objects.link(o_flat)

    m_stack = make_hex_platelet_mesh("HexClay_Stacked_Mesh", radius=0.074, height=0.024, mat=mat, stacked=True)
    o_stack = bpy.data.objects.new("HexClay_Stacked", m_stack)
    bpy.context.scene.collection.objects.link(o_stack)

    os.makedirs(OUT_GLB.parent, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    o_flat.select_set(True)
    o_stack.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=str(OUT_GLB),
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_draco_mesh_compression_enable=True,
        export_draco_mesh_compression_level=6,
        export_materials="EXPORT",
    )
    print(f"HEX_CLAY_EXPORTED glb={OUT_GLB} size_kb={OUT_GLB.stat().st_size / 1024.0:.1f}")


if __name__ == "__main__":
    main()
