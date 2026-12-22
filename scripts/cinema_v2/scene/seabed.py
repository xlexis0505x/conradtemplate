"""Procedural abyssal plain in world space. No files, caches or handlers required.

Both node groups read the collector's world transform. The emission path and
track pitch follow the vehicle travelling toward -X at a constant ride height.
"""
import bpy, bmesh
import math
from math import pi, tau, sin, cos
from mathutils import Vector
import numpy as np

_SEED=14173
_TREAD_PITCH=(2*2.35+tau*.405)/38

def _smooth(a,b,x):
    u=np.clip((x-a)/(b-a),0.,1.)
    return u*u*(3-2*u)

def _base(x,y):
    """Low mounds, an oblique current ripple, then granular micro-relief."""
    outer=_smooth(1.49,3.83,np.abs(y)+.073*np.sin(x*2.1))
    swell=(.126*np.sin(x*.514+.7*np.cos(y*.82))*np.cos(y*.796-.2*x)
           +.067*np.cos(y*1.807+x*.918)+.039*np.sin(x*2.75-y*2.48)
           +.033*np.cos(x*3.46+np.cos(y*2.78))+.014*np.sin(y*6.56+x*4.73))
    ripple=(y*1.1+x*.43+.067*np.sin(x*1.78+.7*y)+.048*np.cos(y*3.81+x*1.86))
    fine=(.64*np.sin(ripple*31+.52*np.cos(x*4.31))+.26*np.sin(ripple*53+x*2.1)
          +.12*np.cos(x*39.2-y*10.7)+.24*np.sin(x*8.26+y*19.93))
    bumps=np.sin(x*10.57+np.sin(y*14.2))*np.cos(y*9.23+x*3.5)
    return (.003+outer*.19)*swell+outer*(swell*.81+.035)+fine*(.0038+outer*.007)+(.005+outer*.011)*bumps

def _surface(name,lo,hi,scale,rough,bump_scale,bump_dist,ground=False):
    m=bpy.data.materials.new('Floor · '+name)
    m.diffuse_color=(*hi,1);m.use_nodes=True
    nd=m.node_tree.nodes; link=m.node_tree.links.new
    def add(kind,x,y):
        n=nd.new(kind);n.location=(x,y);return n
    s=nd.get('Principled BSDF')
    s.inputs['Roughness'].default_value=rough
    s.inputs['Specular IOR Level'].default_value=.28
    tc=add('ShaderNodeTexCoord',-1130,0)
    def noise(f,detail,y):
        n=add('ShaderNodeTexNoise',-905,y)
        n.inputs['Scale'].default_value=f;n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=.705
        link(tc.outputs['Object'],n.inputs['Vector']);return n.outputs['Fac']
    cloud=noise(scale,5.,220)
    grain=noise(bump_scale,2.5,-155)
    grain_mix=add('ShaderNodeMixRGB',-645,250)
    grain_mix.inputs[0].default_value=.39
    link(cloud,grain_mix.inputs[1]);link(grain,grain_mix.inputs[2])
    ramp=add('ShaderNodeValToRGB',-452,241)
    a,b=ramp.color_ramp.elements;a.color=(*lo,1);a.position=.315;b.color=(*hi,1);b.position=.689
    link(grain_mix.outputs[0],ramp.inputs[0])
    col=ramp.outputs['Color']
    if ground:
        cp=add('ShaderNodeAttribute',-479,5);cp.attribute_name='Compression'
        mix=add('ShaderNodeMixRGB',-137,228);mix.blend_type='MULTIPLY'
        mix.inputs[2].default_value=(.38,.43,.47,1)
        link(cp.outputs['Fac'],mix.inputs[0]);link(col,mix.inputs[1]);col=mix.outputs[0]
    link(col,s.inputs['Base Color'])
    bump=add('ShaderNodeBump',-160,-137)
    bump.inputs['Strength'].default_value=.53
    bump.inputs['Distance'].default_value=bump_dist
    link(grain,bump.inputs['Height']);link(bump.outputs['Normal'],s.inputs['Normal'])
    return m

def _attr(mesh,name,values,kind='FLOAT'):
    a=mesh.attributes.new(name,kind,'POINT')
    values=np.ascontiguousarray(values,dtype=np.int32 if kind=='INT' else np.float32)
    a.data.foreach_set('vector' if kind=='FLOAT_VECTOR' else 'value',values.ravel())

def _object(name,mesh,coll):
    ob=bpy.data.objects.new('Floor · '+name,mesh);coll.objects.link(ob);return ob

