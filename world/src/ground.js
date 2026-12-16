import * as THREE from 'three';
import { floorHeight, terrain, walkable } from './navigation.mjs';

export async function loadGroundMaterials(renderer) {
  const loader = new THREE.TextureLoader();
  return Promise.all(['turf', 'stone', 'gravel'].map(async name => {
    const [color, detail] = await Promise.all(['color', 'detail'].map(channel =>
      loader.loadAsync(`./ground-materials/${name}-${channel}.webp`)
    ));
    color.colorSpace = THREE.SRGBColorSpace;
    for (const texture of [color, detail]) {
      texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
      texture.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
    }
    return { color, detail };
  }));
}

export function addHighlandGround(scene, model, layout, nav, [turf, stone, gravel]) {
  const surfaces = new Map();
  const kinds = new Map([
    ['Dirt', 'path'],
    ['Highland turf and exposed shore', 'terrain'],
    ['Atlas painted highland slopes', 'terrain'],
    ['Atlas slate', 'stone'],
    ['Forest granite shade', 'stone'],
    ['Forest moss dabs', 'stone'],
  ]);
  model.traverse(mesh => {
    if (!mesh.isMesh) return;
    const source = mesh.material;
    let kind = kinds.get(source.name);
    if (source.name === 'Atlas lichen' && /Lakeside_cavern|Forest_camp/.test(mesh.parent.name)) kind = 'stone';
    if (!kind) return;
    if (!surfaces.has(source)) {
      const base = kind === 'path' ? gravel : kind === 'stone' ? stone : turf;
      surfaces.set(source, groundMaterial(source, kind, base, stone));
    }
    mesh.material = surfaces.get(source);
  });
  scatterStones(scene, layout, nav, stone);
}

