import type { PlayerProfile } from '../types';
import type { GraphicsProfileId } from '../game/types';

export const PROGRESS_SCHEMA_VERSION = 4;

export interface GameSettings {
  audioMuted: boolean;
  masterVolume: number;
  lowQuality: boolean;
  graphicsProfile: GraphicsProfileId;
  cameraSensitivity: number;
  reducedMotion: boolean;
  showMetrics: boolean;
}

export interface LearningEntry {
  id: string;
  territoryId: string;
  topic: string;
  prompt: string;
  explanation: string;
  discoveredAt: string;
}

export interface BrazilAdventureState {
  discoveredClues: string[];
  springRestored: boolean;
  completedShrines: string[];
  discoveredRelics: string[];
  guardianPurified: boolean;
  portalAwakened: boolean;
}

export type TerritoryAdventureState = BrazilAdventureState;

export interface BrazilJournal {
  discoveredRelics: string[];
  learnedEntries: LearningEntry[];
  bestStreak: number;
  totalCorrect: number;
  totalAttempts: number;
}

export interface RouteProgress {
  pathStep: number;
  bossHp: number;
  playerHp: number;
}

export interface ProgressRepository {
  loadLastPlayer(): Partial<PlayerProfile> | null;
  loadProfile(name: string): Partial<PlayerProfile> | null;
  saveProfile(profile: PlayerProfile): void;
  clearLastPlayer(): void;
  resetProfile(name: string): void;
  loadRoute(playerName: string, territoryId: string): RouteProgress;
  saveRoute(playerName: string, territoryId: string, route: RouteProgress): void;
  clearRoute(playerName: string, territoryId: string): void;
  loadSettings(): GameSettings;
  saveSettings(settings: GameSettings): void;
  loadJournal(playerName: string): BrazilJournal;
  saveJournal(playerName: string, journal: BrazilJournal): void;
  loadBrazilAdventure(playerName: string): BrazilAdventureState;
  saveBrazilAdventure(playerName: string, state: BrazilAdventureState): void;
  clearBrazilAdventure(playerName: string): void;
  loadTerritoryAdventure(playerName: string, territoryId: string): TerritoryAdventureState;
  saveTerritoryAdventure(playerName: string, territoryId: string, state: TerritoryAdventureState): void;
  clearTerritoryAdventure(playerName: string, territoryId: string): void;
}

const LAST_PLAYER_KEY = 'terravox.last-player';
const SETTINGS_KEY_V2 = 'terravox.settings.v2';
const SETTINGS_KEY = 'terravox.settings.v3';
const META_VERSION_KEY = 'terravox.schema-version';

const profileKey = (name: string) => `terravox.profile.${name.trim().toLowerCase()}`;
const routeKey = (name: string, territoryId: string) =>
  `terravox.route.${name.trim().toLowerCase()}.${territoryId}`;
const journalKey = (name: string) => `terravox.journal.v2.${name.trim().toLowerCase()}`;
const brazilAdvKey = (name: string) => `terravox.brazil-adventure.v3.${name.trim().toLowerCase()}`;
const territoryAdvKey = (name: string, territoryId: string) =>
  `terravox.territory.v4.${name.trim().toLowerCase()}.${territoryId}`;

export function defaultSettings(): GameSettings {
  const prefersReduced =
    typeof window !== 'undefined' &&
    typeof window.matchMedia === 'function' &&
    window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  return {
    audioMuted: false,
    masterVolume: 0.65,
    lowQuality: false,
    graphicsProfile: 'balanced',
    cameraSensitivity: 1.0,
    reducedMotion: prefersReduced,
    showMetrics: false,
  };
}

export function emptyJournal(): BrazilJournal {
  return {
    discoveredRelics: [],
    learnedEntries: [],
    bestStreak: 0,
    totalCorrect: 0,
    totalAttempts: 0,
  };
}

export function emptyBrazilAdventure(): BrazilAdventureState {
  return {
    discoveredClues: [],
    springRestored: false,
    completedShrines: [],
    discoveredRelics: [],
    guardianPurified: false,
    portalAwakened: false,
  };
}

function safeParse<T>(raw: string | null): T | null {
  if (!raw) return null;
  try {
    const parsed = JSON.parse(raw);
    return parsed && typeof parsed === 'object' ? (parsed as T) : null;
  } catch {
    return null;
  }
}

function isValidProfileId(val: unknown): val is GraphicsProfileId {
  return val === 'economic' || val === 'balanced' || val === 'cinematic';
}

export class LocalStorageProgressRepository implements ProgressRepository {
  constructor() {
    this.ensureMigrated();
  }

