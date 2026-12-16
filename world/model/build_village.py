"""Build the Honeydukes block and adjoining Hogsmeade street in campus coordinates."""
import json
from math import cos, pi, sin
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory

import bmesh
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from build_station import Parts, material

VILLAGE = 'Hogsmeade · village high street'
# x, Blender frontage y, width, depth, eave height, ridge rise, ridge offset, faces south
HOUSES = (
    (-56.5, 76.8, 4.45, 4.65, 4.5, 2.55, -.36, True),
    (-50.1, 77.35, 5.55, 5.20, 4.2, 2.15, .29, True),
    (-43.0, 77.75, 5.85, 4.95, 4.75, 2.40, -.48, True),
    (-34.2, 76.40, 6.65, 5.10, 4.40, 2.75, .37, True),
    (-26.8, 76.65, 4.60, 5.35, 4.88, 2.10, -.43, True),
    (-57.05, 69.7, 4.55, 4.65, 4.5, 2.45, .35, False),
    (-47.1, 69.95, 5.30, 5.10, 4.8, 2.65, .49, False),
    (-39.9, 69.75, 5.04, 4.68, 4.3, 2.25, -.44, False),
    (-31.8, 69.42, 5.30, 5.35, 4.8, 2.56, -.43, False),
    (-18.2, 71.86, 5.75, 5.28, 5.03, 2.48, .34, False),
)
MARKET_PROPS = ('building_market_green', 'building_well_blue', 'Prop_Wagon',
                'Prop_Crate.004', 'Prop_Crate.005', 'Prop_Crate.006')
OLD_DISPLAY = ('Honeydukes', 'Display shelf', 'Wrapped sweets', 'Mullion',
               'Inset enamel panel', 'Dry-brushed edge', 'Sign plate', 'Sign border', 'Sign inset')
LAMP_POSTS = ((-56.25,74.85),(-48.70,75.65),(-43.1,71.17),(-37.75,75.66),(-29.85,71.05))
CASKS = ((-30.22,75.75),(-52.27,70.45),(-44.35,76.55),(-52.25,76.85))


