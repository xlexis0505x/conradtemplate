"""Ballistic droplets on animated points, plus advected mist for the three media."""
import bpy, numpy as np
from ocean import link_obj,key,domain
from math import pi

def envelope(m,stage,begin,col):
    m.use_nodes=True;tree=m.node_tree;n=tree.nodes;n.clear();lk=tree.links.new
    def N(ty,x,y=0):
        q=n.new('ShaderNode'+ty);q.location=(x,y);return q
    def feed(port,p):
        if isinstance(p,(int,float)):port.default_value=p
        else:lk(p,port)
    def M(op,a,b,x,y=0):
        q=N('Math',x,y);q.operation=op;feed(q.inputs[0],a);feed(q.inputs[1],b);return q.outputs[0]
    def clip(a,b,c,x,y):
        q=N('MapRange',x,y);q.clamp=True;q.interpolation_type='SMOOTHSTEP'
        feed(q.inputs[0],a);feed(q.inputs[1],b);feed(q.inputs[2],c)
        return q.outputs[0]
    gen=N('TexCoord',-2250,0).outputs['Generated']
    sep=N('SeparateXYZ',-2040,0);lk(gen,sep.inputs[0])
    z=M('SUBTRACT',1,sep.outputs[2],-1840,620)
    xy=N('CombineXYZ',-1840,145);lk(sep.outputs[0],xy.inputs[0]);lk(sep.outputs[1],xy.inputs[1])
    dis=N('VectorMath',-1590,100);dis.operation='DISTANCE';lk(xy.outputs[0],dis.inputs[0]);dis.inputs[1].default_value=(.5,.5,0)
    rv=dis.outputs[1]
    coords=N('VectorMath',-1820,-276);coords.operation='ADD';lk(gen,coords.inputs[0])
    key(coords.inputs[1],'default_value',[(begin,(0.,0.,0.)),(begin+62,(.08,0.,4.4))])
    ns=N('TexNoise',-1570,-339);lk(coords.outputs[0],ns.inputs[0]);ns.noise_dimensions='4D'
    ns.inputs['Scale'].default_value=[6.2,4.6,8.5][stage];ns.inputs['Detail'].default_value=4.;ns.inputs['Roughness'].default_value=.689
    ns.inputs['Distortion'].default_value=.38
    key(ns.inputs['W'],'default_value',[(begin,0.),(begin+62,2.5)])
    width=M('ADD',.026,M('MULTIPLY',[.348,.218,.394][stage],z,-1580,496),-1370,433)
    turbulence=M('ADD',.13,M('MULTIPLY',1.67,ns.outputs[0],-1320,-263),-1100,-212)
    radius=M('MULTIPLY',width,turbulence,-1060,250)
    rel=M('DIVIDE',rv,radius,-850,220)
    fall=clip(rel,1.,.0,-635,220)
    trail=clip(z,.97,.12,-1080,720)
    mask=M('MULTIPLY',fall,trail,-380,310)
    # A moving pressure front and a tail travel through the jet; the
    # discharge is not a cone scaled in place.
    tm=N('Value',-1190,1240).outputs[0]
    key(tm,'default_value',[(begin-1,-1),(begin+64,64)])
    age=M('SUBTRACT',tm,M('MULTIPLY',z,10.2,-985,989),-761,1162)
    gate=M('MULTIPLY',clip(age,-.7,1.7,-548,1241),clip(age,44,40,-548,962),-319,1100)
    noise=M('POWER',turbulence,2.67,-843,-264)
    intensity=M('MULTIPLY',M('MULTIPLY',noise,mask,-111,213),gate,135,376)
    p=N('VolumePrincipled',650,391);p.inputs['Color'].default_value=(*col,1)
    p.inputs['Emission Color'].default_value=(*col,1)
    lk(M('MULTIPLY',intensity,[8.,11.,6.8][stage],380,420),p.inputs['Density'])
    lk(M('MULTIPLY',intensity,[9.45,14.,5.71][stage],382,105),p.inputs['Emission Strength'])
    out=N('OutputMaterial',1010,424);lk(p.outputs[0],out.inputs['Volume'])

