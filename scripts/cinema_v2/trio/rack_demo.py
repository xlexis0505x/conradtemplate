"""Standalone, stationary three-stage rack demonstration. Blender 5.3 + numpy + Pillow.
Run e.g. python rack_demo.py --cache /tmp/rack --ffmpeg ffmpeg --out rack.mp4.
All particle trajectories are evaluated in the camera's world coordinate system.
"""
from pathlib import Path
import argparse, os, sys, math, subprocess, time
import bpy
from mathutils import Vector
import numpy as np
from PIL import Image, ImageFilter

SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
import dosing
from ocean import lamp,key,link_obj

START=(25,89,153)
COLOR=((.006,.48,1.),(1,.237,.013),(.74,.876,1.))
W,H=1920,1080
def make():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='BLENDER_EEVEE'
    s.render.resolution_x=W;s.render.resolution_y=H;s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    s.render.image_settings.compression=12;s.render.fps=24;s.frame_start=1;s.frame_end=240
    s.eevee.taa_render_samples=14;s.eevee.use_fast_gi=True
    s.eevee.fast_gi_method='AMBIENT_OCCLUSION_ONLY';s.eevee.fast_gi_distance=.48
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.world=bpy.data.worlds.new('Black cyclorama');s.world.color=(0,0,0)
    s.world.node_tree.nodes.get("Background").inputs[1].default_value=0.0
    root=link_obj('Three-cartridge subsea rack',None)
    source=dosing.CHANNELS
    dosing.CHANNELS=[(*t[:3],f) for t,f in zip(source,START)]
    dosing.build(root)
    dosing.CHANNELS=source
    for a in bpy.data.actions:
        for layer in a.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        ks=fc.keyframe_points
                        begin=min(START,key=lambda f:abs(ks[0].co.x-f))
                        for k in ks:
                            k.co.x=begin+max(-1,k.co.x-begin)*1.125
                        fc.update()
    for m in bpy.data.materials:
        if 'solenoid' in m.name:
            # Dark glass when idle, bright coloured indication during a dose.
            b=m.node_tree.nodes.get('Principled BSDF').inputs
            b['Base Color'].default_value=(.009,.014,.021,1)
            b['Metallic'].default_value=.28
        m.name=' '.join(m.name.encode('ascii','ignore').decode().split())
    for i,(c,f) in enumerate(zip(COLOR,START)):
        light=lamp(None,'Actuation %d'%i,(2.595,.58*(i-1),1.784),c,0,.13,shadow=False)
        key(light.data,'energy',[(f-1,0),(f+2,.54),(f+40,.31),(f+46,0)],False)
        for j in range(5):
            light=lamp(None,'Nozzle return',(2.826,.45*(j-2),.604),c,0,.08,shadow=False)
            key(light.data,'energy',[(f-1,0),(f+2,.99),(f+39,.74),(f+45,0)],False)
    target=(2.125,0,1.37)
    def strip(name,p,c,energy,sx,sy):
        o=lamp(None,name,p,c,energy,sx,target,shadow=True)
        o.data.shape='RECTANGLE';o.data.size=sx;o.data.size_y=sy
        return o
    strip('Neutral softbox',(4.52,-2.7,3.43),(.89,.94,1),148,1.35,3.2)
    strip('Top edge',(1.11,.478,3.45),(.6,.83,1.),161,2.72,.52)
    strip('Left edge',(.91,-1.82,1.95),(.27,.66,1.),93,.264,1.86)
    strip('Port softbox',(2.85,2.75,2.13),(.47,.74,1.),146,.65,2.69)
    strip('Warm return',(4.47,-.28,.62),(1.,.73,.47),29,1.89,.21)
    strip('Front card',(5.3,.9,2.48),(.91,.96,1.),31,.68,2.8)
    cam=link_obj('Locked product camera',bpy.data.cameras.new('Product shot'))
    cam.location=(9.4,2.55,2.82)
    cam.rotation_euler=(Vector((2.08,0,1.07))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=57;cam.data.shift_x=-.142;cam.data.shift_y=-.018;cam.data.clip_start=.1;cam.data.clip_end=30.
    s.camera=cam;s.frame_set(1);bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    proj=cam.calc_matrix_camera(dg,x=W,y=H) @ cam.matrix_world.inverted()
    return s,np.array(proj,dtype=np.float32)

def plate(s,p,f):
    if not p.exists():
        s.frame_set(f);s.render.filepath=str(p.resolve())
        bpy.ops.render.render(write_still=True)
    return Image.open(p).convert('RGB')


def plate_frame(f):
    if f<25:return 1
    start=next(x for x in reversed(START) if f>=x)
    return min(f,start+46)

def render_plates(s,cache):
    for f in sorted({plate_frame(f) for f in range(1,241)}):
        plate(s,cache/('plate_%03d.png'%f),f)

def smooth(x):
    t=np.clip(x,0.,1.)
    return t*t*(3.-2.*t)

def cloud(stage):
    rng=np.random.default_rng(7716+stage)
    count=298000
    born=rng.uniform(-.43,41.8,count)
    # Delay and thin the last droplets at pressure cut-off.
    power=(.22+.78*smooth((born+.45)/1.9))*smooth((42.-born)/3.8)
    port=rng.integers(-2,3,count)
    phase=rng.uniform(0.,math.tau,count)
    wide=rng.random(count)**1.25
    speed=.074*rng.uniform(.76,1.22,count)*(1.-.164*wide)*(.45+.55*power)
    spec=(rng.random(count)**8)*.77+.23
    shine=rng.random(count)**30
    return np.array([born,power,port,phase,wide,speed,spec,shine],dtype=np.float32)

def spray(im,proj,points,t,stage):
    alive=(points[0]<=t)&(points[0]>=t-20.)
    if not alive.any():return im
    born,power,port,phase,wide,speed,spec,shine=points[:,alive]
    age=t-born
    d=speed*age
    rad=(.044+d*(.148+.013*stage)+d*d*.135)*wide
    a=phase+.49*d+.18*np.sin(d*7+port)
    wave=born*.36+port*2.39
    # Co-moving flow ripples, finer turbulence near the shallower discharge axes.
    y=.45*port+rad*np.cos(a)+d*(.021*np.sin(wave+d*3.)+.017*np.sin(wave*2.13+age*.18))
    q=rad*np.sin(a)+d*.029*np.cos(1.62*wave+d*4.52)
    x=2.734+d+.375*q
    z=.6564-d*.404026-.108*d*d+.927*q
    v=proj@np.stack((x,y,z,np.ones_like(y)))
    px=(v[0]/v[3]+1)*.5*W;py=(1-v[1]/v[3])*.5*H
    strength=power*(1-smooth((d-.16)/.70))*(1-smooth((age-9.)/8.))
    strength*=.83+.17*np.cos(.79*born+port+5.2*d)
    strength*=smooth((1054-py)/98)*smooth((px-563)/70)
    l,b,r,h=540,617,1610,1080
    w=r-l;height=h-b
    valid=(px>l+1)&(px<r-2)&(py>b+1)&(py<h-2)&(strength>1.e-4)
    if not valid.any():return im
    u=px[valid]-l;v=py[valid]-b
    xi=u.astype(np.int32);yi=v.astype(np.int32)
    u-=xi;v-=yi
    amt=(strength*spec)[valid];spark=(strength*shine)[valid]
    ids=xi+yi*w
    def splat(weights):
        out=np.zeros(w*height,dtype=np.float32)
        for dd,frac in ((0,(1-u)*(1-v)),(1,u*(1-v)),(w,(1-u)*v),(w+1,u*v)):
            np.add.at(out,ids+dd,weights*frac)
        return out.reshape(height,w)
    density=splat(amt)
    flashes=splat(spark)
    def blur(arr,s,gain):
        return np.asarray(Image.fromarray(np.clip(arr*gain,0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(s)),dtype=np.float32)/255.
    narrow=blur(density,1.07,690)
    mist=blur(density,5.1,1060)
    halo=blur(density,17,1610)
    glints=blur(flashes,1.11,3700)
    c=np.array([(.016,.472,1.),(1.,.302,.028),(.644,.821,1.)][stage],dtype=np.float32)
    main=.91*narrow+.88*mist+.43*halo
    hot=1.4*glints+.81*flashes+.19*narrow**2
    soft=(main[:,:,None]*c+hot[:,:,None]*np.sqrt(c))*.98
    core=smooth((main-.86)/1.13)[:,:,None]
    soft+=core*(.48+.18*narrow[:,:,None])
    background=np.array(im.crop((l,b,r,h)),dtype=np.float32)
    result=255.-(255.-background)*np.exp(-soft)
    result[:,0:14]=background[:,0:14]
    im.paste(Image.fromarray(np.clip(result+.5,0,255).astype(np.uint8)),(l,b))
    return im

def assemble(cache,pr,out,ffmpeg,preview):
    systems=[cloud(i) for i in range(3)]
    if not preview:
        out.parent.mkdir(parents=True,exist_ok=True)
        encoder=subprocess.Popen([ffmpeg,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
            '-s','1920x1080','-r','24','-i','pipe:0','-an','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',
            '-c:v','libx264','-preset','fast','-crf','14','-profile:v','high','-colorspace','bt709','-color_primaries','bt709',
            '-color_trc','bt709','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
    for f in ([24,25,27,31,50,67,72,76,108,180,240] if preview else range(1,241)):
        im=Image.open(cache/('plate_%03d.png'%plate_frame(f))).convert('RGB')
        for i,start in enumerate(START):
            if start<=f<start+61:
                im=spray(im,pr,systems[i],f-start,i)
        # Remove colour-management dithering on the black backing, retaining fine edge antialiasing.
        im=im.point(([0,0,0]+list(range(3,256)))*3)
        im.paste((0,0,0),(0,0,556,H))
        if preview:
            im.resize((960,540),resample=Image.Resampling.LANCZOS).save(cache/('check_%03d.png'%f))
            if f==50:im.save(cache/'sample.png')
        else:encoder.stdin.write(im.tobytes())
    if not preview:
        encoder.stdin.close()
        if encoder.wait():raise RuntimeError('Video encoding failed')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--cache',type=Path,default=Path('/tmp/rack_demo'))
    parser.add_argument('--out',type=Path,default=Path('rack_demo.mp4'))
    parser.add_argument('--ffmpeg',default='ffmpeg')
    parser.add_argument('--preview',action='store_true')
    args=parser.parse_args()
    args.cache.mkdir(exist_ok=True,parents=True)
    sc,projection=make();render_plates(sc,args.cache)
    assemble(args.cache,projection,args.out,args.ffmpeg,args.preview)
