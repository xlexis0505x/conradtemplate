"""Standalone reagent cartridges, a ten-second locked-off plate. Blender 5.3."""
from pathlib import Path
from math import *
import argparse, random, os, sys, warnings, shutil, time
import bpy
from mathutils import Vector as V
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dosing import Batch, surface
from ocean import key, link_obj, lamp
warnings.filterwarnings("ignore",category=DeprecationWarning)
START=(25,89,153)
COLORS=[(.002,.386,.82),(.97,.248,.004),(.50,.619,.703)]
HALO=[(.011,.72,1.),(1,.397,.018),(.715,.85,.97)]
OFF=(-1.29,0,1.29)
NOZZLE=-.628
def plain(name,c,metal=0,r=.36,e=0,coat=0):
    m=surface(name,c,metal,r,e,coat);m.name=name;return m
def socket(m,name):
    return m.node_tree.nodes['Principled BSDF'].inputs[name]
def signal(m,begin,rest,pulse):
    key(socket(m,'Emission Strength'),'default_value',[(begin-5,rest),(begin,pulse),(begin+5,pulse*.68),(begin+42,pulse*.68),(begin+49,rest)],False)

def liquid_shader(i,c,begin):
    m=plain('Fluid %d / suspension'%i,c,.145,.189,.16,.37)
    n=m.node_tree.nodes;lk=m.node_tree.links.new; bs=n['Principled BSDF']
    tex=n.new('ShaderNodeTexCoord');tex.location=(-1150,280)
    sep=n.new('ShaderNodeSeparateXYZ');sep.location=(-896,140);lk(tex.outputs['Generated'],sep.inputs[0])
    g=n.new('ShaderNodeValToRGB');g.location=(-635,265);lk(sep.outputs[2],g.inputs[0])
    col=g.color_ramp;col.interpolation='EASE'
    col.elements[0].color=(*[v*.30 for v in c],1)
    col.elements[1].color=(*[min(1,v*1.35+.035) for v in c],1)
    col.elements.new(.18).color=(*[v*.72 for v in c],1)
    col.elements.new(.78).color=(*c,1)
    face=n.new('ShaderNodeLayerWeight');face.location=(-903,-155)
    edge=n.new('ShaderNodeValToRGB');edge.location=(-635,-88)
    lk(face.outputs[1],edge.inputs[0]);edge.color_ramp.elements[0].color=(1,1,1,1);edge.color_ramp.elements[1].color=(.104,.136,.179,1)
    mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.location=(-250,170);mix.inputs[0].default_value=.88
    lk(g.outputs[0],mix.inputs[1]);lk(edge.outputs[0],mix.inputs[2])
    lk(mix.outputs[0],bs.inputs['Base Color']);lk(mix.outputs[0],bs.inputs['Emission Color'])
    signal(m,begin,.265 if i<2 else .094,1.72 if i<2 else .83)
    return m