  private ensureMigrated(): void {
    try {
      const current = Number(localStorage.getItem(META_VERSION_KEY) || '1');
      if (current < PROGRESS_SCHEMA_VERSION) {
        // Migra configuracoes v2 -> v3 preservando preferencias do jogador
        const legacyRaw = localStorage.getItem(SETTINGS_KEY_V2);
        const v3Raw = localStorage.getItem(SETTINGS_KEY);
        if (legacyRaw && !v3Raw) {
          const legacy = safeParse<Partial<GameSettings>>(legacyRaw);
          if (legacy) {
            const migrated: GameSettings = {
              ...defaultSettings(),
              ...legacy,
              graphicsProfile: legacy.lowQuality ? 'economic' : 'balanced',
              cameraSensitivity: 1.0,
            };
            localStorage.setItem(SETTINGS_KEY, JSON.stringify(migrated));
          }
        }
        localStorage.setItem(META_VERSION_KEY, String(PROGRESS_SCHEMA_VERSION));
      }
    } catch {
      // Ignora erros de quota ou contexto restrito.
    }
  }

  loadLastPlayer(): Partial<PlayerProfile> | null {
    try {
      const raw = localStorage.getItem(LAST_PLAYER_KEY);
      const parsed = safeParse<Partial<PlayerProfile>>(raw);
      if (raw && !parsed) {
        localStorage.removeItem(LAST_PLAYER_KEY);
        return null;
      }
      return parsed;
    } catch {
      return null;
    }
  }

  loadProfile(name: string): Partial<PlayerProfile> | null {
    if (!name.trim()) return null;
    try {
      const raw = localStorage.getItem(profileKey(name));
      const parsed = safeParse<Partial<PlayerProfile>>(raw);
      if (raw && !parsed) {
        localStorage.removeItem(profileKey(name));
        return null;
      }
      return parsed;
    } catch {
      return null;
    }
  }

  saveProfile(profile: PlayerProfile): void {
    if (!profile.name.trim()) return;
    try {
      const payload = JSON.stringify(profile);
      localStorage.setItem(profileKey(profile.name), payload);
      localStorage.setItem(LAST_PLAYER_KEY, payload);
      localStorage.setItem(META_VERSION_KEY, String(PROGRESS_SCHEMA_VERSION));
    } catch {
      // Ignore storage errors gracefully.
    }
  }

  clearLastPlayer(): void {
    try {
      localStorage.removeItem(LAST_PLAYER_KEY);
    } catch {}
  }

  resetProfile(name: string): void {
    const normalized = name.trim().toLowerCase();
    if (!normalized) return;
    try {
      localStorage.removeItem(profileKey(normalized));
      localStorage.removeItem(journalKey(normalized));
      localStorage.removeItem(brazilAdvKey(normalized));
      const routePrefix = `terravox.route.${normalized}.`;
      const territoryPrefix = `terravox.territory.v4.${normalized}.`;
      const keysToRemove: string[] = [];
      for (let i = 0; i < localStorage.length; i++) {
        const k = localStorage.key(i);
        if (k && (k.startsWith(routePrefix) || k.startsWith(territoryPrefix))) keysToRemove.push(k);
      }
      for (const k of keysToRemove) localStorage.removeItem(k);
    } catch {}
  }

  loadRoute(playerName: string, territoryId: string): RouteProgress {
    try {
      const parsed = safeParse<Partial<RouteProgress>>(localStorage.getItem(routeKey(playerName, territoryId)));
      return {
        pathStep: typeof parsed?.pathStep === 'number' && parsed.pathStep >= 0 ? parsed.pathStep : 0,
        bossHp: typeof parsed?.bossHp === 'number' && parsed.bossHp >= 0 && parsed.bossHp <= 100 ? parsed.bossHp : 100,
        playerHp: typeof parsed?.playerHp === 'number' && parsed.playerHp > 0 && parsed.playerHp <= 100 ? parsed.playerHp : 100,
      };
    } catch {
      return { pathStep: 0, bossHp: 100, playerHp: 100 };
    }
  }

  saveRoute(playerName: string, territoryId: string, route: RouteProgress): void {
    try {
      localStorage.setItem(routeKey(playerName, territoryId), JSON.stringify(route));
    } catch {}
  }

  clearRoute(playerName: string, territoryId: string): void {
    try {
      localStorage.removeItem(routeKey(playerName, territoryId));
    } catch {}
  }

  loadSettings(): GameSettings {
    const defaults = defaultSettings();
    try {
      const raw = localStorage.getItem(SETTINGS_KEY) || localStorage.getItem(SETTINGS_KEY_V2);
      const parsed = safeParse<Partial<GameSettings>>(raw);
      if (!parsed) return defaults;
      const profile: GraphicsProfileId = isValidProfileId(parsed.graphicsProfile)
        ? parsed.graphicsProfile
        : parsed.lowQuality
          ? 'economic'
          : defaults.graphicsProfile;
      return {
        audioMuted: typeof parsed.audioMuted === 'boolean' ? parsed.audioMuted : defaults.audioMuted,
        masterVolume:
          typeof parsed.masterVolume === 'number' && Number.isFinite(parsed.masterVolume)
            ? Math.max(0, Math.min(1, parsed.masterVolume))
            : defaults.masterVolume,
        lowQuality: profile === 'economic',
        graphicsProfile: profile,
        cameraSensitivity:
          typeof parsed.cameraSensitivity === 'number' && Number.isFinite(parsed.cameraSensitivity)
            ? Math.max(0.4, Math.min(2.2, parsed.cameraSensitivity))
            : defaults.cameraSensitivity,
        reducedMotion: typeof parsed.reducedMotion === 'boolean' ? parsed.reducedMotion : defaults.reducedMotion,
        showMetrics: typeof parsed.showMetrics === 'boolean' ? parsed.showMetrics : defaults.showMetrics,
      };
    } catch {
      return defaults;
    }
  }