class _Field:
    def __init__(self,ob,root,name):
        group=bpy.data.node_groups.new('Floor · '+name,'GeometryNodeTree')
        group.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
        group.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
        ob.modifiers.new(name,'NODES').node_group=group
        self.group=group
        self.link=group.links.new
        self.geo=self.add('NodeGroupInput',-1180,400).outputs[0]
        self.out=self.add('NodeGroupOutput',1080,400)
        vehicle=self.add('GeometryNodeObjectInfo',-1190,0,'Vehicle position')
        vehicle.transform_space='ORIGINAL';vehicle.inputs['Object'].default_value=root
        pos=self.add('GeometryNodeInputPosition',-1190,180)
        sub=self.add('ShaderNodeVectorMath',-962,180,'Distance behind vehicle');sub.operation='SUBTRACT'
        self.link(pos.outputs[0],sub.inputs[0]);self.link(vehicle.outputs['Location'],sub.inputs[1])
        sep=self.add('ShaderNodeSeparateXYZ',-748,182)
        self.link(sub.outputs[0],sep.inputs[0]);self.dx=sep.outputs['X']
    def add(self,kind,x,y,label=''):
        n=self.group.nodes.new(kind);n.location=(x,y);n.label=label;return n
    def att(self,name,x,y,kind='FLOAT'):
        n=self.add('GeometryNodeInputNamedAttribute',x,y)
        n.data_type=kind;n.inputs['Name'].default_value=name;return n.outputs['Attribute']
    def calc(self,op,a,b,x,y):
        n=self.add('ShaderNodeMath',x,y);n.operation=op
        for i,k in enumerate([a,b]):
            if isinstance(k,(int,float)):n.inputs[i].default_value=k
            else:self.link(k,n.inputs[i])
        return n.outputs[0]
    def ramp(self,value,lo,hi,x,y,label):
        n=self.add('ShaderNodeMapRange',x,y,label)
        n.interpolation_type='SMOOTHSTEP'
        n.inputs[1].default_value=lo;n.inputs[2].default_value=hi
        self.link(value,n.inputs[0]);return n.outputs[0]
    def move(self,dz,x=374):
        v=self.add('ShaderNodeCombineXYZ',x-203,26)
        self.link(dz,v.inputs['Z'])
        p=self.add('GeometryNodeSetPosition',x,400)
        self.link(self.geo,p.inputs['Geometry']); self.link(v.outputs[0],p.inputs['Offset'])
        self.geo=p.outputs[0]

def _bottom(root,coll,mat):
    # Non-uniform tessellation concentrates vertices under the running gear.
    def cuts(parts):
        return np.unique(np.concatenate([np.linspace(a,b,n+1) for a,b,n in parts]))
    xs=cuts([(-27,-12,47),(-12,-8,42),(-8,12,810),(12,16,42),(16,27,36)])
    ys=cuts([(-26,-6,61),(-6,-1.61,52),(-1.61,1.61,158),(1.61,6,52),(6,26,61)])
    x,y=np.meshgrid(xs,ys)
    # Shallow, asymmetrical track grooves with displaced lips and raised webs.
    z=_base(x,y); ay=np.abs(y)
    dr=ay-1.05+.008*np.cos(5*x+y)+.004*np.sin(x*22+y)
    lane=1-_smooth(.286,.356,np.abs(dr))
    ridge=np.exp(-((np.abs(dr)-.358)/.047)**2)
    dirt=.70+.2*np.cos(x*16.21+y*4.85)+.11*np.sin(23.49*x-y*12.4)
    rib=(x-.19*np.abs(dr)+.0032*np.cos(y*28.94+x*5.7)+.008)/_TREAD_PITCH
    tooth=np.cos(rib*tau)
    ridge_line=_smooth(.05,.93,tooth)
    groove=(-.020-.021*ridge_line-.004*np.sin(y*20.1))*lane+.032*ridge*dirt
    area=1-_smooth(.618,.805,ay)
    center=(.012+.005*np.cos(x*8+y*5)+.003*np.sin(y*38.3-x*2.17))*area
    # Relative height, ready to be blended in the geometry node graph.
    dz=groove+.003*area-center*.27
    dark=np.clip(lane*(.565+.389*ridge_line)+.12*area+.12*ridge,0.,1.)
    n=len(xs); start=np.arange(z.size,dtype=np.int32).reshape(z.shape)[:-1,:-1].ravel()
    idx=np.stack([start,start+1,start+n+1,start+n],axis=1)
    m=bpy.data.meshes.new('Graded bathymetry')
    m.vertices.add(z.size)
    m.vertices.foreach_set('co',np.ascontiguousarray(np.stack([x,y,z],axis=2),np.float32).ravel())
    m.loops.add(idx.size);m.loops.foreach_set('vertex_index',idx.ravel())
    m.polygons.add(len(idx));m.polygons.foreach_set('loop_start',np.arange(len(idx),dtype=np.int32)*4)
    m.polygons.foreach_set('use_smooth',np.ones(len(idx),dtype=np.bool_))
    m.update(calc_edges=True)
    m.materials.append(mat)
    _attr(m,'Rut depth',dz);_attr(m,'Clay darkening',dark)
    ob=_object('Pelagic clay',m,coll)
    f=_Field(ob,root,'Progressive compression')
    contact=f.ramp(f.dx,-1.31,1.44,-512,215,'Load passing over clay')
    # Vehicle remains in contact until the tread departs.
    depth=f.calc('MULTIPLY',contact,f.att('Rut depth',-511,-114),-222,51)
    f.move(depth)
    tracks=f.calc('MULTIPLY',contact,f.att('Clay darkening',-192,-208),376,-26)
    ink=f.add('GeometryNodeStoreNamedAttribute',676,400,'Damp, compressed material')
    ink.data_type='FLOAT';ink.domain='POINT';ink.inputs['Name'].default_value='Compression'
    f.link(f.geo,ink.inputs['Geometry']); f.link(tracks,ink.inputs['Value']);f.link(ink.outputs['Geometry'],f.out.inputs[0])
    return ob