def cartridge(i,root,common):
    carbon,satin,rim,seal,brass,graphite,porcelain=common
    start=START[i];c=COLORS[i];hi=HALO[i]
    b=Batch(root)
    pin,turn,box=b.pin,b.lathe,b.box
    def ring(z,r,h,m,e=.002,n=96):pin((0,0,z),r,h,m,n=n,edge=e)
    live=plain('Lightpipe %d'%i,hi,.12,.212,.45,.4);signal(live,start,.57,4.4)
    band=plain('Enamel %d'%i,c,.38,.215,.17,.35)
    shade=plain('Sight chamber %d'%i,tuple(.007+v*.036 for v in c),.43,.19,.038,.40)
    b.part='Vessel %d / optical chamber'%i
    ring(.15,.276,.919,shade,.009,120)
    # The precision shell exposes the liquid level over the full width.
    for sign in [-1,1]:
        z=.15+sign*.454
        def za(u):return z+sign*u
        for dh,r,h,m,e in [(-.004,.283,.026,seal,.003),(.009,.294,.012,rim,.002),(.022,.307,.017,carbon,.003),(.036,.309,.010,live,.0015),(.054,.309,.026,graphite,.0025),(.094,.327,.062,satin,.008),(.132,.306,.016,carbon,.002),(.145,.295,.008,rim,.0015),(.161,.277,.030,graphite,.005)]:
            ring(za(dh),r,h,m,e)
        for j in range(8):
            a=tau*(j+.5)/8;p=V((sin(a),-cos(a),0))
            loc=p*.322+V((0,0,za(.094)))
            box(loc,(.068,.023,.063),satin,.006,(0,0,a))
            pin(loc+p*.012,.019,.008,carbon,axis=p,n=30,edge=.001)
            pin(loc+p*.017,.0138,.009,rim,axis=p,n=6,edge=.001)
            pin(loc+p*.022,.006,.002,seal,axis=p,n=6,edge=.0004)
        # Fine recessed fluting around the end locks.
        for k in range(86):
            a=tau*k/86
            box((.277*sin(a),-.277*cos(a),za(.16)),(.009,.004,.021),seal,0,(0,0,a))
        for k in range(3):
            ring(za(.075+.005*k),.3275,.0015,graphite,.0004)
    # Four clamp rails and split calibration scale on the front.
    for sign in [-1,1]:
        for direction in [-1,1]:
            x=sign*.255;y=direction*.155
            pin((x,y,.15),.027,.916,carbon,n=24,edge=.003)
            pin((x,y-.005,.15),.020,.913,satin,n=32,edge=.002)
            if direction<0:
                box((x,y-.026,.15),(.023,.016,.845),graphite,.004)
                box((x,y-.035,.15),(.006,.002,.788),rim,.0005)
            for k in [-1,1]:
                pin((x,y,.15+k*.415),.033,.068,satin,n=24,edge=.004)
                pin((x,y,.15+k*.389),.034,.008,carbon,n=32)
                pin((x,y,.15+k*.401),.034,.005,rim,n=32)
    a=-.60
    for j in range(21):
        z=-.256+j*.0405;w=.052 if j%5==0 else (.026 if j%2==0 else .016)
        arg=a+w/.574
        box((.285*sin(arg),-.285*cos(arg),z),(w,.004,.0057 if j%5==0 else .0037),porcelain,.0008,(0,0,arg))
    # Pressure regulator, sprung plunger, lower metering bell.
    b.part='Vessel %d / pressure head'%i
    turn((0,0,0),[(.765,.265),(.786,.265),(.802,.235),(.811,.188),(.819,.179)],satin,n=100)
    ring(.82,.153,.023,seal);ring(.836,.134,.021,brass,.004,12)
    ring(.845,.11,.013,carbon);ring(.873,.078,.059,rim,.003)
    for j in range(8):
        a=tau*j/8
        pin((.205*sin(a),.205*cos(a),.81),.016,.02,graphite,n=6)
    for h,r,d,m,e,n in [(-.49,.247,.046,satin,.009,96),(-.516,.216,.015,seal,.001,96),(-.529,.185,.023,graphite,.004,96),(-.545,.144,.014,brass,.002,12),(-.561,.118,.022,carbon,.003,64),(-.575,.101,.010,live,.0018,64),(-.586,.093,.012,graphite,.001,64)]:
        ring(h,r,d,m,e,n)
    turn((0,0,0),[(-.626,.047),(-.619,.054),(-.605,.055),(-.593,.081),(-.59,.083)],brass,n=64)
    ring(-.622,.056,.009,rim);ring(-.626,.043,.005,carbon);ring(-.628,.028,.002,live,.0004)
    b.finish()
    press=link_obj('Valve %d / compression'%i,None,root);b=Batch(press);b.part='Actuator'
    b.pin((0,0,.903),.125,.022,graphite,n=80,edge=.004)
    b.pin((0,0,.92),.137,.022,satin,n=80,edge=.005)
    b.pin((0,0,.933),.108,.008,band,n=80,edge=.002)
    b.pin((0,0,.937),.076,.005,carbon,n=80,edge=.001)
    b.finish()
    key(press,'location',[(start-5,(0,0,0)),(start,(0,0,-.039)),(start+42,(0,0,-.039)),(start+48,(0,0,0))],False)
    # The meniscus and the liquid use the same normalized fill curve.
    fluid=link_obj('Volume %d / level'%i,None,root);fluid.location.z=-.294
    b=Batch(fluid);b.part='Reagent %d'%i
    mat=liquid_shader(i,c,start)
    b.lathe((0,0,0),[(0,.272),(.008,.279),(.022,.28),(.974,.28),(.993,.2798),(1,.276)],mat,n=128)
    b.finish()
    men=link_obj('Volume %d / meniscus'%i,None,root);b=Batch(men);b.part='Refracted edge'
    b.pin((0,0,-.002),.281,.009,live,n=128,edge=.003)
    b.pin((0,0,.003),.279,.002,porcelain,n=128,edge=.0005);b.finish()
    heights=[(start-1,.816),(start+5,.763),(start+14,.63),(start+33,.334),(start+43,.212),(start+45,.207)]
    key(fluid,'scale',[(f,(1,1,g)) for f,g in heights])
    key(men,'location',[(f,(0,0,g-.294)) for f,g in heights])
    # Very fine gas inclusions, inside the transparent measuring vessel.
    r=random.Random(i+39);b=Batch(fluid);b.part='Fine bubbles'
    dots=plain('Entrained bubbles %d'%i,tuple(.15+.85*v for v in c),.2,.17,.2,.34)
    for j in range(84 if i<2 else 47):
        a=r.uniform(-.973,.973);h=r.uniform(.058,.952)
        radius=.00047+.0032*r.random()**3
        b.pin((sin(a)*.280,-cos(a)*.280,h),radius,.001,dots,axis=(sin(a),-cos(a),0),n=8,edge=.0003)
    b.finish()
    l=lamp(root,'Actuator %d / light'%i,(0,-.15,-.68),hi,0,.13,shadow=False,vol=.0)
    key(l.data,'energy',[(start-1,0),(start+3,1.42),(start+40,1.12),(start+46,0)],False)

