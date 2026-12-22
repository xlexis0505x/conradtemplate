"""Abyssal collector. SI units, right-handed, -X forward, Z up.

The rigid parts are batched by assembly. Both tracks share a single linked
pair of shoes, keyed from travelled arc length at the propagation speed.
"""
import bpy
import math
from math import pi, cos, sin, tau
from mathutils import Vector as V, Euler, Matrix

X, Y, Z = V((1,0,0)), V((0,1,0)), V((0,0,1))
A, B, H, R, T = -1.31, 1.04, .464, .405, 1.05
SPEED = .55
HEADLAMPS = [((-1.87,s*y,1.52),(-1,s*dy,dz)) for s in [-1,1] for y,dy,dz in [(.80,.18,-.35),(.54,.05,-.24)]]

def _palette():
    mats={}
    def mat(key, name, color, metal, rough, emit=0., coat=0., grain=0.):
        m=bpy.data.materials.new('CV · '+name)
        mats[key]=m
        m.diffuse_color=(*color,1)
        m.metallic=metal; m.roughness=rough
        m.use_nodes=True
        bs=m.node_tree.nodes.get('Principled BSDF')
        inp=bs.inputs
        inp['Base Color'].default_value=(*color,1)
        inp['Metallic'].default_value=metal
        inp['Roughness'].default_value=rough
        inp['Coat Weight'].default_value=coat
        inp['Coat Roughness'].default_value=.22
        if emit:
            inp['Emission Color'].default_value=(*color,1)
            inp['Emission Strength'].default_value=emit
        if grain:
            n=m.node_tree.nodes; link=m.node_tree.links.new
            tc=n.new('ShaderNodeTexCoord'); tc.location=(-900,0)
            noise=n.new('ShaderNodeTexNoise'); noise.location=(-690,0)
            noise.inputs['Scale'].default_value=grain
            noise.inputs['Detail'].default_value=2.8
            noise.inputs['Roughness'].default_value=.68
            link(tc.outputs['Object'],noise.inputs['Vector'])
            ramp=n.new('ShaderNodeValToRGB'); ramp.location=(-440,70)
            lo,hi=ramp.color_ramp.elements
            lo.position=.24; hi.position=.79
            lo.color=(*(k*.56 for k in color),1); hi.color=(*(min(k*1.24,1.) for k in color),1)
            link(noise.outputs[0],ramp.inputs[0]); link(ramp.outputs[0],inp['Base Color'])
            bump=n.new('ShaderNodeBump'); bump.location=(-390,-210)
            bump.inputs['Distance'].default_value=.0018; bump.inputs['Strength'].default_value=.19
            link(noise.outputs[0],bump.inputs['Height']); link(bump.outputs[0],inp['Normal'])
        return m
    mat('paint','Rescue ochre | syntactic foam',(.96,.337,.021),.18,.33,coat=.24,grain=41)
    mat('edge','Worn enamel | bevels',(.85,.45,.086),.55,.35)
    mat('gold','Copper nickel',(.54,.29,.091),.78,.28)
    mat('metal','Brushed titanium',(.43,.51,.59),.78,.24,coat=.08)
    mat('iron','Manganese steel',(.112,.145,.174),.78,.32)
    mat('hull','Ceramic graphite',(.054,.085,.110),.44,.36,coat=.18,grain=57)
    mat('dark','Powdercoat',(.018,.031,.043),.38,.4)
    mat('seal','EPDM',(.007,.012,.016),.08,.63)
    mat('track','Wet tread compound',(.024,.030,.032),.13,.52,grain=76)
    mat('white','Porcelain markings',(.82,.87,.83),.14,.4)
    mat('lamp','Work light',(.74,.91,1),.06,.12,emit=13)
    mat('blue','Monitor',(.014,.74,1),.08,.16,emit=3.6)
    mat('amber','Position light',(1,.276,.012),.06,.21,emit=3.3)
    mat('optic','Sapphire',(.005,.067,.11),.55,.085,coat=.9)
    return mats