  saveSettings(settings: GameSettings): void {
    try {
      const normalized: GameSettings = {
        ...settings,
        lowQuality: settings.graphicsProfile === 'economic',
      };
      localStorage.setItem(SETTINGS_KEY, JSON.stringify(normalized));
    } catch {}
  }

  loadJournal(playerName: string): BrazilJournal {
    const base = emptyJournal();
    if (!playerName.trim()) return base;
    try {
      const parsed = safeParse<Partial<BrazilJournal>>(localStorage.getItem(journalKey(playerName)));
      if (!parsed) return base;
      return {
        discoveredRelics: Array.isArray(parsed.discoveredRelics)
          ? parsed.discoveredRelics.filter((item): item is string => typeof item === 'string')
          : [],
        learnedEntries: Array.isArray(parsed.learnedEntries)
          ? parsed.learnedEntries.filter(
              (entry): entry is LearningEntry =>
                Boolean(entry && typeof entry.id === 'string' && typeof entry.explanation === 'string')
            )
          : [],
        bestStreak: typeof parsed.bestStreak === 'number' ? parsed.bestStreak : 0,
        totalCorrect: typeof parsed.totalCorrect === 'number' ? parsed.totalCorrect : 0,
        totalAttempts: typeof parsed.totalAttempts === 'number' ? parsed.totalAttempts : 0,
      };
    } catch {
      return base;
    }
  }

  saveJournal(playerName: string, journal: BrazilJournal): void {
    if (!playerName.trim()) return;
    try {
      localStorage.setItem(journalKey(playerName), JSON.stringify(journal));
    } catch {}
  }

  loadBrazilAdventure(playerName: string): BrazilAdventureState {
    return this.loadTerritoryAdventure(playerName, 'brasil');
  }

  saveBrazilAdventure(playerName: string, state: BrazilAdventureState): void {
    this.saveTerritoryAdventure(playerName, 'brasil', state);
  }

  clearBrazilAdventure(playerName: string): void {
    this.clearTerritoryAdventure(playerName, 'brasil');
  }

  loadTerritoryAdventure(playerName: string, territoryId: string): TerritoryAdventureState {
    const base = emptyBrazilAdventure();
    if (!playerName.trim()) return base;
    try {
      const key = territoryAdvKey(playerName, territoryId);
      let raw = localStorage.getItem(key);
      // Migracao automatica sem perda de dados v3 -> v4 para Floresta do Brasil
      if (!raw && territoryId === 'brasil') {
        raw = localStorage.getItem(brazilAdvKey(playerName));
      }
      const parsed = safeParse<Partial<TerritoryAdventureState>>(raw);
      if (raw && !parsed) {
        localStorage.removeItem(key);
        return base;
      }
      if (!parsed) return base;
      return {
        discoveredClues: Array.isArray(parsed.discoveredClues)
          ? parsed.discoveredClues.filter((s): s is string => typeof s === 'string')
          : [],
        springRestored: Boolean(parsed.springRestored),
        completedShrines: Array.isArray(parsed.completedShrines)
          ? parsed.completedShrines.filter((s): s is string => typeof s === 'string')
          : [],
        discoveredRelics: Array.isArray(parsed.discoveredRelics)
          ? parsed.discoveredRelics.filter((s): s is string => typeof s === 'string')
          : [],
        guardianPurified: Boolean(parsed.guardianPurified),
        portalAwakened: Boolean(parsed.portalAwakened),
      };
    } catch {
      return base;
    }
  }

  saveTerritoryAdventure(playerName: string, territoryId: string, state: TerritoryAdventureState): void {
    if (!playerName.trim()) return;
    try {
      const serialized = JSON.stringify(state);
      localStorage.setItem(territoryAdvKey(playerName, territoryId), serialized);
      if (territoryId === 'brasil') {
        localStorage.setItem(brazilAdvKey(playerName), serialized);
      }
    } catch {}
  }

  clearTerritoryAdventure(playerName: string, territoryId: string): void {
    if (!playerName.trim()) return;
    try {
      localStorage.removeItem(territoryAdvKey(playerName, territoryId));
      if (territoryId === 'brasil') {
        localStorage.removeItem(brazilAdvKey(playerName));
      }
    } catch {}
  }
}

export const progressRepository: ProgressRepository = new LocalStorageProgressRepository();