function groundMaterial(source, kind, base, stone) {
  const material = source.clone();
  if (kind !== 'terrain') material.map = null;
  material.normalMap = base.detail;
  material.roughness = 1;
  material.customProgramCacheKey = () => `highland ${kind}`;
  material.onBeforeCompile = shader => {
    Object.assign(shader.uniforms, {
      groundColor: { value: base.color }, rockColor: { value: stone.color }, rockDetail: { value: stone.detail },
    });
    shader.vertexShader = `varying vec3 groundPoint, groundNormal;\n${shader.vertexShader}`
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        groundPoint = (modelMatrix * vec4(position, 1.)).xyz;
        groundNormal = (vec4(transformedNormal, 0.) * viewMatrix).xyz;`);
    shader.fragmentShader = `
      varying vec3 groundPoint, groundNormal;
      uniform sampler2D groundColor, rockColor, rockDetail;
      float groundHash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float groundNoise(vec2 p) {
        vec2 cell = floor(p), f = fract(p);
        f = f * f * (3. - 2. * f);
        return mix(mix(groundHash(cell), groundHash(cell + vec2(1., 0.)), f.x),
                   mix(groundHash(cell + vec2(0., 1.)), groundHash(cell + 1.), f.x), f.y);
      }
      ${shader.fragmentShader}`
      .replace('#include <color_fragment>', `#include <color_fragment>
        vec2 p = groundPoint.xz * vec2(1., -1.);
        float groundVariation = groundNoise(p * .18) * .7 + groundNoise(p * .61) * .3;
        vec2 groundUV = p + .27 * vec2(groundNoise(p * .37), groundNoise(p * .38 + 17.));
        ${kind === 'stone' ? `
          vec3 direction = normalize(groundNormal);
          vec3 weight = pow(abs(direction), vec3(5.));
          weight /= dot(weight, vec3(1.));
          vec3 coords = groundPoint / 1.5;
          vec2 alongX = coords.zy * vec2(-sign(direction.x), 1.);
          vec2 alongY = coords.xz * vec2(1., -sign(direction.y));
          vec2 alongZ = coords.xy * vec2(sign(direction.z), 1.);
          vec3 albedo = texture2D(groundColor, alongX).rgb * weight.x
                      + texture2D(groundColor, alongY).rgb * weight.y
                      + texture2D(groundColor, alongZ).rgb * weight.z;
          vec4 reliefX = texture2D(normalMap, alongX);
          vec4 reliefY = texture2D(normalMap, alongY);
          vec4 reliefZ = texture2D(normalMap, alongZ);
          float wet = .10;
          vec4 details = vec4(0., 0., 0., dot(vec3(reliefX.a, reliefY.a, reliefZ.a), weight));
        ` : kind === 'path' ? `
          float villageCenter = 73.27 + .53 * sin((p.x + 56.) * .135);
          if (p.x > -58.95 && p.x < -23.66 && abs(p.y - villageCenter) < 2.84) discard;
          vec3 albedo = texture2D(groundColor, groundUV / 2.7).rgb * vec3(.90, .88, .79);
          vec4 details = texture2D(normalMap, groundUV / 2.7);
          float wet = .24 * (1. - groundVariation);
        ` : `
          float wet = (1. - smoothstep(-.1, 1.95, groundPoint.y)) * smoothstep(27., 46., groundPoint.z);
          float rock = smoothstep(.25, .70, (1. - abs(normalize(groundNormal).y)) * 1.95 + wet * .75 + groundVariation * .70 - .10);
          vec3 grass = texture2D(groundColor, groundUV / 2.5).rgb * vec3(.87, .97, .85);
          vec3 granite = texture2D(rockColor, groundUV / 3.3).rgb;
          vec3 albedo = mix(grass, granite, rock);
          vec4 details = mix(texture2D(normalMap, groundUV / 2.5), texture2D(rockDetail, groundUV / 3.3), rock);
        `}
        vec3 closeColor = mix(diffuseColor.rgb, vec3(1.), .72) * albedo * (.83 + .36 * groundVariation - .20 * wet);
        ${kind === 'terrain' ? `
          float closeDetail = 1. - smoothstep(32., 104., distance(cameraPosition, groundPoint));
          vec3 broadTint = diffuseColor.rgb * vec3(1.12, 1.26, .94);
          diffuseColor.rgb = mix(broadTint, closeColor, closeDetail);
        ` : 'diffuseColor.rgb = closeColor;'}
      `)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(.16 + .84 * details.a - .25 * wet, .32, 1.);')
      .replace('#include <normal_fragment_maps>', kind === 'stone' ? `
        vec3 relief = (getTangentFrame(-vViewPosition, normal, alongX) * (reliefX.rgb * 2. - 1.)) * weight.x
                    + (getTangentFrame(-vViewPosition, normal, alongY) * (reliefY.rgb * 2. - 1.)) * weight.y
                    + (getTangentFrame(-vViewPosition, normal, alongZ) * (reliefZ.rgb * 2. - 1.)) * weight.z;
        normal = normalize(mix(normal, relief, .82));
      ` : `
        vec3 relief = details.rgb * 2. - 1.;
        relief.xy *= ${kind === 'terrain' ? '.82 * closeDetail' : '.82'};
        normal = normalize(getTangentFrame(-vViewPosition, normal, groundUV) * relief);
      `);
  };
  return material;
}

function scatterStones(scene, layout, nav, stone) {
  const material = new THREE.MeshStandardMaterial({
    map: stone.color, normalMap: stone.detail, roughnessMap: stone.detail,
    normalScale: new THREE.Vector2(.7, .7), vertexColors: true,
  });
  // Roughness shares the normal texture's alpha channel.
  material.onBeforeCompile = shader => {
    shader.fragmentShader = shader.fragmentShader.replace('#include <roughnessmap_fragment>',
      THREE.ShaderChunk.roughnessmap_fragment.replace('texelRoughness.g', 'texelRoughness.a'));
  };
  const geometry = [1, 2].map(detail => {
    const mesh = new THREE.IcosahedronGeometry(1, detail);
    const { position, normal } = mesh.attributes;
    const originalNormal = normal.clone();
    const shade = [];
    for (let i = 0; i < position.count; i++) {
      const x = position.getX(i), y = position.getY(i), z = position.getZ(i);
      const radius = 1 + .17 * Math.sin(3.5 * x + 5.4 * z) * Math.cos(4.7 * y - 2 * z);
      const cap = detail === 2 ? .50 + .24 * x - .16 * z : .72 - .19 * x;
      position.setXYZ(i, x * radius, Math.max(-.56, Math.min(y * radius, cap)), z * radius);
      const value = THREE.MathUtils.lerp(.60, 1, THREE.MathUtils.smoothstep(y, -.2, .48));
      shade.push(value, value, value);
    }
    mesh.computeVertexNormals();
    const face = new THREE.Vector3(), rounded = new THREE.Vector3();
    for (let i = 0; i < normal.count; i++) {
      face.fromBufferAttribute(normal, i).lerp(rounded.fromBufferAttribute(originalNormal, i), .33).normalize();
      normal.setXYZ(i, face.x, face.y, face.z);
    }
    mesh.setAttribute('color', new THREE.Float32BufferAttribute(shade, 3));
    return mesh;
  });
  const points = new Map(layout.places.map(place => [place.id, place.at]));
  const trails = layout.trails.flatMap(trail => {
    const route = trail.map(point => points.get(point) ?? point);
    return route.slice(1).map(([x, z], i) => {
      const [a, b] = route[i];
      return [a, b, x - a, z - b, (x - a) ** 2 + (z - b) ** 2];
    }).filter(segment => segment[4] > 0);
  });
  const [pitchX, pitchZ] = layout.places.find(place => place.id === 'pitch').look;
  const { bridge } = layout;
  let seed = 907;
  const random = () => ((seed = (Math.imul(1664525, seed) + 1013904223) >>> 0) / 4294967296);
  const slope = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
  const transform = new THREE.Object3D();
  const tint = new THREE.Color();
  const cellSize = 3, batchSize = 42;
  for (let left = -117; left < 122; left += batchSize) {
    for (let near = -101; near < 57; near += batchSize) {
      const batches = [[], []];
      for (let col = left; col < left + batchSize; col += cellSize) {
        for (let row = near; row < near + batchSize; row += cellSize) {
          const x = col + cellSize * random(), z = row + cellSize * random();
          const y = terrain(nav, x, z);
          if (y < .12 || !walkable(nav, bridge, x, z)) continue;
          if (((x - pitchX) / 19) ** 2 + ((z - pitchZ) / 26) ** 2 < 1) continue;
          let trailDistance = Infinity;
          for (const [a, b, dx, dz, length] of trails) {
            const t = THREE.MathUtils.clamp(((x - a) * dx + (z - b) * dz) / length, 0, 1);
            trailDistance = Math.min(trailDistance, (x - a - t * dx) ** 2 + (z - b - t * dz) ** 2);
          }
          const atEdge = trailDistance > 1.1 && trailDistance < 8;
          const bank = z > 33 && y < 2.8;
          const wet = bank && y < 1.25;
          const patch = .5 + .27 * Math.sin(.19 * x + .23 * z) + .22 * Math.cos(.32 * x - .16 * z);
          const density = (bank || atEdge ? .44 : .12) + .34 * patch;
          if (random() > density) continue;
          const size = trailDistance < 1.1 ? .09 : (bank ? .47 : .33) * (.56 + .64 * random());
          const count = size < .1 ? 1 : 2 + Math.floor(patch * 4);
          for (let i = 0; i < count; i++) {
            const px = x + (i ? random() - .5 : 0) * 1.4;
            const pz = z + (i ? random() - .5 : 0) * 1.4;
            const ground = terrain(nav, px, pz);
            if (ground < .12 || !walkable(nav, bridge, px, pz) || floorHeight(nav, bridge, px, pz) - ground > .045) continue;
            const radius = size * (i ? .16 + .45 * random() : 1);
            const height = radius * (.61 + .54 * random());
            slope.set(terrain(nav, px - .2, pz) - terrain(nav, px + .2, pz), .4,
              terrain(nav, px, pz - .2) - terrain(nav, px, pz + .2)).normalize();
            transform.quaternion.setFromUnitVectors(up, slope);
            transform.rotateY(random() * Math.PI * 2);
            transform.position.set(px, ground - .07 * radius, pz);
            transform.scale.set(radius, height, radius * (.57 + .46 * random()));
            transform.updateMatrix();
            const value = (.69 + .30 * random()) * (wet ? .92 : 1);
            if (px > -14.8 && px < 22 && pz > -94.2 && pz < -86.65) continue;
            if (px > -59 && px < -23.5 && pz > -76.8 && pz < -69.9) continue;
            batches[Number(radius > .18)].push([transform.matrix.clone(), value]);
          }
        }
      }
      batches.forEach((instances, index) => {
        if (!instances.length) return;
        const rocks = new THREE.InstancedMesh(geometry[index], material, instances.length);
        rocks.name = 'Embedded highland stones';
        rocks.receiveShadow = true;
        rocks.castShadow = index === 1;
        instances.forEach(([matrix, value], i) => {
          rocks.setMatrixAt(i, matrix);
          rocks.setColorAt(i, tint.setRGB(value, value * .98, value * .92));
        });
        rocks.computeBoundingSphere();
        scene.add(rocks);
      });
    }
  }
}