class _Batch:
    def __init__(self):
        self.verts=[]; self.faces=[]; self.materials=[]; self.smooth=[]
    def _rings(self,rings,mat,smooth=False,cap=True,border=None):
        n=len(rings[0]); k=len(self.verts)
        for ring in rings: self.verts.extend(ring)
        if cap:
            self.faces.extend([tuple(k+i for i in range(n-1,-1,-1)),tuple(k+(len(rings)-1)*n+i for i in range(n))])
            self.materials.extend([mat,mat]); self.smooth.extend([False,False])
        for j in range(len(rings)-1):
            u=k+j*n
            for i in range(n):
                v=(i+1)%n
                self.faces.append((u+i,u+v,u+v+n,u+i+n))
                self.materials.append(border if border and (j==0 or j==len(rings)-2) else mat)
                self.smooth.append(smooth and (not cap or (len(rings)==2 or j==1)))
    def box(self,p,size,m='hull',b=.008,rot=(0,0,0),cut=0,edge=None):
        # Eight-sided planform with edge lands on both horizontal faces.
        x,y,z=[i*.5 for i in size]
        b=min(.85*min(x,y,z),b)
        a=min(.95*min(x,y),max(b*1.6,cut))
        p=V(p); r=rot if isinstance(rot,Matrix) else Euler(rot).to_matrix()
        def layer(h,d):
            w=x-d; l=y-d; c=max(.0001,a-.6*d)
            coords=[(-w+c,-l),(w-c,-l),(w,-l+c),(w,l-c),(w-c,l),(-w+c,l),(-w,l-c),(-w,-l+c)] if a else [(-w,-l),(w,-l),(w,l),(-w,l)]
            return [p+r@V((i,j,h)) for i,j in coords]
        self._rings([layer(-z,b),layer(-z+b,0),layer(z-b,0),layer(z,b)] if b else [layer(-z,0),layer(z,0)],m,border=edge)
    def cyl(self,p,r,l,m='iron',axis=Z,n=24,b=.003):
        a=V(axis).normalized(); p=V(p); d=l/2; b=min(d*.8,b,r*.48)
        u=(Y if abs(a.y)<.92 else X).cross(a).normalized(); v=a.cross(u)
        normals=[u*cos(tau*i/n)+v*sin(tau*i/n) for i in range(n)]
        def ring(h,s): return [p+a*h+e*s for e in normals]
        self._rings([ring(-d,r-b),ring(-d+b,r),ring(d-b,r),ring(d,r-b)] if b else [ring(-d,r),ring(d,r)],m,smooth=n>=12)
    def rod(self,p,q,r,m='iron',n=14,b=.001):
        p,q=V(p),V(q)
        self.cyl((p+q)/2,r,(q-p).length,m,q-p,n,b)
    def pipe(self,pts,r,m='seal',n=12,res=4):
        # Centripetal-like chord weighting keeps elbows smooth at short ends.
        pts=[V(p) for p in pts]
        out=[]
        for i in range(len(pts)-1):
            a=pts[max(0,i-1)]; b=pts[i]; c=pts[i+1]; d=pts[min(i+2,len(pts)-1)]
            l=(b-c).length
            u=(c-a).normalized()*l; v=(d-b).normalized()*l
            for k in range(res):
                t=k/res
                out.append(b*(2*t**3-3*t*t+1)+u*(t**3-2*t*t+t)+c*(3*t*t-2*t**3)+v*(t**3-t*t))
        out.append(pts[-1])
        rings=[]; u=None
        for i,p in enumerate(out):
            a=(out[min(i+1,len(out)-1)]-out[max(i-1,0)]).normalized()
            if u is None: u=(Y if abs(a.y)<.92 else X).cross(a)
            v=a.cross(u).normalized(); u=v.cross(a).normalized()
            rings.append([p+(u*cos(tau*j/n)+v*sin(tau*j/n))*r for j in range(n)])
        self._rings(rings,m,True,False)
    def bolt(self,p,axis=Z,size=.018,m='metal'):
        a=V(axis).normalized(); p=V(p)
        self.cyl(p,size*1.30,.007,'dark',a,12,0)
        self.cyl(p+a*.006,size,.014,m,a,6,.0015)
    def mesh(self,name,palette):
        mesh=bpy.data.meshes.new('CV · '+name)
        mesh.from_pydata(self.verts,[],self.faces)
        table={m:i for i,m in enumerate(dict.fromkeys(self.materials))}
        for key in table: mesh.materials.append(palette[key])
        mesh.polygons.foreach_set('material_index',[table[k] for k in self.materials])
        mesh.polygons.foreach_set('use_smooth',self.smooth)
        mesh.update()
        return mesh

