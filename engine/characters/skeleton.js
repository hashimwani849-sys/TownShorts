// Data-driven skeleton: loads a rig definition (assets/models/rigs/<name>/rig.json + one geometry json per part) and builds the Object3D hierarchy.
// Only R15 exists now; add another definition by registering it in SKELETONS (same json shape, see docs/R15.md).
//
// Conventions
//  * The json is in the Roblox frame (+Y up, character front = -Z, character right = +X). Everything is converted ONCE here to the engine frame
//    (front = +Z) by the half turn about Y   D = diag(-1, 1, -1):   p' = (-x, y, -z),   q' = (-qx, qy, -qz, qw).   A half turn is a proper rotation,
//    so triangle winding and handedness are unchanged. Engine side: the character's right hand is at -X (like the legacy rig's `armL`).
//  * Motor6D semantics: child = parent * C0 * rot * C1^-1.  Here   pivot(joint) = Object3D child of the parent part node at C0.p;  pivot.quaternion = rot
//    (the joint rotation, relative to the rest pose, expressed in the PARENT PART frame: zero = rest pose, same handedness as the legacy rig, so
//    rotation.x < 0 swings an arm forward);  child part node = child of the pivot, quaternion restQ = C0.q * C1.q^-1, position -restQ * C1.p.
//  * Each part node sits at the part's origin (its mesh is centred there), so `parts[name].node` is the right parent for anything that
//    follows that part, and `attach[name]` Object3Ds sit at the Attachment CFrames of the rig.
import * as THREE from 'three';

export const SKELETONS = { r15: { url: '/assets/models/rigs/r15/', rig: null, geo: {} } };

const Q = (q) => new THREE.Quaternion(-q[0], q[1], -q[2], q[3]); // roblox quaternion -> engine
const P = (p) => new THREE.Vector3(-p[0], p[1], -p[2]); // roblox position -> engine

