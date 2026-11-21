"""Build the original willow-to-shack passage and its static web geometry."""
from math import cos, pi, sin
from pathlib import Path
from random import Random
import json

import bpy
from mathutils import Vector

WORLD = Path(__file__).resolve().parents[1]
PASSAGE = json.loads((WORLD / 'passage.json').read_text())
SECTIONS = PASSAGE['sections']
LENGTH = SECTIONS[-1][0]
rng = Random(2819)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'


def section(s):
    for a,b in zip(SECTIONS, SECTIONS[1:]):
        if s <= b[0]:
            t = (s-a[0]) / (b[0]-a[0])
            return [a[i]+(b[i]-a[i])*t for i in (1,2,3)]
    return SECTIONS[-1][1:]


def material(name, rgb, strength=0, pigments=False):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb,1)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    shader = nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*rgb,1)
    shader.inputs['Roughness'].default_value = .91
    shader.inputs['Emission Color'].default_value = (*rgb,1)
    shader.inputs['Emission Strength'].default_value = strength
    if pigments:
        attr = nodes.new('ShaderNodeVertexColor')
        attr.layer_name = 'Pigment'
        mat.node_tree.links.new(attr.outputs['Color'], shader.inputs['Base Color'])
    return mat


rock = material('Shale · blue and ochre planes', (.17,.18,.15), pigments=True)
earth = material('Earth · packed clay', (.20,.153,.092), pigments=True)
timber = material('Old oak · exposed grain', (.22,.141,.081), pigments=True)
willow_bark = material('Willow · umber bark', (.10,.058,.038), pigments=True)
iron = material('Oxidized iron',(.10,.107,.095))
amber = material('Amber lamp glass',(.68,.25,.05),1.45)
moss = material('Moss in damp seams',(.082,.102,.045))
water = material('Mineral pools',(.038,.080,.086))
stone = material('Old dressed stone',(.142,.161,.158))
water.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value = .28


def mesh(name, vertices, faces, mat, colors=None):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices,[],faces)
    data.update()
    data.materials.append(mat)
    obj = bpy.data.objects.new(name,data)
    scene.collection.objects.link(obj)
    if colors:
        attr=data.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='CORNER')
        data.color_attributes.active_color = attr
        for face, color in zip(data.polygons,colors):
            for i in face.loop_indices:
                attr.data[i].color=(*color,1)
    return obj


def tint(color, weight):
    return tuple(v*weight for v in color)


def box(name, center, size, mat):
    bpy.ops.mesh.primitive_cube_add(size=1,location=center)
    obj=bpy.context.object
    obj.name=name
    obj.scale=size
    obj.data.materials.append(mat)
    if mat==timber:
        attr=obj.data.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='CORNER')
        col=tint((.24,.148,.082),rng.uniform(.66,1.13))
        for i in attr.data:
            i.color=(*col,1)
    return obj


def beam(name, a, b, r, mat, taper=1.0):
    a,b=Vector(a),Vector(b)
    bpy.ops.mesh.primitive_cone_add(vertices=7,radius1=r,radius2=r*taper,depth=(b-a).length,location=(a+b)/2)
    obj=bpy.context.object
    obj.name=name
    obj.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
    obj.data.materials.append(mat)
    if mat==timber:
        attr=obj.data.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='CORNER')
        for face in obj.data.polygons:
            col=tint((.207,.116,.065),rng.uniform(.68,1.42))
            for i in face.loop_indices:
                attr.data[i].color=(*col,1)
    return obj


# Walkable floor is even across the route. The rock shell is wider than the avatar clearance.
stations=[i*.5 for i in range(int(LENGTH*2)+1)]
vertices, faces, pigments=[],[],[]
for s in stations:
    x,y,w=section(s)
    for j in range(13):
        u=j/12
        angle=u*pi
        shoulder=sin(angle)
        wiggle=rng.uniform(-.15,.16)
        xx=x-(w+.12+wiggle)*cos(angle)
        zz=y-.09+3.19*shoulder**.67 + wiggle*.50
        vertices.append((xx,s,zz))
for i in range(len(stations)-1):
    for j in range(12):
        a=i*13+j
        faces.extend([(a,a+13,a+1),(a+1,a+13,a+14)])
        palette=[(.11,.15,.16),(.155,.179,.17),(.205,.198,.163),(.145,.152,.13),(.133,.157,.162)]
        base=rng.choice(palette)
        pigments.extend([tint(base,rng.uniform(.71,1.28)),tint(base,rng.uniform(.74,1.26))])
