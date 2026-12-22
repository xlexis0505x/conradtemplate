"""Abyssal Containment | Blender 5.3 film build and shot renderer."""
import argparse, os, sys, math, time, warnings, re
from pathlib import Path
from math import sin, cos, pi
import bpy
from mathutils import Vector as V
warnings.filterwarnings("ignore",category=DeprecationWarning)
SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
import crawler,dosing,ocean,seabed
from ocean import link_obj,key
CUTS=[(1,120),(121,264),(265,360),(361,480)]

def camera_rig(sc,root):
    def camera(name,start,finish,lens,aperture,coords,parent,clip=.04):
        d=bpy.data.cameras.new(name);o=link_obj(name,d,parent)
        d.lens=lens;d.clip_start=clip;d.clip_end=95;d.dof.use_dof=True
        d.dof.aperture_fstop=aperture;d.dof.aperture_blades=8
        d.passepartout_alpha=1.;d.display_size=.28
        marker=sc.timeline_markers.new(name,frame=start);marker.camera=o
        prev=None
        for f in list(range(start,finish,3))+[finish]:
            u=(f-start)/(finish-start);pos,at,focus=coords(u)
            p=V(pos);t=V(at);o.location=p
            rot=(t-p).to_track_quat('-Z','Y').to_euler()
            if prev:rot.make_compatible(prev)
            o.rotation_euler=rot;prev=rot
            d.dof.focus_distance=(V(focus)-p).length
            o.keyframe_insert(data_path='location',frame=f);o.keyframe_insert(data_path='rotation_euler',frame=f)
            d.dof.keyframe_insert(data_path='focus_distance',frame=f)
        return o
    def arrival(u):
        a=.40+.78*u;r=8.62+.61*u
        return ((-r*cos(a)-.41,-r*sin(a),1.13+1.58*u+.093*sin(u*pi)),
                (-.68+1.12*u,0,1.01+.14*u+.047*sin(2*pi*u)),(-1.38,-.48,1.12))
    def dosing(u):
        a=.655-.96*u;r=5.32-.28*u
        return ((2.23+r*cos(a),r*sin(a),2.25-.62*u+.07*sin(u*2*pi)),(2.36-.03*u,-.56,1.12-.01*u),
                (2.42,.04,1.26))
    def finale(u):
        a=.36+.58*u
        r=7.48+4.02*u
        return ((1.21+r*cos(a),-r*sin(a),2.83+4.67*u),
                (1.1+1.54*u,-.06,.72+.04*cos(u*pi)),(1.12,0,1.04))
    cam=camera('I   /   The collector',1,120,34,3.5,arrival,root)
    camera('II   /   Three-stage dosing',121,264,39.5,4.0,dosing,root)
    # Legacy crumbly macro.py superseded by scripts/cinema_v2/mechanism/mechanism_build.py
    camera('IV   /   Return to the seabed',361,480,31,4.5,finale,root)
    sc.camera=cam

def compositor(sc):
    g=bpy.data.node_groups.new('Lens diffusion','CompositorNodeTree')
    sc.compositing_node_group=g
    g.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    n=g.nodes;lk=g.links.new
    rl=n.new('CompositorNodeRLayers');rl.location=(-380,0)
    gl=n.new('CompositorNodeGlare');gl.location=(-85,0)
    for k,v in [('Type','Fog Glow'),('Quality','High'),('Threshold',.89),('Strength',.55),('Size',.62)]:
        gl.inputs[k].default_value=v
    out=n.new('NodeGroupOutput');out.location=(225,0)
    lk(rl.outputs['Image'],gl.inputs[0]);lk(gl.outputs[0],out.inputs[0])