def _nodules(root,coll,rng,stone):
    source=bpy.data.collections.new('Floor · Nodule prototypes')
    for i in range(6):
        mesh=bpy.data.meshes.new('Concretion %02d'%i)
        bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2 if i>1 else 1,radius=1.)
        for v in bm.verts:
            p=v.co; x,y,z=p
            p*=1+.089*sin(3.3*x+i+2*y)*cos(4*z-i)+.072*cos(5*y-1.5*x+1.8*i)+rng.uniform(-.078,.078)
            p.y*=.81+.123*sin(i);p.z*=.747+.11*cos(i)
        bm.to_mesh(mesh);bm.free();mesh.materials.append(stone[i%len(stone)])
        for face in mesh.polygons:face.use_smooth=True
        _object('Nodule %02d'%i,mesh,source)
    n=11054; x=rng.uniform(-14.,14.,n);y=rng.uniform(-7.85,7.85,n)
    patches=.57+.20*np.sin(.94*x+np.cos(y*1.4))+.12*np.cos(1.92*x+3.4*y)+.126*np.sin(x*3.88-y*1.78)
    sel=rng.random(n)<patches
    x=x[sel];y=y[sel]
    # Additional fine isolated granules, distributed throughout the shot.
    x=np.hstack((x,rng.uniform(-12.,11.,2860)));y=np.hstack((y,rng.uniform(-5.32,5.32,2860)))
    n=len(x)
    size=.013+.061*rng.random(n)**2.54
    size[-2860:]*=.41
    size*=np.where(np.abs(y)>1.79,1.19,.91)
    scale=np.stack([size,rng.uniform(.76,1.19,n)*size,rng.uniform(.66,1.13,n)*size],axis=1)
    angles=np.stack([rng.uniform(-.32,.32,n),rng.uniform(-.39,.39,n),rng.uniform(-pi,pi,n)],axis=1)
    z=_base(x,y)+size*rng.uniform(-.216,.152,n)
    m=bpy.data.meshes.new('Nodule point field')
    m.vertices.add(n);m.vertices.foreach_set('co',np.ascontiguousarray(np.stack([x,y,z],axis=1),np.float32).ravel());m.update()
    _attr(m,'Radius',scale,'FLOAT_VECTOR');_attr(m,'Tilt',angles,'FLOAT_VECTOR')
    _attr(m,'Morphotype',rng.integers(0,6,n),'INT')
    _attr(m,'Within collector',(np.abs(y)<1.368+rng.uniform(-.021,.021,n)).astype(float))
    ob=_object('Polymetallic nodules',m,coll)
    f=_Field(ob,root,'Gather beneath intake')
    inside=f.att('Within collector',-502,-137)
    removal=f.ramp(f.dx,-2.799,-2.554,-511,190,'Collector mouth')
    swept=f.calc('MULTIPLY',removal,inside,-293,143)
    dz=f.calc('MULTIPLY',swept,-.139,-84,101)
    f.move(dz,335)
    keep=f.calc('LESS_THAN',swept,.997,337,-133)
    src=f.add('GeometryNodeCollectionInfo',340,-351,'Six concretion shapes');src.inputs['Collection'].default_value=source
    src.inputs['Separate Children'].default_value=True;src.inputs['Reset Children'].default_value=True
    inst=f.add('GeometryNodeInstanceOnPoints',835,400,'Nodules outside the path')
    inst.inputs['Pick Instance'].default_value=True
    for key,wire in [('Points',f.geo),('Selection',keep),('Instance',src.outputs[0]),
                     ('Instance Index',f.att('Morphotype',610,127,'INT')),
                     ('Scale',f.att('Radius',610,-305,'FLOAT_VECTOR')),('Rotation',f.att('Tilt',610,-96,'FLOAT_VECTOR'))]:
        f.link(wire,inst.inputs[key])
    f.link(inst.outputs[0],f.out.inputs[0])
    return ob

