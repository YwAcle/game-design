import * as THREE from 'three';
import { terrain, walkable } from './navigation.mjs';

export function addWoodlands(scene, layout, nav, model, renderer) {
  const names = ['Broad', 'Slender', 'Sapling'];
  const variants = names.map(name => [
    model.getObjectByName(name + '_Bark'), model.getObjectByName(name + '_Needles'),
  ]);
  const material = variants[0][1].material;
  material.map.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  // Keep the shadowed side of each thin spray readable in moonlight.
  material.emissiveMap = material.map;
  material.emissive.setRGB(.09, .12, .09);
  const points = new Map(layout.places.map(p=>[p.id, new THREE.Vector2(...p.at)]));
  const segments = layout.trails.flatMap(trail => {
    const nodes=trail.map(p=>typeof p==='string'?points.get(p):new THREE.Vector2(...p));
    return nodes.slice(1).map((p,i)=>new THREE.Line3(
      new THREE.Vector3(nodes[i].x,0,nodes[i].y),new THREE.Vector3(p.x,0,p.y)
    ));
  });
  const close = new THREE.Vector3(), point = new THREE.Vector3(), transform = new THREE.Object3D();
  let seed = 742;
  const random = () => ((seed = (Math.imul(1664525, seed) + 1013904223) >>> 0) / 4294967296);
  // Keep trails and silhouettes readable by grouping trees along the edge of each valley.
  for (const [cx,cz,rx,rz,count] of [
    [106,-57,25,43,275], [96,3,29,37,210], [57,21,16,28,75],
    [-105,-68,15,26,125], [-103,12,16,34,145], [-31,33,30,9,100],
    [52,-78,17,20,90], [-66,-88,17,12,55],
  ]) {
    const groups = variants.map(() => []);
    for (let i=0;i<count;i++) {
      const theta = random()*Math.PI*2, r = Math.sqrt(random());
      const x = cx+Math.cos(theta)*rx*r, z = cz+Math.sin(theta)*rz*r;
      if (z > 57 || !walkable(nav,layout.bridge,x,z)) continue;
      point.set(x,0,z);
      if (segments.some(line=>line.closestPointToPoint(point,true,close).distanceToSquared(point)<10)) continue;
      if (layout.places.some(p=>Math.hypot(p.look[0]-x,p.look[1]-z)<6.2)) continue;
      const y = terrain(nav,x,z);
      const selector = random();
      const variant = selector < .46 ? 0 : selector < .83 ? 1 : 2;
      const scale = .69 + selector * .23 + random() * .17;
      transform.position.set(x,y,z);
      transform.rotation.y = random() * Math.PI * 2;
      transform.scale.set(scale, scale * (.94 + random() * .15), scale);
      transform.updateMatrix();
      const temperature = random(), value = .76 + random() * .23;
      const color = new THREE.Color().setRGB(value, value, value * (.76 + .24 * temperature));
      groups[variant].push([transform.matrix.clone(), color]);
    }
    groups.forEach((instances, index) => {
      if (!instances.length) return;
      for (const {geometry, material} of variants[index]) {
        const trees = new THREE.InstancedMesh(geometry, material, instances.length);
        trees.name = `Highland fir · ${names[index]}`;
        trees.receiveShadow = true;
        instances.forEach(([matrix, color], i) => {
          trees.setMatrixAt(i, matrix);
          trees.setColorAt(i, color);
        });
        trees.computeBoundingSphere();
        scene.add(trees);
      }
    });
  }
}
