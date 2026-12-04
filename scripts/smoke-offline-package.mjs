import { spawn } from 'node:child_process';
import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { setTimeout as sleep } from 'node:timers/promises';

const directory = resolve(process.argv[2] ?? 'offline-preview');
for (const file of ['dist/server.cjs', 'dist/index.html', 'VERSAO.txt', 'INICIAR_TERRAVOX.cmd', 'node_modules/express/package.json']) {
  if (!existsSync(resolve(directory, file))) throw new Error('Missing offline package file: ' + file);
}
const version = readFileSync(resolve(directory, 'VERSAO.txt'), 'utf8');
if (!version.includes('Commit:') || !/^Branch: .+$/m.test(version)) {
  throw new Error('Invalid package version manifest');
}
const server = spawn(process.execPath, ['dist/server.cjs'], {
  cwd: directory,
  env: { ...process.env, NODE_ENV: 'production' },
  stdio: ['ignore', 'pipe', 'pipe'],
  windowsHide: true,
});
let logs = '';
server.stdout.on('data', chunk => { logs += chunk; });
server.stderr.on('data', chunk => { logs += chunk; });
try {
  let started = false;
  for (let attempt = 0; attempt < 50; attempt++) {
    if (server.exitCode !== null) throw new Error('Offline server exited: ' + logs);
    try {
      const response = await fetch('http://127.0.0.1:3000/');
      const html = await response.text();
      if (response.ok && html.includes('type="module"')) { started = true; break; }
    } catch {}
    await sleep(250);
  }
  if (!started) throw new Error('Offline server did not serve the SPA: ' + logs);
  const fav = await fetch('http://127.0.0.1:3000/favicon.ico');
  if (fav.status !== 200 && fav.status !== 204) {
    throw new Error('Bundled offline favicon failed: ' + fav.status);
  }
  for (const path of [
    '/assets/forest-v2/environment.glb',
    '/assets/forest-v2/portal.glb',
    '/assets/forest-v2/explorer.glb',
    '/assets/forest-v2/spirit.glb',
    '/assets/forest-v2/guardian.glb',
    '/assets/forest-v2/shrine.glb',
    '/assets/forest-v2/spring.glb',
    '/assets/forest-v2/relic.glb',
    '/assets/forest-v2/nature/fern_02.glb',
    '/assets/forest-v2/nature/cc0_island_tree.glb',
    '/assets/forest-v2/nature/cc0_jacaranda_tree.glb',
    '/assets/forest-v2/nature/cc0_cliff_01.glb',
    '/assets/forest-v2/nature/cc0_cliff_02.glb',
    '/assets/forest-v2/nature/cc0_moss_rock.glb',
    '/assets/forest-v2/nature/cc0_shrub.glb',
    '/assets/forest-v2/nature/cc0_grass_tuft.glb',
    '/assets/forest-v2/nature/cc0_pachira.glb',
    '/assets/forest-v2/cc0/anthurium_botany_01.glb',
    '/assets/forest-v2/cc0/calathea_orbifolia_01.glb',
    '/assets/forest-v2/cc0/dead_tree_trunk.glb',
    '/assets/v3/guardians/guardian-sunstone.glb',
    '/assets/v3/guardians/guardian-sphinx.glb',
    '/assets/v3/guardians/guardian-wind.glb',
    '/assets/v3/guardians/guardian-coral.glb',
    '/assets/v3/guardians/guardian-frost.glb',
    '/assets/v3/guardians/guardian-astral.glb',
    '/assets/v3/guardians/guardian-lion.glb',
    '/assets/v3/guardians/guardian-dragon.glb',
    '/assets/v3/guardians/guardian-naga.glb',
    '/assets/v3/guardians/guardian-citadel.glb',
    '/assets/v3/guardians/guardian-monolith.glb',
    '/assets/v3/guardians/guardian-magma.glb',
    '/assets/v3/guardians/guardian-phoenix.glb',
    '/assets/v3/guardians/guardian-turtle.glb',
    '/assets/v3/guardians/guardian-archon.glb',
    '/assets/v3/biomes/mexico_terrain.glb',
    '/assets/v3/biomes/mexico_pyramid.glb',
    '/assets/v3/biomes/mexico_agave.glb',
    '/assets/v3/biomes/egypt_terrain.glb',
    '/assets/v3/biomes/egypt_temple.glb',
    '/assets/v3/biomes/egypt_palm.glb',
    '/assets/v3/biomes/cc0_desert_rock.glb',
    '/assets/v3/biomes/japan_terrain.glb',
    '/assets/v3/biomes/japan_pagoda.glb',
    '/assets/v3/biomes/japan_maple_crimson.glb',
    '/assets/v3/biomes/japan_maple_gold.glb',
    '/assets/v3/biomes/japan_cedar.glb',
    '/assets/v3/biomes/ocean_ruins.glb',
    '/assets/v3/biomes/lunar_outpost.glb',
    '/assets/v3/biomes/classical_monument.glb',
    '/assets/v3/biomes/alpine_peak.glb',
    '/assets/v3/biomes/savanna_monolith.glb',
    '/assets/v3/biomes/india_lotus_temple.glb',
    '/assets/v3/biomes/china_great_wall.glb',
    '/assets/v3/biomes/morocco_kasbah.glb',
    '/assets/v3/biomes/peru_machu_terrace.glb',
    '/assets/v3/biomes/nordic_fjord_hall.glb',
    '/assets/v3/biomes/thailand_wat_temple.glb',
    '/assets/v3/biomes/l25_pine_tree.glb',
    '/assets/v3/biomes/l25_snow_pine.glb',
    '/assets/v3/biomes/l25_baobab_tree.glb',
    '/assets/v3/biomes/l25_cypress_tree.glb',
    '/assets/v3/biomes/l25_coral_cluster.glb',
    '/assets/v3/biomes/l25_kelp_frond.glb',
    '/assets/v3/biomes/l25_ice_spire.glb',
    '/assets/v3/biomes/l25_lunar_rock.glb',
    '/assets/v3/biomes/l25_red_mesa_rock.glb',
    '/assets/v3/biomes/usa_innovation_plaza.glb',
    '/assets/v3/biomes/france_louvre_chateau.glb',
    '/assets/v3/biomes/volcano_caldera_shrine.glb',
    '/assets/v3/biomes/scottish_highland_castle.glb',
    '/assets/v3/biomes/dutch_windmill_canal.glb',
    '/assets/v3/biomes/portugal_caravel_harbor.glb',
    '/assets/v3/biomes/antarctica_ice_station.glb',
    '/assets/v3/biomes/final_temple_of_knowledge.glb',
  ]) {
    const response = await fetch('http://127.0.0.1:3000' + path);
    const bytes = new Uint8Array(await response.arrayBuffer());
    if (!response.ok || bytes.length < 1000 || String.fromCharCode(...bytes.slice(0, 4)) !== 'glTF') {
      throw new Error('Bundled offline asset unavailable: ' + path);
    }
  }
  console.log(JSON.stringify({ ok: true, platform: process.platform, version: version.trim(), checks: ['offline server boots', 'built SPA served', 'favicon 204 clean', '75 V2+V3+Phase1B+Phase2(L1-L10) CC0 GLB assets served'] }, null, 2));
} finally {
  server.kill();
}
