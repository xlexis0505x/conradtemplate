"""
Cinema-Grade Subsea PBR & Volumetric Material Library for Blender 5.3 (V3 — Chitosan / PAC / Anionic PAM).

Updated Chemistry Visual Palette (Dec 20, 2026 lab report):
  01. Chitosan (0.5%)        — Luminous translucent Ocean Cyan (charge neutralisation / bio-polymer aid)
  02. PAC (10 mg/mL)         — Warm translucent Golden Amber-Yellow (inorganic coagulant / micro-clumping)
  03. Anionic PAM (25 mg/mL) — Pearlescent Aqua-Silver silk (long-chain polymeric bridging -> large heavy flocs)
"""

import bpy
from . import (
    SONAR_LOCK_FRAME,
    CHITOSAN_START,
    CHITOSAN_END,
    PAC_START,
    PAC_END,
    PAM_START,
    PAM_END,
    STEADY_TERNARY_START,
    FRAME_END,
)


def _add_wet_industrial_weathering(nt, bsdf, base_color, mud_color=(0.065, 0.056, 0.046, 1.0),
                                   base_rough=0.40, noise_scale=11.0, bump_strength=0.05,
                                   mud_amount=0.28):
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    tex_coord.location = (-920, 0)

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.location = (-680, 160)
    noise.inputs["Scale"].default_value = noise_scale
    noise.inputs["Detail"].default_value = 7.0
    noise.inputs["Roughness"].default_value = 0.60
    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])

    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.location = (-680, -140)
    vor.inputs["Scale"].default_value = noise_scale * 2.2
    nt.links.new(tex_coord.outputs["Object"], vor.inputs["Vector"])

    silt_ramp = nt.nodes.new("ShaderNodeValToRGB")
    silt_ramp.location = (-440, -140)
    silt_ramp.color_ramp.elements[0].position = 0.34
    silt_ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    silt_ramp.color_ramp.elements[1].position = 0.80
    silt_ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(noise.outputs["Factor"], silt_ramp.inputs["Fac"])

    mud_fac = nt.nodes.new("ShaderNodeMath")
    mud_fac.operation = "MULTIPLY"
    mud_fac.inputs[1].default_value = mud_amount
    mud_fac.location = (-200, -140)
    nt.links.new(silt_ramp.outputs["Color"], mud_fac.inputs[0])

    col_mix = nt.nodes.new("ShaderNodeMix")
    col_mix.data_type = "RGBA"
    col_mix.location = (-200, 180)
    col_mix.inputs[6].default_value = (*base_color, 1.0)
    col_mix.inputs[7].default_value = mud_color
    nt.links.new(mud_fac.outputs["Value"], col_mix.inputs["Factor"])
    nt.links.new(col_mix.outputs[2], bsdf.inputs["Base Color"])

    r_map = nt.nodes.new("ShaderNodeMapRange")
    r_map.location = (-430, 60)
    r_map.inputs["From Min"].default_value = 0.25
    r_map.inputs["From Max"].default_value = 0.75
    r_map.inputs["To Min"].default_value = max(0.06, base_rough - 0.11)
    r_map.inputs["To Max"].default_value = min(0.90, base_rough + 0.13)
    nt.links.new(noise.outputs["Factor"], r_map.inputs["Value"])
    nt.links.new(r_map.outputs["Result"], bsdf.inputs["Roughness"])

    h_mix = nt.nodes.new("ShaderNodeMath")
    h_mix.operation = "MULTIPLY_ADD"
    h_mix.inputs[1].default_value = 0.25
    h_mix.location = (-430, -320)
    nt.links.new(vor.outputs["Distance"], h_mix.inputs[0])
    nt.links.new(noise.outputs["Factor"], h_mix.inputs[2])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.location = (-200, -320)
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.005
    nt.links.new(h_mix.outputs["Value"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])


def make_industrial_mat(name, color, roughness=0.40, metallic=0.35, coat=0.38, coat_rough=0.13,
                        noise_scale=11.0, bump_strength=0.04, mud_amount=0.26):
    mat = bpy.data.materials.new(name=name)
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = coat_rough
    _add_wet_industrial_weathering(
        nt,
        bsdf,
        base_color=color,
        base_rough=roughness,
        noise_scale=noise_scale,
        bump_strength=bump_strength,
        mud_amount=mud_amount,
    )
    return mat


