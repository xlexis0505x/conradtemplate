"""Low-light water column, stirred sediment, and three sequential discharges."""
import bpy, math, random
from mathutils import Vector as V, Matrix
from math import sin, cos, tau, pi
from functools import lru_cache

def link_obj(name, data, parent=None):
    o = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(o)
    if parent: o.parent = parent
    return o

def key(o, prop, pairs, linear=True):
    for f,val in pairs:
        setattr(o,prop,val)
        o.keyframe_insert(data_path=prop,frame=f)
    if linear:
        owner=o.id_data
        anim=owner.animation_data
        if anim and anim.action:
            for lay in anim.action.layers:
                for st in lay.strips:
                    for bag in st.channelbags:
                        for fc in bag.fcurves:
                            if fc.data_path.endswith(prop):
                                for p in fc.keyframe_points:p.interpolation='LINEAR'
    return o

def lamp(root,name,pos,rgb,power,size,at=None,angle=0,shadow=True,vol=.7):
    d = bpy.data.lights.new(name,'SPOT' if angle else 'AREA' if at else 'POINT')
    d.energy=power;d.color=rgb;d.use_shadow=shadow;d.volume_factor=vol
    if angle: d.spot_size=math.radians(angle);d.spot_blend=.72
    if at and not angle:d.shape='DISK';d.size=size
    else:d.shadow_soft_size=size
    o=link_obj(name,d,root);o.location=pos
    if at: o.rotation_euler=(V(at)-V(pos)).to_track_quat('-Z','Y').to_euler()
    return o

def surface(name,col,metal=.05,rough=.55,emit=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*col,1)
    b=m.node_tree.nodes.get('Principled BSDF').inputs
    b['Base Color'].default_value=(*col,1);b['Metallic'].default_value=metal
    b['Roughness'].default_value=rough;b['Emission Color'].default_value=(*col,1)
    b['Emission Strength'].default_value=emit
    return m

def volume(name, col, peak, glow=0, noise=0, direction=0, active=None):
    m=bpy.data.materials.new(name);m.use_nodes=True
    n=m.node_tree.nodes;n.clear();lk=m.node_tree.links.new
    def node(typ,x,y):
        a=n.new('ShaderNode'+typ);a.location=(x,y);return a
    def calc(op,a,b,x,y):
        c=node('Math',x,y);c.operation=op
        for j,t in enumerate([a,b]):
            if isinstance(t,(int,float)):c.inputs[j].default_value=t
            else:lk(t,c.inputs[j])
        return c.outputs[0]
    out=node('OutputMaterial',900,80);p=node('VolumePrincipled',590,80)
    p.inputs['Anisotropy'].default_value=direction
    p.inputs['Color'].default_value=(*col,1)
    p.inputs['Emission Color'].default_value=(*col,1)
    lk(p.outputs[0],out.inputs['Volume'])
    if not noise:
        p.inputs['Density'].default_value=peak;p.inputs['Emission Strength'].default_value=glow
        return m
    tex=node('TexCoord',-1290,0)
    vec=node('VectorMath',-1090,0);vec.operation='DISTANCE';vec.inputs[1].default_value=(.5,.5,.5)
    lk(tex.outputs['Generated'],vec.inputs[0])
    fuzz=node('TexNoise',-1060,310);fuzz.noise_dimensions='4D'
    fuzz.inputs['Scale'].default_value=noise
    fuzz.inputs['Detail'].default_value=4.;fuzz.inputs['Roughness'].default_value=.62
    fuzz.inputs['Distortion'].default_value=.32
    key(fuzz.inputs['W'],'default_value',[(1,0),(480,5.7 if peak<8 else 17.5)])
    lk(tex.outputs['Generated'],fuzz.inputs['Vector'])
    fac=calc('MULTIPLY',fuzz.outputs[0],.93,-810,270)
    mask=calc('SUBTRACT',fac,vec.outputs[1],-590,200)
    trim=calc('SUBTRACT',mask,.102,-390,140)
    end=calc('MAXIMUM',trim,0,-190,140)
    master=node('Value',-190,360);master.outputs[0].default_value=peak*3.55
    if active:key(master.outputs[0],'default_value',[(f,v*peak*3.55) for f,v in active])
    a=calc('MULTIPLY',end,master.outputs[0],50,200)
    lk(a,p.inputs['Density'])
    if glow:lk(calc('MULTIPLY',a,glow,270,-40),p.inputs['Emission Strength'])
    return m

