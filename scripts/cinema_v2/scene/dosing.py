"""Three-stage pressurised dosing rack. Local units: m. Blender 5.x."""
from math import sin, cos, radians, pi, tau
from collections import defaultdict
import bpy
from mathutils import Vector, Euler, Matrix

X, Y, Z = (1,0,0), (0,1,0), (0,0,1)
CHANNELS = [
    ('CHITOSAN', -.58, (.009, .58, .91), 145),
    ('STARCH',      0, (1, .35, .018), 185),
    ('BENTONITE', .58, (.64, .74, .77), 225)
]


def surface(name, rgb, metal=.0, rough=.3, glow=0, coat=0):
    m = bpy.data.materials.new("Dose • " + name)
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    p = m.node_tree.nodes.get('Principled BSDF')
    for field, val in [('Base Color', (*rgb,1)), ('Metallic', metal), ('Roughness',rough),
                       ('Coat Weight',coat), ('Coat Roughness',.14),
                       ('Emission Color',(*rgb,1)), ('Emission Strength',glow)]:
        p.inputs[field].default_value = val
    return m


def key_lamp(m, pairs):
    p = m.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength']
    for f, s in pairs:
        p.default_value = s
        p.keyframe_insert(data_path="default_value", frame=f)


class Batch:
    """One editable mesh per subassembly and edge finish. No context-dependent operators."""
    def __init__(self, parent):
        self.parent = parent
        self.part = 'Armature'
        self.bins = defaultdict(lambda: ([], [], [], [], {}))

    def add(self, coords, faces, mat, smooth=(), bevel=0):
        v,f,m,s,palette = self.bins[(self.part, bevel)]
        idx = palette.setdefault(mat, len(palette))
        o = len(v)
        v.extend(coords)
        f.extend([tuple(x+o for x in face) for face in faces])
        m.extend([idx]*len(faces))
        s.extend(smooth or [False]*len(faces))

    def finish(self):
        objs = []
        for (name, r), (v,f,m,s,palette) in self.bins.items():
            mesh = bpy.data.meshes.new('Dose • ' + name)
            mesh.from_pydata(v, [], f)
            for mat in palette:
                mesh.materials.append(mat)
            mesh.polygons.foreach_set('material_index',m)
            mesh.polygons.foreach_set('use_smooth',s)
            mesh.update()
            obj = bpy.data.objects.new(mesh.name, mesh)
            self.parent.users_collection[0].objects.link(obj)
            obj.parent = self.parent
            if r:
                b = obj.modifiers.new('Milled edges', 'BEVEL')
                b.width = r
                b.segments = 3 if r > .008 else 2
                b.harden_normals = True
                b.limit_method = 'ANGLE'
                n = obj.modifiers.new('Face weighted normals', 'WEIGHTED_NORMAL')
                n.keep_sharp = True
            objs.append(obj)
        self.bins.clear()
        return objs

    def box(self, center, size, mat, bevel=.003, angles=None):
        p = Vector(center)
        a,b,c = [dim/2 for dim in size]
        rot = Euler(angles).to_matrix() if angles else Matrix.Identity(3)
        vv = [p + rot @ Vector((x,y,z)) for z in (-c,c)
              for x,y in [(-a,-b),(a,-b),(a,b),(-a,b)]]
        ff = [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        self.add(vv,ff,mat,bevel=bevel)

    def lathe(self, center, profile, mat, axis=Z, n=32, cap=True, smooth=True):
        """Profile ordered as (axial position, radius); can turn inwards at the rim."""
        p = Vector(center)
        q = Vector(axis).normalized().to_track_quat('Z','Y')
        vx,vy,vz = [q @ Vector(a) for a in (X,Y,Z)]
        circle = [vx*cos(tau*i/n)+vy*sin(tau*i/n) for i in range(n)]
        vv = [p + vz*z + r*w for z,r in profile for w in circle]
        ff,ss = [],[]
        for k,((z0,r0),(z1,r1)) in enumerate(zip(profile,profile[1:])):
            a = n*k
            for i in range(n):
                j = (i+1)%n
                ff.append((a+i,a+j,a+j+n,a+i+n))
            ss.extend([smooth and n>8 and abs(z1-z0) > abs(r1-r0)*.8]*n)
        if cap:
            ff.extend([tuple(reversed(range(n))),tuple(range(len(vv)-n,len(vv)))])
            ss.extend([False,False])
        self.add(vv,ff,mat,ss)

    def pin(self, center, rad, height, mat, axis=Z, n=24, edge=.002):
        h = height/2
        e = min(edge, h*.45, rad*.32)
        prof = [(-h,rad-e),(-h+e,rad),(h-e,rad),(h,rad-e)] if e else [(-h,rad),(h,rad)]
        self.lathe(center,prof,mat,axis,n)

    def arc(self, center, rad, height, half_angle, mat, n=24):
        x,y,z = center
        arc = [(x+rad*cos(a), y+rad*sin(a)) for a in
               [radians(half_angle)*(2*i/n-1) for i in range(n+1)]]
        vv = [(xx,yy,zz) for zz in (z,z+height) for xx,yy in arc]
        self.add(vv,[(i,i+1,n+2+i,n+1+i) for i in range(n)],mat,[True]*n)

    def tube(self, points, r, mat, bend=.04, n=12):
        ps = list(map(Vector,points))
        path = [ps[0]]
        for a,b,c in zip(ps, ps[1:], ps[2:]):
            l = min(bend,(b-a).length*.45,(c-b).length*.45)
            u,v = b+(a-b).normalized()*l, b+(c-b).normalized()*l
            for i in range(6):
                t = i/5
                path.append((1-t)**2*u+2*t*(1-t)*b+t*t*v)
        path.append(ps[-1])
        vv, ff = [], []
        for i, p in enumerate(path):
            w = (path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
            u = w.orthogonal().normalized() if not i else (u-w*u.dot(w)).normalized()
            v = w.cross(u)
            vv.extend(p + r*(u*cos(tau*j/n)+v*sin(tau*j/n)) for j in range(n))
            if i:
                for j in range(n):
                    a,b = (i-1)*n+j, (i-1)*n+(j+1)%n
                    ff.append((a,b,b+n,a+n))
        self.add(vv,ff,mat,[True]*len(ff))

    def label(self, value, center, size, mat, spacing=1):
        d = bpy.data.curves.new("Dose • " + value, "FONT")
        d.body = value
        d.align_x, d.align_y = 'CENTER','CENTER'
        d.size, d.space_character, d.resolution_u = size, spacing, 5
        d.extrude = .0004
        d.materials.append(mat)
        obj = bpy.data.objects.new(d.name,d)
        self.parent.users_collection[0].objects.link(obj)
        obj.parent = self.parent
        obj.location = center
        obj.rotation_euler = (pi/2,0,pi/2)
        return obj


def build(root):
    b = Batch(root)
    box,pin,spin,tube = b.box,b.pin,b.lathe,b.tube
    carbon = surface("Carbon graphite",(.028,.043,.061),.46,.32,coat=.22)
    alloy = surface("Blue steel",(.11,.158,.20),.65,.29,coat=.25)
    steel = surface("Satin titanium",(.37,.47,.55),.76,.275,coat=.16)
    bright = surface("Polished edges",(.58,.68,.72),.81,.21)
    brass = surface("Bronze",(.54,.265,.069),.72,.275)
    rubber = surface("Nitrile",(.006,.009,.013),.09,.48)
    yellow = surface("Rescue orange",(.96,.325,.012),.25,.29,coat=.36)
    ivory = surface("Ceramic markings",(.79,.86,.88),.07,.365,.43)
    sapphire = surface("Sapphire",(.01,.075,.145),.42,.125,.21,.65)
    def fastener(p, r=.014, d=X):
        v = Vector(d)
        pin(p, r*1.22,.005,rubber,d,12,.001)
        pin(Vector(p)+v*.005,r,.009,steel,d,6,.001)
        pin(Vector(p)+v*.0098,r*.50,.0018,carbon,d,6,0)

    # Armoured backbone and removable service canopy.
    box((1.673,0,1.42),(.35,1.96,1.18),carbon,.055)
    box((1.868,0,1.445),(.095,1.845,1.04),rubber,.02)
    box((1.985,0,1.982),(.82,2.055,.157),alloy,.04)
    box((1.995,0,2.06),(.74,1.93,.043),carbon,.02)
    box((2.367,0,1.985),(.072,1.83,.134),carbon,.02)
    box((2.402,0,1.985),(.013,1.736,.065),rubber,.003)
    for i in (-1,1):
        y = i*.943
        box((1.947,y,1.455),(.75,.121,1.086),alloy,.04)
        box((2.313,y,1.48),(.058,.120,.839),carbon,.02)
        box((2.344,y,1.448),(.02,.063,.495),yellow,.008)
        for z in (1.128,1.810,1.981):
            fastener((2.348 if z<1.9 else 2.393,y,z),.021)
        # Vented outer panels and load-bearing arms.
        box((1.958,i*1.008,1.526),(.514,.037,.666),carbon,.016)
        for j in range(8):
            box((1.955,i*1.032,1.304+j*.058),(.365,.034,.023),alloy,.008,(0,-.08,0))
        box((2.015,i*.962,.93),(1.038,.099,.139),alloy,.024)
        box((2.020,i*.965,.852),(1.053,.115,.023),steel,.008)
        tube([(1.62,i*1.012,1.01),(1.62,i*1.072,.79),
              (1.85,i*1.072,.70),(2.242,i*1.072,.70),(2.51,i*.99,.793)],.038,steel,.078)
        for x in (1.68,2.235):
            for z in (1.21,1.854):
                fastener((x,i*1.01,z),.014,(0,i,0))
        # Canopy corner reflectors.
        box((2.117,i*.937,2.059),(.475,.133,.038),yellow,.008)
        for k in range(3):
            box((1.99+.097*k,i*.937,2.079),(.038,.134,.003),carbon,.0007,(0,0,.33))
    # Top grab bars with protected riser connectors.
    b.part = "ROV recovery bails"
    for s in (-1,1):
        yc = s*.51
        tube([(2.01,yc-.276,2.067),(2.01,yc-.276,2.201),
              (2.01,yc+.276,2.201),(2.01,yc+.276,2.067)],.025,steel,.072,16)
        pin((2.01,yc,2.201),.031,.219,brass,Y)
        for i in (-1,1):
            pin((2.01,yc+i*.276,2.083),.055,.027,alloy)
            pin((2.01,yc+i*.276,2.104),.036,.024,bright)
            pin((2.01,yc+i*.109,2.201),.033,.016,carbon,Y)
    for y in (-.083,.083):
        pin((1.859,y,2.1),.056,.057,brass,Z,6)
        pin((1.859,y,2.152),.042,.065,rubber)
        tube([(1.859,y,2.165),(1.859,y,2.192),(1.62,y,2.192),(1.52,y,2.126),
              (1.52,y,1.988)],.023,rubber,.06)

    # Service manifold behind the three metering valves.
    b.part = "Pressure manifold"
    box((2.181,0,1.004),(.357,1.867,.176),carbon,.03)
    box((2.352,0,1.001),(.057,1.747,.139),alloy,.016)
    pin((2.309,0,.886),.041,1.749,steel,Y,32)
    for y in (-.814,-.343,-.244,.244,.343,.814):
        fastener((2.381,y,1.012),.015)
        pin((2.309,y,.886),.054,.044,brass,Y,6)
    for sign in (-1,1):
        tube([(2.309,sign*.86,.886),(2.309,sign*.95,.886),
              (2.309,sign*.95,.781),(2.525,sign*.95,.781)],.035,alloy,.062)
        tube([(2.179,sign*.88,1.098),(2.31,sign*.88,1.092),
              (2.391,sign*.85,1.133),(2.46,sign*.77,1.134),
              (2.467,sign*.73,1.027),(2.434,sign*.625,1.02)],.014,rubber,.055)
    for k,(name,y,col,start) in enumerate(CHANNELS):
        b.part = "0%d %s • pressure cell" % (k+1,name)
        x = 2.085
        trim = surface(name+" enamel",col,.26,.265,.24,.4)
        glass = surface(name+" sight • empty",tuple(.004+.063*c for c in col),.26,.153,.21,.55)
        liquid = surface(name+" • suspension",col,.12,.172,.97,.4)
        meniscus = surface(name+" • meniscus",tuple(.22+.78*c for c in col),.04,.18,1.68,.23)
        led = surface(name+" • solenoid",col,.16,.195,.28,.25)
        key_lamp(led,[(start-2,.13),(start+1,4.7),(start+6,2.8),(start+35,2.8),(start+40,.17)])
        key_lamp(liquid,[(start-2,.74),(start+3,1.33),(start+35,1.15),(start+40,.46)])
        # Cup and barrel, stepped collars, insulating seals.
        spin((x,y,0),[(1.128,.083),(1.169,.196),(1.211,.24),(1.812,.24),
                      (1.859,.224),(1.907,.134)],alloy,Z,56)
        for z,h,r,m in [(1.194,.056,.252,steel),(1.228,.017,.252,rubber),
                         (1.245,.014,.243,trim),(1.781,.016,.244,trim),
                         (1.801,.021,.252,rubber),(1.833,.052,.257,steel),
                         (1.870,.023,.233,carbon),(1.906,.043,.126,brass)]:
            pin((x,y,z),r,h,m,Z,56,.004)
        for sign in (-1,1):
            yy = y+sign*.175
            pin((x+.177,yy,1.514),.021,.632,bright,Z,16)
            for zz in (1.229,1.8):
                pin((x+.177,yy,zz),.035,.05,carbon,Z,12)
                pin((x+.177,yy,zz+.014),.036,.018,steel,Z,6)
            box((x+.127,y+sign*.226,1.502),(.06,.032,.625),carbon,.008)
        # Curved backlit gauge, calibration marks and raised graduations.
        b.arc((x,y,1.252),.242,.52,38,rubber)
        b.arc((x,y,1.262),.244,.499,33,glass)
        f = Batch(root)
        f.part = "0%d • liquid / %s" % (k+1,name)
        f.arc((0,0,0),.245,.489,31.5,liquid)
        fluid = f.finish()[0]
        fluid.location = (x,y,1.266)
        f.part = "0%d • fluid line" % (k+1)
        f.arc((0,0,0),.246,.009,31.5,meniscus)
        edge = f.finish()[0]
        for frame,amount in [(start,1.),(start+39,.185)]:
            fluid.scale.z = amount
            fluid.keyframe_insert(data_path='scale', index=2, frame=frame)
            edge.location = (x,y,1.266+.489*amount-.004)
            edge.keyframe_insert(data_path='location', index=2, frame=frame)
        for sign in (-1,1):
            a = sign*radians(35.05)
            box((x+.246*cos(a),y+.246*sin(a),1.512),(.012,.016,.51),steel,.003,(0,0,a))
        for j in range(11):
            w = .046 if j%5==0 else (.033 if j%2==0 else .021)
            a = radians(-30)+w/.49
            box((x+.248*cos(a),y+.248*sin(a),1.292+j*.044),
                (.004,w,.009 if j%5==0 else .005),carbon,.001,(0,0,a))
        # Replaceable identification insert above the sight glass.
        box((2.344,y,1.839),(.047,.224,.099),carbon,.008)
        box((2.370,y-.082,1.839),(.006,.019,.064),trim,.001)
        b.label('0%d'%(k+1),(2.37,y+.013,1.839),.104,ivory,1.10)
        for side in (-1,1):
            fastener((2.318,y+side*.129,1.83),.012)
        # Segmented active channel indication.
        for j in range(11):
            box((2.413,y+(j-5)*.042,1.986),(.007,.037,.026),led,.003)
        # Stem, seal and electrohydraulic actuator.
        pin((x,y,1.135),.089,.079,brass,Z,6)
        pin((x,y,1.095),.069,.046,steel)
        pin((2.29,y,1.112),.041,.265,alloy,X)
        for cx,r,h,m,n in [(2.381,.111,.055,steel,32),(2.415,.092,.037,carbon,32),
                           (2.436,.084,.019,led,32),(2.45,.067,.028,alloy,32),
                           (2.475,.046,.037,brass,6),(2.499,.024,.018,steel,12)]:
            pin((cx,y,1.016),r,h,m,X,n,.003)
        for i in range(6):
            a = tau*i/6
            pin((2.412,y+.096*cos(a),1.016+.096*sin(a)),.009,.011,bright,X,6,.001)
        tube([(2.11,y+.145,1.187),(2.25,y+.2,1.174),(2.395,y+.192,1.14),
              (2.446,y+.149,1.092),(2.437,y+.072,1.038)],.016,rubber,.057)
        pin((2.436,y+.10,1.057),.025,.035,brass,(0,1,.58),6)
        pin((2.312,y,.913),.041,.091,steel)
    b.finish()

    # Flanged mixing chamber and common line.
    b.part = "Vortex chamber"
    pin((1.887,0,.690),.139,.787,carbon,X,40)
    for x in (1.573,1.69,1.981,2.205):
        pin((x,0,.690),.167,.053,steel,X,40,.006)
    pin((2.165,0,.71),.172,.307,alloy,Z,40)
    for z,r,h,m in [(.574,.187,.042,steel),(.602,.178,.022,rubber),(.689,.175,.026,brass),
                    (.836,.19,.055,steel),(.881,.138,.046,carbon)]:
        pin((2.165,0,z),r,h,m,Z,40,.004)
    pin((2.383,0,.747),.097,.274,steel,X,32)
    pin((2.406,0,.747),.124,.043,brass,X,32)
    b.part = "Five-port diffuser"
    t = radians(22)
    direction = Vector((cos(t),0,-sin(t)))
    ox, oz = 2.75-.281*cos(t), .65+.281*sin(t)
    pin((ox,0,oz),.077,2.233,steel,Y,40,.005)
    for i in (-1,1):
        pin((ox,1.091*i,oz),.104,.072,carbon,Y,32,.005)
        pin((ox,1.134*i,oz),.078,.039,brass,Y,6)
        for y in (.224, .675, 1.):
            pin((ox,y*i,oz),.084,.024,alloy,Y,24)
    for y in (-.9,-.45,0,.45,.9):
        p = Vector((2.75,y,.65))
        # Hollow turned bell and recessed brass seat. Mouth is exactly p.
        spin(p,[(-.294,.072),(-.234,.093),(-.195,.093),(-.175,.077),(-.116,.07),
                (-.044,.108),(-.014,.111),(-.008,.102),(-.008,.084),(-.071,.056),
                (-.125,.054)],steel,direction,40,False)
        pin(p-direction*.189,.082,.038,brass,direction,8,.003)
        pin(p-direction*.151,.079,.036,carbon,direction,32,.004)
        spin(p,[(-.043,.109),(-.036,.115),(-.01,.115),(0,.109),(0,.09),
                (-.009,.086)],carbon,direction,40,False)
        spin(p,[(-.026,.106),(-.026,.117),(-.015,.117),(-.015,.106)],bright,direction,40,False)
        spin(p,[(-.069,.065),(-.025,.082),(-.018,.076),(-.018,.054),(-.052,.050)],brass,direction,32,False)
        pin(p-direction*.055,.054,.012,rubber,direction,24)
        pin(p-direction*.042,.018,.018,brass,direction,12)
        for j in range(6):
            a = tau*j/6
            q = p+Vector((sin(t)*sin(a),cos(a),cos(t)*sin(a)))*.099
            pin(q,.005,.003,steel,direction,6,.0006)
    # Side-looking ADCP and optical backscatter port.
    b.part = "Doppler and turbidity array"
    box((2.001,1.012,1.447),(.47,.126,.479),alloy,.04)
    for y,r,h,m in [(1.064,.225,.032,steel),(1.101,.206,.074,carbon),
                    (1.144,.222,.039,steel),(1.167,.194,.016,alloy),
                    (1.18,.061,.018,brass),(1.194,.048,.017,sapphire)]:
        pin((2.001,y,1.447),r,h,m,Y,40)
    for i in range(4):
        a = tau*(i+.5)/4
        x,z = 2.001+.125*cos(a),1.447+.125*sin(a)
        pin((x,1.176,z),.053,.019,brass,Y,24)
        pin((x,1.189,z),.042,.014,sapphire,Y,24)
    for i in range(10):
        a = tau*i/10
        fastener((2.001+.206*cos(a),1.164,1.447+.206*sin(a)),.009,Y)
    b.finish()
