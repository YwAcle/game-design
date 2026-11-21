import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { floorHeight, terrain, walkable, atDoor } from '../src/navigation.mjs';
import { sectionAt, inPassage } from '../src/passage.mjs';

const read = file => JSON.parse(fs.readFileSync(new URL('../' + file, import.meta.url)));
const layout = read('layout.json'), nav = read('navigation.json');
const places = Object.fromEntries(layout.places.map(p => [p.id, p.at]));
const at = point => typeof point === 'string' ? places[point] : point;
const key = point => at(point).join(',');

test('the passage follows the surface scale and has a clear walk from end to end', () => {
  const {sections} = read('passage.json');
  const [a,b] = ['willow','shack'].map(id => layout.places.find(place => place.id === id).door);
  const length = sections.at(-1)[0];
  assert.ok(length >= Math.hypot(b[0] - a[0], b[1] - a[1]));
  assert.deepEqual(sectionAt(sections, 2.5), [.1, -.36, 1.9]);
  for (let distance = 1; distance <= length - 1; distance += .25) {
    const [center, , width] = sectionAt(sections, distance);
    assert.ok(inPassage(sections, center, -distance));
    for (const side of [-1, 1]) {
      assert.ok(inPassage(sections, center + side * .6, -distance));
      assert.equal(inPassage(sections, center + side * (width - .4), -distance), false);
    }
  }
  assert.equal(inPassage(sections, 0, 0), false);
  assert.equal(inPassage(sections, 0, -length), false);
});

test('every landmark joins the same trail network', () => {
  const graph = new Map();
  for (const path of layout.trails) {
    for (let i = 1; i < path.length; i++) {
      const a = key(path[i-1]), b = key(path[i]);
      if (!graph.has(a)) graph.set(a, []);
      if (!graph.has(b)) graph.set(b, []);
      graph.get(a).push(b);graph.get(b).push(a);
    }
  }
  const reached = new Set([key('court')]);
  for (const node of reached) for (const next of graph.get(node)) reached.add(next);
  for (const p of layout.places) assert.ok(reached.has(key(p.id)), p.name);
});
for (const [index,path] of layout.trails.entries()) {
  test('walk trail ' + (index+1) + ' including its entrances', () => {
    for (let i = 1; i < path.length; i++) {
      const a=at(path[i-1]), b=at(path[i]);
      const steps=Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])/.25);
      for (let k=0;k<=steps;k++) {
        const x=a[0]+(b[0]-a[0])*k/steps, z=a[1]+(b[1]-a[1])*k/steps;
        assert.ok(walkable(nav,layout.bridge,x,z),'blocked near '+[x,z].map(v=>v.toFixed(1)));
      }
    }
  });
}
test('bridge crosses above the gorge, lake and walls stop movement', () => {
  assert.ok(floorHeight(nav,layout.bridge,-54,0)>terrain(nav,-54,0)+5);
  for (const point of [[-54,2.5],[0,60],[-30,-13]]) assert.equal(walkable(nav,layout.bridge,...point),false);
});

test('all guided walks follow connected, existing paths', () => {
  const edges = new Set();
  for(const trail of layout.trails) for(let i=1;i<trail.length;i++){
    const a=key(trail[i-1]), b=key(trail[i]);
    edges.add(a+'|'+b);edges.add(b+'|'+a);
  }
  for(const route of layout.routes){
    assert.equal(route.stops.length,route.labels.length);
    assert.equal(route.stops.at(-1),route.end);
    let from=route.start;
    for(const to of route.stops){assert.ok(edges.has(key(from)+'|'+key(to)),route.id);from=to;}
  }
});

test('entry, outward return steps and surveyed stone treads are reachable',()=>{
  for(const p of layout.places.filter(p=>p.rooms)){
    assert.ok(atDoor(p,...p.at),p.id);
    const dx=p.at[0]-p.door[0], dz=p.at[1]-p.door[1], d=Math.hypot(dx,dz);
    assert.ok(walkable(nav,layout.bridge,p.at[0]+dx/d*.7,p.at[1]+dz/d*.7),p.id);
    assert.equal(atDoor(p,p.door[0]+8,p.door[1]),false);
  }
  assert.ok(nav.flights.length>0);
  for(const flight of nav.flights){
    const h=floorHeight(nav,layout.bridge,flight.cx,flight.cz);
    assert.ok(Math.abs(h-flight.profile[10])<.25);
  }
});

test('the kitchen barrel approach is walkable and the casks stop movement', () => {
  const kitchen = layout.places.find(place => place.id === 'kitchen');
  const view = layout.views.find(view => view.id === 'kitchen-door');
  assert.ok(atDoor(kitchen, ...view.at));
  assert.ok(walkable(nav, layout.bridge, ...view.at));
  assert.equal(walkable(nav, layout.bridge, ...kitchen.door), false);
});

test('the secret passage connects two accessible approaches', () => {
  const entrances = layout.places.filter(place => place.passage);
  assert.equal(entrances.length, 2);
  for (const place of entrances) {
    const exit = layout.places.find(candidate => candidate.id === place.passage);
    assert.equal(exit.passage, place.id);
    assert.ok(walkable(nav, layout.bridge, ...exit.at));
    const exitView = layout.views.find(view => view.id === exit.passageExit);
    assert.ok(atDoor(exit, ...exitView.at));
    assert.ok(walkable(nav, layout.bridge, ...exitView.at));
    const direction = place.door.map((v, i) => v - place.at[i]);
    const t = 1 - 2.5 / Math.hypot(...direction);
    const approach = place.at.map((v, i) => v + direction[i] * t);
    assert.ok(atDoor(place, ...approach));
    assert.ok(walkable(nav, layout.bridge, ...approach));
  }
});

test('owlery stairs take the player from the path to the landing and stop at the tower', () => {
  const flight = nav.flights.find(flight => flight.site === 'owlery');
  const point = distance => [
    flight.cx - Math.sin(flight.angle) * distance,
    flight.cz - Math.cos(flight.angle) * distance,
  ];
  for (let i = 0; i < 20; i++) {
    const at = point(flight.length * (i / 20 - .5) + .01);
    assert.ok(walkable(nav, layout.bridge, ...at));
    assert.ok(Math.abs(floorHeight(nav, layout.bridge, ...at) - flight.profile[i]) < .02);
  }
  assert.equal(walkable(nav, layout.bridge, ...point(flight.length / 2 + .2)), false);
});
