import test from 'node:test';
import assert from 'node:assert/strict';
import {T, read, glb, decode, readClip, sample, frameCamera, B, curve} from './authoring/posed_court.mjs';

const original = 'assets/visual/e03_court.glb';
const expanded = 'assets/visual/e03_court_entry.glb';
const records = JSON.parse(read('art/units/E03.json')).shots;
const scope = Object.keys(records).filter(k => k.startsWith('E03.S01.')).sort();
const annex = n => /^e03_entry_(?:west|east)_(?:wing|joinery)$/.test(n);
const bin = x => {const r = read(x); return r.subarray(28 + r.readUInt32LE(12));};

function meshes(set, pick = () => true) {
  const r = [];
  set.updateMatrixWorld(true);
  set.traverse(o => {
    if (!o.isMesh || !pick(o)) return;
    o.geometry.computeBoundingBox();
    r.push([o, o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld)]);
  });
  return r;
}
const newNodes = new Set(glb(expanded).nodes.filter(n => annex(n.name)).map(n => n.name));
function isAnnex(o) { for (let p = o; p; p = p.parent) if (newNodes.has(p.name)) return true; return false; }
const oldStage = await decode(original), newStage = await decode(expanded);
const older = meshes(oldStage), newer = meshes(newStage), addition = newer.filter(([o]) => isAnnex(o));
const cam = new T.PerspectiveCamera(42, 16 / 9, .045, 110);
const ray = new T.Raycaster(), point = new T.Vector2(), hit = new T.Vector3();
function hits(list) {
  for (const [o, box] of list) {
    if (ray.ray.intersectBox(box, hit) && ray.intersectObject(o, false).length) return true;
  }
  return false;
}
const clips = scope.map(k => readClip(JSON.parse(read(records[k].clip)), curve));

test('add static civil annexes to exactly six court positions, with no change to the original GLB', () => {
  const old = glb(original), next = glb(expanded);
  assert.deepEqual(scope, ['01', '02', '03', '04', '05', '06'].map(n => `E03.S01.P${n}`));
  assert.ok(scope.every(k => records[k].model === expanded));
  assert.equal(Object.values(records).filter(v => v.model === original).length, 0);
  assert.equal(Object.values(records).filter(v => v.model === expanded).length, 29);
  assert.deepEqual(next.nodes.slice(old.nodes.length).map(x => x.name).sort(), [
    'e03_entry_east_joinery', 'e03_entry_east_wing', 'e03_entry_west_joinery', 'e03_entry_west_wing',
  ]);
  for (const key of ['nodes', 'meshes', 'materials', 'accessors', 'bufferViews', 'images', 'textures'])
    assert.deepEqual(next[key].slice(0, old[key].length), old[key], key);
  assert.deepEqual(next.scenes[0].nodes.slice(0, old.scenes[0].nodes.length), old.scenes[0].nodes);
  assert.deepEqual(bin(expanded).subarray(0, bin(original).length), bin(original));
  for (const k of scope) assert.ok(glb(records[k].dressing.model).nodes.every(n => !newNodes.has(n.name)), k);
  assert.ok(addition.length > 10, 'relief, recesses and real roofing, not an image layer');
  for (const [, volume] of addition) {
    assert.ok(volume.min.x > 10.65 || volume.max.x < -10.65, 'no annex inside central blocking');
    assert.ok(volume.max.y <= 4.71, 'annex roof below the original main eave');
  }
});

test('both actual moving lenses have physical backing, including the reported open edge', () => {
  const grid = [];
  for (let i = 0; i < 11; i++) for (let j = 0; j < 7; j++) grid.push([.985 * (2 * i / 10 - 1), .985 * (2 * j / 6 - 1)]);
  let earlier = 0, sampled = 0;
  for (const aspect of [4 / 3, 16 / 9, 2.4]) {
    cam.aspect = aspect;
    for (const c of clips) {
      const n = Math.ceil(c.duration / .125);
      for (let i = 0; i <= n; i++) {
        const t = c.duration * i / n;
        frameCamera(cam, c, t, T, B); cam.updateMatrixWorld(true);
        ray.near = cam.near; ray.far = cam.far;
        for (const [u, v] of grid) {
          ray.setFromCamera(point.set(u, v), cam);
          if (!hits(older)) { earlier++; assert.ok(hits(addition), `${aspect}, ${t}s, ${u}/${v}`); }
          sampled++;
        }
      }
    }
  }
  assert.ok(sampled > 150000 && earlier > 6000, {sampled, earlier});
  cam.aspect = 16 / 9;
  frameCamera(cam, clips[1], 1.927, T, B); cam.updateMatrixWorld(true);
  const miss = list => grid.reduce((n, [u, v]) => {
    ray.setFromCamera(point.set(u, v), cam); return n + !hits(list);
  }, 0);
  assert.equal(miss(older), 12, 'original opens into the uniform backdrop');
  assert.equal(miss(newer), 0);
});

test('the existing courtyard key light remains unobstructed in performers’ occupied zone', () => {
  // Match stage.mjs's exterior directional source vector. Probe below the
  // body as well as footwear so the new wing cannot shadow existing blocking.
  const sun = B(-5.8, -4.02, 5.04).normalize();
  ray.near = .045; ray.far = 23;
  for (const clip of clips) for (let t = 0; t <= clip.duration; t += .125)
    for (const a of clip.actors.values()) {
      const [x, y] = sample(a.root, t);
      assert.ok(Math.abs(x) < 6);
      for (const dx of [-.3, .3]) {
        ray.set(B(x + dx, y, 0), sun);
        assert.ok(!hits(addition), `${t}s: new architecture shadows existing marks`);
      }
    }
});