def domain(parent,name,center,half,m,rot=0):
    mesh=bpy.data.meshes.new(name)
    verts=[(x,y,z) for z in (-1,1) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    mesh.from_pydata(verts,[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    mesh.materials.append(m);o=link_obj(name,mesh,parent)
    o.display_type='WIRE';o.location=center;o.scale=half;o.rotation_euler.y=rot
    return o

# A single batched point cloud made from faceted grains. The reverse winding of
# the bottom cap keeps each piece solid when light comes from below.
class Grains:
    def __init__(self): self.v=[];self.f=[];self.mi=[]
    def add(self,pos,rx,ry,rz,mat=0):
        x,y,z=pos;i=len(self.v)
        self.v.extend([(x+rx,y,z),(x,y+ry,z),(x-rx,y,z),(x,y-ry,z),(x,y,z+rz),(x,y,z-rz)])
        for j in range(4):
            a,b=i+j,i+(j+1)%4
            self.f.extend([(a,b,i+4),(b,a,i+5)])
        self.mi.extend([mat]*8)
    def make(self,root,name,mats):
        d=bpy.data.meshes.new(name);d.from_pydata(self.v,[],self.f)
        for m in mats:d.materials.append(m)
        d.polygons.foreach_set('material_index',self.mi);d.update()
        o=link_obj(name,d,root);o.visible_shadow=False
        return o

def establish(root,lights):
    sc=bpy.context.scene
    w=bpy.data.worlds.new('Abyss • ambient');w.use_nodes=True;sc.world=w
    w.node_tree.nodes.get('Background').inputs[0].default_value=(.0028,.014,.031,1)
    w.node_tree.nodes.get('Background').inputs[1].default_value=.64
    domain(None,'Water column',(0,0,7),(33,31,13),volume('Seawater',(.086,.28,.48),.069,.00045,0,.50))
    lamp(root,'Cyan rim • ROV',(1.1,3.6,5.4),(.20,.62,1),1210,2.8,(.35,0,1),vol=.19)
    lamp(root,'Work bank • port',(-2.9,-3.6,5.5),(.72,.88,1),516,3.3,(-.6,0,1),vol=.07)
    lamp(root,'Stainless edge • stern',(4.75,-1.9,3.5),(.75,.9,1),316,2.85,(2.,0,1.3),vol=.06)
    lamp(root,'Warm return',(-1.7,-3.4,2.9),(1,.62,.32),74,2.1,(.2,0,.9),shadow=False,vol=.05)
    lamp(root,'Stern • high port',(2.1,1.4,3.8),(.97,.7,.43),115,1.2,(2,0,1),vol=.16)
    lamp(root,'Side sweep',(-1.9,1.3,5.2),(.11,.45,.76),450,.26,(-5,6,0),66,False,vol=.66)
    for i,(pp,dd) in enumerate(lights):
        p=V(pp)+V(dd)*.095
        lamp(root,'Forward search %02d'%i,p,(.52,.83,1),392 if i%2==0 else 242,.066,p+V(dd),46 if i%2==0 else 25,False,vol=3.1)
    for s in [-1,1]:
        lamp(root,'Wake reflector',(2.36,s*1.01,1.35),(.39,.8,1),73,.06,(3.65,s*1.1,.06),64,False,vol=.84)
    rng=random.Random(410);rr=rng.uniform
    ions=[surface('Marine snow '+str(i),(.34,.59,.79),.02,.43,v) for i,v in enumerate([.07,.27,.63,1.45])]
    for layer in range(3):
        g=Grains()
        for i in range(3800):
            x,y,z=rr(-14,14),rr(-8.8,8.8),rr(-.6,7.8)
            r=.0015+.0051*rng.random()**3
            g.add((x,y,z),r,r*.88,r*rr(.67,1.6),rng.choices([0,1,2,3],[.56,.28,.13,.03])[0])
        obj=g.make(None,'Suspended matter • '+str(layer),ions)
        key(obj,'location',[(f,(.018*f/24+.09*sin(f/48+layer),.06*sin(f/36+layer),.34-.029*f/24+.062*cos(f/32+layer))) for f in range(1,501,10)])

def disturbance(root):
    rng=random.Random(1501);rr=rng.uniform
    raw=volume('Unbound silt • rear',(.53,.43,.36),2.21,.128,3.9,.18,[(1,.92),(120,1),(121,.064),(154,.045),(201,.03),(265,.014),(361,.52),(378,.27),(403,.085),(443,.02),(480,.008)])
    side=volume('Tread eddies',(.38,.32,.246),2.6,.059,3.15,.22)
    for i in range(12):
        u=i/11;hx=1.15+1.3*u
        x=1.48+u*5.32; y=rr(-1.,1.)*(1+u)
        z=.36+u*.9+rr(-.28,.25)
        o=domain(root,'Disturbed plume %02d'%i,(x,y,z),(hx,1.14+u*.79,.8+u*1.83),raw)
        key(o,'scale',[(f,(hx,(1.14+u*.79)*k**.55,(.8+u*1.83)*k)) for f,k in [(1,.93),(120,1),(167,.88),(239,.38),(276,.14),(361,.40),(380,.24),(412,.067),(480,.05)]],False)
        key(o,'location',[(f,(x+.28*sin(f/25+i),y+.3*sin(f/31+i),max(.03,z*(1 if f<154 else max(.045,(285-f)/131)))+.05*cos(f/29+i))) for f in range(1,500,12)])
    spill=lamp(root,'Silt backlight',(4.34,1.52,2.82),(.61,.76,.89),350,.74,shadow=False,vol=1.07)
    key(spill.data,'energy',[(1,430),(120,518),(121,21),(184,18),(262,0),(360,0),(361,114),(480,36)])
    for sign in (-1,1):
        for i in range(7):
            x=-2.3+i*.704;z=.1+rr(0,.12)
            y=sign*rr(1.06,1.32)
            o=domain(root,'Tread shear',(x,y,z),(.84,.41+rr(.05,.42),rr(.35,.69)),side)
            key(o,'location',[(f,(x+.155*sin(f/15+i),y+.08*cos(f/19+i),z+.05*sin(f/17+i))) for f in range(0,502,8)])
    flocs=[surface('Aggregate • '+str(i),c,.025,.87,e) for i,(c,e) in enumerate([((.54,.41,.24),.07),((.35,.32,.27),.1),((.63,.67,.58),.13),((.92,.55,.2),.35)])]
    for i in range(7):
        g=Grains()
        for j in range(360):
            u=rr(0,1);r=rr(.001,.0068)
            x=rr(1.93,4.45)+u*.24
            g.add((x,rr(-1.3,1.3)*(.94+.09*sin(x*3)),u**1.6*rr(.74,1.19)),r,rr(.5,1.3)*r,rr(.62,1.3)*r,rng.choice([0,1,1,2]))
        o=g.make(root,'Settling fines • %02d'%i,flocs)
        key(o,'scale',[(1,(1,1.2,1.17)),(150,(1,1.1,1.22)),(215,(1,1,.68)),(268,(1,1,.35)),(365,(1,1,.32)),(480,(1,1,.074))],False)
        key(o,'location',[(f,(.19*sin(f/17+i),.07*cos(f/19+i*2),-.068+.04*sin(f/12+i))) for f in range(0,506,8)])

    # In the last shot the vehicle leaves the settling front behind. Settle
    # each stratum in world coordinates, leaving only the mineral grains at rest.
    for j in range(10):
        g=Grains()
        for k in range(278):
            x=rr(2.77,4.22)+rr(-.07,.07); y=rr(-1.15,1.15)
            z=rr(.12,1.21)*(1-.31*(y/1.18)**2)*(.65+.36*sin(x*6+j)**2)
            r=rr(.003,.0145)
            g.add((x,y,z),r*rr(.91,1.56),r,r*rr(.61,1.4),rng.choices([0,1,2,3],[40,27,28,5])[0])
        ob=g.make(None,'Deposition / layer %02d'%j,flocs)
        key(ob,'hide_render',[(1,True),(360,True),(361,False)])
        key(ob,'location',[(361,(-2.75,0,0)),(398+j*2,(-2.61+rr(-.06,.05),rr(-.044,.044),-.026))],False)
        key(ob,'scale',[(361,(1,1,1)),(371+j,(1,1,.77)),(387+j*2,(1,1,.042)),(410+j*2,(1,1,.031))],False)

def discharges(root):
    rng=random.Random(5413);rr=rng.uniform
    for h,(color,begin,label) in enumerate([((.014,.64,1.),145,'Chitosan'),((1,.368,.028),185,'PAC'),((.71,.74,.72),225,'Anionic PAM')]):
        keys=[(begin-1,0),(begin+3,1),(begin+32,.93),(begin+39,.62),(begin+43,0)]
        m=volume('Stream • '+label,color,14.,[1.38,1.31,.50][h],5.3,.23,keys)
        grains=[surface('Filaments • '+label,color,0,.39,2.1 if h!=2 else .94),surface('Droplets • '+label,tuple(.48+.52*c for c in color),0,.37,1.2)]
        for j in range(5):
            y=(j-2)*.45
            o=domain(root,label+' • nozzle %d'%(j+1),(3.29,y,.423),(.83,.176,.183),m,.4)
            halo=domain(root,label+' • wake %d'%(j+1),(3.73,y,.236),(.64,.355,.35),m,.34)
            for ob in [o,halo]:
                key(ob,'hide_render',[(begin-2,True),(begin-1,False),(begin+44,True)])
            l=lamp(root,label+' • scatter',(3.05,y,.542),color,0,.16,shadow=False,vol=.21)
            key(l.data,'energy',[(f,10*v) for f,v in keys])
        # Streamlines made of short-lived flecks travel along the nozzle axes.
        for j in range(5):
            g=Grains()
            for k in range(5):
                for i in range(123):
                    u=rr(0,1);v=(.032+.126*u)*math.sqrt(rng.random());a=rr(0,tau)
                    x=u*1.17+.012
                    y=(k-2)*.45+cos(a)*v+.028*u*sin(u*15+j)
                    z=-x*.402+sin(a)*v+.019*u*sin(u*17+k)
                    r=rr(.0012,.0042)*(1+.76*u)
                    g.add((x,y,z),r*rr(1.14,2.27),r,r*.76,1 if rng.random()<.154 else 0)
            ob=g.make(root,label+' • phase %d'%j,grains)
            key(ob,'hide_render',[(begin-2,True),(begin-1,False),(begin+43,True)])
            key(ob,'location',[(f,(2.744+.049*sin(f*.76+j*2.4),.006*sin(f*.5+j),.65-.018*sin(f*.76+j*2.4))) for f in range(begin-1,begin+46)])
            key(ob,'scale',[(f,(max(.0001,v),1,max(.0001,v))) for f,v in keys])
