import {
  BookOpen,
  Compass,
  Droplets,
  Flame,
  Pause,
  Shield,
  Sparkles,
  Swords,
  Volume2,
  VolumeX,
  Wind,
  X,
} from 'lucide-react';
import { AdventureSnapshot, GraphicsProfileId } from '../game/types';
import { GRAPHICS_PROFILES } from '../game/graphicsProfiles';
import {
  getActiveEcologyClues,
  getActiveTerritory,
  getActiveWorldRelics,
} from '../game/worldData';
import { getTerritoryGameplayCopy } from '../game/territories/territoryMessages';
import type { BrazilJournal, GameSettings } from '../lib/progressRepository';

export interface DiscoveryToast {
  title: string;
  body: string;
  accent: 'emerald' | 'cyan' | 'amber';
}

interface GameHUDProps {
  snapshot: AdventureSnapshot;
  settings: GameSettings;
  journal: BrazilJournal;
  paused: boolean;
  journalOpen: boolean;
  toast: DiscoveryToast | null;
  onTogglePause: () => void;
  onToggleJournal: () => void;
  onUpdateSettings: (patch: Partial<GameSettings>) => void;
  onAction: (action: 'melee' | 'magic' | 'dodge' | 'jump' | 'interact' | 'lockon') => void;
  onLeave: () => void;
  onTouchMove?: (x: number, z: number) => void;
}

function compassDirectionLabel(cameraYaw: number, playerPos: { x: number; z: number }, target: { x: number; z: number }): {
  offsetPercent: number;
  distanceMeters: number;
} {
  const dx = target.x - playerPos.x;
  const dz = target.z - playerPos.z;
  const distanceMeters = Math.round(Math.hypot(dx, dz));
  // Forward da camera e (-sin(yaw), -cos(yaw))
  const fx = -Math.sin(cameraYaw);
  const fz = -Math.cos(cameraYaw);
  const rx = Math.cos(cameraYaw);
  const rz = -Math.sin(cameraYaw);
  const forwardDot = dx * fx + dz * fz;
  const rightDot = dx * rx + dz * rz;
  const relAngle = Math.atan2(rightDot, forwardDot); // -pi..pi
  const clamped = Math.max(-1, Math.min(1, relAngle / (Math.PI * 0.65)));
  return { offsetPercent: 50 + clamped * 44, distanceMeters };
}