def replace_village():
    painted_landmarks = bpy.data.collections['Campus · painted landmarks']
    for obj in list(bpy.data.collections['霍格莫德 · 街铺与石路'].objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for obj in list(bpy.context.scene.objects):
        if obj.name.startswith('Hogsmeade · ') or obj.name in MARKET_PROPS:
            bpy.data.objects.remove(obj, do_unlink=True)
        elif painted_landmarks in obj.users_collection and obj.name.startswith(OLD_DISPLAY):
            bpy.data.objects.remove(obj, do_unlink=True)
    for obj in list(bpy.data.collections['Atlas · Hogsmeade shopfronts'].objects):
        if obj.location.x > -24:
            bpy.data.objects.remove(obj, do_unlink=True)
    lanterns = bpy.data.objects['Wayfinding lanterns']
    mesh = bmesh.new()
    mesh.from_mesh(lanterns.data)
    inside = [face for face in mesh.faces if all(
        -60 < v.co.x < -23.5 and 69.8 < v.co.y < 77.4 for v in face.verts)]
    bmesh.ops.delete(mesh, geom=inside, context='FACES')
    mesh.to_mesh(lanterns.data)
    mesh.free()
    with bpy.data.libraries.load(str(ROOT / 'Village.blend')) as (_, loaded):
        loaded.collections = [VILLAGE]
    bpy.context.scene.collection.children.link(loaded.collections[0])


def street_height(nav, x, y):
    u, v = (x-nav['x0'])/nav['step'], (-y-nav['z0'])/nav['step']
    i, j = int(u), int(v)
    a, b = u-i, v-j
    p, q = nav['heights'][j][i:i+2]
    r, s = nav['heights'][j+1][i:i+2]
    return p+(q-p)*a+(s-q)*b if a >= b else p+(s-r)*a+(r-p)*b


def textured(name, asset, normal_scale, roughness):
    mat = material(name, (.32,.30,.26), roughness)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    shader = next(node for node in nodes if node.type == 'BSDF_PRINCIPLED')
    for tag, color_space in (('diff', 'sRGB'), ('nor_gl', 'Non-Color')):
        texture = nodes.new('ShaderNodeTexImage')
        texture.image = bpy.data.images.load(str(ROOT / 'village-textures' / f'{asset}_{tag}.jpg'))
        texture.image.colorspace_settings.name = color_space
        texture.image.pack()
        if tag == 'diff':
            links.new(texture.outputs[0], shader.inputs['Base Color'])
        else:
            relief = nodes.new('ShaderNodeNormalMap')
            relief.inputs['Strength'].default_value = normal_scale
            links.new(texture.outputs[0], relief.inputs['Color'])
            links.new(relief.outputs[0], shader.inputs['Normal'])
    return mat


def roof(mesh, left, right, front, back, eave, ridge, peak, tiles, beam, rng):
    for edge in (left, right):
        span = edge-ridge
        for layer in range(10):
            a, b = layer/10, (layer+1.10)/10
            xx, zz = ridge+span*a, peak+(eave-peak)*a-.016*layer
            xx1, zz1 = ridge+span*b, peak+(eave-peak)*b-.016*layer
            row = front
            while row < back-.05:
                end = min(back, row+rng.uniform(.29,.46))
                lift = rng.uniform(0,.014)
                points = ((xx,row,zz+lift),(xx,end-.012,zz+lift),
                          (xx1,end-.012,zz1+lift),(xx1,row,zz1+lift))
                face = (0,3,2,1) if span > 0 else (0,1,2,3)
                mesh.add(points,[face],rng.choice(tiles),projection=1.6)
                mesh.add([points[3],points[2],(xx1,end-.012,zz1-.023),(xx1,row,zz1-.023)],
                         [(0,1,2,3) if span>0 else (3,2,1,0)],rng.choice(tiles),projection=1.6)
                row = end
        mesh.box((edge,(front+back)/2,eave-.13),(.16,back-front,.26),beam,projection=1.5)
        for y in (front,back):
            mesh.brace((edge,y,eave-.15),(ridge,y,peak+.015),.18,.17,beam)
    for i in range(2):
        y = front + (back-front)*i/2
        mesh.pin((ridge,y,peak+.04),(ridge,y+(back-front)/2+.02,peak+.04),.105,tiles[i],10)


def build_village():
    nav = json.loads((ROOT.parent / 'navigation.json').read_text())
    rng = Random(934)
    group = bpy.data.collections.new(VILLAGE)
    bpy.context.scene.collection.children.link(group)
    stone = textured('Pitted village rubble', 'old_stone_wall_02', .70, .88)
    render = textured('Weathered lime render', 'worn_plaster_wall', .42, .91)
    cobbles = textured('Worn village setts', 'cobblestone_floor_05', .72, .79)
    beams = material('Dark oiled oak', (.088,.044,.026), .88, maps=('gallery-oak.jpg',))
    tiles = [material('Hand-cut slate '+str(i), c, .77) for i,c in enumerate(
        [(.102,.136,.150),(.073,.104,.125),(.133,.158,.168),(.105,.121,.145),(.091,.125,.13)])]
    lime = material('Cut sandstone dressings', (.25,.208,.16))
    green = material('Deep juniper joinery', (.033,.169,.118), .53)
    green_edge = material('Worn green painted mouldings', (.062,.215,.146), .52)
    berry = material('Oxidized berry paint', (.279,.055,.061), .60)
    blue = material('Faded ink-blue paint', (.062,.105,.165), .70)
    brown = material('Tobacco painted joinery', (.186,.087,.056), .73)
    iron = material('Forged dark iron', (.042,.052,.053), .53, .19)
    brass = material('Age-darkened brass', (.45,.249,.078), .44, .24, .12)
    paper = material('Cream lettering', (.83,.62,.33), .79, 0, .34)
    glass = material('Amber leaded windows', (.315,.137,.045), .34, 0, .48)
    bright = material('Candlelight glass', (.95,.345,.067), .40, 0, 1.0)
    backing = material('Painted display recess', (.175,.054,.045), .89)
    clear = material('Slightly green display glass', (.26,.40,.33), .26)
    clear.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value = .10
    clear.surface_render_method = 'BLENDED'
    cloth = material('Aged oxblood canvas', (.235,.047,.038), .96)
    candy = [material('Window sweets '+str(i), c, .46, 0, .24) for i,c in enumerate(
        [(.76,.29,.30),(.23,.52,.43),(.53,.19,.34),(.67,.45,.18),(.50,.63,.31),(.32,.36,.66)])]

    def ground(x,y):
        return street_height(nav, x, y)

    def brick(x,y,z,w,d,h,mesh):
        mesh.box((x,y,z),(w,d,h),stone,projection=1.84)

    def window(mesh, x, y, z, w, h, paint, panes=glass):
        mesh.box((x,y+.018,z),(w+.24,.13,h+.22),lime)
        mesh.box((x,y-.053,z),(w+.05,.12,h+.05),paint)
        mesh.box((x,y-.123,z),(w-.10,.032,h-.10),panes)
        for dx in (-w*.43,0,w*.43):
            mesh.box((x+dx,y-.15,z),(.04,.06,h),paint)
        for dz in (-h*.44,0,h*.44):
            mesh.box((x,y-.15,z+dz),(w,.056,.041),paint)
        mesh.box((x,y-.114,z-h/2-.085),(w+.30,.31,.14),lime)

    def panel_door(mesh, x, y, z, paint):
        mesh.box((x,y,z+1.09),(1.05,.17,2.18),lime)
        mesh.box((x,y-.107,z+1.075),(.84,.13,2.07),paint)
        window(mesh,x,y-.17,z+1.46,.48,.62,paint)
        for dx in (-.20,.20):
            mesh.box((x+dx,y-.18,z+.51),(.26,.041,.64),paint)
        mesh.pin((x+.32,y-.24,z+.99),(x+.32,y-.20,z+.99),.046,brass)
        mesh.box((x,y-.16,z-.008),(1.22,.49,.13),lime)

    def lantern(mesh, x,y,z, reach=.29):
        mesh.pin((x,y+reach,z+.27),(x,y,z+.27),.028,iron,8)
        mesh.revolve((x,y,z),(0,0,1),[(-.20,.12),(.16,.173)],bright,8)
        for layer,r in ((-.22,.13),(.17,.187)):
            mesh.pin((x,y,z+layer-.035),(x,y,z+layer+.02),r,iron,8)
        mesh.revolve((x,y,z),(0,0,1),[(.18,.19),(.29,.063),(.33,.026)],iron,8)
        for a in range(4):
            angle = pi/4 + pi/2*a
            mesh.pin((x+.12*cos(angle),y+.12*sin(angle),z-.19),
                     (x+.175*cos(angle),y+.175*sin(angle),z+.18),.015,iron,6)

    def fascia(mesh,x,y,z,width,paint):
        mesh.box((x,y,z),(width,.19,.39),iron)
        mesh.box((x,y-.102,z),(width-.09,.045,.324),brass)
        mesh.box((x,y-.136,z),(width-.166,.032,.263),paint)

    def write_sign(wording, x,y,z,size,faces_south=True):
        font = bpy.data.curves.new(wording,'FONT')
        font.body, font.align_x, font.align_y, font.size = wording,'CENTER','CENTER',size
        font.extrude = .0015
        font.materials.append(paper)
        obj = bpy.data.objects.new(wording,font)
        obj.location = (x,y,z)
        obj.rotation_euler = (pi/2,0,0 if faces_south else pi)
        group.objects.link(obj)

    lane = Parts(group)
    # Subdivide the paving so it follows the survey triangles and never becomes a raised bridge.
    for i in range(89):
        x0 = -59 + i*.398
        x1 = x0+.398
        center = 73.27+.53*sin((x0+56)*.135)
        for j in range(14):
            start = center-2.91+j*.416
            end = start+.416
            points = [(x,y,ground(x,y)+.083) for x,y in [(x0,start),(x1,start),(x1,end),(x0,end)]]
            lane.add(points,[(0,1,2),(0,2,3)],cobbles,projection=2.15)
        if i%2 == 0:
            for side in (-1,1):
                y = center+side*2.90
                lane.box((x1,y,ground(x1,y)+.067),(.775,.28,.17),lime)
    lane.finish('Hogsmeade · graded cobbled lane and curb stones')

    for index, (x,y,w,d,h,rise,ridge,south) in enumerate(HOUSES):
        mesh = Parts(group)
        hero, tavern = index == 3, index == 9
        face = 1 if south else -1
        base = ground(x,y)
        bottom = min(ground(x+side*w/2,y+face*back) for side in (-1,1) for back in (0,d))-base-.11
        edge = w/2
        paint = [blue,brown,berry,green,brown,brown,blue,berry,blue,berry][index]
        facade = stone if index in (0,2,4,5,7,9) else render
        brick(0,d/2,(bottom+.30)/2,w+.08,d+.07,.30-bottom,mesh)
        # Ground-level wall strips leave real front window and door openings.
        shop_centers = (-1.71,1.71) if hero else (-w*.24,w*.24)
        openings = [(c, 1.02 if hero else .65, .75 if hero else .92, 2.33 if hero else 2.19) for c in shop_centers]
        openings.insert(1,(0,.52,.23,2.34))
        cursor = -edge
        for cx,half,lo,hi in openings:
            lo = max(lo,.301)
            mesh.box(((cursor+cx-half)/2,.15,1.46),(cx-half-cursor,.34,2.31),facade,projection=2.0)
            for a,b in ((.30,lo),(hi,2.66)):
                if b-a>.01:
                    mesh.box((cx,.15,(a+b)/2),(2*half,.34,b-a),facade,projection=2.0)
            cursor = cx+half
        mesh.box(((cursor+edge)/2,.15,1.46),(edge-cursor,.34,2.31),facade,projection=2.0)
        mesh.box((0,.15,(2.61+h)/2),(w,.34,h-2.61),facade,projection=2.0)
        mesh.box((0,d-.18,(h+bottom)/2),(w,.35,h-bottom),facade,projection=2.0)
        for xx in (-edge,edge):
            mesh.box((xx,d/2,(h+bottom)/2),(.33,d,h-bottom),facade,projection=2.0)
            for k in range(int(h/.34)):
                height = .43+k*.34
                shift = .043 if k%2 else -.029
                mesh.box((xx+shift,.09,height),(.39+abs(shift),.38,.29),lime)
                mesh.box((xx+shift,d-.05,height),(.39,.34,.29),lime)
        panel_door(mesh,0,-.08,.30,paint)
        for cx in shop_centers:
            if not hero:
                window(mesh,cx,-.19,1.55,1.34,1.37,paint,glass if index%2 else backing)
            window(mesh,cx*.83,-.082,h-.79,.68,1.0,paint)
        if hero:
            for cx in shop_centers:
                # Three glazed facets wrap each deep display with a solid base and cornice.
                points = [(cx-1.01,-.11),(cx-.65,-.61),(cx+.65,-.61),(cx+1.01,-.11)]
                for z0,z1,surface in [(.48,.86,green),(.87,.925,green_edge),(2.27,2.39,green_edge),(2.43,2.64,berry)]:
                    for (a,b),(c,e) in zip(points,points[1:]):
                        mesh.add([(a,b,z0),(c,e,z0),(c,e,z1),(a,b,z1)],[(0,1,2,3)],surface)
                    mesh.add([(a,b,z1) for a,b in points],[(0,1,2,3)],surface)
                for (a,b),(c,e) in zip(points,points[1:]):
                    mesh.pin((a,b,2.406),(c,e,2.406),.025,green_edge,8)
                    mesh.add([(a,b-.008,.925),(c,e-.008,.925),(c,e-.008,2.27),(a,b-.008,2.27)],[(0,1,2,3)],clear)
                    mesh.add([(a,b-.015,2.64),(c,e-.015,2.64),
                              (cx+(c-cx)*.79,e*.29,2.85),(cx+(a-cx)*.79,b*.29,2.85)],[(0,1,2,3)],berry)
                for a,b in points:
                    mesh.box((a,b,1.57),(.085,.09,1.51),green_edge)
                mesh.box((cx,-.63,1.57),(.055,.07,1.47),green)
                mesh.box((cx,-.624,1.80),(1.30,.06,.062),green)
                mesh.box((cx,.21,1.55),(1.97,.06,1.49),backing)
                for zz, count in ((.98,5),(1.48,5),(1.98,4)):
                    mesh.box((cx,-.175,zz),(1.91,.67,.045),beams)
                    for j in range(count):
                        a=cx+(j-(count-1)/2)*.285
                        b=rng.uniform(-.385,-.24)
                        tall=rng.uniform(.17,.31)
                        color=rng.choice(candy)
                        if (j+count)%3:
                            mesh.revolve((a,b,zz+.027),(0,0,1),
                                         [(0,.092),(.025,.113),(tall-.061,.099),(tall-.037,.066)],color,12)
                            mesh.pin((a,b,zz+tall-.019),(a,b,zz+tall+.011),.083,brass,12)
                        else:
                            mesh.box((a,b,zz+tall*.42),(.173,.126,tall*.82),color)
                            mesh.box((a,b-.069,zz+tall*.42),(.102,.014,.092),paper)
                            mesh.box((a+.042,b-.078,zz+tall*.42),(.018,.011,tall*.80),berry)
            for dx in (-.65,.65):
                lantern(mesh,dx,-.44,2.13)
            fascia(mesh,0,-.37,2.89,w-.32,berry)
            write_sign('HONEYDUKES',x,y-.542,base+2.89,.322)
        else:
            for dx in (-.63,.63):
                if (index+int(dx>0))%3==0:
                    lantern(mesh,dx,-.39,2.44)
            if index in (1,8):
                for j in range(9):
                    a=-1.36+j*.302
                    mesh.add([(a,-.035,2.57),(a+.299,-.035,2.57),(a+.299,-.96,2.29),(a,-.96,2.29)],
                             [(3,2,1,0)],cloth if j%2 else render)
                    mesh.box((a+.15,-.963,2.225),(.297,.04,.15),cloth if j%2 else render)
                for xx in (-1.35,1.35):
                    mesh.pin((xx,-.94,2.29),(xx,.03,2.04),.026,iron,8)
            if index in (0,2,4):
                fascia(mesh,0,-.25,2.75,w*.60,brown if index%2==0 else blue)
                write_sign({0:'CANDLE & WICK',2:'INK & QUILL',4:'WINTER HERBS'}[index],
                           x,y-.422,base+2.75,.190)
            if tavern:
                fascia(mesh,0,-.25,2.84,w*.73,berry)
                write_sign('THE THREE BROOMSTICKS',x,y+.422,base+2.84,.196,False)
                for offset, lift in ((-.37,.045),(0,0),(.36,-.056)):
                    start=(offset-.31,-.226,3.34+lift)
                    end=(offset+.27,-.226,3.65-lift)
                    mesh.pin(start,end,.025,brass,10)
                    mesh.revolve(end,Vector(end)-Vector(start),[(0,.039),(.16,.088),(.20,.078)],brass,10)
        for back in (-.10,d+.09):
            mesh.add([(-edge,back,h),(edge,back,h),(ridge,back,h+rise)],[(0,1,2) if back<0 else (2,1,0)],
                     facade,projection=1.75)
            mesh.brace((-edge,back,h),(ridge,back,h+rise),.144,.15,beams)
            mesh.brace((edge,back,h),(ridge,back,h+rise),.144,.15,beams)
            mesh.box((0,back,h-.028),(w,.15,.124),beams,projection=1.7)
        window(mesh,ridge*.58,-.145,h+.79,.57,.81,paint)
        roof(mesh,-edge-.27,edge+.34,-.27,d+.34,h+.035,ridge,h+rise+.07,tiles,beams,rng)
        if index in (1,6,9):
            # A short perpendicular roof covers the projecting stair bay on the side.
            wing = Parts(group)
            wing.box((0,.70,2.43),(1.85,1.43,4.93),facade,projection=1.75)
            window(wing,0,-.06,3.54,.62,1.08,paint)
            wing.add([(-.93,0,4.9),(.93,0,4.9),(-.12,0,5.98)],[(0,1,2)],facade)
            roof(wing,-1.05,1.05,-.18,1.58,4.90,-.12,6.00,tiles,beams,rng)
            for v in wing.vertices:
                v.x,v.y = edge+1.14-v.y,d*.65+v.x
            offset = len(mesh.vertices)
            mesh.vertices.extend(wing.vertices)
            mesh.faces.extend([i+offset for i in face] for face in wing.faces)
            mesh.surfaces.extend(wing.surfaces)
            mesh.smooth.extend(wing.smooth)
            mesh.uvs.extend(wing.uvs)
        chx = (edge-.43) * (-1 if index%2 else 1)
        chy = d*(.59+rng.uniform(.02,.18))
        height = h+rise*.58
        brick(chx,chy,height-.20,.67,.74,2.25,mesh)
        mesh.box((chx,chy,height+.84),(.84,.91,.16),lime)
        for delta in (-.17,.17):
            mesh.revolve((chx+delta,chy,height+.92),(0,0,1),[(0,.129),(.30,.107),(.34,.135)],berry,10)
        for vertex in mesh.vertices:
            vertex.x = x+face*vertex.x
            vertex.y = y+face*vertex.y
            vertex.z += base
        mesh.finish('Honeydukes · candy shop and display bays' if hero else
                    'The Three Broomsticks' if tavern else 'High Street · house '+str(index+1))

    props = Parts(group)
    for x,y in LAMP_POSTS:
        z=ground(x,y)
        props.revolve((x,y,z),(0,0,1),[(0,.22),(.13,.19),(.25,.10),(2.04,.052),(2.19,.09)],iron,10)
        lantern(props,x,y,z+2.34,reach=.04)
    for x,y in CASKS:
        base=ground(x,y)
        props.revolve((x,y,base),(0,0,1),[(0,.274),(.12,.30),(.31,.336),(.51,.308),(.61,.27)],beams,14)
        for z,r in ((.125,.312),(.485,.324)):
            props.pin((x,y,base+z-.021),(x,y,base+z+.034),r,iron,14)
    props.finish('Hogsmeade · forged lanterns and coopered casks')

    blocks = []
    for index,(x,y,w,d,_,_,_,south) in enumerate(HOUSES):
        z0,z1 = sorted((-y,-(y+d*(1 if south else -1))))
        blocks.append([x-w/2,z0-.04,x+w/2,z1+(.64 if x==-34.2 else .04)])
        if index in (1,6,9):
            side = 1 if south else -1
            c = x+side*w/2
            left,right = sorted((c,c+side*1.16))
            center = -y-side*d*.65
            blocks.append([left,center-.93,right,center+.93])
    for points, radius in ((LAMP_POSTS,.19),(CASKS,.31)):
        blocks.extend([x-radius,-y-radius,x+radius,-y+radius] for x,y in points)
    nav['villageBlocks'] = [[round(v,3) for v in box] for box in blocks]
    (ROOT.parent/'navigation.json').write_text(json.dumps(nav,separators=(',',':'))+'\n')

    with TemporaryDirectory() as temporary:
        library = str(Path(temporary)/'village.blend')
        bpy.data.libraries.write(library,{group})
        bpy.ops.wm.read_factory_settings(use_empty=True)
        with bpy.data.libraries.load(library) as (_, loaded):
            loaded.collections = [VILLAGE]
        bpy.context.scene.name = 'Hogsmeade High Street'
        bpy.context.scene.collection.children.link(loaded.collections[0])
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                viewport = area.spaces.active
                viewport.shading.color_type = 'MATERIAL'
                viewport.region_3d.view_location = (-42,73,6)
                viewport.region_3d.view_rotation = Vector((13,21,-14)).to_track_quat('-Z','Y')
                viewport.region_3d.view_distance = 37
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Village.blend'),compress=True)


if __name__ == '__main__':
    build_village()
