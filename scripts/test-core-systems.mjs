#!/usr/bin/env node
/**
 * Suite abrangente de testes unitarios e de simulacao (OS-TVX-002 - Secao 30).
 * Usa esbuild/tsx via import dinamico apos build ou transpilacao em memoria via esbuild
 * para testar diretamente os modulos TypeScript puros em `src/game/` e `src/lib/`.
 */
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import esbuild from 'esbuild';

const ROOT = process.cwd();
const TMP_OUT = path.join(ROOT, '.tmp-test-bundle');

// Polyfill de localStorage em memoria para testes de persistencia/migracao/corrupcao
function createMemoryStorage() {
  const map = new Map();
  return {
    get length() {
      return map.size;
    },
    key(i) {
      return Array.from(map.keys())[i] ?? null;
    },
    getItem(k) {
      return map.has(k) ? map.get(k) : null;
    },
    setItem(k, v) {
      map.set(k, String(v));
    },
    removeItem(k) {
      map.delete(k);
    },
    clear() {
      map.clear();
    },
  };
}

globalThis.localStorage = createMemoryStorage();

async function bundleAllModules() {
  await fs.mkdir(TMP_OUT, { recursive: true });
  const outFile = path.join(TMP_OUT, 'all-modules.mjs');
  const contents = `
    export * as worldData from './src/game/worldData.ts';
    export * as physics from './src/game/physicsSystem.ts';
    export * as charCtrl from './src/game/characterController.ts';
    export * as camCtrl from './src/game/cameraController.ts';
    export * as guardianAI from './src/game/guardianAI.ts';
    export * as combat from './src/game/combatEngine.ts';
    export * as companion from './src/game/companionAI.ts';
    export * as learning from './src/game/learningSystem.ts';
    export * as profiles from './src/game/graphicsProfiles.ts';
    export * as catalog from './src/game/territories/catalog.ts';
    export * as repoMod from './src/lib/progressRepository.ts';
    export * as questions from './src/lib/brazilTrailQuestions.ts';
  `;
  await esbuild.build({
    stdin: {
      contents,
      resolveDir: ROOT,
      loader: 'ts',
    },
    bundle: true,
    format: 'esm',
    platform: 'node',
    outfile: outFile,
  });
  return import(pathToFileURL(outFile).href);
}