def _shoes():
    g=_Batch(); box=g.box; cyl=g.cyl
    for s in (-1,1):
        y=T*s
        box((0,y,0),(.174,.642,.069),'track',.009,cut=.021)
        for j in (-1,1):
            box((0,y+j*.152,.040),(.047,.306,.037),'track',.005,(0,0,j*.19))
            box((-.052,y+j*.18,.034),(.013,.206,.009),'iron',.002,(0,0,j*.19))
            cyl((.072,y+j*.258,-.017),.029,.123,'iron',Y,10,0)
            cyl((.072,y+j*.324,-.017),.018,.018,'metal',Y,6,.0015)
        box((0,y,-.049),(.086,.070,.050),'iron',.01)
    return g

def _track_location(distance):
    l=B-A; c=pi*R; period=2*(l+c)
    lap=math.floor(distance/period)
    d=distance-lap*period
    if d<l: x,z,theta=A+d,H-R,pi
    elif d<l+c:
        theta=pi-(d-l)/R; x,z=B+R*sin(theta),H+R*cos(theta)
    elif d<2*l+c: x,z,theta=B-(d-l-c),H+R,0
    else:
        theta=-(d-2*l-c)/R; x,z=A+R*sin(theta),H+R*cos(theta)
    return x,z,theta-tau*lap

def _wheel(radius,large):
    g=_Batch(); cyl=g.cyl
    for s in (-1,1):
        p=V((0,s*T,0)); a=Y*s
        cyl(p,radius,.481,'track',Y,40,.011)
        cyl(p+a*.208,radius*.95,.106,'iron',a,40,.012)
        cyl(p+a*.256,radius*.82,.027,'dark',a,40,.004)
        cyl(p+a*.274,radius*.60,.032,'hull',a,32,.005)
        cyl(p+a*.293,radius*.42,.037,'metal',a,32,.006)
        cyl(p+a*.314,radius*.35,.025,'iron',a,24,.004)
        cyl(p+a*.330,radius*.22,.046,'gold' if large else 'hull',a,12,.005)
        for i in range(12 if large else 6):
            t=tau*i/(12 if large else 6); u=X*cos(t)+Z*sin(t)
            if large:
                cyl(p+a*.271+u*radius*.716,.037,.008,'seal',a,12,0)
                g.box(p+u*(radius-.006),(.040,.486,.053),'iron',.005,(0,-t,0))
            cyl(p+a*.294+u*radius*.506,.015 if large else .012,.018,'metal',Y,6,.002)
    return g