mesh('Hewn shale vault',vertices,faces,rock,pigments)

vertices,faces,pigments=[],[],[]
for s in stations:
    x,y,w=section(s)
    for j in range(9):
        u=(j-4)/4
        vertices.append((x+u*(w+.31),s,y+rng.uniform(-.019,.025)))
for i in range(len(stations)-1):
    for j in range(8):
        a=i*9+j
        faces.extend([(a,a+1,a+9),(a+1,a+10,a+9)])
        base=(.162,.127,.086) if j in (2,3,4,5) else (.109,.111,.082)
        pigments.extend([tint(base,rng.uniform(.89,1.11)),tint(base,rng.uniform(.88,1.12))])
mesh('Worn earthen floor',vertices,faces,earth,pigments)

for s in (1.7,5.7,10,16,22,34,45,51,63,74,82,114,123,137,144,152,161,169,175.5):
    x,y,w=section(s)
    offset=w-.17
    for side in (-1,1):
        beam('Oak post',(x+side*offset,s,y-.08),(x+side*(offset-.39),s+.05,y+2.31),.13,timber,.92)
        beam('Corner brace',(x+side*(offset-.21),s,y+1.72),
             (x+side*(offset-.62),s+.05,y+2.38),.071,timber,.85)
        shoe=box('Iron shoe',(x+side*(offset-.035),s,y+.13),(.22,.23,.23),iron)
        shoe.rotation_euler.y=-side*.16
    beam('Lintel',(x-offset+.24,s+.05,y+2.43),(x+offset-.24,s+.05,y+2.43),.15,timber,.94)

def root(anchors, radius):
    points = list(map(Vector, anchors))
    knots = [points[0], *points, points[-1]]
    centers = []
    for a,b,c,d in zip(knots, knots[1:], knots[2:], knots[3:]):
        for step in range(8):
            t = step / 8
            centers.append(.5 * (2*b + (c-a)*t + (2*a-5*b+4*c-d)*t*t + (3*b-a-3*c+d)*t*t*t))
    centers.append(points[-1])
    vertices, faces, pigments = [], [], []
    sides = 9
    for i, center in enumerate(centers):
        tangent = (centers[min(i+1,len(centers)-1)] - centers[max(i-1,0)]).normalized()
        across = Vector((0,1,0)).cross(tangent).normalized()
        up = tangent.cross(across)
        width = radius * (1 - .81*i/(len(centers)-1))
        for j in range(sides):
            angle = 2*pi*j/sides
            sample = width * (1+.11*sin(j*12+i*.51))
            vertices.append(center + sample*(cos(angle)*across + sin(angle)*up))
    for i in range(len(centers)-1):
        for j in range(sides):
            a = i*sides + j
            b = i*sides + (j+1)%sides
            faces.append((a,b,b+sides,a+sides))
            pigments.append(tint((.128,.061,.035), .8+.26*sin(j*2.1)+.18*sin(i*.6+j)))
    mesh('Curved willow root', vertices, faces, willow_bark, pigments)


# Tapered roots emerge from the wall and curl into the rock above the aisle.
for i,s in enumerate((1.8,3.4,5.1,7.3,9.2,11.9)):
    x,y,w=section(s)
    side=(-1)**i
    anchors=[
        (x+side*(w+.28),s+.55,y+.38),
        (x+side*(w-.22),s,y+1.75),
        (x+side*.90,s-.51,y+2.62),
        (x-side*.35,s-1.02,y+3.18)
    ]
    root(anchors, rng.uniform(.19,.29))
    root([anchors[1],(x+side*(w-.32),s-.92,y+1.89),
          (x+side*(w-.04),s-1.79,y+2.22)], .075)

for s in PASSAGE['lamps']:
    x,y,w=section(s)
    cx=x+w-.44
    cz=y+1.45
    box('Lantern arm',(x+w-.22,s,cz-.26),(.58,.14,.12),timber)
    box('Lamp base',(cx,s,cz-.16),(.25,.24,.079),iron)
    box('Lamp warm pane',(cx,s,cz),(.17,.16,.24),amber)
    box('Lamp cap',(cx,s,cz+.16),(.27,.25,.08),iron)
    for dx,dy in ((-.098,-.087),(-.098,.087),(.098,-.087),(.098,.087)):
        box('Iron lamp edge',(cx+dx,s+dy,cz),(.030,.027,.29),iron)