def drops(stage,parent,begin,col,nozzle):
    rng=np.random.default_rng(771+stage)
    N=[9700,6800,10000][stage]
    # Reuse a point only after its droplet has left the focal zone.
    theta=rng.uniform(0,2*pi,N)
    u=rng.uniform(0,1,N)
    bloom=(.16+1.07*u**1.2)*[.385,.221,.456][stage]
    speed=rng.uniform(.043,.073,N)*(1-.14*u)
    offset=rng.uniform(0.,19.,N)
    sizes=(.00048+.00231*rng.random(N)**4)*[.87,1.10,.98][stage]
    sx=sizes;sz=sizes*rng.uniform(1.18,2.78,N)*[.94,1.4,.53][stage]
    mesh=bpy.data.meshes.new('Drops / trajectories')
    mesh.from_pydata([(0,0,.02)]*N,[],[]);mesh.update()
    attr=mesh.attributes.new('Radius xyz','FLOAT_VECTOR','POINT')
    attr.data.foreach_set('vector',np.asarray(np.stack((sx,sx,sz),axis=1),dtype='f').ravel())
    o=link_obj('Discharge %d / droplets'%stage,mesh,parent);o.location.z=nozzle
    o.visible_shadow=False
    o.shape_key_add(name='Park')
    # Absolute shape keys store just the point positions. Instancing keeps
    # each frame small and makes playback independent of external caches.
    ks=mesh.shape_keys;ks.use_relative=False
    for t in range(-1,62):
        age=(t+offset)%19.
        born=t-age
        pressure=np.minimum(np.clip((born+1.7)/3,0.,1.),np.clip((44.7-born)/4,0.,1.))
        h=age*speed*(.49+.51*pressure)+.00049*age**2
        ang=theta+.72*np.sin(6.2*h+.57*born)+h*1.31
        w=bloom*(h+.28*h*h)+.016*u
        x=w*np.cos(ang)+h*(.022*np.sin(.28*born+h*11.)+.029*np.cos(born*.57)+.029*np.sin(.94*born+2*h))
        y=w*np.sin(ang)+.05*h*np.cos(h*8.+born*.48)
        z=-h
        z[(born<-.93)|(born>=43.35)]=.025
        coords=np.asarray(np.stack((x,y,z),axis=1),dtype='f')
        k=o.shape_key_add(name='Pulse %d'%t,from_mix=False);k.interpolation='KEY_LINEAR'
        k.data.foreach_set('co',coords.ravel())
    key(ks,'eval_time',[(begin-1,10.),(begin+61,630.)])
    key(o,'hide_render',[(begin-1,True),(begin,False),(begin+61,True)],False)
    mat=bpy.data.materials.new('Atomized medium %d'%stage);mat.use_nodes=True
    bs=mat.node_tree.nodes['Principled BSDF'].inputs
    bs['Base Color'].default_value=(*col,1);bs['Roughness'].default_value=.24
    bs['Emission Color'].default_value=(*[min(1,.077+.87*c) for c in col],1)
    bs['Emission Strength'].default_value=[1.22,1.34,.59][stage]
    g=bpy.data.node_groups.new('Spray %d / droplet scale'%stage,'GeometryNodeTree')
    g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    mod=o.modifiers.new('Atomisation','NODES');mod.node_group=g
    def node(typ,x,y):
        a=g.nodes.new(typ);a.location=(x,y);return a
    lk=g.links.new
    inp=node('NodeGroupInput',-510,558);out=node('NodeGroupOutput',806,297)
    pos=node('GeometryNodeInputPosition',-1016,0);sp=node('ShaderNodeSeparateXYZ',-790,0);lk(pos.outputs[0],sp.inputs[0])
    def lim(a,b,y):
        m=node('ShaderNodeMapRange',-531,y);m.clamp=True;m.interpolation_type='SMOOTHSTEP'
        m.inputs[1].default_value=a;m.inputs[2].default_value=b
        lk(sp.outputs['Z'],m.inputs[0]);return m.outputs[0]
    mu=node('ShaderNodeMath',-248,-110);mu.operation='MULTIPLY'
    lk(lim(-.693,-.185,16),mu.inputs[0]);lk(lim(.003,-.006,-302),mu.inputs[1])
    att=node('GeometryNodeInputNamedAttribute',-241,164);att.data_type='FLOAT_VECTOR';att.inputs['Name'].default_value='Radius xyz'
    vs=node('ShaderNodeVectorMath',0,164);vs.operation='SCALE';lk(att.outputs[0],vs.inputs[0]);lk(mu.outputs[0],vs.inputs['Scale'])
    shape=node('GeometryNodeMeshIcoSphere',-435,356);shape.inputs['Subdivisions'].default_value=1
    paint=node('GeometryNodeSetMaterial',-112,375);paint.inputs['Material'].default_value=mat;lk(shape.outputs[0],paint.inputs[0])
    ins=node('GeometryNodeInstanceOnPoints',346,400);lk(inp.outputs[0],ins.inputs[0]);lk(paint.outputs[0],ins.inputs['Instance'])
    lk(vs.outputs[0],ins.inputs['Scale']);lk(ins.outputs[0],out.inputs[0])

def discharge(i,root,begin,col,nozzle):
    m=bpy.data.materials.new('Diffusion %d / cone'%i)
    envelope(m,i,begin,col)
    v=domain(root,'Flow %d / dispersion'%i,(0,0,nozzle-.358),(.40,.40,.36),m)
    key(v,'hide_render',[(begin-1,True),(begin,False),(begin+56,True)],False)
    drops(i,root,begin,col,nozzle)
