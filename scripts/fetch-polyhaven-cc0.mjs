#!/usr/bin/env node
/**
 * Baixa texturas PBR 1K e modelos naturais CC0-1.0 oficiais do Poly Haven
 * para o pipeline artístico V2 do TerraVox (OS-TVX-002).
 *
 * Todos os assets do Poly Haven possuem licença CC0-1.0 (domínio público,
 * redistribuição comercial e offline permitida). O manifesto gerado em
 * `public/assets/forest-v2/cc0/manifest.json` registra origem, autores,
 * licença, versão e arquivos de cada item.
 */
import fs from 'node:fs/promises';
import path from 'node:path';

const HEADERS = { 'User-Agent': 'TerraVox-AssetPipeline/2.0 (+https://github.com/CMOURASIGA/terravox)' };
const ROOT = process.cwd();
const TEX_DIR = path.join(ROOT, 'art', 'v2', 'textures-cc0');
const MOD_DIR = path.join(ROOT, 'art', 'v2', 'models-cc0');
const MANIFEST_PATH = path.join(ROOT, 'public', 'assets', 'forest-v2', 'cc0', 'manifest.json');

const TEXTURES = [
  'bark_brown_01',
  'bark_willow',
  'dark_rock',
  'aerial_grass_rock',
  'brown_mud_leaves_01',
  'brown_leather',
  'cotton_jersey',
];

const MODELS = [
  'jacaranda_tree',
  'island_tree_01',
  'anthurium_botany_01',
  'calathea_orbifolia_01',
  'dead_tree_trunk',
];

async function fetchJson(url) {
  const res = await fetch(url, { headers: HEADERS });
  if (!res.ok) throw new Error(`HTTP ${res.status} for ${url}`);
  return res.json();
}

async function downloadFile(url, dest) {
  await fs.mkdir(path.dirname(dest), { recursive: true });
  try {
    const st = await fs.stat(dest);
    if (st.size > 0) return st.size;
  } catch {}
  const res = await fetch(url, { headers: HEADERS });
  if (!res.ok) throw new Error(`HTTP ${res.status} downloading ${url}`);
  const buf = Buffer.from(await res.arrayBuffer());
  await fs.writeFile(dest, buf);
  return buf.length;
}

async function run() {
  await fs.mkdir(TEX_DIR, { recursive: true });
  await fs.mkdir(MOD_DIR, { recursive: true });
  await fs.mkdir(path.dirname(MANIFEST_PATH), { recursive: true });

  const manifest = {
    provider: 'Poly Haven',
    license: 'CC0-1.0',
    licenseUrl: 'https://polyhaven.com/license',
    fetchedAt: new Date().toISOString(),
    textures: [],
    models: [],
  };

  for (const id of TEXTURES) {
    const info = await fetchJson(`https://api.polyhaven.com/info/${id}`);
    const files = await fetchJson(`https://api.polyhaven.com/files/${id}`);
    const dir = path.join(TEX_DIR, id);
    const downloaded = {};

    for (const mapKey of ['Diffuse', 'nor_gl', 'Rough', 'arm']) {
      const slot = files[mapKey]?.['1k'];
      if (!slot) continue;
      const fmt = slot.jpg ? 'jpg' : slot.png ? 'png' : null;
      if (!fmt) continue;
      const entry = slot[fmt];
      const outPath = path.join(dir, `${id}_${mapKey}_1k.${fmt}`);
      const bytes = await downloadFile(entry.url, outPath);
      downloaded[mapKey] = {
        path: path.relative(ROOT, outPath),
        bytes,
        md5: entry.md5,
      };
    }

    manifest.textures.push({
      id,
      name: info.name || id,
      authors: Object.keys(info.authors || {}),
      license: 'CC0-1.0',
      source: `https://polyhaven.com/a/${id}`,
      files: downloaded,
    });
    console.log(`[TEX] ${id}: ${Object.keys(downloaded).join(', ')}`);
  }

  for (const id of MODELS) {
    const info = await fetchJson(`https://api.polyhaven.com/info/${id}`);
    const files = await fetchJson(`https://api.polyhaven.com/files/${id}`);
    const gltfSlot = files.gltf?.['1k']?.gltf;
    if (!gltfSlot) {
      console.warn(`[MOD] ${id}: no 1k gltf slot, skipping`);
      continue;
    }
    const dir = path.join(MOD_DIR, id);
    const gltfPath = path.join(dir, `${id}_1k.gltf`);
    let totalBytes = await downloadFile(gltfSlot.url, gltfPath);
    const includes = gltfSlot.include || {};
    for (const [rel, inc] of Object.entries(includes)) {
      const incPath = path.join(dir, rel);
      totalBytes += await downloadFile(inc.url, incPath);
    }

    manifest.models.push({
      id,
      name: info.name || id,
      authors: Object.keys(info.authors || {}),
      license: 'CC0-1.0',
      source: `https://polyhaven.com/a/${id}`,
      gltfPath: path.relative(ROOT, gltfPath),
      totalBytes,
    });
    console.log(`[MOD] ${id}: ${(totalBytes / 1024).toFixed(0)} KB`);
  }

  await fs.writeFile(MANIFEST_PATH, JSON.stringify(manifest, null, 2) + '\n');
  console.log(`\nManifest written to ${path.relative(ROOT, MANIFEST_PATH)}`);
}

run().catch((err) => {
  console.error(err);
  process.exit(1);
});
