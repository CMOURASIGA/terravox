import { useCallback, useEffect, useRef, useState } from 'react';
import { BookOpen, Sparkles, Volume2, VolumeX, X } from 'lucide-react';
import { canStand } from '../lib/forestNavigation';
import { forestAudio } from '../lib/forestAudio';
import { BRAZIL_FOREST_RELICS, type ForestRelic } from '../lib/brazilRelics';
import { progressRepository, type GameSettings, type LearningEntry } from '../lib/progressRepository';
import { Forest3D } from './Forest3D';
import type { ForestPosition } from './Forest3D';
import type { GuardianAnimState } from './ForestCinematicAssets';
import type { CombatFxEvent } from './ForestMagicFX';

const INITIAL = { x: 0, z: 7 };

export type ForestMission = {
  title: string;
  target: ForestPosition;
  completedTargets?: ForestPosition[];
  objective: string;
  action: string;
  progress: string;
  energy: number;
  bossHp?: number;
  streak?: number;
  feedback: string;
  lastExplanation?: { topic: string; text: string } | null;
  combatEvent?: CombatFxEvent | null;
  guardianAnim?: GuardianAnimState;
  damageFlash?: { id: number; kind: 'hit' | 'player-hurt'; amount: number } | null;
  ready: boolean;
  busy: boolean;
  boss: boolean;
  activate: () => void;
  retry?: () => void;
  playerName?: string;
  learnedEntries?: LearningEntry[];
  onCollectRelic?: (relic: ForestRelic) => void;
  discoveredRelics?: string[];
};