def _suspension():
    g=_Batch(); box=g.box; cyl=g.cyl
    box((-.095,0,.748),(2.94,1.43,.398),'dark',.05)
    for ax in (-1.20,-.55,.26,.94):
        cyl((ax,0,.552),.109,2.12,'iron',Y,24,.008)
    for s in (-1,1):
        t=T*s
        box((-.135,t,.488),(2.38,.390,.28),'dark',.045)
        box((-.135,t+s*.205,.565),(2.1,.084,.135),'iron',.018)
        box((-.123,t,.979),(2.957,.695,.090),'hull',.017,cut=.091)
        box((-.123,s*1.391,.984),(2.69,.019,.042),'metal',.004)
        for j in range(5):
            x=-.875+.371*j
            g.rod((x,t+s*.207,.266),(x+.183,t+s*.207,.585),.063,'metal')
            cyl((x+.183,t+s*.263,.585),.054,.051,'iron',Y,16,.005)
            g.bolt((x+.183,t+s*.29,.585),s*Y)
        for x in (-1.17,-.635,-.10,.435,.97):
            box((x,t,.992),(.105,.708,.099),'iron',.013)
            g.bolt((x,t+s*.296,1.043))
        g.pipe([(-1.07,t+s*.28,.694),(-.73,t+s*.28,.713),(.597,t+s*.28,.713),(.811,t+s*.28,.65)],.019,'seal')
        g.rod((-.80,t+s*.28,.715),(-.195,t+s*.28,.715),.038,'gold')
        g.rod((-.19,t+s*.28,.715),(.59,t+s*.28,.715),.023,'metal')
    return g