def make_smooth_polymer_mat(name, color, roughness=0.28, metallic=0.06, coat=0.38, coat_rough=0.18):
    """Clean, silky-smooth, zero-bump shader for reagent vessels (zero sparkly/bubbly Voronoi grain!)."""
    mat = bpy.data.materials.new(name=name)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = coat_rough
    return mat


def make_emissive_mat(name, base_col, emit_col, strength=4.0, roughness=0.12, alpha=1.0, coat=0.6):
    mat = bpy.data.materials.new(name=name)
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base_col, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Emission Color"].default_value = (*emit_col, 1.0)
    bsdf.inputs["Emission Strength"].default_value = strength
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.08
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        if hasattr(mat, "surface_render_method"):
            mat.surface_render_method = "BLENDED"
    return mat


def _kf_socket(socket, frame: int, value):
    socket.default_value = value
    socket.keyframe_insert(data_path="default_value", frame=frame)


def make_turbulent_plume_volume(name, scatter_col, absorb_col, base_density=0.72,
                                emit_col=(0.0, 0.0, 0.0), emit_strength=0.0,
                                noise_scale=2.2, speed_x=0.032, speed_z=0.014,
                                anisotropy=0.48, falloff_power=2.5):
    """
    Smooth, clean 3D-Noise-modulated Principled Volume using Generated coords so
    scaling never stretches noise into streaks.
    """
    mat = bpy.data.materials.new(name=name)
    nt = mat.node_tree
    for node in list(nt.nodes):
        if node.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(node)
    out = nt.nodes.get("Material Output")
    out.location = (680, 0)

    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.location = (400, 0)
    pv.inputs["Color"].default_value = (*scatter_col, 1.0)
    pv.inputs["Absorption Color"].default_value = (*absorb_col, 1.0)
    pv.inputs["Anisotropy"].default_value = anisotropy
    pv.inputs["Emission Color"].default_value = (*emit_col, 1.0)
    pv.inputs["Emission Strength"].default_value = emit_strength
    nt.links.new(pv.outputs["Volume"], out.inputs["Volume"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.location = (-1080, 0)

    dist = nt.nodes.new("ShaderNodeVectorMath")
    dist.operation = "DISTANCE"
    dist.inputs[1].default_value = (0.5, 0.5, 0.5)
    dist.location = (-840, 200)
    nt.links.new(tc.outputs["Generated"], dist.inputs[0])

    falloff = nt.nodes.new("ShaderNodeMapRange")
    falloff.interpolation_type = "SMOOTHSTEP"
    falloff.inputs["From Min"].default_value = 0.05
    falloff.inputs["From Max"].default_value = 0.47
    falloff.inputs["To Min"].default_value = 1.0
    falloff.inputs["To Max"].default_value = 0.0
    falloff.location = (-610, 200)
    nt.links.new(dist.outputs["Value"], falloff.inputs["Value"])

    soft_env = nt.nodes.new("ShaderNodeMath")
    soft_env.operation = "POWER"
    soft_env.inputs[1].default_value = falloff_power
    soft_env.location = (-390, 200)
    nt.links.new(falloff.outputs["Result"], soft_env.inputs[0])

    advect = nt.nodes.new("ShaderNodeMapping")
    advect.location = (-840, -140)
    nt.links.new(tc.outputs["Generated"], advect.inputs["Vector"])

    drv_x = advect.inputs["Location"].driver_add("default_value", 0).driver
    drv_x.expression = f"-frame * {speed_x:.5f}"
    drv_z = advect.inputs["Location"].driver_add("default_value", 2).driver
    drv_z.expression = f"-frame * {speed_z:.5f}"

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.location = (-610, -140)
    noise.inputs["Scale"].default_value = noise_scale
    noise.inputs["Detail"].default_value = 5.0
    noise.inputs["Roughness"].default_value = 0.58
    noise.inputs["Distortion"].default_value = 0.30
    nt.links.new(advect.outputs["Vector"], noise.inputs["Vector"])

    n_remap = nt.nodes.new("ShaderNodeMapRange")
    n_remap.interpolation_type = "SMOOTHSTEP"
    n_remap.inputs["From Min"].default_value = 0.28
    n_remap.inputs["From Max"].default_value = 0.78
    n_remap.inputs["To Min"].default_value = 0.14
    n_remap.inputs["To Max"].default_value = 1.28
    n_remap.location = (-390, -140)
    nt.links.new(noise.outputs["Factor"], n_remap.inputs["Value"])

    modulate = nt.nodes.new("ShaderNodeMath")
    modulate.operation = "MULTIPLY"
    modulate.location = (-150, 80)
    nt.links.new(soft_env.outputs["Value"], modulate.inputs[0])
    nt.links.new(n_remap.outputs["Result"], modulate.inputs[1])

    dens = nt.nodes.new("ShaderNodeMath")
    dens.name = "DensityGain"
    dens.operation = "MULTIPLY"
    dens.inputs[1].default_value = base_density
    dens.location = (110, 80)
    nt.links.new(modulate.outputs["Value"], dens.inputs[0])
    nt.links.new(dens.outputs["Value"], pv.inputs["Density"])

    return mat


def build_material_library() -> dict:
    """Create and return the complete dictionary of scene materials."""
    mats = {}

    # ── 1. Hero Crawler & Dosing Module Industrial Subsea Palette ────────────
    mats["graphite"] = make_industrial_mat(
        "Mat_Graphite_Wet", (0.032, 0.038, 0.048), roughness=0.36, metallic=0.46, coat=0.52, mud_amount=0.22
    )
    mats["graphite_lid"] = make_industrial_mat(
        "Mat_GraphiteLid_Wet", (0.052, 0.060, 0.074), roughness=0.33, metallic=0.50, coat=0.56, mud_amount=0.16
    )
    mats["buoyancy"] = make_industrial_mat(
        "Mat_Buoyancy_Syntactic", (0.095, 0.112, 0.135), roughness=0.38, metallic=0.20, coat=0.54, mud_amount=0.18
    )
    mats["titanium"] = make_industrial_mat(
        "Mat_Titanium_Grade5", (0.52, 0.56, 0.62), roughness=0.24, metallic=0.92, coat=0.34,
        noise_scale=20.0, bump_strength=0.020, mud_amount=0.14
    )
    mats["chrome"] = make_industrial_mat(
        "Mat_Chrome_Hydraulic", (0.80, 0.83, 0.87), roughness=0.09, metallic=0.98, coat=0.44,
        noise_scale=28.0, bump_strength=0.006, mud_amount=0.04
    )
    mats["dark_steel"] = make_industrial_mat(
        "Mat_DarkSteel_Subsea", (0.125, 0.138, 0.158), roughness=0.32, metallic=0.86, coat=0.36, mud_amount=0.24
    )
    mats["sled"] = make_industrial_mat(
        "Mat_Sled_Armor", (0.055, 0.062, 0.074), roughness=0.40, metallic=0.66, coat=0.32, mud_amount=0.34
    )
    mats["brass"] = make_industrial_mat(
        "Mat_Brass_Machined", (0.68, 0.52, 0.24), roughness=0.22, metallic=0.92, coat=0.32,
        noise_scale=24.0, bump_strength=0.018, mud_amount=0.10
    )
    mats["rubber"] = make_industrial_mat(
        "Mat_Rubber_Tracks", (0.018, 0.020, 0.025), roughness=0.76, metallic=0.04, coat=0.20,
        noise_scale=16.0, bump_strength=0.065, mud_amount=0.40
    )
    mats["liner"] = make_industrial_mat(
        "Mat_Cavity_Liner", (0.008, 0.010, 0.014), roughness=0.82, metallic=0.12, coat=0.10, mud_amount=0.28
    )
    mats["hazard_amber"] = make_industrial_mat(
        "Mat_Safety_Amber", (0.84, 0.48, 0.05), roughness=0.30, metallic=0.15, coat=0.60, mud_amount=0.18
    )

    # ── 2. Cartridge Shells, Sight-Glass & Internal Glowing Reagents ─────────
    # Silky-smooth zero-bump vessels (removes sparkling/bubbly firefly highlights!)
    mats["tank_chitosan"] = make_smooth_polymer_mat("Mat_Tank_Chitosan", (0.08, 0.50, 0.74), roughness=0.26, coat=0.36, coat_rough=0.18)
    mats["tank_pac"] = make_smooth_polymer_mat("Mat_Tank_PAC", (0.78, 0.54, 0.09), roughness=0.28, coat=0.36, coat_rough=0.18)
    mats["tank_pam"] = make_smooth_polymer_mat("Mat_Tank_AnionicPAM", (0.14, 0.62, 0.50), roughness=0.26, coat=0.38, coat_rough=0.18)

    sg = bpy.data.materials.new("Mat_SightGlass")
    sg_bsdf = sg.node_tree.nodes.get("Principled BSDF")
    sg_bsdf.inputs["Base Color"].default_value = (0.80, 0.94, 1.0, 1.0)
    sg_bsdf.inputs["Roughness"].default_value = 0.04
    sg_bsdf.inputs["IOR"].default_value = 1.49
    sg_bsdf.inputs["Alpha"].default_value = 0.16
    if hasattr(sg, "surface_render_method"):
        sg.surface_render_method = "BLENDED"
    mats["sight_glass"] = sg

    mats["fluid_chitosan"] = make_emissive_mat(
        "Mat_Fluid_Chitosan", (0.04, 0.80, 1.0), (0.02, 0.78, 1.0), strength=5.0, roughness=0.08
    )
    mats["fluid_pac"] = make_emissive_mat(
        "Mat_Fluid_PAC", (1.0, 0.70, 0.10), (1.0, 0.64, 0.06), strength=5.0, roughness=0.10
    )
    mats["fluid_pam"] = make_emissive_mat(
        "Mat_Fluid_AnionicPAM", (0.36, 0.98, 0.78), (0.28, 0.95, 0.72), strength=5.0, roughness=0.06
    )

    # ── 3. Practical Vehicle Lamps, Animated Telemetry & Solenoid Rings ──────
    mats["headlight"] = make_emissive_mat(
        "Mat_Subsea_Headlight", (0.94, 0.98, 1.0), (0.86, 0.96, 1.0), strength=28.0, roughness=0.04
    )
    mats["rear_flood"] = make_emissive_mat(
        "Mat_Rear_Floodlight", (0.90, 0.96, 1.0), (0.80, 0.93, 1.0), strength=14.0, roughness=0.06
    )
    mats["adcp_lens"] = make_emissive_mat(
        "Mat_ADCP_Sapphire", (0.04, 0.34, 0.48), (0.06, 0.80, 1.0), strength=3.6, roughness=0.05, coat=0.95
    )

    strobe = make_emissive_mat("Mat_Nav_Strobe", (1.0, 0.58, 0.08), (1.0, 0.52, 0.04), strength=2.0)
    st_sock = strobe.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    drv_st = st_sock.driver_add("default_value").driver
    drv_st.expression = "16.0 if (frame % 36) < 4 else 1.2"
    mats["strobe"] = strobe

    telem = make_emissive_mat("Mat_Telemetry_LED", (0.15, 0.75, 0.98), (0.10, 0.55, 0.85), strength=1.6)
    t_bsdf = telem.node_tree.nodes["Principled BSDF"]
    _kf_socket(t_bsdf.inputs["Emission Color"], 1, (0.08, 0.45, 0.78, 1.0))
    _kf_socket(t_bsdf.inputs["Emission Strength"], 1, 1.6)
    _kf_socket(t_bsdf.inputs["Emission Color"], SONAR_LOCK_FRAME - 4, (0.08, 0.45, 0.78, 1.0))
    _kf_socket(t_bsdf.inputs["Emission Strength"], SONAR_LOCK_FRAME - 4, 1.8)
    _kf_socket(t_bsdf.inputs["Emission Color"], SONAR_LOCK_FRAME, (0.12, 0.92, 1.0, 1.0))
    _kf_socket(t_bsdf.inputs["Emission Strength"], SONAR_LOCK_FRAME, 7.2)
    # 01 Chitosan -> Cyan
    _kf_socket(t_bsdf.inputs["Emission Color"], CHITOSAN_START, (0.02, 0.86, 1.0, 1.0))
    _kf_socket(t_bsdf.inputs["Emission Strength"], CHITOSAN_START, 11.0)
    _kf_socket(t_bsdf.inputs["Emission Color"], CHITOSAN_END, (0.02, 0.86, 1.0, 1.0))
    # 02 PAC -> Golden Amber-Yellow
    _kf_socket(t_bsdf.inputs["Emission Color"], PAC_START + 3, (1.0, 0.68, 0.08, 1.0))
    _kf_socket(t_bsdf.inputs["Emission Strength"], PAC_START + 3, 11.2)
    _kf_socket(t_bsdf.inputs["Emission Color"], PAC_END, (1.0, 0.68, 0.08, 1.0))
    # 03 Anionic PAM -> Aqua-Emerald Silk
    _kf_socket(t_bsdf.inputs["Emission Color"], PAM_START + 3, (0.28, 0.98, 0.74, 1.0))
    _kf_socket(t_bsdf.inputs["Emission Strength"], PAM_START + 3, 11.5)
    _kf_socket(t_bsdf.inputs["Emission Color"], PAM_END, (0.28, 0.98, 0.74, 1.0))
    _kf_socket(t_bsdf.inputs["Emission Color"], STEADY_TERNARY_START + 8, (0.22, 0.96, 0.82, 1.0))
    _kf_socket(t_bsdf.inputs["Emission Strength"], STEADY_TERNARY_START + 8, 8.2)
    mats["telemetry_led"] = telem

    # Sequential pulsing solenoid indicator rings repeating cleanly across f222..720!
    sol_windows = [
        ("solenoid_1", (0.02, 0.88, 1.0), [(222, 262), (358, 390), (464, 496), (570, 602), (676, 708)]),
        ("solenoid_2", (1.0, 0.68, 0.08), [(264, 304), (392, 424), (498, 530), (604, 636)]),
        ("solenoid_3", (0.28, 0.98, 0.74), [(306, 348), (426, 458), (532, 564), (638, 670)]),
    ]
    for key, col, wins in sol_windows:
        sm = make_emissive_mat(f"Mat_{key}", col, col, strength=0.4)
        s_sock = sm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        _kf_socket(s_sock, 1, 0.35)
        for f_on, f_off in wins:
            _kf_socket(s_sock, f_on - 2, 0.35)
            _kf_socket(s_sock, f_on + 3, 15.0)
            _kf_socket(s_sock, f_off - 3, 15.0)
            _kf_socket(s_sock, f_off + 3, 0.35)
        _kf_socket(s_sock, FRAME_END, 0.35)
        mats[key] = sm

    # ── 4. Deep-Sea Pelagic Seabed, Nodules & Benthic Ecology ────────────────
    seabed = bpy.data.materials.new("Mat_Seabed_PelagicClay")
    s_nt = seabed.node_tree
    s_bsdf = s_nt.nodes["Principled BSDF"]
    s_bsdf.inputs["Metallic"].default_value = 0.0
    s_bsdf.inputs["Specular IOR Level"].default_value = 0.22

    s_tc = s_nt.nodes.new("ShaderNodeTexCoord")
    s_tc.location = (-920, 0)
    s_n1 = s_nt.nodes.new("ShaderNodeTexNoise")
    s_n1.location = (-680, 180)
    s_n1.inputs["Scale"].default_value = 3.4
    s_n1.inputs["Detail"].default_value = 9.0
    s_n1.inputs["Roughness"].default_value = 0.68
    s_nt.links.new(s_tc.outputs["Object"], s_n1.inputs["Vector"])

    s_vor = s_nt.nodes.new("ShaderNodeTexVoronoi")
    s_vor.location = (-680, -120)
    s_vor.inputs["Scale"].default_value = 28.0
    s_nt.links.new(s_tc.outputs["Object"], s_vor.inputs["Vector"])

    s_ramp = s_nt.nodes.new("ShaderNodeValToRGB")
    s_ramp.location = (-410, 180)
    s_ramp.color_ramp.elements[0].position = 0.20
    s_ramp.color_ramp.elements[0].color = (0.042, 0.038, 0.033, 1.0)
    s_ramp.color_ramp.elements[1].position = 0.80
    s_ramp.color_ramp.elements[1].color = (0.092, 0.084, 0.073, 1.0)
    s_nt.links.new(s_n1.outputs["Factor"], s_ramp.inputs["Fac"])
    s_nt.links.new(s_ramp.outputs["Color"], s_bsdf.inputs["Base Color"])

    s_rmap = s_nt.nodes.new("ShaderNodeMapRange")
    s_rmap.location = (-410, -40)
    s_rmap.inputs["To Min"].default_value = 0.82
    s_rmap.inputs["To Max"].default_value = 0.96
    s_nt.links.new(s_n1.outputs["Factor"], s_rmap.inputs["Value"])
    s_nt.links.new(s_rmap.outputs["Result"], s_bsdf.inputs["Roughness"])

    s_mix_h = s_nt.nodes.new("ShaderNodeMath")
    s_mix_h.operation = "MULTIPLY_ADD"
    s_mix_h.inputs[1].default_value = 0.35
    s_mix_h.location = (-410, -240)
    s_nt.links.new(s_vor.outputs["Distance"], s_mix_h.inputs[0])
    s_nt.links.new(s_n1.outputs["Factor"], s_mix_h.inputs[2])

    s_bump = s_nt.nodes.new("ShaderNodeBump")
    s_bump.location = (-190, -200)
    s_bump.inputs["Strength"].default_value = 0.42
    s_bump.inputs["Distance"].default_value = 0.025
    s_nt.links.new(s_mix_h.outputs["Value"], s_bump.inputs["Height"])
    s_nt.links.new(s_bump.outputs["Normal"], s_bsdf.inputs["Normal"])
    mats["seabed"] = seabed

    nod = bpy.data.materials.new("Mat_Manganese_Nodule")
    n_nt = nod.node_tree
    n_bsdf = n_nt.nodes["Principled BSDF"]
    n_bsdf.inputs["Metallic"].default_value = 0.14
    if "Coat Weight" in n_bsdf.inputs:
        n_bsdf.inputs["Coat Weight"].default_value = 0.38
        n_bsdf.inputs["Coat Roughness"].default_value = 0.22
    n_tc = n_nt.nodes.new("ShaderNodeTexCoord")
    n_vor = n_nt.nodes.new("ShaderNodeTexVoronoi")
    n_vor.inputs["Scale"].default_value = 18.0
    n_nt.links.new(n_tc.outputs["Object"], n_vor.inputs["Vector"])
    n_cr = n_nt.nodes.new("ShaderNodeValToRGB")
    n_cr.color_ramp.elements[0].position = 0.15
    n_cr.color_ramp.elements[0].color = (0.016, 0.018, 0.023, 1.0)
    n_cr.color_ramp.elements[1].position = 0.85
    n_cr.color_ramp.elements[1].color = (0.058, 0.052, 0.046, 1.0)
    n_nt.links.new(n_vor.outputs["Distance"], n_cr.inputs["Fac"])
    n_nt.links.new(n_cr.outputs["Color"], n_bsdf.inputs["Base Color"])
    n_bsdf.inputs["Roughness"].default_value = 0.46
    n_bump = n_nt.nodes.new("ShaderNodeBump")
    n_bump.inputs["Strength"].default_value = 0.45
    n_bump.inputs["Distance"].default_value = 0.012
    n_nt.links.new(n_vor.outputs["Distance"], n_bump.inputs["Height"])
    n_nt.links.new(n_bump.outputs["Normal"], n_bsdf.inputs["Normal"])
    mats["nodule"] = nod

    mats["glass_sponge"] = make_emissive_mat(
        "Mat_Abyssal_GlassSponge",
        (0.58, 0.82, 0.92),
        (0.16, 0.56, 0.74),
        strength=0.95,
        roughness=0.16,
        alpha=0.58,
        coat=0.85,
    )

    mats["marine_snow"] = make_emissive_mat(
        "Mat_Marine_Snow", (0.68, 0.80, 0.88), (0.28, 0.45, 0.56), strength=0.40, roughness=0.55, alpha=0.52, coat=0.0
    )

    water_vol = bpy.data.materials.new("Mat_AbyssalWater_Volume")
    w_nt = water_vol.node_tree
    for n in list(w_nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            w_nt.nodes.remove(n)
    w_out = w_nt.nodes["Material Output"]
    w_pv = w_nt.nodes.new("ShaderNodeVolumePrincipled")
    w_pv.inputs["Color"].default_value = (0.04, 0.16, 0.25, 1.0)
    w_pv.inputs["Absorption Color"].default_value = (0.008, 0.05, 0.11, 1.0)
    w_pv.inputs["Density"].default_value = 0.018
    w_pv.inputs["Anisotropy"].default_value = 0.66
    w_nt.links.new(w_pv.outputs["Volume"], w_out.inputs["Volume"])
    mats["water_volume"] = water_vol

    # ── 5. Plume Volumes, 3 Chemical Jet Volumes & Multi-Stage Floc Materials ──
    mats["vol_raw_plume"] = make_turbulent_plume_volume(
        "Mat_Vol_RawSedimentPlume",
        scatter_col=(0.14, 0.12, 0.098),
        absorb_col=(0.06, 0.05, 0.04),
        base_density=0.55,
        noise_scale=2.6,
        speed_x=0.025,
        speed_z=0.012,
        anisotropy=0.45,
        falloff_power=2.6,
    )
    mats["vol_jet_chitosan"] = make_turbulent_plume_volume(
        "Mat_Vol_Jet_Chitosan",
        scatter_col=(0.04, 0.88, 1.0),
        absorb_col=(0.02, 0.58, 0.90),
        base_density=2.5,
        emit_col=(0.02, 0.85, 1.0),
        emit_strength=7.8,
        noise_scale=2.2,
        speed_x=0.10,
        speed_z=0.09,
        anisotropy=0.60,
        falloff_power=1.9,
    )
    mats["vol_jet_pac"] = make_turbulent_plume_volume(
        "Mat_Vol_Jet_PAC",
        scatter_col=(1.0, 0.72, 0.10),
        absorb_col=(0.80, 0.45, 0.04),
        base_density=2.6,
        emit_col=(1.0, 0.68, 0.08),
        emit_strength=7.6,
        noise_scale=2.1,
        speed_x=0.095,
        speed_z=0.085,
        anisotropy=0.56,
        falloff_power=1.9,
    )
    mats["vol_jet_pam"] = make_turbulent_plume_volume(
        "Mat_Vol_Jet_AnionicPAM",
        scatter_col=(0.38, 0.98, 0.80),
        absorb_col=(0.14, 0.65, 0.48),
        base_density=2.4,
        emit_col=(0.30, 0.96, 0.76),
        emit_strength=7.4,
        noise_scale=2.3,
        speed_x=0.09,
        speed_z=0.09,
        anisotropy=0.62,
        falloff_power=1.9,
    )
    mats["vol_coanda"] = make_turbulent_plume_volume(
        "Mat_Vol_CoandaWaterJet",
        scatter_col=(0.55, 0.80, 0.94),
        absorb_col=(0.20, 0.42, 0.60),
        base_density=1.15,
        emit_col=(0.18, 0.58, 0.82),
        emit_strength=0.45,
        noise_scale=2.8,
        speed_x=0.14,
        speed_z=0.04,
    )

    mats["sonar_cone"] = make_emissive_mat(
        "Mat_ADCP_SonarCone", (0.04, 0.80, 1.0), (0.04, 0.85, 1.0), strength=1.5, roughness=0.1, alpha=0.055, coat=0.0
    )

    # Kaolin / pelagic clay silt + 3 distinct chemical indicators for flocculation
    mats["clay_platelet"] = make_industrial_mat(
        "Mat_Clay_Platelet", (0.085, 0.072, 0.058), roughness=0.84, metallic=0.0, coat=0.14,
        noise_scale=24.0, bump_strength=0.22, mud_amount=0.32
    )
    mats["chitosan_strand"] = make_emissive_mat(
        "Mat_Chitosan_ChargeAid", (0.04, 0.88, 1.0), (0.02, 0.85, 1.0), strength=7.2, roughness=0.08, alpha=0.92, coat=0.8
    )
    mats["pac_coat"] = make_emissive_mat(
        "Mat_PAC_CoagulantHalo", (1.0, 0.72, 0.10), (1.0, 0.64, 0.06), strength=6.4, roughness=0.18, alpha=0.92, coat=0.7
    )
    mats["pam_bridge"] = make_emissive_mat(
        "Mat_AnionicPAM_PolymerBridge", (0.36, 0.98, 0.78), (0.28, 0.95, 0.72), strength=7.8, roughness=0.06, alpha=0.94, coat=0.9
    )
    mats["expelled_water"] = make_emissive_mat(
        "Mat_Expelled_PoreWater", (0.85, 0.96, 1.0), (0.35, 0.82, 1.0), strength=2.2, roughness=0.02, alpha=0.42, coat=0.95
    )

    return mats