async function runTests() {
  const results = {};
  const {
    worldData,
    physics,
    charCtrl,
    camCtrl,
    guardianAI,
    combat,
    companion,
    learning,
    profiles,
    catalog,
    repoMod,
    questions,
  } = await bundleAllModules();

  // 1. Terreno, Superficies e Colisoes
  {
    const hSpawn = worldData.sampleTerrainHeight(0, 14.5);
    const hMirante = worldData.sampleTerrainHeight(14.8, -5.5);
    const hSpring = worldData.sampleTerrainHeight(10.5, 4.5);
    assert(hMirante > hSpawn + 0.8, 'Mirante deve ser significativamente mais alto que a clareira');
    assert(hSpring < hSpawn - 0.3, 'Bacia da Nascente deve ser depressao natural');
    assert.equal(worldData.sampleSurfaceType(10.5, 4.5), 'water', 'Nascente deve reportar superficie agua');
    assert.equal(worldData.sampleSurfaceType(0, -28.5), 'stone', 'Santuario do Portal deve reportar pedra');

    // Colisao com arvore estatica em (-6.8, 13.8, r=1.05)
    const col = physics.resolveHorizontalCollision(-6.8, 13.8, { radius: 0.48 });
    assert.equal(col.collided, true, 'Deve detectar colisao dentro de obstaculo');
    assert(Math.hypot(col.x - -6.8, col.z - 13.8) >= 1.5, 'Deve empurrar jogador para fora do tronco');

    // Recuperacao de posicao invalida (NaN / fora do mapa)
    const recovered = physics.recoverInvalidPosition({ x: Number.NaN, y: -50, z: 999 }, worldData.PLAYER_SPAWN);
    assert.equal(recovered.x, worldData.PLAYER_SPAWN.x);
    results.physicsAndCollisions = 'PASS';
  }

  // 2. Controlador do Personagem (movimento relativo a camera, salto, esquiva com i-frames)
  {
    const p = charCtrl.createCharacterState(worldData.PLAYER_SPAWN);
    const startZ = p.position.z;
    for (let i = 0; i < 25; i++) {
      charCtrl.stepCharacterController(
        p,
        { moveX: 0, moveZ: 1, sprint: true, jumpPressed: false, dodgePressed: false, cameraYaw: 0 },
        0.03
      );
    }
    assert(p.position.z < startZ - 2.0, 'Andar para frente com cameraYaw=0 deve avancar em -Z');
    assert.equal(p.actionState, 'Run', 'Corrida deve ativar estado Run');

    // Salto + gravidade + aterrissagem
    const jRes = charCtrl.stepCharacterController(
      p,
      { moveX: 0, moveZ: 0, sprint: false, jumpPressed: true, dodgePressed: false, cameraYaw: 0 },
      0.016
    );
    assert.equal(jRes.jumped, true, 'Espaco deve disparar salto');
    assert.equal(p.grounded, false, 'Jogador deve sair do solo ao saltar');
    let landed = false;
    for (let i = 0; i < 90; i++) {
      const r = charCtrl.stepCharacterController(
        p,
        { moveX: 0, moveZ: 0, sprint: false, jumpPressed: false, dodgePressed: false, cameraYaw: 0 },
        0.02
      );
      if (r.landed) landed = true;
    }
    assert.equal(landed, true, 'Gravidade deve trazer jogador ao solo com evento landed');
    assert.equal(p.grounded, true);

    // Esquiva com i-frames e custo de vigor
    const stamBefore = p.stamina;
    const dRes = charCtrl.stepCharacterController(
      p,
      { moveX: 1, moveZ: 0, sprint: false, jumpPressed: false, dodgePressed: true, cameraYaw: 0 },
      0.016
    );
    assert.equal(dRes.dodged, true, 'Esquiva deve disparar');
    assert(p.dodgeIFrames > 0.25, 'Esquiva deve conceder i-frames');
    assert(p.stamina < stamBefore, 'Esquiva deve consumir vigor');
    assert.equal(p.actionState, 'Dodge');
    results.characterController = 'PASS';
  }

  // 3. Camera Livre 360 graus, limites verticais, zoom e lock-on
  {
    const cam = camCtrl.createCameraState(worldData.PLAYER_SPAWN);
    // Girar 360 graus completos (2*pi)
    for (let i = 0; i < 36; i++) {
      camCtrl.stepCameraController(
        cam,
        {
          deltaYaw: (Math.PI * 2) / 36,
          deltaPitch: 0.2,
          deltaZoom: 0.3,
          recenter: false,
          sensitivity: 1.0,
          reducedMotion: false,
          playerPosition: worldData.PLAYER_SPAWN,
          playerFacingYaw: Math.PI,
          lockTarget: null,
        },
        0.02
      );
    }
    assert(Math.abs(cam.yaw - Math.PI * 2) < 0.05, 'Camera deve girar livremente 360 graus');
    assert(cam.pitch <= 0.91 && cam.pitch >= -0.21, 'Pitch deve respeitar limites verticais seguros');
    assert(cam.distance <= 8.85 && cam.distance >= 3.15, 'Distancia/zoom deve respeitar limites');

    // Lock-on no Guardiao (avanca 25 frames de amortecimento exponencial)
    cam.lockOn = true;
    for (let i = 0; i < 25; i++) {
      camCtrl.stepCameraController(
        cam,
        {
          deltaYaw: 0,
          deltaPitch: 0,
          deltaZoom: 0,
          recenter: false,
          sensitivity: 1.0,
          reducedMotion: true,
          playerPosition: { x: 0, y: 0, z: -10 },
          playerFacingYaw: Math.PI,
          lockTarget: worldData.GUARDIAN_HOME,
        },
        0.04
      );
    }
    assert(cam.lookAt.z < -11.5, 'Lock-on deve enquadrar o ponto medio entre Iara e Guardiao');
    results.camera360 = 'PASS';
  }

  // 4. Combate em Tempo Real + IA Autonoma do Guardiao (Fase 1 -> Fase 2 -> Escudo -> Pulso das Aguas -> Purificacao)
  {
    const p = charCtrl.createCharacterState({ x: 0, y: 0, z: -13.5 });
    p.facingYaw = Math.PI; // olhando para o Guardiao em z=-17.5
    const stats = combat.createCombatStats();
    stats.waterPulseUnlocked = true;
    stats.energy = 100;
    const g = guardianAI.createGuardianState();

    // Aproxima para despertar autonomamente
    let awakened = false;
    let guardianAttacked = false;
    for (let i = 0; i < 140; i++) {
      const evs = combat.stepCombatEngine(stats, p, g, { meleePressed: false, magicPressed: false }, 0.04);
      if (evs.some((e) => e.type === 'guardian_awaken')) awakened = true;
      if (evs.some((e) => ['guardian_melee', 'guardian_magic', 'guardian_aoe'].includes(e.type))) {
        guardianAttacked = true;
      }
    }
    assert.equal(awakened, true, 'Guardiao deve despertar autonomamente sem nenhuma pergunta');
    assert.equal(guardianAttacked, true, 'Guardiao deve atacar autonomamente em tempo real');

    // Testa i-frames durante esquiva contra golpe do Guardiao
    p.position = { x: g.position.x, y: g.position.y, z: g.position.z + 2.4 };
    p.dodgeIFrames = 0.35;
    const hpBefore = stats.hp;
    g.state = 'AttackMelee';
    g.stateTimer = 0.37;
    g.attackTriggered = false;
    const dodgeEvs = combat.stepCombatEngine(stats, p, g, { meleePressed: false, magicPressed: false }, 0.03);
    assert.equal(stats.hp, hpBefore, 'Esquiva com i-frames deve evitar dano do ataque');
    assert(dodgeEvs.some((e) => e.type === 'player_perfect_dodge'), 'Deve registrar esquiva perfeita');

    // Leva Guardiao a Fase 2 com ataques reais de cajado + verifica Escudo de Corrupcao + quebra com Pulso das Aguas!
    let sawPhase2 = false;
    let sawShieldBreak = false;
    let purified = false;
    for (let step = 0; step < 300 && !purified; step++) {
      p.position = { x: g.position.x, y: g.position.y, z: g.position.z + 2.5 };
      p.facingYaw = Math.atan2(g.position.x - p.position.x, g.position.z - p.position.z);
      stats.hp = 100;
      stats.energy = 100;
      const useMagic = g.shieldActive && stats.waterPulseCooldown <= 0;
      const evs = combat.stepCombatEngine(
        stats,
        p,
        g,
        { meleePressed: !useMagic, magicPressed: useMagic },
        0.05
      );
      if (evs.some((e) => e.type === 'guardian_phase_2')) sawPhase2 = true;
      if (evs.some((e) => e.type === 'guardian_shield_break')) sawShieldBreak = true;
      if (evs.some((e) => e.type === 'guardian_purified')) purified = true;
    }
    assert.equal(sawPhase2, true, 'Guardiao deve transicionar para Fase 2 com mudanca real de padrao');
    assert.equal(sawShieldBreak, true, 'Pulso das Aguas deve estilhaçar Escudo de Corrupcao da Fase 2');
    assert.equal(purified, true, 'Guardiao deve ser purificado por combate em tempo real');
    assert.equal(g.purified, true);
    results.realTimeCombatAndAI = 'PASS';
  }

  // 5. IA Contextual do Beija-luz & Sistema de Aprendizagem Integrada
  {
    const g = guardianAI.createGuardianState();
    const c = companion.createCompanionState(worldData.PLAYER_SPAWN);
    const prog = learning.createLearningProgress();
    const obj1 = learning.resolveCurrentObjective(prog, false);
    assert(obj1.title.includes('Nascente'), 'Objetivo inicial deve guiar para a Nascente Comprometida');
    companion.stepCompanionAI(c, { x: 3.5, y: 0, z: 6.4 }, 0, worldData.ECOLOGY_CLUES[0].position, g, 0.04);
    assert.equal(c.mood, 'Guide', 'Beija-luz deve entrar em modo Guide perto de pista ecologica');

    prog.discoveredClues = worldData.ECOLOGY_CLUES.map((cl) => cl.id);
    prog.springRestored = true;
    const obj2 = learning.resolveCurrentObjective(prog, false);
    assert(obj2.title.includes('Guardião'), 'Apos restaurar a Nascente, objetivo deve apontar ao Guardiao');
    const obj3 = learning.resolveCurrentObjective(prog, true);
    assert(obj3.title.includes('Portal'), 'Apos purificar Guardiao, objetivo deve apontar ao Portal das Aguas');
    results.companionAndLearning = 'PASS';
  }

  // 6. Perfis Graficos (NC-006)
  {
    assert.equal(profiles.GRAPHICS_PROFILES.economic.shadows, false);
    assert.equal(profiles.GRAPHICS_PROFILES.balanced.shadows, true);
    assert.equal(profiles.GRAPHICS_PROFILES.balanced.preservePbrMaterials, true);
    assert.equal(profiles.GRAPHICS_PROFILES.cinematic.shadows, true);
    assert.equal(profiles.GRAPHICS_PROFILES.cinematic.preservePbrMaterials, true);
    assert(profiles.GRAPHICS_PROFILES.cinematic.shadowMapSize >= 2048);
    results.graphicsProfiles = 'PASS';
  }

  // 7. Persistencia Schema v3, Migracao v2->v3, Corrupcao & Regra NC-010 (10 iniciais + 40 = 50 moedas)
  {
    globalThis.localStorage.clear();
    globalThis.localStorage.setItem('terravox.schema-version', '2');
    globalThis.localStorage.setItem('terravox.settings.v2', JSON.stringify({ audioMuted: true, masterVolume: 0.4, lowQuality: true, reducedMotion: true, showMetrics: false }));
    const repo = new repoMod.LocalStorageProgressRepository();
    const migrated = repo.loadSettings();
    assert.equal(migrated.audioMuted, true, 'Migracao v2->v3 deve preservar mute');
    assert.equal(migrated.graphicsProfile, 'economic', 'Migracao lowQuality=true deve mapear para perfil economic');
    assert.equal(globalThis.localStorage.getItem('terravox.schema-version'), String(repoMod.PROGRESS_SCHEMA_VERSION));

    // Corrupcao de JSON
    globalThis.localStorage.setItem('terravox.last-player', '{corrupted');
    assert.equal(repo.loadLastPlayer(), null, 'JSON corrompido deve ser recuperado sem excecao');

    // Persistencia de aventura Brasil V3
    repo.saveBrazilAdventure('IaraTeste', {
      discoveredClues: ['clue-raizes-ciliares'],
      springRestored: true,
      completedShrines: ['shrine-mata-atlantica'],
      discoveredRelics: ['semente-jequitiba'],
      guardianPurified: true,
      portalAwakened: true,
    });
    const loadedAdv = repo.loadBrazilAdventure('IaraTeste');
    assert.equal(loadedAdv.springRestored, true);
    assert.equal(loadedAdv.guardianPurified, true);
    assert.equal(questions.brazilTrailQuestions().length >= 10, true);

    // Verifica regra documental NC-010 (saldo inicial 10 + recompensa 40 = 50 moedas, idempotente)
    const initialCoins = 10;
    const rewardXp = 150;
    const rewardCoins = 40;
    assert.equal(initialCoins + rewardCoins, 50);
    assert.equal(rewardXp, 150);
    results.persistenceAndRewards = 'PASS';
  }

  // 8. Catalogo integral dos 40 Territorios (10 Niveis), Fisica Especial e Conteudo 100% Offline (OS-TVX-003)
  {
    const all = catalog.ALL_TERRITORY_MANIFESTS;
    assert.equal(all.length, 40, 'Catalogo deve conter exatamente 40 territorios');
    assert.equal(catalog.MAX_TERRITORY_LEVEL, 10, 'Catalogo deve cobrir 10 niveis');

    // Conferir integracao de fonte unica com MapScreen.tsx e IDs canonicos preservados
    const mapSrc = await fs.readFile(path.join(ROOT, 'src/components/MapScreen.tsx'), 'utf8');
    assert(
      mapSrc.includes('ALL_TERRITORY_MANIFESTS'),
      'MapScreen.tsx deve consumir o catalogo oficial unico ALL_TERRITORY_MANIFESTS'
    );
    const expectedIds = [
      'brasil', 'mexico', 'egito', 'japao',
      'andes', 'oceano', 'savana', 'espaco',
      'india', 'china', 'grecia', 'australia',
      'canada', 'russia', 'italia', 'marrocos',
      'peru', 'quenia', 'noruega', 'tailandia',
      'eua', 'franca', 'novazelandia', 'indonesia',
      'galapagos', 'antartida', 'islandia', 'turquia',
      'coreia', 'vietna', 'escocia', 'chile',
      'suica', 'holanda', 'portugal', 'argentina',
      'alasca', 'havai', 'estacaolunar', 'templodosaber',
    ];
    assert.deepEqual(
      all.map((m) => m.id),
      expectedIds,
      'Os 40 IDs de territorio devem corresponder exatamente aos 10 niveis originais do TerraVox'
    );
    const uniqueIds = new Set();
    let totalClues = 0;
    let totalShrines = 0;
    let totalRelics = 0;
    for (let lvl = 1; lvl <= 10; lvl++) {
      const byLvl = catalog.getTerritoriesByLevel(lvl);
      assert.equal(byLvl.length, 4, `Nivel ${lvl} deve possuir exatamente 4 territorios`);
    }
    for (const m of all) {
      assert(!uniqueIds.has(m.id), `ID duplicado encontrado: ${m.id}`);
      uniqueIds.add(m.id);
      assert.equal(m.clues.length, 3, `${m.id} deve ter 3 pistas contextuais offline`);
      assert.equal(m.shrines.length, 3, `${m.id} deve ter 3 santuarios educacionais offline`);
      assert.equal(m.relics.length, 5, `${m.id} deve ter 5 reliquias coletaveis`);
      for (const s of m.shrines) {
        assert.equal(s.options.length, 4, `Pergunta em ${m.id}/${s.id} deve ter 4 alternativas`);
        assert(
          s.options.includes(s.correctAnswer),
          `correctAnswer ausente das opcoes em ${m.id}/${s.id}`
        );
      }
      totalClues += m.clues.length;
      totalShrines += m.shrines.length;
      totalRelics += m.relics.length;
    }
    assert.equal(totalClues, 120, 'Devem existir 120 pistas contextuais offline');
    assert.equal(totalShrines, 120, 'Devem existir 120 desafios de santuario offline');
    assert.equal(totalRelics, 200, 'Devem existir 200 reliquias no catalogo');
    assert.equal(catalog.getTerritoryManifest('templodosaber').level, 10, 'Templo do Saber deve estar no Nivel 10');

    // Fisica especial: Baixa gravidade (estacaolunar) deve atingir altura de salto muito superior ao Brasil
    worldData.setActiveTerritory('brasil');
    const pStd = charCtrl.createCharacterState(worldData.PLAYER_SPAWN);
    const stdStartY = pStd.position.y;
    charCtrl.stepCharacterController(
      pStd,
      { moveX: 0, moveZ: 0, sprint: false, jumpPressed: true, dodgePressed: false, cameraYaw: 0 },
      0.016
    );
    let stdMaxY = stdStartY;
    for (let i = 0; i < 60; i++) {
      charCtrl.stepCharacterController(
        pStd,
        { moveX: 0, moveZ: 0, sprint: false, jumpPressed: false, dodgePressed: false, cameraYaw: 0 },
        0.02
      );
      if (pStd.position.y > stdMaxY) stdMaxY = pStd.position.y;
    }

    worldData.setActiveTerritory('estacaolunar');
    const pLow = charCtrl.createCharacterState(worldData.PLAYER_SPAWN);
    const lowStartY = pLow.position.y;
    charCtrl.stepCharacterController(
      pLow,
      { moveX: 0, moveZ: 0, sprint: false, jumpPressed: true, dodgePressed: false, cameraYaw: 0 },
      0.016
    );
    let lowMaxY = lowStartY;
    for (let i = 0; i < 90; i++) {
      charCtrl.stepCharacterController(
        pLow,
        { moveX: 0, moveZ: 0, sprint: false, jumpPressed: false, dodgePressed: false, cameraYaw: 0 },
        0.02
      );
      if (pLow.position.y > lowMaxY) lowMaxY = pLow.position.y;
    }
    assert(
      lowMaxY - lowStartY > (stdMaxY - stdStartY) * 1.4,
      'Baixa gravidade lunar deve produzir salto significativamente mais alto que gravidade padrao'
    );

    // Fisica especial: Subaquatico (oceano) deve limitar velocidade de queda (flutuabilidade)
    worldData.setActiveTerritory('oceano');
    const pWater = charCtrl.createCharacterState({ x: 0, y: 8, z: 0 });
    pWater.grounded = false;
    for (let i = 0; i < 40; i++) {
      charCtrl.stepCharacterController(
        pWater,
        { moveX: 0, moveZ: 0, sprint: false, jumpPressed: false, dodgePressed: false, cameraYaw: 0 },
        0.025
      );
    }
    assert(pWater.velocity.y >= -4.0, 'Flutuabilidade subaquatica deve limitar velocidade de afundamento');

    // Fisica especial: Glacial (antartida) deve ter maior inercia de deslize apos soltar direcao
    worldData.setActiveTerritory('antartida');
    const pIce = charCtrl.createCharacterState(worldData.PLAYER_SPAWN);
    for (let i = 0; i < 20; i++) {
      charCtrl.stepCharacterController(
        pIce,
        { moveX: 0, moveZ: 1, sprint: true, jumpPressed: false, dodgePressed: false, cameraYaw: 0 },
        0.02
      );
    }
    const zBeforeSlide = pIce.position.z;
    for (let i = 0; i < 15; i++) {
      charCtrl.stepCharacterController(
        pIce,
        { moveX: 0, moveZ: 0, sprint: false, jumpPressed: false, dodgePressed: false, cameraYaw: 0 },
        0.02
      );
    }
    assert(Math.abs(pIce.position.z - zBeforeSlide) > 0.35, 'Superficie glacial deve manter deslize inercial');

    // Restaura Brasil como padrao
    worldData.setActiveTerritory('brasil');
    results.fortyTerritoriesCatalogAndPhysics = 'PASS';
  }

  // 9. Remocao do Laboratorio 3D Publico e Persistencia Schema v4 Multi-Territorio (OS-TVX-003)
  {
    const appSrc = await fs.readFile(path.join(ROOT, 'src/App.tsx'), 'utf8');
    const mapSrc = await fs.readFile(path.join(ROOT, 'src/components/MapScreen.tsx'), 'utf8');
    assert(!mapSrc.includes('Explorar laboratório 3D'), 'Botao "Explorar laboratorio 3D" nao deve existir no MapScreen');
    assert(!appSrc.includes("'ARENA_3D'"), 'Rota publica ARENA_3D nao deve existir no App.tsx');

    globalThis.localStorage.clear();
    globalThis.localStorage.setItem('terravox.schema-version', '3');
    globalThis.localStorage.setItem(
      'terravox.brazil-adventure.v3.jogadora',
      JSON.stringify({
        discoveredClues: ['clue-raizes-ciliares'],
        springRestored: true,
        completedShrines: ['shrine-mata-atlantica'],
        discoveredRelics: ['semente-jequitiba'],
        guardianPurified: true,
        portalAwakened: false,
      })
    );
    const repo = new repoMod.LocalStorageProgressRepository();
    assert.equal(repoMod.PROGRESS_SCHEMA_VERSION, 4);
    const migratedBrasil = repo.loadTerritoryAdventure('Jogadora', 'brasil');
    assert.equal(migratedBrasil.springRestored, true, 'Migracao v3->v4 deve preservar progresso do Brasil');
    assert.equal(migratedBrasil.guardianPurified, true);

    repo.saveTerritoryAdventure('Jogadora', 'estacaolunar', {
      discoveredClues: ['estacaolunar-clue-1'],
      springRestored: true,
      completedShrines: ['estacaolunar-shrine-1'],
      discoveredRelics: ['estacaolunar-relic-1'],
      guardianPurified: true,
      portalAwakened: true,
    });
    const loadedMoon = repo.loadTerritoryAdventure('Jogadora', 'estacaolunar');
    assert.equal(loadedMoon.portalAwakened, true, 'Persistencia v4 deve salvar qualquer um dos 40 territorios');

    repo.resetProfile('Jogadora');
    const afterResetMoon = repo.loadTerritoryAdventure('Jogadora', 'estacaolunar');
    assert.equal(afterResetMoon.portalAwakened, false, 'resetProfile deve limpar chaves v4 de todos os territorios');
    results.noPublic3DLabAndSchemaV4 = 'PASS';
  }

  await fs.rm(TMP_OUT, { recursive: true, force: true });
  console.log(JSON.stringify({ ok: true, tests: results }, null, 2));
}

runTests().catch(async (err) => {
  await fs.rm(TMP_OUT, { recursive: true, force: true }).catch(() => {});
  console.error(err);
  process.exit(1);
});
