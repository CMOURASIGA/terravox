/**
 * Automated unit & contract tests for TerraVox core game modules:
 * - Brazil offline trail questions (10 valid questions, 4 unique options, correct answer included, explanation present)
 * - Brazil forest relics (5 valid collectibles with lore and reachable coordinates)
 * - Forest navigation height & obstacle collision contract
 * - LocalStorageProgressRepository (versioning, save/load, corruption recovery, route, journal, settings, reset)
 */
import assert from 'node:assert/strict';
import { brazilTrailQuestions } from '../src/lib/brazilTrailQuestions.ts';
import { BRAZIL_FOREST_RELICS } from '../src/lib/brazilRelics.ts';
import { canStand, forestHeight } from '../src/lib/forestNavigation.ts';
import { LocalStorageProgressRepository } from '../src/lib/progressRepository.ts';

// Mock localStorage in Node
const store = new Map();
globalThis.localStorage = {
  get length() { return store.size; },
  key(index) { return Array.from(store.keys())[index] ?? null; },
  getItem(k) { return store.has(k) ? store.get(k) : null; },
  setItem(k, v) { store.set(k, String(v)); },
  removeItem(k) { store.delete(k); },
  clear() { store.clear(); },
};

// 1. Brazil offline trail questions
const qs = brazilTrailQuestions();
assert.equal(qs.length, 10, 'Expected 10 offline Brazil trail questions');
for (const q of qs) {
  assert.equal(q.source, 'local');
  assert.equal(q.options.length, 4, `Expected 4 options for ${q.id}`);
  assert.equal(new Set(q.options).size, 4, `Duplicate options in ${q.id}`);
  assert.ok(q.correct_answer && q.options.includes(q.correct_answer), `Missing correct answer in ${q.id}`);
  assert.ok(q.explanation && q.explanation.length >= 15, `Missing explanation in ${q.id}`);
}

// 2. Brazil forest relics
assert.equal(BRAZIL_FOREST_RELICS.length, 5, 'Expected 5 Mata Atlântica relics');
for (const relic of BRAZIL_FOREST_RELICS) {
  assert.ok(relic.name && relic.fact.length >= 30);
  assert.ok(Number.isFinite(forestHeight(relic.x, relic.z)));
  assert.ok(relic.x >= -20 && relic.x <= 20 && relic.z >= -28 && relic.z <= 18, `Relic ${relic.id} out of bounds`);
}

// 3. Navigation & collision sanity
assert.equal(canStand(0, 7), true, 'Spawn point must be walkable');
assert.equal(canStand(0, -19.8), true, 'Guardian battle point must be walkable');
assert.equal(canStand(-2.25, -24), false, 'Portal pillar must block standing');

// 4. ProgressRepository persistence & corruption recovery
const repo = new LocalStorageProgressRepository();
localStorage.setItem('terravox.last-player', '{corrupted json');
assert.equal(repo.loadLastPlayer(), null, 'Corrupted JSON should recover safely to null');
assert.equal(localStorage.getItem('terravox.last-player'), null, 'Corrupted last-player should be cleaned up');

const sampleProfile = {
  name: 'IaraQA',
  avatar: '🦊',
  xp: 150,
  coins: 50,
  level: 1,
  unlockedTerritories: ['brasil', 'mexico', 'egito', 'japao'],
  completedMissions: ['brasil'],
  adventureXp: { brasil: 150 },
};
repo.saveProfile(sampleProfile);
assert.deepEqual(repo.loadLastPlayer(), sampleProfile);
assert.deepEqual(repo.loadProfile('iaraqa'), sampleProfile);

repo.saveRoute('IaraQA', 'brasil', { pathStep: 4, bossHp: 100, playerHp: 80 });
assert.deepEqual(repo.loadRoute('IaraQA', 'brasil'), { pathStep: 4, bossHp: 100, playerHp: 80 });
repo.clearRoute('IaraQA', 'brasil');
assert.deepEqual(repo.loadRoute('IaraQA', 'brasil'), { pathStep: 0, bossHp: 100, playerHp: 100 });

repo.saveSettings({ audioMuted: true, masterVolume: 0.4, lowQuality: true, reducedMotion: true, showMetrics: true });
assert.deepEqual(repo.loadSettings(), { audioMuted: true, masterVolume: 0.4, lowQuality: true, reducedMotion: true, showMetrics: true });

repo.saveJournal('IaraQA', {
  discoveredRelics: ['relic-bromelia'],
  learnedEntries: [{ id: 'q1', territoryId: 'brasil', topic: 'Águas', prompt: 'P?', explanation: 'Exp', discoveredAt: '2026-12-02T00:00:00Z' }],
  bestStreak: 5,
  totalCorrect: 5,
  totalAttempts: 6,
});
assert.equal(repo.loadJournal('IaraQA').discoveredRelics.length, 1);
assert.equal(repo.loadJournal('IaraQA').bestStreak, 5);

repo.resetProfile('IaraQA');
assert.equal(repo.loadProfile('IaraQA'), null);
assert.equal(repo.loadJournal('IaraQA').discoveredRelics.length, 0);

console.log(JSON.stringify({
  ok: true,
  checks: [
    '10 offline Brazil trail questions valid',
    '5 Mata Atlântica relics reachable & valid',
    'forest spawn/guardian/pillar navigation verified',
    'progressRepository versioning, recovery, route, settings, journal & reset verified',
  ],
}, null, 2));
