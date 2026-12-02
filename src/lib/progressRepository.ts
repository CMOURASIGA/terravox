import type { PlayerProfile } from '../types';

export const PROGRESS_SCHEMA_VERSION = 2;

export interface GameSettings {
  audioMuted: boolean;
  masterVolume: number;
  lowQuality: boolean;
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
}

const LAST_PLAYER_KEY = 'terravox.last-player';
const SETTINGS_KEY = 'terravox.settings.v2';
const META_VERSION_KEY = 'terravox.schema-version';

const profileKey = (name: string) => `terravox.profile.${name.trim().toLowerCase()}`;
const routeKey = (name: string, territoryId: string) =>
  `terravox.route.${name.trim().toLowerCase()}.${territoryId}`;
const journalKey = (name: string) => `terravox.journal.v2.${name.trim().toLowerCase()}`;

export function defaultSettings(): GameSettings {
  const prefersReduced =
    typeof window !== 'undefined' &&
    typeof window.matchMedia === 'function' &&
    window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  return {
    audioMuted: false,
    masterVolume: 0.65,
    lowQuality: false,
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

function safeParse<T>(raw: string | null): T | null {
  if (!raw) return null;
  try {
    const parsed = JSON.parse(raw);
    return parsed && typeof parsed === 'object' ? (parsed as T) : null;
  } catch {
    return null;
  }
}

export class LocalStorageProgressRepository implements ProgressRepository {
  constructor() {
    this.ensureMigrated();
  }

  private ensureMigrated(): void {
    try {
      const current = Number(localStorage.getItem(META_VERSION_KEY) || '1');
      if (current < PROGRESS_SCHEMA_VERSION) {
        localStorage.setItem(META_VERSION_KEY, String(PROGRESS_SCHEMA_VERSION));
      }
    } catch {
      // Ignore storage quota or restricted-context errors cleanly.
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
      return safeParse<Partial<PlayerProfile>>(localStorage.getItem(profileKey(name)));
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
    } catch {
      // Ignore storage errors.
    }
  }

  resetProfile(name: string): void {
    const normalized = name.trim().toLowerCase();
    if (!normalized) return;
    try {
      localStorage.removeItem(profileKey(normalized));
      localStorage.removeItem(journalKey(normalized));
      const prefix = `terravox.route.${normalized}.`;
      const keysToRemove: string[] = [];
      for (let i = 0; i < localStorage.length; i++) {
        const k = localStorage.key(i);
        if (k && k.startsWith(prefix)) keysToRemove.push(k);
      }
      for (const k of keysToRemove) localStorage.removeItem(k);
    } catch {
      // Ignore storage errors.
    }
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
    } catch {
      // Ignore storage errors.
    }
  }

  clearRoute(playerName: string, territoryId: string): void {
    try {
      localStorage.removeItem(routeKey(playerName, territoryId));
    } catch {
      // Ignore storage errors.
    }
  }

  loadSettings(): GameSettings {
    const defaults = defaultSettings();
    try {
      const parsed = safeParse<Partial<GameSettings>>(localStorage.getItem(SETTINGS_KEY));
      if (!parsed) return defaults;
      return {
        audioMuted: typeof parsed.audioMuted === 'boolean' ? parsed.audioMuted : defaults.audioMuted,
        masterVolume:
          typeof parsed.masterVolume === 'number' && Number.isFinite(parsed.masterVolume)
            ? Math.max(0, Math.min(1, parsed.masterVolume))
            : defaults.masterVolume,
        lowQuality: typeof parsed.lowQuality === 'boolean' ? parsed.lowQuality : defaults.lowQuality,
        reducedMotion: typeof parsed.reducedMotion === 'boolean' ? parsed.reducedMotion : defaults.reducedMotion,
        showMetrics: typeof parsed.showMetrics === 'boolean' ? parsed.showMetrics : defaults.showMetrics,
      };
    } catch {
      return defaults;
    }
  }

  saveSettings(settings: GameSettings): void {
    try {
      localStorage.setItem(SETTINGS_KEY, JSON.stringify(settings));
    } catch {
      // Ignore storage errors.
    }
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
                Boolean(entry && typeof entry.id === 'string' && typeof entry.explanation === 'string'),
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
    } catch {
      // Ignore storage errors.
    }
  }
}

export const progressRepository: ProgressRepository = new LocalStorageProgressRepository();