def _body():
    g=_Batch(); box=g.box; cyl=g.cyl; pipe=g.pipe
    box((-.121,0,1.226),(2.972,1.682,.690),'hull',.066,cut=.172)
    box((-.126,0,1.58),(3.044,1.817,.446),'dark',.046,cut=.173)
    box((1.425,0,1.199),(.15,1.884,1.187),'iron',.029)
    box((-.108,0,1.813),(2.849,1.637,.134),'hull',.033,cut=.119)
    box((-1.582,0,1.455),(.339,1.919,.549),'dark',.05,cut=.093)
    box((-1.542,0,1.772),(.390,1.921,.194),'paint',.031,(0,-.121,0),cut=.087,edge='edge')
    # Nose stereo optics and depth sensor.
    box((-1.746,0,1.508),(.09,.781,.284),'iron',.032)
    for s in (-1,1):
        cy=s*.211
        cyl((-1.804,cy,1.512),.113,.141,'dark',X,24,.012)
        cyl((-1.871,cy,1.512),.087,.035,'metal',X,24,.004)
        cyl((-1.891,cy,1.512),.069,.022,'optic',X,32,.008)
        cyl((-1.904,cy,1.512),.043,.016,'seal',X,24,.004)
        cyl((-1.913,cy+.014,1.531),.008,.003,'blue',X,12,0)
        # Horizontal pressure vessels, structural rings and wiring.
        cyl((-.108,s*.887,1.247),.167,2.725,'iron',X,28,.037)
        for x in (-1.27,-.757,-.008,.691,1.133):
            cyl((x,s*.887,1.247),.181,.051,'metal',X,24,.004)
            box((x,s*1.008,1.246),(.059,.128,.385),'hull',.009)
            g.bolt((x,s*1.071,1.383),s*Y,.014)
        for j in range(3):
            z=1.103+j*.051
            pipe([(-1.596,s*.792,z+.106),(-1.37,s*1.067,z+.02),(-1.151,s*1.086,z),(.938,s*1.086,z),(1.245,s*.926,z+.063),(1.415,s*.827,z+.065)],.022,'seal' if j!=1 else 'gold')
        # Split buoyancy panels and machined lifting recesses.
        for i,(x,w) in enumerate([(-.937,.824),(-.019,.978),(.896,.811)]):
            box((x,s*.673,1.675),(w,.664,.502),'paint',.04,cut=.083,edge='edge')
            box((x,s*.677,1.928),(w-.135,.460,.026),'paint',.009,cut=.055)
            for d in (-1,1):
                for h in (-1,1):
                    g.bolt((x+d*(w/2-.079),s*1.006,1.683+h*.156),s*Y,.014,'iron')
                    g.bolt((x+d*(w/2-.114),s*.671+h*.176,1.941),Z,.013,'iron')
            if i!=1:
                box((x,s*1.008,1.675),(.499,.016,.228),'dark',.006)
                for j in range(8):
                    box((x-.204+.058*j,s*1.024,1.675),(.029,.022,.196),'iron',.006,(0,.196,0))
            else:
                box((x,s*1.007,1.606),(.683,.016,.030),'dark',.003)
                for j in range(3):
                    box((x-.248+j*.091,s*1.009,1.722),(.054,.016,.125),'dark',.003,(0,.38,0))
                box((x+.162,s*1.01,1.738),(.321,.015,.073),'dark',.003)
                for j in range(5):
                    box((x+.047+j*.054,s*1.02,1.739),(.032,.008,.022),'white' if j else 'blue',.001)
            box((x,s*.891,1.445),(w-.098,.278,.055),'iron',.011)
        # Monolithic crash rails, spindles and sacrificial collars.
        pipe([(-1.608,s*.86,1.019),(-1.608,s*1.14,1.18),(-1.449,s*1.182,1.309),(-1.181,s*1.187,1.322),(1.024,s*1.187,1.322),(1.324,s*1.15,1.278),(1.409,s*.894,1.135)],.038,'metal',16)
        for x in (-1.19,-.549,.49,1.024):
            g.rod((x,s*1.186,1.314),(x,s*1.093,1.027),.033,'iron')
            cyl((x,s*1.184,1.317),.048,.079,'dark',X,16)
        pipe([(-1.343,s*.862,1.845),(-1.288,s*.862,2.014),(-1.09,s*.862,2.041),(.914,s*.862,2.041),(1.14,s*.862,2.004),(1.18,s*.862,1.883)],.031,'metal',14)
        for x in (-.544,.477):
            cyl((x,s*.862,1.98),.031,.147,'iron',Z,16)
            cyl((x,s*.862,2.041),.041,.071,'gold',X,16)
        for x in (-1.21,1.113):
            box((x,s*1.235,1.046),(.407,.228,.052),'dark',.009)
            for j in range(5):
                box((x-.143+j*.071,s*1.235,1.073),(.041,.167,.009),'paint',.002,(0,0,s*-.36))
        for x in (-1.46,1.295):
            box((x,s*1.004,1.486),(.121,.07,.226),'iron',.016)
            box((x,s*1.041,1.486),(.053,.021,.148),'amber',.007)
        # Protective work-light cages.
        for z in (1.351,1.677):
            pipe([(-1.56,s*.96,z),(-1.83,s*.975,z),(-1.93,s*.874,z),(-1.93,s*.465,z),(-1.819,s*.372,z),(-1.658,s*.383,z)],.016,'metal')
        for y in (.413,.923):
            g.rod((-1.898,s*y,1.358),(-1.898,s*y,1.682),.014,'iron')
    for pos,axis in HEADLAMPS:
        p=V(pos); a=V(axis).normalized()
        for offset,r,l,m in [(-.114,.108,.208,'iron'),(-.044,.123,.079,'dark'),(-.018,.115,.037,'metal'),(-.005,.096,.022,'seal'),(.006,.087,.013,'lamp')]:
            cyl(p+a*offset,r,l,m,a,32,.004)
    return g

