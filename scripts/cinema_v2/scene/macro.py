"""Optical insert: a porous, settling aggregate and an illuminated suspension."""
import bpy, bmesh, random
from math import pi, tau, cos, sin, exp
from mathutils import Vector as V, Euler
from ocean import link_obj, key, surface, lamp, Grains

def mineral(name, col):
    m=surface('Macro / '+name,col,.02,.67,.021)
    n=m.node_tree.nodes; lk=m.node_tree.links.new
    p=n.get('Principled BSDF')
    tex=n.new('ShaderNodeTexCoord');tex.location=(-990,110)
    a=n.new('ShaderNodeTexNoise');a.location=(-755,90)
    a.inputs['Scale'].default_value=245.;a.inputs['Detail'].default_value=3.5
    a.inputs['Roughness'].default_value=.66
    lk(tex.outputs['Object'],a.inputs['Vector'])
    b=n.new('ShaderNodeBump');b.location=(-347,-195)
    b.inputs['Strength'].default_value=.74;b.inputs['Distance'].default_value=.00195
    lk(a.outputs['Fac'],b.inputs['Height']);lk(b.outputs['Normal'],p.inputs['Normal'])
    g=n.new('ShaderNodeValToRGB');g.location=(-414,166)
    for e,v,t in zip(g.color_ramp.elements,[.276,.677],[.17,1.43]):
        e.position=v;e.color=(*[c*t for c in col],1.)
    lk(a.outputs['Fac'],g.inputs['Fac']);lk(g.outputs[0],p.inputs['Base Color'])
    return m

def backdrop(root):
    m=bpy.data.materials.new('Macro / water falloff');m.use_nodes=True
    n=m.node_tree.nodes;n.clear();lk=m.node_tree.links.new
    coord=n.new('ShaderNodeTexCoord');coord.location=(-950,20)
    d=n.new('ShaderNodeVectorMath');d.operation='DISTANCE';d.location=(-716,20)
    d.inputs[1].default_value=(.65,.5,.74)
    lk(coord.outputs['Generated'],d.inputs[0])
    g=n.new('ShaderNodeValToRGB');g.location=(-414,55)
    r=g.color_ramp
    r.elements[0].color=(.005,.102,.175,1)
    r.elements[1].position=.68;r.elements[1].color=(.0002,.0018,.008,1)
    r.elements.new(.305).color=(.001,.016,.039,1)
    lk(d.outputs['Value'],g.inputs[0])
    e=n.new('ShaderNodeEmission');e.location=(-70,55);lk(g.outputs[0],e.inputs[0])
    out=n.new('ShaderNodeOutputMaterial');out.location=(162,55);lk(e.outputs[0],out.inputs[0])
    mesh=bpy.data.meshes.new('Macro / distant water')
    mesh.from_pydata([(-2.5,5,-1.95),(2.5,5,-1.95),(2.5,5,1.65),(-2.5,5,1.65)],[],[(0,1,2,3)])
    mesh.materials.append(m);ob=link_obj('Macro / distant water',mesh,root);ob.visible_shadow=False

