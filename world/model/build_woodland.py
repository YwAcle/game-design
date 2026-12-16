"""Build three editable fir variants and the shared browser GLB with Blender 5.3."""

from math import cos, pi, sin
from pathlib import Path
from random import Random

import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parent
TEXTURES = ROOT / 'woodland-textures'
TAU = 2 * pi
# The four sprays are measured in the 650-pixel Fir Tree 01 atlas preview.
SPRAYS = (
    (118, 24, 279, 205),
    (420, 24, 613, 243),
    (193, 255, 420, 505),
    (409, 290, 619, 538),
)


def material(name, color, normal=None, cutout=False):
    result = bpy.data.materials.new(name)
    result.use_nodes = True
    result.use_backface_culling = not cutout
    nodes, links = result.node_tree.nodes, result.node_tree.links
    shader = next(node for node in nodes if node.type == 'BSDF_PRINCIPLED')
    shader.inputs['Roughness'].default_value = .89
    albedo = nodes.new('ShaderNodeTexImage')
    albedo.image = bpy.data.images.load(str(TEXTURES / color))
    links.new(albedo.outputs['Color'], shader.inputs['Base Color'])
    if cutout:
        threshold = nodes.new('ShaderNodeMath')
        threshold.operation = 'GREATER_THAN'
        threshold.inputs[1].default_value = .28
        links.new(albedo.outputs['Alpha'], threshold.inputs[0])
        links.new(threshold.outputs[0], shader.inputs['Alpha'])
    if normal:
        texture = nodes.new('ShaderNodeTexImage')
        texture.image = bpy.data.images.load(str(TEXTURES / normal))
        texture.image.colorspace_settings.name = 'Non-Color'
        relief = nodes.new('ShaderNodeNormalMap')
        relief.inputs['Strength'].default_value = .64
        links.new(texture.outputs['Color'], relief.inputs['Color'])
        links.new(relief.outputs['Normal'], shader.inputs['Normal'])
    return result


class Mesh:
    def __init__(self):
        self.vertices = []
        self.faces = []
        self.uvs = []

    def tube(self, centers, radii, sides):
        axis = (centers[-1] - centers[0]).normalized()
        side = axis.orthogonal().normalized()
        forward = axis.cross(side)
        base = len(self.vertices)
        length = 0
        for row, (center, radius) in enumerate(zip(centers, radii)):
            for i in range(sides):
                angle = TAU * i / sides
                shape = 1 + .085 * cos(angle * 3 + row * .42)
                self.vertices.append(center + radius * shape * (cos(angle) * side + sin(angle) * forward))
            if not row:
                continue
            next_length = length + (center - centers[row - 1]).length / .94
            start = base + (row - 1) * sides
            for i in range(sides):
                j = (i + 1) % sides
                self.faces.append((start + i, start + j, start + sides + j, start + sides + i))
                a, b = i / sides, (i + 1) / sides
                self.uvs.append(((a, length), (b, length), (b, next_length), (a, next_length)))
            length = next_length

    def spray(self, start, direction, side, length, index):
        x0, y0, x1, y1 = SPRAYS[index]
        aspect = (x1 - x0) / (y1 - y0)
        width = side.normalized() * length * aspect / 2
        tip = start + direction.normalized() * length
        offset = len(self.vertices)
        self.vertices.extend((start - width, start + width, tip + width, tip - width))
        self.faces.append(tuple(range(offset, offset + 4)))
        self.uvs.append(((x0/650, 1-y1/650), (x1/650, 1-y1/650),
                         (x1/650, 1-y0/650), (x0/650, 1-y0/650)))

    def object(self, group, name, surface, smooth=False):
        data = bpy.data.meshes.new(name)
        data.from_pydata(self.vertices, [], self.faces)
        data.materials.append(surface)
        uv = data.uv_layers.new()
        for polygon, coords in zip(data.polygons, self.uvs):
            polygon.use_smooth = smooth
            for loop, value in zip(polygon.loop_indices, coords):
                uv.data[loop].uv = value
        obj = bpy.data.objects.new(name, data)
        group.objects.link(obj)
        return obj