def _head():
    g=_Batch(); box=g.box; cyl=g.cyl
    box((-2.212,0,.442),(.465,2.433,.547),'dark',.038,(0,-.19,0))
    box((-2.386,0,.636),(.771,2.533,.163),'hull',.038,(0,-.284,0),cut=.087)
    box((-2.405,0,.298),(.146,2.31,.338),'seal',.011)
    box((-2.608,0,.098),(.433,2.449,.068),'iron',.017,(0,-.086,0))
    box((-2.810,0,.077),(.063,2.434,.042),'metal',.009)
    cyl((-2.519,0,.283),.122,2.297,'iron',Y,32,.007)
    for j in range(21):
        y=(j-10)*.113
        box((-2.708,y,.278),(.081,.029,.393),'metal',.005,(0,.173,0))
        cyl((-2.51,y,.279),.153,.047,'dark',Y,14,.003)
        g.bolt((-2.754,y,.451),-X,.011)
    # Divergent sacrificial castings, pilot rails and hydraulic pistons.
    for s in (-1,1):
        y=s*1.217
        box((-2.407,y,.352),(.762,.105,.6),'iron',.036,(0,-.134,0),cut=.039)
        box((-2.416,y+s*.057,.353),(.598,.052,.418),'paint',.021,(0,-.134,0))
        for x in (-2.638,-2.206):
            for dz in (-.128,.128):
                g.bolt((x,y+s*.086,.366+dz+(x+2.41)*.119),s*Y,.022)
        cyl((-2.352,y+s*.093,.374),.115,.052,'dark',Y,24,.007)
        cyl((-2.352,y+s*.119,.374),.068,.047,'metal',Y,12,.004)
        for i in range(2):
            v=s*(.728+.251*i)
            p=V((-2.374+.07*i,v,.711)); q=V((-1.415,v,1.23-.08*i)); d=q-p
            g.rod(p,q,.045,'metal',20)
            g.rod(p+d*.379,p+d*.912,.077,'hull',24)
            g.rod(p+d*.369,p+d*.429,.086,'gold',24)
            g.rod(p+d*.844,p+d*.925,.086,'iron',24)
            for pt in (p,q):
                g.cyl(pt,.103,.161,'iron',Y,20,.008)
                g.cyl(pt+s*Y*.089,.056,.049,'metal',Y,12,.006)
            g.pipe([p+d*.45+Z*.055,p+d*.4+Z*.127,p+d*.727+Z*.147,q+Z*.04],.017,'seal')
        for i in range(3):
            v=s*(.235+i*.109)
            g.pipe([(-2.206,v,.646),(-2.05,v,.91),(-1.928,v,1.076),(-1.631,v,1.127),(-1.418,v,1.026)],.046,'seal' if i else 'iron')
    for i in range(7):
        y=(i-3)*.327
        box((-2.416,y,.724),(.549,.301,.046),'paint' if i in (0,6) else 'iron',.012,(0,-.282,0))
        for x in (-2.609,-2.244):
            g.bolt((x,y,.753+(x+2.416)*.29),V((-.274,0,.959)),.016)
    cyl((-2.710,0,.598),.038,2.454,'metal',Y,18)
    for i in range(12):
        v=(i-5.5)*.198
        cyl((-2.714,v,.597),.049,.052,'dark',Y,14)
        g.rod((-2.722,v,.59),(-2.775,v,.527),.026,'gold')
    return g

def _riser():
    g=_Batch(); cyl=g.cyl
    for x in (-.884,.761):
        g.box((x,0,1.914),(.645,.574,.101),'iron',.024)
        for i in (-1,1):
            for j in (-1,1): g.bolt((x+i*.241,.221*j,1.965),Z,.021)
    for s in (-1,1):
        g.pipe([(-1.589,s*.283,1.788),(-1.378,s*.274,1.978),(-.857,s*.248,2.019),(-.419,s*.198,2.015),(-.271,s*.103,1.956)],.053,'iron')
        g.pipe([(.069,s*.188,1.951),(.442,s*.236,2.032),(1.188,s*.249,1.999),(1.343,s*.254,1.832)],.047,'seal')
        for x in (-1.145,-.733,.653,.947):
            cyl((x,s*.245,2.017),.062,.051,'gold',X,18)
    for r,h,l,m in [(.339,1.918,.144,'dark'),(.315,1.991,.047,'metal'),(.252,2.044,.093,'iron'),(.269,2.102,.057,'gold'),(.221,2.199,.183,'dark'),(.222,2.287,.045,'metal')]:
        cyl((-.137,0,h),r,l,m,Z,40,.009)
    for i in range(12): g.bolt((-.137+.283*cos(i*pi/6),.283*sin(i*pi/6),2.015),Z,.015)
    def path(z):
        u=z-2.2
        return V((-.137+.373*(u-1.27*math.sin(u/1.27)),.22*(cos(u*.73)-1),z))
    g.pipe([path(2.24+j*.28) for j in range(41)],.153,'seal',n=24,res=2)
    for j in range(74):
        z=2.317+.079*j; a=(path(z+.01)-path(z-.01)).normalized()
        cyl(path(z),.166,.029,'iron' if j%9==0 else 'track',a,18,.004)
    for s in (-1,1):
        g.pipe([path(2.18+j*.21)+V((.03,s*(.17+.024*sin(.5*j)),0)) for j in range(55)],.027,'gold' if s<0 else 'dark')
    for j in range(8):
        z=2.554+.711*j; a=(path(z+.01)-path(z-.01)).normalized()
        cyl(path(z),.212,.078,'iron',a,24,.006)
        cyl(path(z)+a*.016,.214,.016,'paint',a,24,.002)
    return g