for i in range(265):
    s=rng.uniform(1,LENGTH-1)
    x,y,w=section(s)
    side=(-1)**i
    cx=x+side*(w-rng.uniform(.16,.44))
    if i%4==0:
        mesh('Wet silt',[(cx-.20,s-.28,y+.029),(cx+.20,s-.19,y+.029),
                          (cx+.26,s+.26,y+.029),(cx-.16,s+.33,y+.029)],[(0,1,2,3)],water)
        continue
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1,location=(cx,s,y+.015))
    obj=bpy.context.object
    obj.name='Loose shale'
    obj.scale=(rng.uniform(.08,.20),rng.uniform(.10,.32),rng.uniform(.06,.17))
    obj.rotation_euler.z=rng.random()*pi
    obj.data.materials.append(moss if i%5==0 else iron)

# Fallen slabs and mineral deposits distinguish a natural chamber midway through.
for s in (91,94,98,102,105):
    x,y,w=section(s)
    for side in (-1,1):
        for j in range(3):
            size = rng.uniform(.21,.36)
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, location=(
                x+side*(w-.12+rng.uniform(-.14,.1)),s+(j-1)*.58,y+size*.43))
            obj=bpy.context.object
            obj.name='Fractured blue shale'
            obj.scale=(.32,rng.uniform(.29,.56),size)
            obj.rotation_euler.z=rng.uniform(-.2,.2)
            obj.data.materials.append(stone)
    cx=x-w+.44
    mesh('Water in rock seam',[(cx-.31,s-1.2,y+.034),(cx+.26,s-.91,y+.034),
         (cx+.25,s+.8,y+.034),(cx-.36,s+1.1,y+.034)],[(0,1,2,3)],water)

# Stone jambs support the boarded cellar entrance.
for s in (171.5,173.7,176.2):
    x,y,w=section(s)
    for side in (-1,1):
        for j in range(5):
            block=box('Cellar jamb',(x+side*(w-.24-j*.035),s,y+.12+j*.41),
                      (.48,.45,.42),stone)
            block.rotation_euler.z=rng.uniform(-.12,.12)
    box('Cellar lintel',(x,s,y+2.51),(2*w-.35,.38,.27),stone)

# Planked ends conceal the surface geometry. The near end is a ladder to the hatch.
for s in (.13,LENGTH-.13):
    x,y,w=section(s)
    for j in range(10):
        box('Rough plank end wall',(x-w+(j+.5)*w/5,s,y+1.35),(w/5+.035,.18,2.72),timber)
    for height in (.44,1.92):
        box('Door crosspiece',(x,s+(.13 if s<1 else -.13),y+height),(2*w,.12,.14),timber)

x,y,_=section(.31)
for side in (-1,1):
    beam('Hatch ladder upright',(x+side*.38,.54,y+.03),(x+side*.38,.36,y+2.72),.059,timber)
for i in range(8):
    height=y+.23+i*.29
    beam('Hatch ladder rung',(x-.40,.54-i*.021,height),(x+.40,.54-i*.021,height),.041,timber)

x,y,_=section(LENGTH-.3)
for side in (-1,1):
    box('Cellar door jamb',(x+side*.69,LENGTH-.31,y+1.05),(.17,.20,2.25),timber)
box('Cellar door header',(x,LENGTH-.31,y+2.17),(1.55,.20,.18),timber)
box('Cellar door latch',(x-.42,LENGTH-.34,y+1.1),(.26,.09,.08),iron)

# Keep the source editable. Group boxes and beams by material only in the web export copy.
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(WORLD/'model'/'Secret_Passage.blend'),compress=True)
for mat in list(bpy.data.materials):
    objects=[obj for obj in scene.objects if obj.type=='MESH' and tuple(obj.data.materials)==(mat,)]
    if len(objects)<2:
        continue
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    bpy.ops.object.join()
    bpy.context.object.name=mat.name
bpy.ops.export_scene.gltf(filepath=str(WORLD/'passage.glb'),export_format='GLB',
                          export_animations=False,export_lights=False,export_cameras=False)
