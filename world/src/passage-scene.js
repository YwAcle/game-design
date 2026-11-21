import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { lamps, sections } from '../passage.json';
import { sectionAt } from './passage.mjs';

export async function loadPassage() {
  const {scene: model} = await new GLTFLoader().loadAsync('./passage.glb?v=passage');
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x121a1c);
  scene.fog = new THREE.FogExp2(0x121a1c, .063);
  scene.add(model);
  scene.add(new THREE.HemisphereLight(0xb2cdd1, 0x574139, .95));
  const positions = lamps.map(distance => {
    const [center, floor, width] = sectionAt(sections, distance);
    return new THREE.Vector3(center + width - .73, floor + 1.55, -distance);
  });
  const lights = Array.from({length: 4}, () => new THREE.PointLight(0xffba70, 16, 15));
  scene.add(...lights);
  return {
    scene,
    lightAt(z) {
      // Reuse four lights. The fifth lantern is always outside the light's range.
      const nearest = positions.slice().sort((a, b) => Math.abs(a.z - z) - Math.abs(b.z - z));
      lights.forEach((light, i) => light.position.copy(nearest[i]));
    }
  };
}
