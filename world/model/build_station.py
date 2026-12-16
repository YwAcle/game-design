"""Author the Highland terminus on the campus survey grid (Blender 5.3)."""
import json
from math import cos, pi, sin
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parent
STATION = 'Highland · terminus'
RAIL = 4.305
TRACK = 95.0


def replace_station():
    """Insert the editable station in the web export copy and retain the village market."""
    for obj in list(bpy.data.collections['Hogsmeade · market and railway platform'].objects):
        if obj.location.y > 85:
            bpy.data.objects.remove(obj, do_unlink=True)
    for name in ('霍格莫德车站 · 站屋与月台', '霍格莫德车站 · 铁轨与机车'):
        for obj in list(bpy.data.collections[name].objects):
            bpy.data.objects.remove(obj, do_unlink=True)
    for obj in list(bpy.context.scene.objects):
        if obj.name == 'Village station' or obj.name.startswith(('Station sign', 'Hogsmeade · station sign', 'Platform bench')):
            bpy.data.objects.remove(obj, do_unlink=True)
    with bpy.data.libraries.load(str(ROOT / 'Station.blend')) as (_, loaded):
        loaded.collections = [STATION]
    bpy.context.scene.collection.children.link(loaded.collections[0])


def material(name, rgb, rough=.85, metal=0, glow=0, maps=()):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1)
    shader = next(node for node in mat.node_tree.nodes if node.type == 'BSDF_PRINCIPLED')
    shader.inputs['Base Color'].default_value = (*rgb, 1)
    shader.inputs['Metallic'].default_value = metal
    shader.inputs['Roughness'].default_value = rough
    shader.inputs['Emission Color'].default_value = (*rgb, 1)
    shader.inputs['Emission Strength'].default_value = glow
    if maps:
        for image_name, socket in zip(maps, ('Base Color', 'Roughness', 'Normal')):
            tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
            tex.image = bpy.data.images[image_name]
            if socket != 'Normal':
                mat.node_tree.links.new(tex.outputs['Color'], shader.inputs[socket])
                continue
            relief = mat.node_tree.nodes.new('ShaderNodeNormalMap')
            relief.inputs['Strength'].default_value = .58
            mat.node_tree.links.new(tex.outputs['Color'], relief.inputs['Color'])
            mat.node_tree.links.new(relief.outputs[0], shader.inputs['Normal'])
    return mat


class Parts:
    def __init__(self, group):
        self.group = group
        self.vertices, self.faces, self.surfaces, self.uvs = [], [], [], []
        self.smooth = []

    def add(self, vertices, faces, surface, *, smooth=False, projection=1):
        offset = len(self.vertices)
        self.vertices.extend(Vector(vertex) for vertex in vertices)
        for face in faces:
            self.faces.append([offset + index for index in face])
            self.surfaces.append(surface)
            self.smooth.append(smooth)
            a, b, c = (Vector(vertices[i]) for i in face[:3])
            normal = (b-a).cross(c-a)
            omit = max(range(3), key=lambda i: abs(normal[i]))
            u, v = ((1, 2), (0, 2), (0, 1))[omit]
            if omit == 1:
                u, v = v, u
            self.uvs.append([(vertices[i][u]/projection, vertices[i][v]/projection) for i in face])

    def box(self, center, size, surface, axis=None, projection=1):
        center = Vector(center)
        if axis is None:
            x, y, z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
        else:
            z = axis.normalized()
            y = Vector((0, 1, 0))
            x = y.cross(z).normalized()
            y = z.cross(x)
        a, b, c = (direction*extent/2 for direction, extent in zip((x,y,z), size))
        vertices = [center + i*a + j*b + k*c for k in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        self.add(vertices, ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)),
                 surface, projection=projection)

    def brace(self, a, b, width, depth, surface):
        a, b = Vector(a), Vector(b)
        self.box((a+b)/2, (width,depth,(b-a).length), surface, b-a)

    def revolve(self, center, axis, profile, surface, sides=24, closed=True):
        axis = Vector(axis).normalized()
        first = axis.orthogonal().normalized()
        other = axis.cross(first)
        vertices = [Vector(center)+axis*distance+r*(cos(i*2*pi/sides)*first+sin(i*2*pi/sides)*other)
                    for distance,r in profile for i in range(sides)]
        faces = []
        for index in range(len(profile)-1):
            a = index*sides
            faces.extend((a+i,a+(i+1)%sides,a+sides+(i+1)%sides,a+sides+i) for i in range(sides))
        self.add(vertices, faces, surface, smooth=True)
        if closed:
            self.add(vertices[:sides], [tuple(reversed(range(sides)))], surface)
            self.add(vertices[-sides:], [tuple(range(sides))], surface)

    def pin(self, a, b, radius, surface, sides=12):
        delta = Vector(b)-Vector(a)
        self.revolve(a, delta, [(0,radius),(delta.length,radius)], surface, sides)

    def finish(self, name):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.vertices, [], self.faces)
        indices = {}
        for surface in dict.fromkeys(self.surfaces):
            indices[surface] = len(mesh.materials)
            mesh.materials.append(surface)
        uv = mesh.uv_layers.new()
        for face, surface, coords, smooth in zip(mesh.polygons, self.surfaces, self.uvs, self.smooth):
            face.material_index = indices[surface]
            face.use_smooth = smooth
            for loop, pair in zip(face.loop_indices, coords):
                uv.data[loop].uv = pair
        mesh.validate(verbose=True)
        obj = bpy.data.objects.new(name, mesh)
        self.group.objects.link(obj)