def make_fir(name, seed, height, spread, crown_start, tiers, lean, bark, needles):
    rng = Random(seed)
    range_float = rng.uniform
    stem, crown = Mesh(), Mesh()
    group = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(group)

    def center(t):
        return Vector((lean[0] * t*t, lean[1] * t*t, -.10 + height * t))

    trunk_radius = .026 * height
    levels = (0, .06, .21, .42, .65, .84, 1)
    radii = (1.32, 1, .80, .60, .43, .24, .015)
    stem.tube([center(t) for t in levels], [trunk_radius*r for r in radii], 9)
    for i in range(4):
        angle = i * TAU/4 + range_float(-.40, .40)
        direction = Vector((cos(angle), sin(angle), 0))
        root = direction * trunk_radius
        stem.tube([Vector((0, 0, .16)), root*1.7, root*2.8 - Vector((0, 0, .20))],
                  [trunk_radius*.54, trunk_radius*.30, .005], 5)

    for tier in range(tiers):
        crown_pos = tier / tiers
        t = crown_start + (1 - crown_start) * crown_pos
        count = (5 if crown_pos < .50 else 4 if crown_pos < .77 else 3)
        for i in range(count):
            level = t + range_float(-.036, .036)
            origin = center(level)
            angle = tier * 2.39996 + i * TAU/count + range_float(-.34, .34)
            outward = Vector((cos(angle), sin(angle), 0))
            across = Vector((-outward.y, outward.x, 0))
            extent = spread * (1 - .79*crown_pos)**1.04 * range_float(.72, 1.25)
            rise = Vector((0, 0, extent * (crown_pos - .34) * .40))
            elbow = origin + outward * extent*.49 + rise*.28
            tip = origin + outward * extent + rise
            branch_radius = trunk_radius * (1 - .73*level) * range_float(.19, .28)
            if tier < 4:
                stem.tube([origin, elbow, tip], [branch_radius, branch_radius*.59, .002], 4)
            else:
                stem.tube([origin, tip], [branch_radius, .002], 4)

            # The sprays fan out along each limb and turn upward at the growing tip.
            for side_sign, anchor in [(-1, .14), (1, .29), (-1, .53), (1, .68)]:
                side = across * side_sign
                start = origin.lerp(tip, anchor)
                direction = outward * .65 + side*.74 + Vector((0, 0, range_float(-.12, .39)))
                cross = Vector((-direction.y, direction.x, side_sign * range_float(.55, 1.25)))
                crown.spray(start, direction, cross, extent * range_float(.53, .74), rng.randrange(4))
            crown.spray(origin.lerp(tip, .24), outward + Vector((0, 0, .46)),
                        across + Vector((0, 0, .92)), extent * .81, 2)
            crown.spray(origin.lerp(tip, .53), outward + Vector((0, 0, .30)),
                        across + Vector((0, 0, -1.22)), extent * .64, 3)
            crown.spray(origin.lerp(tip, .31), outward*.56 + Vector((0, 0, .83)),
                        across + Vector((0, 0, -.34)), .24 + extent * .40, 2)
    for i in range(4):
        angle = i * TAU/4 + seed
        side = Vector((cos(angle), sin(angle), 0))
        crown.spray(center(.93), Vector((-side.y*.25, side.x*.25, 1)), side, height*.125, i)

    stem.object(group, name + '_Bark', bark, smooth=True)
    crown.object(group, name + '_Needles', needles)


bpy.ops.wm.read_factory_settings(use_empty=True)
bark = material('Fir bark', 'fir-bark.jpg', normal='fir-bark-normal.jpg')
needles = material('Fir needles', 'fir-needles.png', cutout=True)

make_fir('Broad', 1942, 6.1, 1.83, .17, 11, (.21, -.15), bark, needles)
make_fir('Slender', 756, 7.5, 1.53, .30, 11, (-.35, .32), bark, needles)
make_fir('Sapling', 817, 3.35, 1.02, .14, 8, (.12, .05), bark, needles)

bpy.ops.file.pack_all()
bpy.ops.export_scene.gltf(filepath=str(ROOT.parent / 'woodland.glb'), export_format='GLB',
                          export_animations=False, export_draco_mesh_compression_enable=True,
                          export_draco_mesh_compression_level=6)

# Space the editable source variants for inspection, after exporting at the same origin.
for x, name in [(-4.8, 'Broad'), (0, 'Slender'), (4.3, 'Sapling')]:
    for obj in bpy.data.collections[name].objects:
        obj.location.x = x
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / 'Woodland.blend'), compress=True)