export function Arena3DPreview({ onBack, mission }: { onBack: () => void; mission?: ForestMission }) {
  const [settings, setSettings] = useState<GameSettings>(() => progressRepository.loadSettings());
  const [position, setPosition] = useState<ForestPosition>(INITIAL);
  const [moving, setMoving] = useState(false);
  const [sprinting, setSprinting] = useState(false);
  const [paused, setPaused] = useState(false);
  const [journalOpen, setJournalOpen] = useState(false);
  const [portalReached, setPortalReached] = useState(false);
  const [active, setActive] = useState(false);
  const [interacting, setInteracting] = useState(false);
  const [pulseId, setPulseId] = useState(0);
  const [pulseBoost, setPulseBoost] = useState(0);
  const [pulseCooldown, setPulseCooldown] = useState(false);
  const [metrics, setMetrics] = useState('');
  const [message, setMessage] = useState('Use WASD ou as setas para caminhar. Pressione Q para emitir o Pulso Espiritual.');
  const [relicBanner, setRelicBanner] = useState<ForestRelic | null>(null);
  const [dismissedExplanationText, setDismissedExplanationText] = useState<string | null>(null);
  const [localRelics, setLocalRelics] = useState<string[]>(() =>
    mission?.discoveredRelics ?? progressRepository.loadJournal(mission?.playerName || 'exploracao').discoveredRelics,
  );
  const [flashVisible, setFlashVisible] = useState<'hit' | 'player-hurt' | null>(null);

  const discoveredRelics = mission?.discoveredRelics ?? localRelics;
  const low = settings.lowQuality;
  const showMetrics = settings.showMetrics;
  const reducedMotion = settings.reducedMotion;

  const updateSettings = useCallback((patch: Partial<GameSettings>) => {
    setSettings((prev) => {
      const next = { ...prev, ...patch };
      progressRepository.saveSettings(next);
      return next;
    });
  }, []);

  // Sync audio configuration and stop ambience on exit
  useEffect(() => {
    forestAudio.configure(settings.audioMuted, settings.masterVolume);
  }, [settings.audioMuted, settings.masterVolume]);

  useEffect(() => {
    forestAudio.setMode(mission?.boss ? 'boss' : 'explore');
  }, [mission?.boss]);

  useEffect(() => () => forestAudio.stop(), []);

  // Trigger brief interact cast animation on combat attack too
  useEffect(() => {
    if (!mission?.combatEvent) return;
    if (mission.combatEvent.kind === 'attack' || mission.combatEvent.kind === 'purify') {
      setInteracting(true);
    }
  }, [mission?.combatEvent]);

  // Brief damage / hit overlay flash respecting reducedMotion
  useEffect(() => {
    if (!mission?.damageFlash) return;
    setFlashVisible(mission.damageFlash.kind);
    const timer = window.setTimeout(() => setFlashVisible(null), reducedMotion ? 250 : 650);
    return () => window.clearTimeout(timer);
  }, [mission?.damageFlash, reducedMotion]);

  useEffect(() => {
    if (!interacting || paused) return;
    const timer = window.setTimeout(() => setInteracting(false), 1250);
    return () => window.clearTimeout(timer);
  }, [interacting, paused]);

  const keys = useRef(new Set<string>());
  const positionRef = useRef(INITIAL);
  const destination = useRef<ForestPosition | null>(null);
  const portalRef = useRef(false);
  const pausedRef = useRef(false);
  const relicsRef = useRef<string[]>(discoveredRelics);
  relicsRef.current = discoveredRelics;

  const unlockAudio = useCallback(() => {
    forestAudio.unlockAndStart(mission?.boss ? 'boss' : 'explore');
  }, [mission?.boss]);

  const collectRelic = useCallback(
    (relic: ForestRelic) => {
      if (relicsRef.current.includes(relic.id)) return;
      forestAudio.playRelicPickup();
      setRelicBanner(relic);
      if (mission?.onCollectRelic) {
        mission.onCollectRelic(relic);
      } else {
        const next = [...relicsRef.current, relic.id];
        setLocalRelics(next);
        const owner = mission?.playerName || 'exploracao';
        const j = progressRepository.loadJournal(owner);
        progressRepository.saveJournal(owner, { ...j, discoveredRelics: next });
      }
      window.setTimeout(() => {
        setRelicBanner((current) => (current?.id === relic.id ? null : current));
      }, 5200);
    },
    [mission],
  );

  const triggerSpiritPulse = useCallback(() => {
    if (pausedRef.current || mission?.busy || pulseCooldown) return;
    unlockAudio();
    forestAudio.playSpiritPulse();
    setPulseId((n) => n + 1);
    setPulseBoost(1);
    setPulseCooldown(true);
    setInteracting(true);
    const { x, z } = positionRef.current;
    // Spirit Pulse can also resonate and collect any Semente de Luz within 4.5 m
    for (const relic of BRAZIL_FOREST_RELICS) {
      if (!relicsRef.current.includes(relic.id) && Math.hypot(x - relic.x, z - relic.z) <= 4.5) {
        collectRelic(relic);
      }
    }
    if (!mission) {
      setMessage('Pulso Espiritual emitido! O beija-luz ilumina o caminho até o portal.');
    }
    window.setTimeout(() => setPulseBoost(0), 1700);
    window.setTimeout(() => setPulseCooldown(false), 2400);
  }, [collectRelic, mission, pulseCooldown, unlockAudio]);

  const togglePause = () => {
    pausedRef.current = !pausedRef.current;
    setPaused(pausedRef.current);
    if (pausedRef.current) setJournalOpen(false);
    keys.current.clear();
    destination.current = null;
    setMoving(false);
    setSprinting(false);
  };

  useEffect(() => {
    if (mission?.busy) {
      keys.current.clear();
      destination.current = null;
      setMoving(false);
      setSprinting(false);
    }
  }, [mission?.busy]);

  const activatePortal = useCallback(() => {
    unlockAudio();
    const { x, z } = positionRef.current;
    if (mission) {
      if (mission.ready && !mission.busy && !pausedRef.current && Math.hypot(x - mission.target.x, z - mission.target.z) <= 2.2) {
        forestAudio.playUiTick();
        mission.activate();
      }
      return;
    }
    if (pausedRef.current || Math.hypot(x, z + 24) >= 3.4 || active) return;
    setActive(true);
    setInteracting(true);
    forestAudio.playPortalAwaken();
    setMessage('Portal ativado. O beija-luz despertou a passagem da floresta.');
  }, [active, mission, unlockAudio]);

  const move = useCallback(
    (next: ForestPosition) => {
      let x = Math.max(-20, Math.min(20, next.x));
      let z = Math.max(-28, Math.min(18, next.z));
      const old = positionRef.current;
      if (!canStand(x, old.z)) x = old.x;
      if (!canStand(x, z)) z = old.z;
      if (x === old.x && z === old.z) destination.current = null;
      positionRef.current = { x, z };
      setPosition({ x, z });
      if (Math.hypot(x, z + 24) < 3.4 && !portalRef.current) {
        portalRef.current = true;
        setPortalReached(true);
        forestAudio.playRelicPickup();
        setMessage('Portal descoberto! Continue explorando a floresta livremente.');
      }
      // Passive proximity pickup for Sementes de Luz
      for (const relic of BRAZIL_FOREST_RELICS) {
        if (!relicsRef.current.includes(relic.id) && Math.hypot(x - relic.x, z - relic.z) <= 1.85) {
          collectRelic(relic);
        }
      }
    },
    [collectRelic],
  );

  useEffect(() => {
    const down = (e: KeyboardEvent) => {
      if (mission?.busy) return;
      const lower = e.key.toLowerCase();
      if (lower === 'e' && !e.repeat) activatePortal();
      if (lower === 'q' && !e.repeat) {
        e.preventDefault();
        triggerSpiritPulse();
        return;
      }
      if (lower === 'm' && !e.repeat) {
        updateSettings({ audioMuted: !settings.audioMuted });
        return;
      }
      if (lower === 'j' && !e.repeat && !pausedRef.current) {
        setJournalOpen((open) => !open);
        return;
      }
      if (e.key.toLowerCase() === 'escape') {
        e.preventDefault();
        if (!e.repeat) togglePause();
        return;
      }
      if (['w', 'a', 's', 'd', 'arrowup', 'arrowdown', 'arrowleft', 'arrowright', 'shift'].includes(lower)) {
        const target = e.target;
        if (target instanceof HTMLElement && (target.isContentEditable || ['INPUT', 'TEXTAREA', 'SELECT'].includes(target.tagName))) return;
        e.preventDefault();
        if (pausedRef.current) return;
        unlockAudio();
        const key = lower;
        keys.current.add(key);
        // Sprint must not cancel an active click-to-move destination.
        if (key !== 'shift') destination.current = null;
      }
    };
    const up = (e: KeyboardEvent) => keys.current.delete(e.key.toLowerCase());
    const blur = () => {
      keys.current.clear();
      setMoving(false);
      setSprinting(false);
    };
    const visibility = () => {
      if (document.hidden && !pausedRef.current) {
        pausedRef.current = true;
        setPaused(true);
        keys.current.clear();
        setMoving(false);
        setSprinting(false);
      }
    };
    window.addEventListener('keydown', down);
    window.addEventListener('keyup', up);
    window.addEventListener('blur', blur);
    document.addEventListener('visibilitychange', visibility);
    let raf = 0;
    let last = performance.now();
    const tick = (now: number) => {
      const dt = Math.min(0.25, (now - last) / 1000);
      last = now;
      if (pausedRef.current || mission?.busy) {
        raf = requestAnimationFrame(tick);
        return;
      }
      const pressed = keys.current;
      const dx = Number(pressed.has('d') || pressed.has('arrowright')) - Number(pressed.has('a') || pressed.has('arrowleft'));
      const dz = Number(pressed.has('s') || pressed.has('arrowdown')) - Number(pressed.has('w') || pressed.has('arrowup'));
      let nextX = dx;
      let nextZ = dz;
      if (!dx && !dz && destination.current) {
        nextX = destination.current.x - positionRef.current.x;
        nextZ = destination.current.z - positionRef.current.z;
        if (Math.hypot(nextX, nextZ) < 0.15) {
          destination.current = null;
          nextX = 0;
          nextZ = 0;
        }
      }
      const distance = Math.hypot(nextX, nextZ);
      const isMovingNow = distance > 0.01;
      setMoving((previous) => (previous === isMovingNow ? previous : isMovingNow));
      const running = pressed.has('shift') && isMovingNow;
      setSprinting((previous) => (previous === running ? previous : running));
      const speed = running ? 8.2 : 5.2;
      if (isMovingNow) {
        forestAudio.playFootstep(running);
        const step = destination.current && !dx && !dz ? Math.min(distance, dt * speed) : dt * speed;
        const count = Math.ceil(step / 0.18);
        for (let part = 0; part < count; part++) {
          const previous = positionRef.current;
          move({ x: previous.x + (nextX / distance) * (step / count), z: previous.z + (nextZ / distance) * (step / count) });
        }
        if (destination.current && !dx && !dz && step >= distance) destination.current = null;
      }
      raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => {
      cancelAnimationFrame(raf);
      keys.current.clear();
      window.removeEventListener('keydown', down);
      window.removeEventListener('keyup', up);
      window.removeEventListener('blur', blur);
      document.removeEventListener('visibilitychange', visibility);
    };
  }, [move, activatePortal, triggerSpiritPulse, unlockAudio, updateSettings, settings.audioMuted, mission?.busy]);

  const resetExplorer = () => {
    keys.current.clear();
    destination.current = null;
    pausedRef.current = false;
    setPaused(false);
    positionRef.current = INITIAL;
    setPosition(INITIAL);
    setMoving(false);
    setSprinting(false);
    portalRef.current = false;
    setPortalReached(false);
    setActive(false);
    setInteracting(false);
    setMessage('Exploração reiniciada. Siga pela floresta até encontrar o portal.');
  };

  const portalDistance = Math.hypot(position.x, position.z + 24);
  const progress = Math.max(0, Math.min(100, Math.round((1 - portalDistance / 32) * 100)));
  const lateralOffset = -position.x;
  const directionLabel =
    position.z < -24
      ? 'Atrás de você'
      : Math.abs(lateralOffset) < 2.5
        ? 'À frente'
        : lateralOffset < 0
          ? 'À esquerda'
          : 'À direita';

  const navigate = (target: ForestPosition) => {
    if (pausedRef.current) return;
    unlockAudio();
    destination.current = { x: Math.max(-20, Math.min(20, target.x)), z: Math.max(-28, Math.min(18, target.z)) };
  };

  const inMissionRange = Boolean(
    mission && mission.ready && Math.hypot(position.x - mission.target.x, position.z - mission.target.z) <= 2.2,
  );
  const bossHp = mission?.bossHp ?? 100;
  const bossPhase = bossHp <= 50 ? 2 : 1;
  const showExplanation =
    Boolean(mission?.lastExplanation) && mission?.lastExplanation?.text !== dismissedExplanationText;

  return (
    <main className="relative flex h-[100dvh] min-h-[480px] flex-col overflow-hidden bg-[#071528] text-white">
      <header className="pointer-events-none absolute inset-x-0 top-0 z-10 flex flex-wrap items-start justify-between gap-2 bg-gradient-to-b from-black/70 via-black/35 to-transparent px-4 pb-9 pt-3 sm:px-8 sm:pt-4">
        <div>
          <p className="text-[10px] font-black tracking-[.22em] text-cyan-300">TERRAVOX</p>
          <h1 className="font-serif text-lg tracking-wide drop-shadow-md sm:text-2xl">
            {mission?.title ?? 'Floresta do Brasil · Trilha do Portal'}
          </h1>
        </div>
        <div className="pointer-events-auto flex max-w-full flex-wrap items-center gap-1 sm:gap-2">
          <button
            type="button"
            onClick={triggerSpiritPulse}
            disabled={pulseCooldown}
            title="Emitir Pulso Espiritual (Q)"
            className="hidden items-center gap-1.5 rounded-xl border border-emerald-300/40 bg-emerald-950/80 px-3 py-2 text-sm font-bold text-emerald-100 hover:bg-emerald-900/85 disabled:opacity-50 sm:flex"
          >
            <Sparkles className="h-4 w-4 text-amber-200" />
            <span>Pulso (Q)</span>
          </button>
          <button
            type="button"
            onClick={() => {
              unlockAudio();
              updateSettings({ audioMuted: !settings.audioMuted });
            }}
            aria-label={settings.audioMuted ? 'Ativar som' : 'Silenciar som'}
            title={settings.audioMuted ? 'Ativar som (M)' : 'Silenciar som (M)'}
            className="rounded-xl border border-white/25 bg-slate-950/75 p-1.5 text-white hover:bg-white/10 sm:p-2"
          >
            {settings.audioMuted ? <VolumeX className="h-4 w-4 text-rose-300" /> : <Volume2 className="h-4 w-4 text-cyan-200" />}
          </button>
          <button
            type="button"
            onClick={() => setJournalOpen((open) => !open)}
            aria-label="Abrir Diário da Floresta"
            title="Diário da Floresta (J)"
            className="flex items-center gap-1 rounded-xl border border-white/25 bg-slate-950/75 px-2 py-1.5 text-[11px] font-bold hover:bg-white/10 sm:px-2.5 sm:py-2 sm:text-sm"
          >
            <BookOpen className="h-4 w-4 text-amber-200" />
            <span className="hidden md:inline">Diário</span>
            <span className="rounded bg-amber-300/20 px-1 text-[10px] text-amber-200">
              {discoveredRelics.length}/{BRAZIL_FOREST_RELICS.length}
            </span>
          </button>
          <button
            type="button"
            onClick={togglePause}
            className="rounded-xl border border-white/25 bg-slate-950/75 px-2 py-1.5 text-[11px] font-bold hover:bg-white/10 sm:px-3 sm:py-2 sm:text-sm"
          >
            {paused ? 'Continuar' : 'Pausar'}
          </button>
          <button
            type="button"
            onClick={resetExplorer}
            className="rounded-xl border border-white/25 bg-slate-950/75 px-2 py-1.5 text-[11px] font-bold hover:bg-white/10 sm:px-3 sm:py-2 sm:text-sm"
          >
            Reiniciar
          </button>
          <button
            type="button"
            onClick={onBack}
            className="rounded-xl border border-white/25 bg-slate-950/75 px-2 py-1.5 text-[11px] font-bold hover:bg-white/10 sm:px-3 sm:py-2 sm:text-sm"
          >
            Voltar ao mapa
          </button>
        </div>
      </header>

      <section className="relative min-h-0 flex-1" aria-label="Floresta 3D explorável">
        <Forest3D
          checkpoint={mission?.ready ? mission.target : undefined}
          completedCheckpoints={mission?.completedTargets}
          position={position}
          moving={moving}
          onNavigate={navigate}
          sprinting={sprinting}
          active={mission ? mission.boss || (mission.bossHp === 0) : active}
          low={low}
          reducedMotion={reducedMotion}
          report={showMetrics ? setMetrics : undefined}
          interacting={interacting}
          paused={paused || mission?.busy}
          portalReached={portalReached}
          showGuardian={Boolean(mission)}
          bossActive={Boolean(mission?.boss)}
          bossHp={bossHp}
          guardianAnim={mission?.guardianAnim ?? (mission?.boss ? 'battle' : 'vigil')}
          pulseId={pulseId}
          pulseBoost={pulseBoost}
          combatEvent={mission?.combatEvent ?? null}
          discoveredRelics={discoveredRelics}
        />

        {/* Subtle combat hit/hurt screen vignette */}
        {flashVisible && (
          <div
            aria-hidden="true"
            className={`pointer-events-none absolute inset-0 z-10 transition-opacity duration-300 ${
              flashVisible === 'player-hurt'
                ? 'bg-[radial-gradient(circle,transparent_45%,rgba(225,45,60,0.42)_100%)]'
                : 'bg-[radial-gradient(circle,rgba(94,255,220,0.16)_0%,transparent_65%)]'
            }`}
          />
        )}

        {/* Guardian Boss Health Bar (visible during Guardian confrontation) */}
        {mission?.boss && (
          <div className="pointer-events-none absolute left-1/2 top-20 z-10 w-[min(24rem,calc(100%-2rem))] -translate-x-1/2 rounded-2xl border border-amber-200/40 bg-slate-950/88 px-4 py-2.5 shadow-2xl">
            <div className="flex items-center justify-between text-xs font-black">
              <span className="tracking-wider text-amber-200">
                GUARDIÃO DAS RAÍZES · FASE {bossPhase}
              </span>
              <span className="tabular-nums text-cyan-100">{bossHp}/100</span>
            </div>
            <div
              role="progressbar"
              aria-label="Energia do Guardião"
              aria-valuemin={0}
              aria-valuemax={100}
              aria-valuenow={bossHp}
              className="mt-1.5 h-2.5 overflow-hidden rounded-full bg-slate-800"
            >
              <div
                className={`h-full rounded-full transition-all duration-500 ${
                  bossPhase === 2
                    ? 'bg-gradient-to-r from-rose-500 via-orange-400 to-amber-300'
                    : 'bg-gradient-to-r from-emerald-400 via-teal-300 to-amber-300'
                }`}
                style={{ width: `${bossHp}%` }}
              />
            </div>
          </div>
        )}

        {/* Relic Discovery Notification Toast */}
        {relicBanner && (
          <aside
            role="status"
            className="pointer-events-none absolute right-4 top-24 z-20 max-w-xs rounded-2xl border border-emerald-300/50 bg-slate-950/92 p-3.5 shadow-2xl"
          >
            <p className="text-[10px] font-black tracking-[.18em] text-emerald-300">
              SEMENTE DE LUZ DESCOBERTA · {relicBanner.category.toUpperCase()}
            </p>
            <p className="mt-1 font-serif text-base font-bold text-amber-200">{relicBanner.name}</p>
            <p className="mt-1 text-xs leading-relaxed text-slate-200">{relicBanner.fact}</p>
          </aside>
        )}

        {/* Non-blocking Educational Explanation Card ("Sabedoria da Floresta") */}
        {showExplanation && mission?.lastExplanation && (
          <aside className="absolute bottom-20 right-4 z-10 max-w-sm rounded-2xl border border-cyan-200/40 bg-slate-950/90 p-3.5 text-xs shadow-2xl">
            <div className="flex items-start justify-between gap-2">
              <p className="text-[10px] font-black tracking-[.18em] text-cyan-200">
                SABEDORIA DA FLORESTA · {mission.lastExplanation.topic.toUpperCase()}
              </p>
              <button
                type="button"
                aria-label="Fechar explicação"
                onClick={() => setDismissedExplanationText(mission.lastExplanation?.text ?? null)}
                className="rounded p-0.5 text-slate-300 hover:bg-white/10"
              >
                <X className="h-3.5 w-3.5" />
              </button>
            </div>
            <p className="mt-1.5 leading-relaxed text-slate-100">{mission.lastExplanation.text}</p>
          </aside>
        )}

        {/* Diário da Floresta Drawer */}
        {journalOpen && !paused && (
          <div
            className="absolute inset-0 z-20 flex items-center justify-center bg-slate-950/70 p-4 backdrop-blur-sm"
            role="dialog"
            aria-modal="true"
            aria-label="Diário da Floresta"
          >
            <div className="max-h-[82vh] w-full max-w-lg overflow-y-auto rounded-2xl border border-emerald-200/30 bg-slate-900/95 p-5 shadow-2xl">
              <div className="flex items-center justify-between gap-2 border-b border-white/10 pb-3">
                <div>
                  <p className="text-[10px] font-black tracking-[.2em] text-emerald-300">DIÁRIO DE CAMPO · MATA ATLÂNTICA</p>
                  <h2 className="font-serif text-xl font-bold">Descobertas de Iara</h2>
                </div>
                <button
                  type="button"
                  onClick={() => setJournalOpen(false)}
                  aria-label="Fechar diário"
                  className="rounded-lg border border-white/15 p-1.5 hover:bg-white/10"
                >
                  <X className="h-4 w-4" />
                </button>
              </div>
              <div className="mt-4">
                <h3 className="text-xs font-black tracking-wider text-amber-200">
                  SEMENTES DE LUZ ({discoveredRelics.length}/{BRAZIL_FOREST_RELICS.length})
                </h3>
                <div className="mt-2 space-y-2">
                  {BRAZIL_FOREST_RELICS.map((relic) => {
                    const found = discoveredRelics.includes(relic.id);
                    return (
                      <div
                        key={relic.id}
                        className={`rounded-xl border p-3 text-xs ${
                          found ? 'border-emerald-300/30 bg-emerald-950/40' : 'border-white/10 bg-white/5 opacity-60'
                        }`}
                      >
                        <p className="font-bold text-amber-200">
                          {found ? `${relic.name} · ${relic.category}` : 'Semente não descoberta — use o Pulso Espiritual (Q) fora da trilha'}
                        </p>
                        {found && <p className="mt-1 text-slate-200">{relic.fact}</p>}
                      </div>
                    );
                  })}
                </div>
              </div>
              {mission?.learnedEntries && mission.learnedEntries.length > 0 && (
                <div className="mt-5">
                  <h3 className="text-xs font-black tracking-wider text-cyan-200">
                    CONHECIMENTOS CONQUISTADOS ({mission.learnedEntries.length})
                  </h3>
                  <div className="mt-2 space-y-2">
                    {mission.learnedEntries.slice(0, 10).map((entry) => (
                      <div key={entry.id} className="rounded-xl border border-cyan-300/20 bg-cyan-950/35 p-3 text-xs">
                        <p className="font-bold text-cyan-100">{entry.topic}</p>
                        <p className="mt-1 text-slate-200">{entry.explanation}</p>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        )}

        {/* Pause Dialog */}
        {paused && (
          <div className="absolute inset-0 z-20 flex items-center justify-center bg-slate-950/70 p-4 backdrop-blur-sm" role="dialog" aria-modal="true" aria-label="Jogo pausado">
            <div className="w-full max-w-sm rounded-2xl border border-white/20 bg-slate-900 p-6 text-center shadow-2xl">
              <h2 className="text-2xl font-black">Exploração pausada</h2>
              <p className="mt-2 text-sm text-slate-300">
                WASD ou setas para caminhar, Shift para correr, Q para Pulso Espiritual, E para interagir e M para silenciar. Clique no chão para escolher um destino.
              </p>
              <fieldset className="mt-4 grid gap-2.5 text-left text-sm">
                <legend className="mb-1.5 font-bold text-cyan-200">Desempenho, Áudio e Acessibilidade</legend>
                <label className="flex items-center gap-2">
                  <input
                    type="checkbox"
                    checked={low}
                    onChange={(e) => updateSettings({ lowQuality: e.target.checked })}
                  />
                  Reduzir resolução 3D para 75%
                </label>
                <label className="flex items-center gap-2">
                  <input
                    type="checkbox"
                    checked={reducedMotion}
                    onChange={(e) => updateSettings({ reducedMotion: e.target.checked })}
                  />
                  Movimento reduzido (sem tremor de câmera)
                </label>
                <label className="flex items-center gap-2">
                  <input
                    type="checkbox"
                    checked={settings.audioMuted}
                    onChange={(e) => updateSettings({ audioMuted: e.target.checked })}
                  />
                  Silenciar paisagem sonora e efeitos
                </label>
                <label className="grid gap-1 text-xs text-slate-300">
                  Volume ({Math.round(settings.masterVolume * 100)}%)
                  <input
                    type="range"
                    min={0}
                    max={1}
                    step={0.05}
                    value={settings.masterVolume}
                    onChange={(e) => updateSettings({ masterVolume: Number(e.target.value), audioMuted: false })}
                  />
                </label>
                <label className="flex items-center gap-2">
                  <input
                    type="checkbox"
                    checked={showMetrics}
                    onChange={(e) => updateSettings({ showMetrics: e.target.checked })}
                  />
                  Mostrar FPS e chamadas de desenho
                </label>
              </fieldset>
              <button
                type="button"
                onClick={togglePause}
                autoFocus
                className="mt-5 w-full rounded-xl bg-cyan-300 px-5 py-3 font-bold text-slate-950 hover:bg-cyan-200"
              >
                Continuar exploração
              </button>
              <button
                type="button"
                onClick={resetExplorer}
                className="mt-2 w-full rounded-xl border border-white/25 px-5 py-3 font-semibold hover:bg-white/10"
              >
                Reiniciar exploração
              </button>
            </div>
          </div>
        )}

        {/* Mission HUD */}
        {mission && (
          <aside className="absolute left-3 top-28 z-10 w-64 rounded-2xl border border-white/15 bg-slate-950/88 px-4 py-3 text-sm text-white shadow-xl sm:left-5 sm:top-20">
            <div className="flex items-center justify-between gap-2 text-xs text-amber-200">
              <span>{mission.progress} · Energia {mission.energy}/100</span>
            </div>
            <div className="mt-1.5 h-2 overflow-hidden rounded-full bg-slate-800">
              <div
                className={`h-full rounded-full transition-all duration-300 ${
                  mission.energy > 35
                    ? 'bg-gradient-to-r from-cyan-400 to-emerald-300'
                    : 'bg-gradient-to-r from-orange-400 to-rose-500'
                }`}
                style={{ width: `${mission.energy}%` }}
              />
            </div>
            <p className="mt-2 font-bold">
              {mission.objective}
              {mission.ready &&
                ' · ' + Math.round(Math.hypot(position.x - mission.target.x, position.z - mission.target.z)) + ' m'}
            </p>
            {(mission.streak ?? 0) >= 2 && (
              <p className="mt-1 text-[11px] font-bold text-emerald-300">
                Sequência de Sabedoria: {mission.streak} acertos!
              </p>
            )}
            {inMissionRange && (
              <button
                type="button"
                onClick={activatePortal}
                className="mt-2.5 w-full rounded-xl bg-gradient-to-r from-amber-300 to-yellow-200 px-3 py-2 font-black text-slate-950 shadow-lg hover:brightness-105"
              >
                {mission.action} (E)
              </button>
            )}
            {mission.retry && (
              <button type="button" onClick={mission.retry} className="mt-2 underline">
                Recarregar desafios
              </button>
            )}
          </aside>
        )}

        {/* Free Exploration HUD */}
        {!mission && (
          <>
            <div className="pointer-events-none absolute bottom-20 left-5 hidden w-56 rounded-xl border border-white/15 bg-black/65 px-3.5 py-2.5 text-xs text-white sm:block">
              <div className="flex items-center justify-between gap-2 text-[11px] font-semibold">
                <span>{portalReached ? 'Portal descoberto' : 'Rumo ao portal'}</span>
                <span className="tabular-nums text-cyan-200">{portalReached ? 'Concluído' : Math.round(portalDistance) + ' m'}</span>
              </div>
              <div
                role="progressbar"
                aria-label="Proximidade do portal"
                aria-valuemin={0}
                aria-valuemax={100}
                aria-valuenow={portalReached ? 100 : progress}
                className="mt-1.5 h-1.5 overflow-hidden rounded-full bg-white/20"
              >
                <div
                  className="h-full rounded-full bg-cyan-300 transition-[width] duration-150"
                  style={{ width: (portalReached ? 100 : progress) + '%' }}
                />
              </div>
              {!portalReached && <p className="mt-1.5 text-[10px] text-white/70">Direção aproximada: {directionLabel}</p>}
            </div>
            {portalReached && (
              <div
                role="status"
                className="pointer-events-none absolute bottom-24 right-3 z-10 max-w-[min(19rem,calc(100%-2rem))] rounded-xl border border-cyan-200/40 bg-slate-950/88 px-4 py-2 text-right text-xs font-semibold text-cyan-100 shadow-xl sm:bottom-14 sm:right-4 sm:text-sm"
              >
                {active ? 'Portal ativado · Trilha concluída' : 'Portal descoberto'}
                {!active && portalDistance < 3.4 && (
                  <button
                    type="button"
                    className="pointer-events-auto ml-3 rounded-lg bg-amber-200 px-3 py-2 font-bold text-slate-950"
                    onClick={activatePortal}
                  >
                    Ativar portal (E)
                  </button>
                )}
              </div>
            )}
          </>
        )}

        {/* Mobile Touch Controls: D-Pad + Magic Pulse / Action */}
        <div className="absolute bottom-14 left-3 z-10 grid touch-none select-none grid-cols-3 gap-1 rounded-xl border border-white/20 bg-slate-950/75 p-2 shadow-lg sm:hidden">
          <span />
          <button
            type="button"
            aria-label="Avançar"
            onPointerDown={() => {
              unlockAudio();
              keys.current.add('w');
            }}
            onPointerUp={() => keys.current.delete('w')}
            onPointerCancel={() => keys.current.delete('w')}
            onPointerLeave={() => keys.current.delete('w')}
            className="rounded bg-cyan-400 p-3 font-bold text-slate-950"
          >
            ↑
          </button>
          <span />
          <button
            type="button"
            aria-label="Esquerda"
            onPointerDown={() => {
              unlockAudio();
              keys.current.add('a');
            }}
            onPointerUp={() => keys.current.delete('a')}
            onPointerCancel={() => keys.current.delete('a')}
            onPointerLeave={() => keys.current.delete('a')}
            className="rounded bg-cyan-400 p-3 font-bold text-slate-950"
          >
            ←
          </button>
          <button
            type="button"
            aria-label="Recuar"
            onPointerDown={() => {
              unlockAudio();
              keys.current.add('s');
            }}
            onPointerUp={() => keys.current.delete('s')}
            onPointerCancel={() => keys.current.delete('s')}
            onPointerLeave={() => keys.current.delete('s')}
            className="rounded bg-cyan-400 p-3 font-bold text-slate-950"
          >
            ↓
          </button>
          <button
            type="button"
            aria-label="Direita"
            onPointerDown={() => {
              unlockAudio();
              keys.current.add('d');
            }}
            onPointerUp={() => keys.current.delete('d')}
            onPointerCancel={() => keys.current.delete('d')}
            onPointerLeave={() => keys.current.delete('d')}
            className="rounded bg-cyan-400 p-3 font-bold text-slate-950"
          >
            →
          </button>
        </div>
        <div className="absolute bottom-14 right-3 z-10 flex flex-col gap-2 sm:hidden">
          <button
            type="button"
            onClick={triggerSpiritPulse}
            disabled={pulseCooldown}
            className="rounded-xl border border-emerald-200/50 bg-emerald-500/90 px-3.5 py-2.5 text-xs font-black text-slate-950 shadow-lg disabled:opacity-50"
          >
            PULSO
          </button>
          {(inMissionRange || (!mission && portalReached && !active && portalDistance < 3.4)) && (
            <button
              type="button"
              onClick={activatePortal}
              className="rounded-xl border border-yellow-100 bg-amber-300 px-3.5 py-2.5 text-xs font-black text-slate-950 shadow-lg"
            >
              ATIVAR
            </button>
          )}
        </div>
      </section>

      <footer className="pointer-events-none absolute inset-x-0 bottom-0 z-10 flex flex-wrap items-center justify-between gap-2 bg-gradient-to-t from-black/85 to-transparent px-4 pb-2 pt-7 sm:px-5">
        <p role="status" className="min-w-0 flex-1 text-xs text-cyan-100 sm:text-sm">
          {mission?.feedback ?? message}
        </p>
        {showMetrics && <output className="text-xs tabular-nums text-amber-200">{metrics}</output>}
        <span className="shrink-0 rounded-full border border-cyan-300/50 px-3 py-1 text-xs text-cyan-200">
          {mission
            ? 'Missão do Brasil'
            : portalReached
              ? 'Portal encontrado'
              : sprinting
                ? 'Correndo'
                : moving
                  ? 'Caminhando'
                  : 'Exploração livre'}
        </span>
      </footer>
    </main>
  );
}