export function GameHUD({
  snapshot,
  settings,
  journal,
  paused,
  journalOpen,
  toast,
  onTogglePause,
  onToggleJournal,
  onUpdateSettings,
  onAction,
  onLeave,
  onTouchMove,
}: GameHUDProps) {
  const hpPct = Math.max(0, Math.min(100, (snapshot.playerHp / snapshot.playerMaxHp) * 100));
  const energyPct = Math.max(0, Math.min(100, (snapshot.playerEnergy / snapshot.playerMaxEnergy) * 100));
  const staminaPct = Math.max(0, Math.min(100, (snapshot.playerStamina / snapshot.playerMaxStamina) * 100));
  const bossPct = Math.max(0, Math.min(100, (snapshot.guardianHp / snapshot.guardianMaxHp) * 100));
  const compass = compassDirectionLabel(snapshot.cameraYaw, snapshot.playerPosition, snapshot.objectiveTarget);
  const magicReady = snapshot.waterPulseCooldown <= 0.05 && snapshot.playerEnergy >= 32;
  const dodgeReady = snapshot.dodgeCooldown <= 0.05 && snapshot.playerStamina >= 24;

  return (
    <div className="pointer-events-none fixed inset-0 z-20 select-none text-white">
      {/* 1. TOP-LEFT: Barras Organicas Discretas (Vida, Energia Espiritual, Vigor) */}
      <div className="absolute left-4 top-4 flex flex-col gap-1.5 sm:left-6 sm:top-5">
        <div className="flex items-center gap-2.5">
          {/* Emblema botanico sutil */}
          <div className="grid h-8 w-8 place-items-center rounded-full border border-emerald-200/45 bg-slate-950/55 shadow-[0_0_14px_rgba(45,212,191,0.3)]">
            <Sparkles className="h-4 w-4 text-emerald-300" />
          </div>
          <div className="w-40 sm:w-52">
            {/* Barra de Vida */}
            <div className="h-2.5 overflow-hidden rounded-full border border-white/20 bg-slate-950/65 shadow-inner">
              <div
                className={`h-full rounded-full transition-all duration-150 ${
                  hpPct > 35
                    ? 'bg-gradient-to-r from-emerald-500 via-emerald-400 to-teal-200'
                    : 'bg-gradient-to-r from-rose-600 to-amber-400'
                }`}
                style={{ width: `${hpPct}%` }}
              />
            </div>
            {/* Energia Espiritual (segmentada) */}
            <div className="mt-1.5 flex items-center gap-1.5">
              <div className="h-1.5 flex-1 overflow-hidden rounded-full bg-slate-950/65">
                <div
                  className="h-full rounded-full bg-gradient-to-r from-cyan-400 to-teal-200 transition-all duration-150"
                  style={{ width: `${energyPct}%` }}
                />
              </div>
              <span className="text-[10px] font-bold tracking-wider text-cyan-200/90">
                {Math.round(snapshot.playerEnergy)}
              </span>
            </div>
            {/* Vigor / Esquiva ultrafino */}
            <div className="mt-1 h-1 w-28 overflow-hidden rounded-full bg-slate-950/50">
              <div
                className="h-full rounded-full bg-amber-300/85 transition-all duration-100"
                style={{ width: `${staminaPct}%` }}
              />
            </div>
          </div>
        </div>
        <div className="flex items-center gap-2 pl-10">
          <p className="text-[11px] font-semibold tracking-wide text-emerald-100/80 drop-shadow-[0_1px_2px_rgba(0,0,0,0.85)]">
            {snapshot.zoneName}
          </p>
          {snapshot.physicsMode && snapshot.physicsMode !== 'standard' && (
            <span className="rounded-full border border-cyan-300/40 bg-slate-950/70 px-2 py-0.5 text-[9px] font-black uppercase tracking-wider text-cyan-200">
              {snapshot.physicsMode === 'low_gravity'
                ? 'Baixa Gravidade'
                : snapshot.physicsMode === 'underwater'
                  ? 'Subaquático'
                  : 'Superfície Glacial'}
            </span>
          )}
        </div>
      </div>

      {/* 2. TOP-CENTER: Bussola Translucida Discreta + Objetivo Sutil */}
      <div className="absolute left-1/2 top-20 flex -translate-x-1/2 flex-col items-center sm:top-3.5">
        <div className="relative h-6 w-48 overflow-hidden rounded-full border border-white/15 bg-slate-950/35 sm:w-64">
          <div className="flex h-full items-center justify-between px-4 text-[10px] font-bold tracking-[0.22em] text-white/50">
            <span>O</span>
            <span>N</span>
            <span>L</span>
          </div>
          <div
            className="absolute top-1/2 flex -translate-x-1/2 -translate-y-1/2 items-center gap-1 transition-all duration-100"
            style={{ left: `${compass.offsetPercent}%` }}
          >
            <Compass className="h-3.5 w-3.5 text-amber-300 drop-shadow-[0_0_6px_rgba(251,191,36,0.9)]" />
            <span className="text-[9px] font-black text-amber-200">{compass.distanceMeters}m</span>
          </div>
        </div>
        <p className="mt-1 max-w-[240px] truncate text-center text-[11px] font-bold tracking-wide text-amber-100/95 drop-shadow-[0_1px_3px_rgba(0,0,0,0.95)] sm:max-w-xs">
          {snapshot.objectiveTitle}
        </p>
      </div>

      {/* 3. TOP-RIGHT: Icones Minimos sob Demanda (Diario, Som, Pausa) */}
      <div className="pointer-events-auto absolute right-3.5 top-3.5 flex items-center gap-1.5 sm:right-5 sm:top-4">
        <button
          type="button"
          onClick={onToggleJournal}
          aria-label="Abrir Diário de Exploração (J)"
          title="Diário de Exploração (J)"
          className="grid h-9 w-9 place-items-center rounded-full border border-white/20 bg-slate-950/50 text-emerald-100 transition hover:border-emerald-300/60 hover:bg-slate-900/75"
        >
          <BookOpen className="h-4 w-4" />
        </button>
        <button
          type="button"
          onClick={() => onUpdateSettings({ audioMuted: !settings.audioMuted })}
          aria-label={settings.audioMuted ? 'Ativar áudio (M)' : 'Silenciar áudio (M)'}
          title={settings.audioMuted ? 'Ativar áudio (M)' : 'Silenciar áudio (M)'}
          className="grid h-9 w-9 place-items-center rounded-full border border-white/20 bg-slate-950/50 text-cyan-100 transition hover:border-cyan-300/60 hover:bg-slate-900/75"
        >
          {settings.audioMuted ? <VolumeX className="h-4 w-4" /> : <Volume2 className="h-4 w-4" />}
        </button>
        <button
          type="button"
          onClick={onTogglePause}
          aria-label="Pausar e Configurações (Esc)"
          title="Menu e Configurações (Esc)"
          className="grid h-9 w-9 place-items-center rounded-full border border-white/20 bg-slate-950/50 text-white transition hover:border-amber-300/60 hover:bg-slate-900/75"
        >
          <Pause className="h-4 w-4" />
        </button>
      </div>

      {/* 4. BARRA CINEMATOGRAFICA DO GUARDIAO (Visivel apenas durante confronto ativo!) */}
      {snapshot.guardianActive && !snapshot.guardianPurified && (
        <div className="absolute left-1/2 top-16 w-[min(90vw,440px)] -translate-x-1/2 sm:top-20">
          <div className="flex items-center justify-between px-1 text-[11px] font-black tracking-[0.16em] drop-shadow-[0_1px_3px_rgba(0,0,0,0.95)]">
            <span className="flex items-center gap-1.5 uppercase text-amber-100">
              {snapshot.guardianPhase === 2 ? (
                <Flame className="h-3.5 w-3.5 text-orange-400" />
              ) : (
                <Shield className="h-3.5 w-3.5 text-teal-300" />
              )}
              {snapshot.guardianName || getActiveTerritory().guardian.name}
            </span>
            <span className="text-[10px] text-amber-200/90">
              {snapshot.guardianShielded
                ? 'ESCUDO DE CORRUPÇÃO'
                : snapshot.guardianVulnerable
                  ? 'VULNERÁVEL'
                  : snapshot.guardianPhase === 2
                    ? 'FASE II'
                    : 'FASE I'}
            </span>
          </div>
          <div className="mt-1 h-2.5 overflow-hidden rounded-full border border-amber-200/35 bg-slate-950/75 shadow-lg">
            <div
              className={`h-full rounded-full transition-all duration-150 ${
                snapshot.guardianShielded
                  ? 'bg-gradient-to-r from-amber-500 via-orange-400 to-yellow-200'
                  : snapshot.guardianPhase === 2
                    ? 'bg-gradient-to-r from-rose-600 via-orange-500 to-amber-300'
                    : 'bg-gradient-to-r from-teal-500 via-emerald-400 to-cyan-200'
              }`}
              style={{ width: `${bossPct}%` }}
            />
          </div>
        </div>
      )}

      {/* 5. DICA SUTIL DO BEIJA-LUZ / TOAST DE DESCOBERTA */}
      {(toast || snapshot.companionHint) && !paused && !journalOpen && (
        <div className="absolute bottom-24 left-1/2 w-[min(90vw,460px)] -translate-x-1/2 sm:bottom-20">
          {toast ? (
            <div
              className={`rounded-2xl border px-4 py-2.5 text-left shadow-xl ${
                toast.accent === 'cyan'
                  ? 'border-cyan-300/45 bg-slate-950/80'
                  : toast.accent === 'amber'
                    ? 'border-amber-300/45 bg-slate-950/80'
                    : 'border-emerald-300/45 bg-slate-950/80'
              }`}
            >
              <p className="text-xs font-black tracking-wider text-emerald-200">{toast.title}</p>
              <p className="mt-0.5 text-xs leading-relaxed text-slate-100">{toast.body}</p>
            </div>
          ) : (
            <div className="rounded-full border border-cyan-300/35 bg-slate-950/70 px-4 py-1.5 text-center text-xs font-semibold text-cyan-100 shadow-lg">
              {snapshot.companionHint}
            </div>
          )}
        </div>
      )}

      {/* 6. BOTTOM-LEFT: 3 Medalhoes Circulares Compactos de Habilidade */}
      <div className="pointer-events-auto absolute bottom-4 left-4 flex items-center gap-2.5 sm:bottom-6 sm:left-6">
        <button
          type="button"
          onClick={() => onAction('melee')}
          title="Golpe de Cajado (Clique Esq. / F)"
          className="group relative grid h-12 w-12 place-items-center rounded-full border border-emerald-200/45 bg-slate-950/60 shadow-lg transition hover:scale-105 hover:border-emerald-200"
        >
          <Swords className="h-5 w-5 text-emerald-200" />
          <span className="absolute -bottom-1.5 rounded bg-slate-950/90 px-1 text-[9px] font-black text-emerald-100">
            LMB
          </span>
        </button>

        <button
          type="button"
          onClick={() => onAction('magic')}
          title={`${snapshot.abilityName || getActiveTerritory().abilityName} (Q / Clique Dir.)`}
          className={`relative grid h-12 w-12 place-items-center rounded-full border shadow-lg transition ${
            magicReady
              ? 'border-cyan-300/75 bg-cyan-950/65 text-cyan-200 hover:scale-105'
              : 'border-white/15 bg-slate-950/55 text-slate-400'
          }`}
        >
          <Droplets className="h-5 w-5" />
          <span className="absolute -bottom-1.5 rounded bg-slate-950/90 px-1 text-[9px] font-black">
            {snapshot.waterPulseCooldown > 0.1 ? `${snapshot.waterPulseCooldown.toFixed(0)}s` : 'Q'}
          </span>
        </button>

        <button
          type="button"
          onClick={() => onAction('dodge')}
          title="Esquiva (C / Alt / K)"
          className={`relative grid h-12 w-12 place-items-center rounded-full border shadow-lg transition ${
            dodgeReady
              ? 'border-amber-200/55 bg-slate-950/60 text-amber-200 hover:scale-105'
              : 'border-white/15 bg-slate-950/50 text-slate-400'
          }`}
        >
          <Wind className="h-5 w-5" />
          <span className="absolute -bottom-1.5 rounded bg-slate-950/90 px-1 text-[9px] font-black">
            C/ALT
          </span>
        </button>
      </div>

      {/* 7. BOTTOM-RIGHT: Prompt Diegetico Contextual [E] + Dica Ultra-Discreta */}
      <div className="pointer-events-auto absolute bottom-4 right-4 flex flex-col items-end gap-2 sm:bottom-6 sm:right-6">
        {snapshot.activePrompt && !paused && !journalOpen && (
          <button
            type="button"
            onClick={() => onAction('interact')}
            className="flex items-center gap-2.5 rounded-full border border-emerald-200/70 bg-slate-950/75 px-4 py-2 text-left shadow-[0_0_20px_rgba(45,212,191,0.35)] transition hover:scale-105"
          >
            <span className="grid h-7 w-7 place-items-center rounded-full bg-emerald-400 text-xs font-black text-slate-950">
              E
            </span>
            <div>
              <p className="text-xs font-black text-white">{snapshot.activePrompt.label}</p>
              <p className="text-[10px] text-emerald-200/85">{snapshot.activePrompt.sublabel}</p>
            </div>
          </button>
        )}

        <div className="hidden items-center gap-2 text-[10px] font-semibold text-white/60 drop-shadow-[0_1px_2px_rgba(0,0,0,0.9)] sm:flex">
          <span>WASD Mover</span>
          <span>·</span>
          <span>Shift Correr</span>
          <span>·</span>
          <span>C/Alt Esquivar</span>
          <span>·</span>
          <span>Espaço Saltar</span>
          <span>·</span>
          <span>Arrastar Câmera 360°</span>
          {snapshot.guardianActive && (
            <>
              <span>·</span>
              <span>Tab Foco</span>
            </>
          )}
        </div>

        {/* Controles de Toque Compactos Mobile (<sm) */}
        {onTouchMove && (
          <div className="flex items-center gap-2 sm:hidden">
            <button
              type="button"
              onTouchStart={() => onTouchMove(0, 1)}
              onTouchEnd={() => onTouchMove(0, 0)}
              onMouseDown={() => onTouchMove(0, 1)}
              onMouseUp={() => onTouchMove(0, 0)}
              className="rounded-full border border-white/25 bg-slate-950/65 px-3.5 py-2 text-xs font-black"
            >
              AVANÇAR
            </button>
            <button
              type="button"
              onClick={() => onAction('jump')}
              className="rounded-full border border-emerald-300/45 bg-slate-950/65 px-3 py-2 text-xs font-black text-emerald-200"
            >
              SALTAR
            </button>
          </div>
        )}
      </div>

      {/* 8. DRAWER SOB DEMANDA: DIARIO DE CAMPO DO TERRITORIO ATIVO (Tecla J) */}
      {journalOpen && (() => {
        const activeManifest = getActiveTerritory();
        const copy = getTerritoryGameplayCopy(activeManifest);
        const activeClues = getActiveEcologyClues();
        const activeRelics = getActiveWorldRelics();
        return (
        <div className="pointer-events-auto fixed inset-0 z-40 grid place-items-center bg-slate-950/75 p-4">
          <section
            role="dialog"
            aria-modal="true"
            aria-label={copy.journalAriaLabel}
            className="max-h-[86vh] w-full max-w-2xl overflow-y-auto rounded-3xl border border-emerald-200/30 bg-[#0b1918] p-6 text-white shadow-2xl"
          >
            <div className="flex items-center justify-between border-b border-white/10 pb-3">
              <div>
                <p className="text-[11px] font-black tracking-[0.2em] text-emerald-300">DIÁRIO DE CAMPO · IARA</p>
                <h2 className="text-xl font-black">{copy.journalHeading}</h2>
              </div>
              <button
                type="button"
                onClick={onToggleJournal}
                className="grid h-9 w-9 place-items-center rounded-full bg-white/10 hover:bg-white/20"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            <div className="mt-4 grid gap-4 sm:grid-cols-2">
              <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
                <p className="text-xs font-black tracking-wider text-cyan-200">
                  {copy.cluesSectionTitle} ({snapshot.discoveredClues.length}/{activeClues.length})
                </p>
                <ul className="mt-2 space-y-2 text-xs">
                  {activeClues.map((clue) => {
                    const found = snapshot.discoveredClues.includes(clue.id);
                    return (
                      <li key={clue.id} className="rounded-xl bg-black/25 p-2.5">
                        <p className="font-bold text-white">{found ? clue.title : 'Pista ainda não investigada'}</p>
                        <p className="mt-0.5 text-slate-300">{found ? clue.summary : copy.clueUndiscoveredHint}</p>
                      </li>
                    );
                  })}
                </ul>
              </div>

              <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
                <p className="text-xs font-black tracking-wider text-amber-200">
                  RELÍQUIAS DO TERRITÓRIO ({snapshot.discoveredRelics.length}/{activeRelics.length})
                </p>
                <ul className="mt-2 space-y-2 text-xs">
                  {activeRelics.map((r) => {
                    const found = snapshot.discoveredRelics.includes(r.id);
                    return (
                      <li key={r.id} className="rounded-xl bg-black/25 p-2.5">
                        <p className="font-bold text-white">{found ? `${r.name} (${r.region})` : `Relíquia oculta · ${r.region}`}</p>
                        <p className="mt-0.5 text-slate-300">{found ? r.fact : copy.relicBonusHint}</p>
                      </li>
                    );
                  })}
                </ul>
              </div>
            </div>

            {journal.learnedEntries.length > 0 && (
              <div className="mt-4 rounded-2xl border border-white/10 bg-white/5 p-4">
                <p className="text-xs font-black tracking-wider text-emerald-200">
                  ANOTAÇÕES DOS MARCOS DO SABER ({journal.learnedEntries.length})
                </p>
                <div className="mt-2 space-y-2 text-xs text-slate-200">
                  {journal.learnedEntries.slice(0, 5).map((entry) => (
                    <div key={entry.id} className="rounded-xl bg-black/25 p-2.5">
                      <p className="font-bold text-emerald-200">{entry.topic}</p>
                      <p className="mt-0.5">{entry.explanation}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </section>
        </div>
        );
      })()}

      {/* 9. MENU DE PAUSA E PERFIS GRAFICOS (Tecla Esc) */}
      {paused && (
        <div className="pointer-events-auto fixed inset-0 z-50 grid place-items-center bg-slate-950/75 p-4">
          <section
            role="dialog" aria-modal="true" aria-label="Jogo pausado"
            className="w-full max-w-md rounded-3xl border border-emerald-200/30 bg-[#0b1918] p-6 text-white shadow-2xl"
          >
            <p className="text-[11px] font-black tracking-[0.22em] text-emerald-300">
              TERRAVOX · {(snapshot.zoneName || 'AVENTURA 3D').toUpperCase()}
            </p>
            <h2 className="mt-1 text-2xl font-black">Jogo Pausado</h2>

            {/* Seletor dos 3 Perfis Graficos (NC-006 / Secao 25) */}
            <div className="mt-5">
              <p className="text-xs font-black tracking-wider text-cyan-200">PERFIL GRÁFICO</p>
              <div className="mt-2 grid grid-cols-3 gap-2">
                {(['economic', 'balanced', 'cinematic'] as GraphicsProfileId[]).map((pid) => {
                  const cfg = GRAPHICS_PROFILES[pid];
                  const active = settings.graphicsProfile === pid;
                  return (
                    <button
                      key={pid}
                      type="button"
                      onClick={() => onUpdateSettings({ graphicsProfile: pid, lowQuality: pid === 'economic' })}
                      className={`rounded-xl border px-2 py-2.5 text-xs font-black transition ${
                        active
                          ? 'border-emerald-300 bg-emerald-400/20 text-emerald-100'
                          : 'border-white/15 bg-white/5 text-slate-300 hover:bg-white/10'
                      }`}
                    >
                      {cfg.label}
                    </button>
                  );
                })}
              </div>
              <p className="mt-1.5 text-[11px] text-slate-300">
                {GRAPHICS_PROFILES[settings.graphicsProfile].description}
              </p>
            </div>

            {/* Volume & Sensibilidade da Camera */}
            <div className="mt-4 space-y-3 rounded-2xl border border-white/10 bg-white/5 p-3.5 text-xs">
              <label className="flex items-center justify-between gap-3">
                <span className="font-bold">Volume</span>
                <input
                  type="range"
                  min={0}
                  max={1}
                  step={0.05}
                  value={settings.masterVolume}
                  onChange={(e) => onUpdateSettings({ masterVolume: Number(e.target.value) })}
                  className="w-36 accent-emerald-400"
                />
              </label>
              <label className="flex items-center justify-between gap-3">
                <span className="font-bold">Sensibilidade da Câmera</span>
                <input
                  type="range"
                  min={0.4}
                  max={2.2}
                  step={0.1}
                  value={settings.cameraSensitivity}
                  onChange={(e) => onUpdateSettings({ cameraSensitivity: Number(e.target.value) })}
                  className="w-36 accent-cyan-400"
                />
              </label>
              <label className="flex cursor-pointer items-center justify-between">
                <span className="font-bold">Redução de movimento</span>
                <input
                  type="checkbox"
                  checked={settings.reducedMotion}
                  onChange={(e) => onUpdateSettings({ reducedMotion: e.target.checked })}
                  className="h-4 w-4 accent-emerald-400"
                />
              </label>
            </div>

            <div className="mt-5 flex flex-col gap-2">
              <button
                type="button"
                onClick={onTogglePause}
                className="w-full rounded-xl bg-emerald-400 py-3 text-sm font-black text-slate-950 transition hover:bg-emerald-300"
              >
                CONTINUAR AVENTURA
              </button>
              <button
                type="button"
                onClick={onLeave}
                className="w-full rounded-xl border border-white/20 bg-white/5 py-2.5 text-xs font-bold text-slate-200 transition hover:bg-white/10"
              >
                Voltar ao mapa
              </button>
            </div>
          </section>
        </div>
      )}
    </div>
  );
}