function proceduralR15Rig() {
  const IQ = [0, 0, 0, 1];
  const cf = (p, q = IQ) => ({ p, q });
  const parts = [
    { name: 'HumanoidRootPart', size: [2, 2, 1], cf: cf([0, 0, 0]) },
    { name: 'LowerTorso', size: [1.991, 0.401, 1.004], cf: cf([0, -0.8, 0]), mesh: 'LowerTorso.json' },
    { name: 'UpperTorso', size: [1.943, 1.698, 1.004], cf: cf([0, 0.25, 0]), mesh: 'UpperTorso.json' },
    { name: 'Head', size: [1.159, 1.182, 1.161], cf: cf([0, 1.674, 0]), mesh: 'Head.json' },
    { name: 'RightUpperArm', size: [1.001, 1.242, 1.002], cf: cf([1.472, 0.428, 0]), mesh: 'RightUpperArm.json' },
    { name: 'LeftUpperArm', size: [1.001, 1.242, 1.002], cf: cf([-1.472, 0.428, 0]), mesh: 'LeftUpperArm.json' },
    { name: 'RightLowerArm', size: [1.001, 1.118, 1.002], cf: cf([1.472, -0.202, 0]), mesh: 'RightLowerArm.json' },
    { name: 'LeftLowerArm', size: [1.001, 1.118, 1.002], cf: cf([-1.472, -0.202, 0]), mesh: 'LeftLowerArm.json' },
    { name: 'RightHand', size: [0.984, 0.316, 1.028], cf: cf([1.472, -0.865, 0]), mesh: 'RightHand.json' },
    { name: 'LeftHand', size: [0.984, 0.316, 1.028], cf: cf([-1.472, -0.865, 0]), mesh: 'LeftHand.json' },
    { name: 'RightUpperLeg', size: [0.993, 1.363, 0.973], cf: cf([0.498, -1.471, 0]), mesh: 'RightUpperLeg.json' },
    { name: 'LeftUpperLeg', size: [0.993, 1.363, 0.973], cf: cf([-0.498, -1.471, 0]), mesh: 'LeftUpperLeg.json' },
    { name: 'RightLowerLeg', size: [0.993, 1.301, 0.973], cf: cf([0.498, -2.334, 0]), mesh: 'RightLowerLeg.json' },
    { name: 'LeftLowerLeg', size: [0.993, 1.301, 0.973], cf: cf([-0.498, -2.334, 0]), mesh: 'LeftLowerLeg.json' },
    { name: 'RightFoot', size: [1.009, 0.312, 1.001], cf: cf([0.498, -3.036, 0]), mesh: 'RightFoot.json' },
    { name: 'LeftFoot', size: [1.009, 0.312, 1.001], cf: cf([-0.498, -3.036, 0]), mesh: 'LeftFoot.json' },
  ];
  const joints = [
    { name: 'Root', parent: 'HumanoidRootPart', child: 'LowerTorso', c0: cf([0, -1.0, 0]), c1: cf([0, -0.2, 0]) },
    { name: 'Waist', parent: 'LowerTorso', child: 'UpperTorso', c0: cf([0, 0.2, 0]), c1: cf([0, -0.849, 0]) },
    { name: 'Neck', parent: 'UpperTorso', child: 'Head', c0: cf([0, 0.849, 0]), c1: cf([0, -0.576, 0]) },
    { name: 'RightShoulder', parent: 'UpperTorso', child: 'RightUpperArm', c0: cf([0.972, 0.598, 0]), c1: cf([-0.501, 0.419, 0]) },
    { name: 'LeftShoulder', parent: 'UpperTorso', child: 'LeftUpperArm', c0: cf([-0.972, 0.598, 0]), c1: cf([0.501, 0.419, 0]) },
    { name: 'RightElbow', parent: 'RightUpperArm', child: 'RightLowerArm', c0: cf([0, -0.355, 0]), c1: cf([0, 0.275, 0]) },
    { name: 'LeftElbow', parent: 'LeftUpperArm', child: 'LeftLowerArm', c0: cf([0, -0.355, 0]), c1: cf([0, 0.275, 0]) },
    { name: 'RightWrist', parent: 'RightLowerArm', child: 'RightHand', c0: cf([0, -0.532, 0]), c1: cf([0, 0.132, 0]) },
    { name: 'LeftWrist', parent: 'LeftLowerArm', child: 'LeftHand', c0: cf([0, -0.532, 0]), c1: cf([0, 0.132, 0]) },
    { name: 'RightHip', parent: 'LowerTorso', child: 'RightUpperLeg', c0: cf([0.498, -0.2, 0]), c1: cf([0, 0.471, 0]) },
    { name: 'LeftHip', parent: 'LowerTorso', child: 'LeftUpperLeg', c0: cf([-0.498, -0.2, 0]), c1: cf([0, 0.471, 0]) },
    { name: 'RightKnee', parent: 'RightUpperLeg', child: 'RightLowerLeg', c0: cf([0, -0.449, 0]), c1: cf([0, 0.413, 0]) },
    { name: 'LeftKnee', parent: 'LeftUpperLeg', child: 'LeftLowerLeg', c0: cf([0, -0.449, 0]), c1: cf([0, 0.413, 0]) },
    { name: 'RightAnkle', parent: 'RightLowerLeg', child: 'RightFoot', c0: cf([0, -0.597, 0]), c1: cf([0, 0.106, 0]) },
    { name: 'LeftAnkle', parent: 'LeftLowerLeg', child: 'LeftFoot', c0: cf([0, -0.597, 0]), c1: cf([0, 0.106, 0]) },
  ];
  const gripQ = [-0.707107, 0, 0, 0.707107];
  const attachments = {
    HumanoidRootPart: { RootAttachment: cf([0, 0, 0]) },
    LowerTorso: { WaistCenterAttachment: cf([0, -0.2, 0]), WaistFrontAttachment: cf([0, -0.2, -0.502]), WaistBackAttachment: cf([0, -0.2, 0.502]) },
    UpperTorso: { BodyFrontAttachment: cf([0, -0.212, -0.502]), BodyBackAttachment: cf([0, -0.212, 0.502]), LeftCollarAttachment: cf([-0.972, 0.849, 0]), RightCollarAttachment: cf([0.972, 0.849, 0]), NeckAttachment: cf([0, 0.849, 0]) },
    Head: { HatAttachment: cf([0, 0.59, 0]), HairAttachment: cf([0, 0.59, 0]), FaceFrontAttachment: cf([0, 0, -0.581]), FaceCenterAttachment: cf([0, -0.092, 0]) },
    LeftUpperArm: { LeftShoulderAttachment: cf([0, 0.621, 0]) },
    RightUpperArm: { RightShoulderAttachment: cf([0, 0.621, 0]) },
    LeftHand: { LeftGripAttachment: cf([0, -0.158, 0], gripQ) },
    RightHand: { RightGripAttachment: cf([0, -0.158, 0], gripQ) },
    LeftFoot: { LeftFootAttachment: cf([-0.018, -0.16, -0.05]) },
    RightFoot: { RightFootAttachment: cf([0.018, -0.16, -0.05]) },
  };
  return { name: 'r15', hipHeight: 2.192, height: 5.458, soleY: -3.192, order: parts.map((p) => p.name), parts, joints, attachments };
}