def build(args):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.name='ABYSSAL   /   Source control'
    sc.frame_start=1;sc.frame_end=480;sc.render.fps=24;sc.render.fps_base=1.
    sc.render.resolution_x=args.width;sc.render.resolution_y=round(args.width*9/16);sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.compression=15
    sc.render.engine='BLENDER_EEVEE' if args.engine=='eevee' else 'CYCLES'
    sc.render.film_transparent=False
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - High Contrast';sc.view_settings.exposure=-.52
    ee=sc.eevee;ee.shadow_pool_size='1536';ee.taa_render_samples=args.samples;ee.taa_samples=12
    ee.volumetric_tile_size='4';ee.volumetric_samples=72;ee.volumetric_sample_distribution=.65
    ee.use_volume_custom_range=True;ee.volumetric_start=.065;ee.volumetric_end=29.
    ee.use_volumetric_shadows=True;ee.volumetric_shadow_samples=6;ee.volumetric_light_clamp=16
    ee.use_fast_gi=True;ee.fast_gi_method='AMBIENT_OCCLUSION_ONLY';ee.fast_gi_distance=.72
    sc.render.use_motion_blur=False
    if args.engine=='cycles':
        prefs=bpy.context.preferences.addons['cycles'].preferences
        try:
            prefs.compute_device_type='METAL';devices=prefs.get_devices_for_type('METAL')
            for d in devices:d.use=(d.type=='METAL')
            sc.cycles.device='GPU'
        except Exception:sc.cycles.device='CPU'
        sc.cycles.samples=args.samples;sc.cycles.max_bounces=4;sc.cycles.volume_bounces=1;sc.cycles.use_denoising=True
    root=link_obj('CV-01   /   Master travel',None);root.empty_display_size=.34
    key(root,'location',[(1,(5.5,0,0)),(480,(5.5-.55*479/24,0,0))])
    crawler.build(root);dosing.build(root)
    seabed.build(root)
    ocean.establish(root,crawler.HEADLAMPS)
    ocean.disturbance(root);ocean.discharges(root)
    camera_rig(sc,root);compositor(sc)
    def collect(name,objects):
        c=bpy.data.collections.new(name);sc.collection.children.link(c)
        for obj in objects:
            c.objects.link(obj)
            sc.collection.objects.unlink(obj)
    for title,pred in [('02   /   Collector',lambda o:o.name.startswith(('CV','Track','Wheel'))),
                       ('03   /   Dosing rack',lambda o:o.name.startswith('Dose')),
                       ('04   /   Optics',lambda o:o.type in ('LIGHT','CAMERA')),
                       ('05   /   Floc detail',lambda o:o.name.startswith('Macro')),
                       ('06   /   Current & discharge',lambda o:True)]:
        collect(title,[o for o in sc.collection.objects if pred(o)])
    for group in [bpy.data.materials,bpy.data.worlds,bpy.data.lights]:
        for i,m in enumerate(group):
            m.name=' '.join(m.name.encode('ascii','ignore').decode().split()) or 'Substance %d'%i
    sc.frame_set(1)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active;sp.region_3d.view_perspective='CAMERA';sp.overlay.show_overlays=False
                sp.shading.color_type='MATERIAL';sp.shading.light='STUDIO'
    sc.render.filepath='//frames/abyss_'
    print('Scene',len(sc.objects),'objects',len(bpy.data.materials),'materials',flush=True)
    return sc

def main():
    pa=argparse.ArgumentParser()
    pa.add_argument('--out',type=Path,default=SRC.parents[1]/'renders')
    pa.add_argument('--frames',default='')
    pa.add_argument('--shot',default='all',choices=['all','1','2','3','4'])
    pa.add_argument('--engine',default='eevee',choices=['eevee','cycles'])
    pa.add_argument('--width',type=int,default=1920);pa.add_argument('--samples',type=int,default=12)
    pa.add_argument('--mode',choices=['build','stills','full'],default='build')
    pa.add_argument('--save',action='store_true');pa.add_argument('--resume',action='store_true')
    args=pa.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
    args.out.mkdir(parents=True,exist_ok=True)
    sc=build(args)
    if args.save or (args.mode=='build' and not args.frames):
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str((args.out/'Abyssal_Containment.blend').resolve()),compress=True)
    if args.frames:frames=[int(x) for x in args.frames.split(',')]
    elif args.mode=='stills':frames=[60,165,205,245,315,440]
    elif args.mode=='full':frames=range(1,481)
    else:return
    for f in frames:
        if args.shot!='all':
            a,b=CUTS[int(args.shot)-1]
            if not a<=f<=b:continue
        path=args.out/('abyss_%04d.png'%f)
        if args.resume and path.exists():continue
        now=time.monotonic();sc.frame_set(f);sc.render.filepath=str(path.resolve())
        bpy.ops.render.render(write_still=True)
        print('f%04d | %.3fs | %s'%(f,time.monotonic()-now,sc.camera.name),flush=True)
if __name__=='__main__':main()