def build(camera):
    rng=random.Random(49321);un=rng.uniform;rand=rng.random
    def vec():
        w=V((un(-1,1),un(-1,1),un(-1,1)))
        return w.normalized()
    root=link_obj('Macro / scale stage',None);root.location=(0,70,0)
    backdrop(root)
    def motion(u):
        return V((.093+.034*sin(u*3.2),.037*cos(u*pi),.117-.184*u-.22*u*u))
    def coords(u):
        pos=motion(u)+V((-.148+.043*u,-2.21+.402*sin(pi*u*.77),-.038+.108*u))
        target=motion(u)+V((-.107+.047*u,0,-.043+.094*u))
        return pos,target, (pos+(target-pos).normalized()*(target.y-pos.y-.044+.012*sin(5*u)))
    camera('III   /   A settling aggregate',265,360,92,1.36,coords,root,.02)
    lamp(root,'Macro / blue caustic',(.23,.56,.23),(.044,.69,1),42,.34,(.08,0,-.06),shadow=True)
    lamp(root,'Macro / golden rake',(-.49,.22,.38),(1,.49,.147),12,.42,(.08,0,-.07),shadow=True)
    lamp(root,'Macro / soft key',(.03,-.67,.5),(1,.86,.73),3.1,.69,(.08,0,-.045),shadow=True)
    lamp(root,'Macro / bottom return',(.35,-.19,-.71),(.22,.62,.84),1.25,.48,(.08,0,-.18),shadow=False)
    clays=[mineral(k,c) for k,c in [('ochre',(.45,.239,.106)),('feldspar',(.58,.452,.292)),
           ('ash',(.25,.204,.164)),('ivory',(.69,.628,.488)),('iron',(.17,.102,.059))]]
    thread=[surface('Macro / polymer %d'%k,c,.05,.37,l) for k,(c,l) in enumerate([
        ((1,.375,.038),1.48),((.91,.31,.025),.49),((.018,.52,.77),.69),((.79,.63,.38),.19)])]
    roundness=[]
    for level in (1,2,3):
        bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=level,radius=1.)
        bm.verts.index_update();roundness.append(([v.co.copy() for v in bm.verts], [tuple(q.index for q in f.verts) for f in bm.faces]));bm.free()
    class Silt:
        def __init__(self):
            self.v=[];self.faces=[];self.idx=[]
        def granule(self,center,r,mi,lod=0):
            vv,ff=roundness[lod]
            rot=Euler((un(-3,3),un(-3,3),un(-3,3))).to_matrix()
            count=len(self.v)
            s=V((r,r*un(.34,.92),r*un(.53,1.14)))
            self.v.extend(center+rot@(q*s)*un(.65,1.32) for q in vv)
            self.faces.extend(tuple(count+i for i in f) for f in ff)
            self.idx.extend([mi]*len(ff))
        def finish(self,parent,name):
            m=bpy.data.meshes.new(name);m.from_pydata(self.v,[],self.faces)
            for mat in clays:m.materials.append(mat)
            m.polygons.foreach_set('material_index',self.idx)
            m.polygons.foreach_set('use_smooth',[True]*len(self.idx))
            m.update();return link_obj(name,m,parent)
    def fibrils(parent,anchors,nf,scale=1.):
        cu=bpy.data.curves.new('Macro / bridging network','CURVE');cu.dimensions='3D'
        cu.bevel_depth=.00064*scale;cu.bevel_resolution=1;cu.resolution_u=3
        for m in thread:cu.materials.append(m)
        for j in range(nf):
            x,y=rng.sample(anchors,2)
            a,b=vec(),vec()
            if rand()<.17:y=y+a*un(.024,.047)*scale
            n=17;s=cu.splines.new('POLY');s.points.add(n-1)
            s.material_index=rng.choices([0,1,2,3],[.26,.37,.13,.24])[0]
            phase=un(0,tau);r=un(.29,1.19);width=(y-x).length
            for i,p in enumerate(s.points):
                u=i/(n-1)
                q=x.lerp(y,u)+width*sin(u*pi)*(a*(.273+.098*cos(7*u+phase))+b*(.074*sin(12*u+phase)))
                p.co=(*q,1);p.radius=r*(.83+.25*sin(u*9+phase))*(.55+sin(pi*u)*.55)
        return link_obj('Macro / polysaccharide bridges',cu,parent)
    star=link_obj('Macro / sediment nucleus',None,root)
    key(star,'location',[(f,motion((f-265)/95)) for f in range(265,361,5)])
    key(star,'rotation_euler',[(265,(-.11,-.38,.18)),(311,(.092,.008,-.052)),(360,(.32,.52,-.31))])
    bases=[(-.118,.004,.003),(-.073,.005,.017),(-.031,-.011,.014),(.002,.005,-.018),
           (.046,.017,-.024),(.076,.013,-.066),(.126,.007,-.068),(.049,.001,.035),
           (.069,.029,.079),(.114,.043,.09),(-.03,.018,.068),(-.077,.045,.095),
           (-.032,-.037,-.038),(-.001,-.029,-.069),(-.062,-.011,-.089),
           (.018,-.044,.026),(.101,.039,-.011),(-.154,.009,-.031),(.136,.044,.027)]
    for idx,pp in enumerate(bases):
        target=V(pp);size=un(.032,.053) if target.length<.112 else un(.026,.039)
        g=Silt();pivots=[V((0,0,0))]
        for i in range(12):
            p=vec()*size*un(.21,.98)
            pivots.append(p)
            g.granule(p,size*un(.16,.49),rng.randrange(5),2 if i<4 else 1)
            for j in range(6):
                q=p+vec()*un(.13,.52)*size
                g.granule(q,size*un(.068,.21),rng.randrange(5),1 if j==0 else 0)
                if j<2:pivots.append(q)
        for i in range(74):
            q=rng.choice(pivots)+vec()*size*un(.02,.53)
            g.granule(q,un(.0006,.00248),rng.randrange(5))
        ob=g.finish(star,'Macro / friable aggregate %02d'%idx)
        fibrils(ob,pivots,rng.randrange(22,36))
        offset=target*un(.65,1.32)+vec()*.05
        if idx in (2,3,4,7,12,15):offset*=.135
        phase=un(-.19,.18);twist=un(-1.,1.)
        def fit(f):
            u=min(1,max(0,(f-265)/95*1.5+phase));return 1-u*u*(3-2*u)
        schedule=list(range(265,361,5))
        key(ob,'location',[(f,target+offset*fit(f)+V((.007*sin(idx+f*.06),.012*sin(f*.044),.014*cos(f*.04+idx)))*fit(f)) for f in schedule])
        key(ob,'rotation_euler',[(265,(twist,-.5,twist*.43)),(339,(0,0,0))],False)
    # A continuous scaffold confined to the central, already bound part.
    fibrils(star,[V(bases[i]) for i in (2,3,4,7,12,15)]+[vec()*.058 for _ in range(8)],44)
    # Secondary clumps cross the shallow focal volume on independent paths.
    falloff=[surface("Macro / distant clay "+str(k),c,.06,.76,.06) for k,c in enumerate([(.046,.056,.079),(.074,.099,.117),(.031,.076,.085),(.148,.121,.092),(.15,.064,.027)])]
    for idx in range(16):
        g=Silt();r=un(.014,.064)
        for j in range(97):
            q=vec()*un(.15,1.48)*r
            g.granule(q,un(.045,.49)*r,rng.randrange(5),1 if j<6 else 0)
        ob=g.finish(root,'Macro / passing floc %02d'%idx)
        for k,mat in enumerate(falloff):ob.data.materials[k]=mat
        ob.scale=(.66,)*3
        p=V((un(-.52,.67),un(.35,1.5),un(-.42,.45)))
        if idx<4:p=V([(-.295,-.64,.042),(.366,-.72,-.192),(-.162,.22,-.209),(.46,.31,.089)][idx])
        key(ob,'location',[(265,p),(360,p+V((un(-.09,.055),-.04,un(-.34,-.081))))])
        key(ob,'rotation_euler',[(265,(0,0,0)),(360,(un(-1,1),un(-1,1),un(-1,1)))])
    matter=[surface('Macro / scattered light %02d'%i,c,.02,.42,e) for i,(c,e) in enumerate([
      ((.389,.584,.702),.097),((.61,.489,.363),.15),((.056,.467,.733),.66),
      ((.129,.627,.92),3.7),((.99,.455,.112),2.55),((.51,.86,1),3.6)])]
    for h in range(11):
        d=Grains()
        for k in range(640):
            p=V((un(-.77,.79),un(-.82,1.82),un(-.79,.77)))
            r=un(.00047,.0011)*(1+3.62*rand()**8)
            mi=rng.choices(range(6),[.49,.23,.16,.07,.026,.024])[0]
            d.add(p,r,.68*r,r*un(.69,1.27),mi)
        o=d.make(root,'Macro / suspended clay %02d'%h,matter)
        key(o,'location',[(f,(.053*sin(f*.021+h),.087*cos(f*.026+h),-.0002*(f-265)*h+.031*sin(f*.028+h))) for f in range(265,361,5)])
    # Keep this physically enlarged illustration outside the wide-shot light set.
    for obj in root.children_recursive:
        if obj.type not in {'EMPTY','CAMERA'}:
            key(obj,'hide_render',[(264,True),(265,False),(360,False),(361,True)],False)
