"""
Shared Photorealistic Material Palette for the Hexagonal Kaolin Mechanism Shot.

Combines the delivered film's photoreal mineral & lighting quality (ochre/feldspar/ash/ivory/iron
kaolin PBR shaders, AgX High Contrast, Fog Glow) with clean colour-coded reagents matching the
3 jars in shot II (trio.py):
  - Chitosan (0.5%)       : Cyan         (0.014, 0.64, 1.0)
  - PAC (10 mg/mL)        : Golden Amber (1.0,   0.37, 0.03)
  - Anionic PAM (25 mg/mL): Pearl White  (0.84,  0.88, 0.90)
  - Negative '−' / shell  : Coral Red    (1.0,   0.26, 0.18)
"""

import bpy


def _pbr_mineral(name, col, rough=0.46, sss=0.10):
    """Photoreal layered kaolin crystal shader: subtle noise bump, roughness breakup, micro-SSS."""
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    lk = nt.links.new

    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.location = (-900, 0)

    # Fine crystalline basal cleavage grain
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.location = (-660, 120)
    noise.inputs["Scale"].default_value = 42.0
    noise.inputs["Detail"].default_value = 7.0
    noise.inputs["Roughness"].default_value = 0.62
    lk(tc.outputs["Object"], noise.inputs["Vector"])

    # Gentle warm mineral tonal variation
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.location = (-400, 180)
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (col[0] * 0.58, col[1] * 0.58, col[2] * 0.58, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (min(1.0, col[0] * 1.24), min(1.0, col[1] * 1.24), min(1.0, col[2] * 1.24), 1.0)
    lk(noise.outputs["Factor"], ramp.inputs["Fac"])
    lk(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.location = (-400, -40)
    rmap.inputs["From Min"].default_value = 0.25
    rmap.inputs["From Max"].default_value = 0.75
    rmap.inputs["To Min"].default_value = max(0.24, rough - 0.14)
    rmap.inputs["To Max"].default_value = min(0.84, rough + 0.16)
    lk(noise.outputs["Factor"], rmap.inputs["Value"])
    lk(rmap.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.location = (-360, -240)
    bump.inputs["Strength"].default_value = 0.26
    bump.inputs["Distance"].default_value = 0.0028
    lk(noise.outputs["Factor"], bump.inputs["Height"])
    lk(bump.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Specular IOR Level"].default_value = 0.48
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.16
        bsdf.inputs["Coat Roughness"].default_value = 0.28
    if "Subsurface Weight" in bsdf.inputs and sss > 0:
        bsdf.inputs["Subsurface Weight"].default_value = sss
        bsdf.inputs["Subsurface Radius"].default_value = (0.45, 0.38, 0.28)
        bsdf.inputs["Subsurface Scale"].default_value = 0.012
    return m


def _polymer_mat(name, col, emit_col=None, emit_str=0.0, rough=0.16, coat=0.72, metallic=0.0):
    """Smooth glossy/clearcoat polymer shader (zero transmission for fast, clean EEVEE renders)."""
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*col, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.09
    if emit_col and emit_str > 0:
        bsdf.inputs["Emission Color"].default_value = (*emit_col, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return m


def _emissive_glyph_mat(name, col, strength=3.6, alpha=1.0):
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*col, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.14
    bsdf.inputs["Emission Color"].default_value = (*col, 1.0)
    bsdf.inputs["Emission Strength"].default_value = strength
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        if hasattr(m, "surface_render_method"):
            m.surface_render_method = "BLENDED"
    return m


def _fresnel_shell_mat(name):
    """Soft rim-lit electrostatic charge halo driven per-object via Object Info Color + Alpha."""
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    lk = nt.links.new

    oi = nt.nodes.new("ShaderNodeObjectInfo")
    oi.location = (-600, 120)

    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.location = (-600, -140)
    lw.inputs["Blend"].default_value = 0.58

    rim = nt.nodes.new("ShaderNodeMath")
    rim.operation = "POWER"
    rim.inputs[1].default_value = 2.6
    rim.location = (-360, -140)
    lk(lw.outputs["Facing"], rim.inputs[0])

    alpha_mul = nt.nodes.new("ShaderNodeMath")
    alpha_mul.operation = "MULTIPLY"
    alpha_mul.location = (-160, -140)
    lk(rim.outputs["Value"], alpha_mul.inputs[0])
    lk(oi.outputs["Alpha"], alpha_mul.inputs[1])

    lk(oi.outputs["Color"], bsdf.inputs["Base Color"])
    lk(oi.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 2.2
    bsdf.inputs["Roughness"].default_value = 0.18
    lk(alpha_mul.outputs["Value"], bsdf.inputs["Alpha"])
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"
    return m


def _object_tint_glyph_mat(name, strength=4.2):
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    oi.location = (-400, 80)
    nt.links.new(oi.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(oi.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = strength
    bsdf.inputs["Roughness"].default_value = 0.15
    nt.links.new(oi.outputs["Alpha"], bsdf.inputs["Alpha"])
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"
    return m


def build_palette() -> dict:
    # Exact 5 photorealistic kaolin mineral tones from delivered macro.py
    clays = [
        _pbr_mineral("Mech / Kaolin Ochre", (0.46, 0.25, 0.115), rough=0.48, sss=0.12),
        _pbr_mineral("Mech / Kaolin Feldspar", (0.58, 0.45, 0.30), rough=0.44, sss=0.10),
        _pbr_mineral("Mech / Kaolin Ash", (0.28, 0.23, 0.185), rough=0.52, sss=0.06),
        _pbr_mineral("Mech / Kaolin Ivory", (0.68, 0.62, 0.49), rough=0.42, sss=0.14),
        _pbr_mineral("Mech / Kaolin Iron", (0.20, 0.125, 0.075), rough=0.50, sss=0.06),
    ]

    return {
        "clays": clays,
        "charge_shell": _fresnel_shell_mat("Mech / Electrostatic Shell"),
        "ring_flash": _object_tint_glyph_mat("Mech / Pulse Ring", strength=4.8),
        "minus_glyph": _emissive_glyph_mat("Mech / Minus Glyph", (1.0, 0.26, 0.18), strength=3.9),
        "plus_glyph": _emissive_glyph_mat("Mech / Plus Chitosan", (0.04, 0.84, 1.0), strength=4.4),
        "pac_plus_glyph": _emissive_glyph_mat("Mech / Plus PAC", (1.0, 0.56, 0.08), strength=4.5),
        "chitosan_chain": _polymer_mat("Mech / Chitosan Polymer", (0.016, 0.66, 1.0), (0.014, 0.64, 1.0), emit_str=1.65, rough=0.14, coat=0.78),
        "chitosan_bead": _polymer_mat("Mech / Chitosan Bead", (0.08, 0.84, 1.0), (0.02, 0.72, 1.0), emit_str=2.35, rough=0.10, coat=0.88),
        "pac_ion": _polymer_mat("Mech / PAC Ion", (1.0, 0.42, 0.04), (1.0, 0.36, 0.02), emit_str=2.1, rough=0.14, coat=0.75),
        "pam_chain": _polymer_mat("Mech / Anionic PAM Chain", (0.88, 0.92, 0.95), (0.68, 0.84, 0.92), emit_str=0.95, rough=0.14, coat=0.90),
        "pam_bead": _polymer_mat("Mech / Anionic PAM Bead", (0.94, 0.97, 1.0), (0.72, 0.90, 0.98), emit_str=1.55, rough=0.08, coat=0.92),
        "pore_water": _polymer_mat("Mech / Pore Water", (0.58, 0.88, 1.0), (0.36, 0.76, 1.0), emit_str=1.8, rough=0.04, coat=0.95),
        "dust_cool": _emissive_glyph_mat("Mech / Dust Cool", (0.38, 0.68, 0.86), strength=0.65),
        "dust_warm": _emissive_glyph_mat("Mech / Dust Warm", (0.74, 0.56, 0.38), strength=0.45),
    }