export async function loadSkeleton(name = 'r15') {
  const S = SKELETONS[name];
  if (!S) throw new Error('unknown skeleton ' + name);
  if (S.rig) return S;
  let rig = null;
  try {
    const res = await fetch(S.url + 'rig.json');
    if (res.ok) rig = await res.json();
  } catch {}
  if (!rig) {
    rig = proceduralR15Rig();
    for (const p of rig.parts) {
      if (!p.mesh) continue;
      const [sx, sy, sz] = p.size;
      const g = p.name === 'Head' ? new THREE.CylinderGeometry(sx * 0.5, sx * 0.5, sy, 24, 1) : new THREE.BoxGeometry(sx, sy, sz);
      g.computeBoundingBox();
      g.computeBoundingSphere();
      S.geo[p.name] = g;
    }
    S.rig = rig;
    S.byName = Object.fromEntries(rig.parts.map((p) => [p.name, p]));
    S.jointByName = Object.fromEntries(rig.joints.map((j) => [j.name, j]));
    return S;
  }
  await Promise.all(
    rig.parts
      .filter((p) => p.mesh)
      .map(async (p) => {
        const d = await (await fetch(S.url + p.mesh)).json(),
          g = new THREE.BufferGeometry(),
          n = d.p.length / 3,
          pos = new Float32Array(n * 3),
          nor = new Float32Array(n * 3);
        for (let i = 0; i < n; i++) {
          pos[i * 3] = -d.p[i * 3];
          pos[i * 3 + 1] = d.p[i * 3 + 1];
          pos[i * 3 + 2] = -d.p[i * 3 + 2];
          nor[i * 3] = -d.n[i * 3];
          nor[i * 3 + 1] = d.n[i * 3 + 1];
          nor[i * 3 + 2] = -d.n[i * 3 + 2];
        }
        g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
        g.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
        g.setAttribute('uv', new THREE.Float32BufferAttribute(d.uv, 2));
        g.setIndex(d.i);
        g.computeBoundingBox();
        g.computeBoundingSphere();
        S.geo[p.name] = g;
      }),
  );
  S.rig = rig;
  S.byName = Object.fromEntries(rig.parts.map((p) => [p.name, p]));
  S.jointByName = Object.fromEntries(rig.joints.map((j) => [j.name, j]));
  return S;
}
export function getSkeleton(name = 'r15') {
  const S = SKELETONS[name];
  if (!S || !S.rig) throw new Error(`skeleton "${name}" not loaded (await loadSkeleton)`);
  return S;
}

// Builds one instance. makeMaterial(partName) -> THREE.Material (one per part, the caller decides sharing); parts without a mesh (HumanoidRootPart) get no Mesh.
// Returns { hrp, parts: {name: {node, mesh}}, joints: {name: pivot}, attach: {name: Object3D}, rest: {height, soleY, hipY, rootHeight} }.
// `hrp` is positioned so the soles are at y = 0 when it is added to a group sitting on the floor.
export function buildSkeleton(name, makeMaterial) {
  const S = getSkeleton(name),
    rig = S.rig,
    parts = {},
    joints = {},
    attach = {};
  for (const p of rig.parts) {
    const node = new THREE.Object3D();
    node.name = p.name;
    let mesh = null;
    if (p.mesh) {
      mesh = new THREE.Mesh(S.geo[p.name], makeMaterial(p.name));
      mesh.name = p.name + 'Mesh';
      mesh.castShadow = mesh.receiveShadow = true;
      node.add(mesh);
    }
    parts[p.name] = { node, mesh, size: p.size };
    for (const [an, c] of Object.entries(rig.attachments[p.name] || {})) {
      if (an.endsWith('RigAttachment')) continue; // joint anchors: they ARE the joint pivots
      const o = new THREE.Object3D();
      o.name = an;
      o.position.copy(P(c.p));
      o.quaternion.copy(Q(c.q));
      node.add(o);
      attach[an] = o;
      if (an.endsWith('Attachment')) attach[an.slice(0, -10)] = o; // RightGripAttachment and RightGrip are the same Object3D
    }
  }
  for (const j of rig.joints) {
    const pivot = new THREE.Object3D();
    pivot.name = j.name;
    pivot.position.copy(P(j.c0.p));
    parts[j.parent].node.add(pivot);
    joints[j.name] = pivot;
    const c1q = Q(j.c1.q),
      restQ = Q(j.c0.q).multiply(c1q.clone().invert()),
      c = parts[j.child].node;
    c.quaternion.copy(restQ);
    c.position.copy(P(j.c1.p).applyQuaternion(restQ).negate());
    pivot.add(c);
  }
  const hrp = parts[rig.order[0]].node;
  hrp.position.y = -rig.soleY; // soles on the floor
  return {
    hrp,
    parts,
    joints,
    attach,
    rest: { height: rig.height, soleY: rig.soleY, hipY: rig.hipHeight, rootHeight: -rig.soleY },
  };
}

// joint rotation [x, y, z] radians, three.js Euler 'XYZ', relative to the rest pose (zero = rest).
export function setJoint(sk, name, r) {
  const j = sk.joints[name];
  if (j) j.rotation.set(r[0], r[1], r[2]);
}