def label(group, wording, x, y, z, size, ink, side=False):
    font = bpy.data.curves.new(wording, 'FONT')
    font.body, font.align_x, font.align_y, font.size = wording, 'CENTER', 'CENTER', size
    font.extrude = .0015
    font.materials.append(ink)
    obj = bpy.data.objects.new(wording, font)
    obj.location = (x,y,z)
    obj.rotation_euler = (pi/2,0,pi/2 if side else 0)
    group.objects.link(obj)


def build_station():
    rng = Random(914)
    nav = json.loads((ROOT.parent / 'navigation.json').read_text())
    station = bpy.data.collections.new(STATION)
    bpy.context.scene.collection.children.link(station)

    def ground(x,y):
        u,v = (x-nav['x0'])/nav['step'], (-y-nav['z0'])/nav['step']
        i,j = int(u),int(v)
        a,b = u-i,v-j
        p,q = nav['heights'][j][i:i+2]
        r,s = nav['heights'][j+1][i:i+2]
        return p+(q-p)*a+(s-q)*b if a>=b else p+(s-r)*a+(r-p)*b

    def track_grade(x):
        return 3.63 + .048 * x

    def fit_rail(builder):
        for vertex in builder.vertices:
            vertex[2] += track_grade(vertex[0]) - RAIL

    brick = material('Kiln-fired station walls', (.34,.15,.085), maps=(
        'T_UnevenBrick_BaseColor','T_UnevenBrick_Roughness','T_UnevenBrick_Normal'))
    slate = material('Blue-grey slate', (.16,.21,.24), maps=('slate.jpg',))
    iron = material('Cast iron', (.095,.145,.137), .50, .23)
    dark = material('Soot-stained iron', (.046,.054,.060), .51, .12)
    steel = material('Worked steel', (.24,.27,.29), .33, .27)
    red = material('Crimson enamel', (.39,.041,.026), .30, .11)
    shade = material('Wine red panels', (.17,.032,.029), .51)
    gold = material('Aged brass', (.52,.29,.10), .36, .26, .075)
    trim = material('Pale sandstone', (.34,.28,.19), .91)
    plaster = material('Warm cream paint', (.54,.43,.28))
    amber = material('Amber opal glass', (.92,.40,.12), .37, 0, 1.65)
    pane = material('Smoked amber windows', (.37,.18,.067), .41, 0, .30)
    oak = material('Weathered timber', (.20,.12,.065), maps=('gallery-oak.jpg',))
    pavers = [material('Platform flags '+str(i), (v,v*.87,v*.70)) for i,v in enumerate((.185,.211,.231,.251,.275))]
    leather = material('Oxblood luggage', (.23,.079,.041), .67)

    work = Parts(station)
    for i in range(52):
        a,b = -14+i*.68, -14+i*.68+.664
        for j in range(7):
            c,d = 87.40+j*.83,87.40+j*.83+.808
            points = [(x,y,ground(x,y)+.028+rng.uniform(0,.012)) for x,y in ((a,c),(b,c),(b,d),(a,d))]
            work.add(points, [(0,1,2),(0,2,3)], rng.choice(pavers))
        y = 93.25
        z = ground((a+b)/2,y)
        work.box(((a+b)/2,y,z-.115),(b-a,.32,.29),trim)
    work.finish('Sandstone flag apron and platform coping')

    railway = Parts(station)
    for index in range(101):
        x=-27 + index*.60
        rail=track_grade(x)
        points=[(x-.30, TRACK-1.59, ground(x-.30,TRACK-1.59)-.045),
                (x+.30, TRACK-1.59, ground(x+.30,TRACK-1.59)-.045),
                (x+.30, TRACK-1.22, track_grade(x+.30)-.16),
                (x-.30, TRACK-1.22, track_grade(x-.30)-.16),
                (x-.30, TRACK+1.22, track_grade(x-.30)-.16),
                (x+.30, TRACK+1.22, track_grade(x+.30)-.16),
                (x+.30, TRACK+1.59, ground(x+.30,TRACK+1.59)-.045),
                (x-.30, TRACK+1.59, ground(x-.30,TRACK+1.59)-.045)]
        railway.add(points,[(0,1,2,3),(3,2,5,4),(4,5,6,7)],rng.choice(pavers))
        railway.box((x,TRACK,rail-.118),(.22,2.59,.096),oak,projection=2.1)
    for y in (TRACK-.91,TRACK+.91):
        a,b=-27.3,33.3
        for height, extent in ((.021,.12),(.065,.065),(.102,.104)):
            start=(a,y,track_grade(a)-.12+height)
            end=(b,y,track_grade(b)-.12+height)
            railway.brace(start,end,.038,extent,steel)
    railway.finish('Graded track, sleepers and ballast')

    shed = Parts(station)
    # Five cantilever bays share a continuous pitched roof and a level fascia.
    columns = (-8.8,-4.45,-.1,4.25,8.6)
    for x in columns:
        y, head = 90.65, 7.18
        base = ground(x,y)
        shed.box((x,y,base+.088),(.43,.42,.25),trim)
        shed.revolve((x,y,base),(0,0,1),[(.18,.16),(.24,.123),(.55,.102),(head-base-.12,.083),
                                       (head-base,.15)],iron,12)
        for direction in (-1,1):
            y0,y1=y+direction*.12,y+direction*1.8
            points = [(x,y0,6.27),(x,y+direction*.6,6.67),(x,y+direction*1.13,7.01),(x,y1,7.15)]
            for a,b in zip(points,points[1:]):
                shed.pin(a,b,.048,iron,8)
            shed.pin((x,y0,7.17),(x,y1,7.17),.06,iron,8)
            shed.pin((x,points[2][1],7.16),points[2],.025,iron,8)
    for direction in (-1,1):
        edge = 90.65+direction*2.18
        shed.box((-.1, edge,7.12),(19.16,.15,.25),iron)
        for i in range(40):
            x = -9.55+i*.48
            for row in range(5):
                a,b=.012+row*.435,.47+row*.435
                av,bv=90.65+direction*a,90.65+direction*b
                z0,z1=7.71-.245*a,7.71-.245*b
                points=[(x,av,z0),(x+.487,av,z0),(x+.487,bv,z1),(x,bv,z1)]
                shed.add(points,[(0,1,2,3) if direction>0 else (3,2,1,0)],slate,projection=2.3)
        for x in (-9.65,9.45):
            shed.pin((x,90.65,7.73),(x,edge,7.19),.075,iron)
        for x in (-6.65,-2.25,2.08,6.43):
            shed.pin((x,90.65,7.68),(x,edge,7.18),.038,iron)
    shed.pin((-9.7,90.65,7.76),(9.51,90.65,7.76),.10,iron)
    shed.finish('Iron columns and enamelled canopy')

    house = Parts(station)
    front, back, sill = 91.05, 93.48, 3.72
    left,right,eave,ridge=11.1,19.4,7.08,8.57
    openings = (12.70,15.25,17.78)
    edges = [left]+[v for x in openings for v in (x-.65,x+.65)]+[right]
    for a,b in zip(edges[::2],edges[1::2]):
        house.box(((a+b)/2,front+.16,(sill+eave)/2),(b-a,.34,eave-sill),brick,projection=2.8)
    for i,x in enumerate(openings):
        bottom, spring = (4.10,5.97) if i==1 else (4.94,5.91)
        house.box((x,front+.16,(sill+bottom)/2),(1.30,.34,bottom-sill),brick,projection=2.8)
        house.box((x,front+.27,(bottom+spring)/2),(1.30,.07,spring-bottom),pane if i!=1 else oak)
        for column in (-.62, .62):
            house.box((x+column,front-.05,(bottom+spring)/2),(.16,.22,spring-bottom),trim)
        for k in range(13):
            a,b = k*pi/13,(k+1)*pi/13-.011
            a0,b0=x+.62*cos(a),x+.62*cos(b)
            z0,z1=spring+.62*sin(a),spring+.62*sin(b)
            outer=[(x+.78*cos(b),spring+.78*sin(b)),(x+.78*cos(a),spring+.78*sin(a))]
            face=[(a0,z0),(b0,z1),*outer]
            verts=[(xx,y,zz) for y in (front-.17,front+.27) for xx,zz in face]
            house.add(verts,[(3,2,1,0),(4,5,6,7),(1,5,4,0),(2,6,5,1),(3,7,6,2),(0,4,7,3)],trim)
            af,bf=x+.65*cos(a),x+.65*cos((k+1)*pi/13)
            az,bz=spring+.65*sin(a),spring+.65*sin((k+1)*pi/13)
            house.add([(af,front,az),(bf,front,bz),(bf,front,eave),(af,front,eave)],[(3,2,1,0)],brick,projection=2.8)
            house.add([(x,front+.23,spring),(a0,front+.23,z0),
                       (x+.62*cos((k+1)*pi/13),front+.23,spring+.62*sin((k+1)*pi/13))],[(0,1,2)],pane)
        house.box((x,front-.025,spring),(1.25,.13,.11),iron)
        house.box((x,front-.025,(spring+bottom)/2),(.08,.13,spring-bottom),iron)
        for angle in (pi/4,pi/2,3*pi/4):
            house.brace((x,front+.15,spring),(x+.63*cos(angle),front+.15,spring+.63*sin(angle)),.036,.035,iron)
        if i != 1:
            house.box((x,front-.11,bottom),(1.51,.46,.13),trim)
        else:
            house.box((x,front-.08,bottom+.13),(1.48,.41,.11),trim)
            for dx in (-.17,.17):
                house.box((x+dx,front-.07,bottom+.92),(.042,.11,.17),gold)
    middle=(front+back)/2
    house.box(((left+right)/2,back-.16,(sill+eave)/2),(right-left,.34,eave-sill),brick,projection=2.8)
    for x in (left,right):
        house.box((x,middle,(sill+eave)/2),(.30,back-front,eave-sill),brick,projection=2.8)
        points=[(x-.15,front,eave),(x-.15,back,eave),(x-.15,middle,ridge),
                (x+.15,front,eave),(x+.15,back,eave),(x+.15,middle,ridge)]
        house.add(points,[(2,1,0),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],brick,projection=2.8)
        for y in (front,back):
            for k in range(8):
                house.box((x,y,sill+.19+k*.41),(.45,.44,.36),trim)
    for direction in (-1,1):
        yedge=middle+direction*1.74
        for k in range(33):
            x=left-.36+k*.275
            pts=[(x,middle,ridge),(x+.281,middle,ridge),
                 (x+.281,yedge,eave-.07),(x,yedge,eave-.07)]
            house.add(pts,[(0,1,2,3) if direction>0 else (3,2,1,0)],slate,projection=2.2)
        house.box(((left+right)/2,yedge,eave-.09),(9.02,.16,.18),oak)
    house.pin((left-.35,middle,ridge),(right+.36,middle,ridge),.083,slate)
    house.box((18.25,92.82,8.46),(.71,.72,1.41),brick,projection=2.8)
    house.box((18.25,92.82,9.14),(.85,.81,.18),trim)
    house.box((18.25,92.82,9.32),(.43,.42,.32),dark)
    house.finish('Booking office, arches, slate roof and chimney')

    props = Parts(station)
    props.box((15.25,front-.20,6.79),(4.5,.19,.38),shade)
    label(station,'HOGSMEADE',15.25,front-.30,6.79,.23,plaster)
    props.box((1.95,88.70,6.74),(1.53,.105,.68),iron)
    props.box((1.95,88.639,6.74),(1.40,.03,.56),shade)
    for x in (1.40,2.50):
        props.pin((x,88.70,7.18),(x,88.70,7.08),.025,iron)
    label(station,'9 ¾',1.95,88.617,6.75,.40,plaster)
    props.revolve((10.56,90.30,6.31),(0,-1,0),[(0,.30),(.085,.30)],iron)
    props.revolve((10.56,90.30,6.31),(0,-1,0),[(.086,.252),(.091,.252)],plaster)
    props.pin((10.56,90.30,6.45),(11.25,91.03,6.45),.055,iron)
    props.pin((10.56,90.30,6.29),(11.25,91.03,6.10),.033,iron)
    for i in range(12):
        angle=i*pi/6
        props.box((10.56+.212*sin(angle),90.205,6.31+.212*cos(angle)),(.024,.014,.024),dark)
    props.brace((10.56,90.20,6.31),(10.44,90.20,6.43),.022,.014,dark)
    props.brace((10.56,90.19,6.31),(10.74,90.19,6.37),.016,.014,dark)
    for x,y,z in [(-6.65,89.52,6.53),(-2.25,89.52,6.53),(6.43,89.52,6.53),(15.25,90.54,6.40)]:
        if x < 10:
            props.pin((x,y,7.36),(x,y,z+.27),.022,dark)
        else:
            props.pin((x,y,z+.25),(x,front+.03,z+.25),.034,iron)
        props.box((x,y,z),(.24,.23,.29),amber)
        props.box((x,y,z-.17),(.29,.27,.05),iron)
        props.box((x,y,z+.18),(.32,.31,.071),iron)
        for dx in (-.122,.122):
            for dy in (-.117,.117):
                props.box((x+dx,y+dy,z),(.018,.018,.36),iron)
    for x,y in [(-5.4,92.0),(4.8,91.96),(18.98,89.55)]:
        z=ground(x,y)+.04
        for i,(width,depth,h,offset) in enumerate(((.89,.58,.38,0),(.68,.46,.32,.095),(.45,.34,.23,-.05))):
            if i==2 and x>0:
                continue
            props.box((x+offset,y,z+h/2),(width,depth,h),oak if i==1 else leather)
            for direction in (-1,1):
                sx=x+offset+direction*width*.32
                props.box((sx,y,z+h+.007),(.063,depth+.017,.018),gold)
                props.box((sx,y-depth/2-.008,z+h/2),(.063,.018,h),gold)
            z+=h
    for x in (-7.2,7.02):
        y,z=91.85,ground(x,91.85)+.46
        for dy in (-.15,-.03,.09,.21):
            props.box((x,y+dy,z),(1.55,.105,.055),oak)
        for dx in (-.57,.57):
            props.box((x+dx,y,z-.215),(.073,.40,.43),iron)
            props.box((x+dx,y+.19,z+.20),(.048,.058,.40),iron)
        for dz in (.23,.36):
            props.box((x,y+.19,z+dz),(1.55,.052,.10),oak)
    props.finish('Station signs, clock, amber pendants, benches and baggage')

    def wheel(builder,x,y,r,spokes,hub=red):
        z=RAIL+r
        center=(x,y,z)
        # Each tyre has a dark tread, a visible flange and an open spoke web.
        builder.revolve(center,(0,1,0),[(-.106,r-.083),(-.106,r),(.09,r),(.10,r-.075),
                                       (-.106,r-.083)],steel,24,False)
        builder.pin((x,y-.116,z),(x,y+.116,z),r*.24,hub,16)
        for i in range(spokes):
            angle=i*2*pi/spokes
            dx,dz=cos(angle)*r,sin(angle)*r
            builder.brace((x+dx*.16,y,z+dz*.16),(x+dx*.93,y,z+dz*.93),r*.10,.110,hub)
        return z

    engine = Parts(station)
    y = TRACK
    engine.box((1.39,y,RAIL+1.11),(10.70,2.62,.24),dark)
    engine.box((6.80,y,RAIL+.94),(.22,2.82,.43),red)
    engine.revolve((0,y,RAIL+2.11),(1,0,0),[(-2.82,.81),(-2.6,.88),(3.9,.82),(4.72,.81)],red,36)
    engine.revolve((0,y,RAIL+2.11),(1,0,0),[(4.63,.825),(6.16,.825),(6.27,.76),(6.31,.69)],dark,36)
    for x in (-2.56,-.72,1.32,3.36,4.61):
        radius=.895-(x+2.56)*.008
        engine.pin((x-.042,y,RAIL+2.11),(x+.042,y,RAIL+2.11),radius,gold if x<4 else dark,36)
    engine.revolve((6.31,y,RAIL+2.11),(1,0,0),[(0,.69),(.085,.60),(.13,.36)],dark,32)
    engine.pin((6.41,y,RAIL+2.11),(6.51,y,RAIL+2.11),.109,steel)
    for i in range(16):
        angle=i*pi/8
        yy,zz=y+.62*cos(angle),RAIL+2.11+.62*sin(angle)
        engine.pin((6.365,yy,zz),(6.407,yy,zz),.019,steel,8)
    for x,r,h,surface in [(5.44,.24,.76,dark),(.58,.29,.49,red),(-1.22,.17,.43,gold)]:
        engine.revolve((x,y,RAIL+2.83),(0,0,1),[(0,r*1.35),(.13,r),(.26,r*.75),(h-.09,r*.84),
                                                (h,r*.98)],surface,24)
    for dx in (-.89,.89):
        engine.pin((6.88,y+dx,RAIL+.97),(7.14,y+dx,RAIL+.97),.135,dark,16)
        engine.pin((7.14,y+dx,RAIL+.97),(7.23,y+dx,RAIL+.97),.195,steel,16)
    engine.box((6.65,y,RAIL+1.36),(.29,.32,.32),iron)
    engine.pin((6.78,y,RAIL+1.42),(6.81,y,RAIL+1.42),.116,amber,18)
    engine.box((-3.30,y,RAIL+3.31),(2.17,2.70,.25),dark)
    engine.box((-3.31,y,RAIL+3.47),(2.20,1.99,.13),dark)
    for direction in (-1,1):
        side=y+direction*1.18
        engine.box((-3.32,side,RAIL+1.65),(1.90,.15,.93),red)
        engine.box((-3.32,side,RAIL+3.10),(1.90,.15,.20),red)
        for x in (-4.20,-3.46,-2.44):
            engine.box((x,side,RAIL+2.62),(.14,.15,1.05),red)
        engine.box((-3.85,side-direction*.13,RAIL+2.60),(.58,.049,.75),pane)
        engine.box((-3.31,side+direction*.08,RAIL+1.86),(1.38,.03,.11),gold)
        engine.pin((-2.43,y+direction*.83,RAIL+2.51),(5.52,y+direction*.83,RAIL+2.51),.029,steel)
        for x in (-2.27,-.46,1.42,3.29,5.48):
            engine.pin((x,y+direction*.72,RAIL+2.51),(x,y+direction*.86,RAIL+2.51),.04,gold)
        for x in (-1.60,.12,1.84):
            z=wheel(engine,x,y+direction*.91,.78,12)
            engine.pin((x+.16,side-direction*.10,z-.25),(x+.16,side+direction*.02,z-.25),.09,steel)
        engine.brace((-1.65,side,RAIL+.53),(2.09,side,RAIL+.53),.12,.10,steel)
        engine.brace((.25,side+direction*.06,RAIL+.54),(4.47,side+direction*.06,RAIL+1.04),.10,.079,steel)
        engine.box((4.48,side-direction*.05,RAIL+1.03),(1.04,.34,.37),dark)
        for x in (4.42,5.64):
            wheel(engine,x,y+direction*.91,.39,8,dark)
    label(station,'274',6.44,y,track_grade(6.44)+2.47,.18,plaster,side=True)
    fit_rail(engine)
    engine.finish('Express locomotive, brake gear and linkage')

    coaches = Parts(station)
    coaches.box((-7.01,y,RAIL+1.10),(4.89,2.61,.27),dark)
    coaches.box((-7.01,y,RAIL+1.83),(4.82,2.48,1.10),red)
    coaches.box((-7.01,y,RAIL+2.42),(4.89,2.55,.16),dark)
    for i in range(34):
        x=-9.18+rng.random()*4.27
        yy=y+rng.uniform(-1.09,1.09)
        s=rng.uniform(.13,.28)
        coaches.box((x,yy,RAIL+2.51),(s,s*.8,s*.57),dark)
    for direction in (-1,1):
        side=y+direction*1.245
        coaches.box((-7.01,side,RAIL+1.89),(3.92,.039,.68),shade)
        coaches.box((-7.01,side+direction*.025,RAIL+2.22),(4.02,.021,.034),gold)
        coaches.box((-7.01,side+direction*.025,RAIL+1.52),(4.02,.021,.034),gold)
        if direction == -1:
            label(station,'HIGHLAND EXPRESS',-7.01,side-.057,track_grade(-7.01)+1.88,.164,gold)
        for x in (-8.65,-7.04,-5.36):
            wheel(coaches,x,y+direction*.91,.43,8,dark)
        side=y+direction*1.26
        for bogie in (-19.58,-12.35):
            coaches.box((bogie,y+direction*.90,RAIL+.64),(1.52,.30,.41),dark)
            for dx in (-.54,.54):
                wheel(coaches,bogie+dx,y+direction*.91,.40,8,dark)
        coaches.box((-16.0,side,RAIL+1.63),(10.9,.13,1.09),shade)
        coaches.box((-16.0,side,RAIL+3.17),(10.9,.13,.32),red)
        coaches.box((-16.0,side,RAIL+2.18),(10.9,.14,.04),gold)
        for i in range(8):
            x=-20.67+i*1.34
            coaches.box((x,side,RAIL+2.57),(1.16,.10,.81),iron)
            coaches.box((x,side+direction*.062,RAIL+2.57),(.99,.035,.65),pane)
            coaches.box((x,side+direction*.086,RAIL+2.57),(.035,.022,.66),gold)
    coaches.box((-16,y,RAIL+1.05),(11.03,2.65,.25),dark)
    coaches.box((-7.01,y,RAIL+.83),(4.04,1.86,.30),dark)
    coaches.box((-16,y,RAIL+3.37),(11.05,2.70,.23),dark)
    coaches.box((-16,y,RAIL+3.53),(11.02,1.89,.15),dark)
    for x in (-21.42,-10.58):
        coaches.box((x,y,RAIL+2.23),(.14,2.49,2.26),shade)
    fit_rail(coaches)
    coaches.finish('Coal tender and first passenger carriage')

    with TemporaryDirectory() as temporary:
        library = str(Path(temporary) / 'station.blend')
        bpy.data.libraries.write(library, {station})
        bpy.ops.wm.read_factory_settings(use_empty=True)
        with bpy.data.libraries.load(library) as (_, loaded):
            loaded.collections = [STATION]
        scene = bpy.context.scene
        scene.name = 'Station study'
        scene.collection.children.link(loaded.collections[0])
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type != 'VIEW_3D':
                continue
            viewport = area.spaces.active
            viewport.shading.color_type = 'MATERIAL'
            viewport.region_3d.view_location = (0, 92, 5)
            viewport.region_3d.view_rotation = Vector((-14, 25, -10)).to_track_quat('-Z', 'Y')
            viewport.region_3d.view_distance = 42
            viewport.region_3d.view_perspective = 'PERSP'
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / 'Station.blend'), compress=True)


if __name__ == '__main__':
    build_station()