def _cable_motion(ob):
    """Two small bending modes. The ferrule and deck remain rigidly attached."""
    ob.shape_key_add(name='Docked',from_mix=False)
    for i,(period,phase) in enumerate(((9.8,.4),(14.6,2.5))):
        key=ob.shape_key_add(name=('Cross current','Tow tension')[i],from_mix=False)
        key.slider_min=-1
        for point in key.data:
            height=max(0.,point.co.z-2.34)
            if height:
                bend=(height/(height+3.1))**2
                point.co[i]+=(.46 if i==0 else .72)*bend
        for f in (*range(1,481,12),480):
            key.value=sin((f-1)/24*tau/period+phase)
            key.keyframe_insert(data_path='value',frame=f)

def _linear(ob):
    if not ob.animation_data: return
    action=ob.animation_data.action
    if not action: return
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for kp in fc.keyframe_points: kp.interpolation='LINEAR'

def build(root):
    palette=_palette()
    collection=bpy.data.collections.new('02A · Collector / running gear')
    (root.users_collection[0] if root.users_collection else bpy.context.scene.collection).children.link(collection)
    def attach(name,data):
        ob=bpy.data.objects.new('CV · '+name,data)
        collection.objects.link(ob); ob.parent=root
        return ob
    for title,fn in [('Belly and suspension',_suspension),('Buoyancy and optical array',_body),('Hydraulic collector',_head),('Armoured riser',_riser)]:
        ob=attach(title,fn().mesh(title,palette))
        if fn is _riser:
            _cable_motion(ob)
    sole=_shoes().mesh('Tread pair',palette)
    perimeter=2*(B-A)+tau*R
    for i in range(38):
        ob=attach('Track shoe %02d'%(i+1),sole)
        for f in [*range(1,481,4),480]:
            x,z,a=_track_location(perimeter*i/38+(f-1)/24*SPEED)
            ob.location=(x,0,z); ob.rotation_euler[1]=a
            ob.keyframe_insert(data_path='location',index=0,frame=f)
            ob.keyframe_insert(data_path='location',index=2,frame=f)
            ob.keyframe_insert(data_path='rotation_euler',index=1,frame=f)
        _linear(ob)
    for title,r,large,positions in [('Sprocket',.363,True,[(A,H),(B,H)]),('Roller',.172,False,[(-.875+.371*j,.263) for j in range(5)])]:
        mesh=_wheel(r,large).mesh(title,palette)
        for i,(x,z) in enumerate(positions):
            ob=attach(title+' %02d'%i,mesh); ob.location=(x,0,z)
            for f in (1,480):
                ob.rotation_euler[1]=-(f-1)/24*SPEED/(R if large else r)
                ob.keyframe_insert(data_path='rotation_euler',index=1,frame=f)
            _linear(ob)
    return collection