def rig(sc):
    world=bpy.data.worlds.new('Black studio');world.use_nodes=True
    world.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1);sc.world=world
    data=bpy.data.cameras.new('Static 90mm');data.type='ORTHO';data.ortho_scale=4.84;data.clip_start=.1;data.clip_end=35
    o=link_obj('Front elevation',data);o.location=(0,-8.6,1.245)
    o.rotation_euler=(V((0,0,0))-o.location).to_track_quat('-Z','Y').to_euler();sc.camera=o
    for name,pos,c,power,width,height in [
        ('Softbox / left',(-3.98,-3.17,2.32),(.91,.96,1),265,.94,4.6),
        ('Softbox / right',(4.16,-1.96,1.23),(.66,.81,1),232,.67,3.7),
        ('Softbox / ceiling',(0,-.38,4.35),(.80,.91,1),326,4.95,1.68),
        ('Rim / port',(-2.62,2.78,1.16),(.47,.72,1),440,.81,3.45),
        ('Rim / starboard',(2.57,2.85,2.35),(.82,.93,1),479,1.34,2.6),
        ('Gold bounce',(1.55,-3.05,-1.6),(1.,.75,.54),71,4.28,.56),
        ('Frontal trace',(-.27,-4.55,.54),(.85,.92,1),40,3.8,1.74)]:
        a=lamp(None,name,pos,c,power,width,(0,0,.04),vol=0);a.data.shape='RECTANGLE';a.data.size_y=height
    for i,start in enumerate(START):sc.timeline_markers.new(['Chitosan','PAC','Anionic PAM'][i],frame=start)
    for area in (a for screen in bpy.data.screens for a in screen.areas if a.type=='VIEW_3D'):
        area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.overlay.show_overlays=False;area.spaces.active.shading.color_type='MATERIAL'

def build(args):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.name='Three reagents / studio'
    sc.frame_start=1;sc.frame_end=240;sc.render.fps=24;sc.render.fps_base=1.0
    sc.render.resolution_x=args.width;sc.render.resolution_y=round(args.width*9/16);sc.render.resolution_percentage=100
    sc.render.engine='BLENDER_EEVEE'
    ee=sc.eevee;ee.shadow_pool_size='1024';ee.taa_render_samples=args.samples;ee.volumetric_tile_size='4' if args.width>=3000 else '2';ee.volumetric_samples=40
    ee.use_volume_custom_range=True;ee.volumetric_start=7.18;ee.volumetric_end=10.15
    ee.use_fast_gi=True;ee.fast_gi_method='AMBIENT_OCCLUSION_ONLY';ee.fast_gi_distance=.12
    sc.render.dither_intensity=0.0;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.compression=8
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=-.07
    common=[plain('Graphite',(.021,.035,.052),.46,.29,0,.24),plain('Anodized titanium',(.32,.395,.46),.76,.264,0,.12),plain('Polished steel',(.59,.679,.76),.85,.146),plain('Rubber',(.006,.011,.016),.07,.5),plain('Machined brass',(.54,.28,.064),.76,.26),plain('Blued alloy',(.088,.132,.169),.67,.295),plain('Ceramic',(.78,.86,.89),.09,.27,.18)]
    rig(sc)
    for i,c in enumerate(('Chitosan','PAC','Anionic PAM')):
        root=link_obj(c,None);root.location=(OFF[i],0,0);cartridge(i,root,common)
        if (Path(__file__).parent/'spray.py').is_file():
            from spray import discharge
            discharge(i,root,START[i],HALO[i],NOZZLE)
    sc.frame_set(1);sc.render.filepath='//frames/Tanks_'
    return sc

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--frames',default='');ap.add_argument('--save',action='store_true');ap.add_argument('--samples',type=int,default=16)
    ap.add_argument('--width',type=int,default=1920)
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]);args.out.mkdir(parents=True,exist_ok=True)
    sc=build(args)
    if args.save:
        bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str((args.out/'Three_Reagents.blend').resolve()),compress=True)
    for f in ([int(x) for x in args.frames.split(',')] if args.frames else range(1,241)):
        path=args.out/('Tanks_%04d.png'%f)
        if not args.frames:
            holds=[(1,19),(214,240)]
            still=next((a for a,z in holds if a < f <= z),None)
            if still:
                ref=args.out/('Tanks_%04d.png'%still)
                if path.exists():path.unlink()
                os.link(ref,path)
                continue
        sc.frame_set(f);sc.render.filepath=str(path.resolve())
        bpy.ops.render.render(write_still=True)
