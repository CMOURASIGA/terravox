import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve(process.cwd(), 'public/assets/forest-v2');
const expected = [
  {
    file: 'explorer.glb',
    minBones: 24,
    animations: [
      'Idle',
      'IdleAlt',
      'Walk',
      'Run',
      'Turn',
      'Jump',
      'Land',
      'Dodge',
      'Interact',
      'AttackBasic',
      'AttackMagic',
      'Hit',
      'Recover',
      'Celebrate',
    ],
  },
  {
    file: 'guardian.glb',
    minBones: 20,
    animations: [
      'Rest',
      'Awaken',
      'Alert',
      'Move',
      'Windup',
      'AttackMelee',
      'AttackMagic',
      'AttackAoE',
      'Defend',
      'Hit',
      'Recover',
      'PhaseChange',
      'Purify',
      'Defeat',
    ],
  },
  {
    file: 'spirit.glb',
    minBones: 8,
    animations: ['Hover', 'Dart', 'Alert', 'Guide', 'Celebrate', 'MagicAssist'],
  },
  { file: 'portal.glb', minBones: 0, animations: [] },
  { file: 'shrine.glb', minBones: 0, animations: ['Idle'] },
  { file: 'spring.glb', minBones: 0, animations: [] },
  { file: 'relic.glb', minBones: 0, animations: ['Idle'] },
  { file: 'environment.glb', minBones: 0, animations: [] },
];

function readGlbJson(filePath) {
  const buf = fs.readFileSync(filePath);
  if (buf.length < 20 || buf.toString('utf8', 0, 4) !== 'glTF') {
    throw new Error(`Not a valid GLB header: ${filePath}`);
  }
  const chunkLen = buf.readUInt32LE(12);
  const chunkType = buf.readUInt32LE(16);
  if (chunkType !== 0x4e4f534a) {
    throw new Error(`Missing JSON chunk in GLB: ${filePath}`);
  }
  return {
    bytes: buf.length,
    json: JSON.parse(buf.toString('utf8', 20, 20 + chunkLen)),
  };
}

let totalTris = 0;
let totalClips = 0;

for (const item of expected) {
  const filePath = path.join(root, item.file);
  if (!fs.existsSync(filePath)) {
    throw new Error(`Missing required V2 GLB: ${item.file}`);
  }
  const { bytes, json } = readGlbJson(filePath);
  const meshes = json.meshes || [];
  let tris = 0;
  for (const m of meshes) {
    for (const p of m.primitives || []) {
      const idxAcc = p.indices !== undefined ? json.accessors[p.indices] : null;
      const posAcc = p.attributes?.POSITION !== undefined ? json.accessors[p.attributes.POSITION] : null;
      tris += idxAcc ? Math.floor(idxAcc.count / 3) : posAcc ? Math.floor(posAcc.count / 3) : 0;
    }
  }
  const skins = json.skins || [];
  const boneCount = skins.reduce((sum, s) => sum + (s.joints?.length || 0), 0);
  if (boneCount < item.minBones) {
    throw new Error(`${item.file}: expected at least ${item.minBones} bones, got ${boneCount}`);
  }

  const animNames = (json.animations || []).map((a) => a.name);
  for (const req of item.animations) {
    if (!animNames.includes(req)) {
      throw new Error(`${item.file}: missing required animation "${req}" (found: ${animNames.join(', ')})`);
    }
  }
  const images = json.images || [];
  const materials = json.materials || [];
  totalTris += tris;
  totalClips += animNames.length;
  console.log(
    `[OK] ${item.file}: ${(bytes / 1024).toFixed(1)} KB | ${tris} tris | ${boneCount} bones | ${materials.length} mats | ${images.length} textures | ${animNames.length} clips`
  );
}

const cc0ManifestPath = path.join(root, 'cc0', 'manifest.json');
if (!fs.existsSync(cc0ManifestPath)) {
  throw new Error('Missing CC0 manifest at public/assets/forest-v2/cc0/manifest.json');
}
console.log(`\nFOREST_V2_ASSETS_PASS (8 core GLBs | ${totalTris} total tris | ${totalClips} animations)`);
