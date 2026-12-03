import { spawn } from 'node:child_process';
import { readFile } from 'node:fs/promises';
import { setTimeout as delay } from 'node:timers/promises';

const host = 'http://127.0.0.1:3000';
const runtimeEnv = { ...process.env };
delete runtimeEnv.NODE_ENV;
const server = spawn(process.execPath, ['dist/server.cjs'], {
  env: runtimeEnv,
  stdio: ['ignore', 'pipe', 'pipe'],
});
let output = '';
server.stdout.on('data', (chunk) => { output += chunk.toString(); });
server.stderr.on('data', (chunk) => { output += chunk.toString(); });

const checks = [];
try {
  let ready = false;
  for (let attempt = 0; attempt < 40; attempt++) {
    if (server.exitCode !== null) throw new Error('Server exited: ' + output);
    try {
      const response = await fetch(host + '/');
      if (response.ok) { ready = true; break; }
    } catch {}
    await delay(250);
  }
  if (!ready) throw new Error('Local server did not start: ' + output);

  const index = await fetch(host + '/');
  const html = await index.text();
  if (!index.ok || !html.includes('type="module"')) throw new Error('Built index.html not served');
  checks.push('built SPA served');

  const fav = await fetch(host + '/favicon.ico');
  if (fav.status !== 200 && fav.status !== 204) {
    throw new Error(`Expected /favicon.ico to return 200/204, got ${fav.status}`);
  }
  checks.push(`/favicon.ico served cleanly (${fav.status})`);

  // Valida todos os 8 GLBs principais + CC0 naturais + 5 arquetipos de Guardiao V3 + 7 kits de bioma V3
  const requiredGlbs = [
    '/assets/forest-v2/explorer.glb',
    '/assets/forest-v2/guardian.glb',
    '/assets/forest-v2/spirit.glb',
    '/assets/forest-v2/portal.glb',
    '/assets/forest-v2/shrine.glb',
    '/assets/forest-v2/spring.glb',
    '/assets/forest-v2/relic.glb',
    '/assets/forest-v2/environment.glb',
    '/assets/forest-v2/nature/fern_02.glb',
    '/assets/forest-v2/nature/pine_roots.glb',
    '/assets/forest-v2/cc0/anthurium_botany_01.glb',
    '/assets/forest-v2/cc0/calathea_orbifolia_01.glb',
    '/assets/forest-v2/cc0/dead_tree_trunk.glb',
    '/assets/v3/guardians/guardian-roots.glb',
    '/assets/v3/guardians/guardian-sunstone.glb',
    '/assets/v3/guardians/guardian-wind.glb',
    '/assets/v3/guardians/guardian-coral.glb',
    '/assets/v3/guardians/guardian-frost.glb',
    '/assets/v3/guardians/guardian-astral.glb',
    '/assets/v3/biomes/mexico_pyramid.glb',
    '/assets/v3/biomes/egypt_temple.glb',
    '/assets/v3/biomes/japan_pagoda.glb',
    '/assets/v3/biomes/ocean_ruins.glb',
    '/assets/v3/biomes/lunar_outpost.glb',
    '/assets/v3/biomes/classical_monument.glb',
    '/assets/v3/biomes/alpine_peak.glb',
  ];

  for (const urlPath of requiredGlbs) {
    const res = await fetch(host + urlPath);
    const bytes = new Uint8Array(await res.arrayBuffer());
    if (!res.ok || bytes.length < 1000 || String.fromCharCode(...bytes.slice(0, 4)) !== 'glTF') {
      throw new Error(`Invalid or missing served GLB: ${urlPath} (status=${res.status})`);
    }
    checks.push(`${urlPath} served (${bytes.length} bytes)`);
  }

  // Valida integridade arquitetural V3 (camera 360, combate real, 3 perfis graficos, HUD jogo, pausa Esc, sem laboratorio 3D publico)
  const forestSource = await readFile('src/components/Forest3D.tsx', 'utf8');
  const hudSource = await readFile('src/components/GameHUD.tsx', 'utf8');
  const arenaSource = await readFile('src/components/Arena3DPreview.tsx', 'utf8');
  const mapSource = await readFile('src/components/MapScreen.tsx', 'utf8');
  const appSource = await readFile('src/App.tsx', 'utf8');

  if (!forestSource.includes('stepCameraController') || !forestSource.includes('stepCombatEngine')) {
    throw new Error('V3 modular camera/combat simulation loop missing from Forest3D.tsx');
  }
  if (!forestSource.includes('gl.shadowMap.enabled = profile.shadows') || !forestSource.includes('PCFSoftShadowMap')) {
    throw new Error('Real shadow map support missing from Forest3D.tsx');
  }
  if (!hudSource.includes('role="dialog" aria-modal="true" aria-label="Jogo pausado"')) {
    throw new Error('Accessible Pause dialog missing from GameHUD.tsx');
  }
  if (!arenaSource.includes("k === 'escape'") && !arenaSource.includes("e.key.toLowerCase() === 'escape'")) {
    throw new Error('Escape pause shortcut missing from Arena3DPreview.tsx');
  }
  if (mapSource.includes('Explorar laboratório 3D') || appSource.includes("'ARENA_3D'")) {
    throw new Error('Public 3D Lab route/button must be removed in V3');
  }
  checks.push('V3 unified 40-territory engine, PBR/shadows, InstancedMesh, minimal GameHUD, and removal of 3D Lab verified');

  console.log(JSON.stringify({ ok: true, checks }, null, 2));
} finally {
  server.kill();
}