def _communities(coll,rng):
    # Small latticed stalked specimens on undisturbed ground, kept sparse.
    silica=_surface('Siliceous fibre',(.21,.20,.157),(.65,.637,.493),43,.57,119,.0005)
    ivory=_surface('Glass sponge',(.315,.299,.214),(.746,.70,.51),31,.72,167,.00065)
    verts=[]; faces=[]; ids=[]
    def tube(path,radii,count,material):
        start=len(verts);axis=Vector((1.,0.,0.))
        for i,p in enumerate(path):
            tangent=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
            perp=tangent.cross(axis).normalized();axis=perp.cross(tangent).normalized()
            for j in range(count):
                t=j*tau/count
                verts.append(tuple(p+(axis*cos(t)+perp*sin(t))*radii[i]))
            if i>0:
                off=start+count*(i-1)
                for j in range(count):
                    a=off+j;b=off+(j+1)%count
                    faces.append((a,b,b+count,a+count));ids.append(material)
    groups=[(-4.7,-2.94),(-6.45,2.34),(-1.9,-3.27),(.48,2.15),(2.47,-2.294),(3.85,3.117),
            (5.95,-3.31),(6.4,2.079),(8.853,-2.133),(-9.64,-2.49),(-10.3,2.43)]
    groups+=[(rng.uniform(-12,12),rng.choice([-1,1])*rng.uniform(3.6,7.8)) for _ in range(24)]
    for i,(gx,gy) in enumerate(groups):
        for j in range(int(rng.integers(1,4))):
            x=gx+rng.uniform(-.229,.229);y=gy+rng.uniform(-.177,.177)
            h=rng.uniform(.127,.348)*(1 if not j else .79)
            origin=Vector((x,y,float(_base(x,y))-.017))
            lateral=Vector((rng.uniform(-.26,.23),rng.uniform(-.22,.21),0))
            def at(u):
                return origin+h*(Vector((0.,0.,u))+lateral*(.28*u+.72*u*u))
            stem=[at(i/12) for i in range(9)]
            tube(stem,[h*(.018-.007*i/8) for i in range(9)],6,0)
            if i%3==2:
                # A low fan of feeding appendages.
                for v in range(11):
                    phi=tau*v/11+rng.uniform(-.13,.13)
                    flat=Vector((cos(phi),sin(phi),0))*h
                    path=[at(.59+.32*u)+flat*(.24*u**1.42) for u in (0,.3,.6,.8,1)]
                    tube(path,[h*.008,h*.008,h*.006,h*.004,h*.0015],4,1)
            else:
                # Narrow near the stalk and flared at the open crown.
                us=(.61,.677,.74,.828,.92,.965,1)
                rr=(.014,.046,.067,.082,.072,.063,.071)
                path=[at(u) for u in us];tube(path,[h*r for r in rr],10,0)
                for n in range(7):
                    p=[]
                    for u,r in zip(us,rr):
                        t=tau*n/7+u*1.6
                        p.append(at(u)+h*r*Vector((cos(t),sin(t),0)))
                    tube(p,[h*.0046]*len(p),4,1)
                rim=[at(1)+h*.071*Vector((cos(tau*m/12),sin(tau*m/12),0)) for m in range(13)]
                tube(rim,[h*.009]*len(rim),5,1)
    m=bpy.data.meshes.new('Stalked sponge colonies');m.from_pydata(verts,[],faces)
    m.materials.append(silica);m.materials.append(ivory)
    m.polygons.foreach_set('material_index',ids);m.polygons.foreach_set('use_smooth',[True]*len(faces));m.update()
    return _object('Sponge colonies',m,coll)

def build(root):
    """Create a world-fixed seabed. Only the two procedural modifiers refer to root."""
    coll=bpy.data.collections.new('01 · Abyssal plain')
    bpy.context.scene.collection.children.link(coll)
    rng=np.random.default_rng(_SEED)
    clay=_surface('Pelagic clay',(.091,.085,.077),(.285,.246,.195),3.6,.919,119,.0047,True)
    stone=[_surface('Ferromanganese',(.017,.021,.023),(.104,.092,.074),3.9,.56,14,.108),
           _surface('Oxide crust',(.026,.021,.017),(.124,.093,.067),2.8,.69,19,.083)]
    _bottom(root,coll,clay);_nodules(root,coll,rng,stone);_communities(coll,rng)
    return coll
