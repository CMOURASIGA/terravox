import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Award, Compass, Sparkles, X } from 'lucide-react';
import { Forest3D, ForestWorldBridge } from './Forest3D';
import { DiscoveryToast, GameHUD } from './GameHUD';
import { AdventureSnapshot } from '../game/types';
import { resolveDefaultGraphicsProfile } from '../game/graphicsProfiles';
import { getTerritoryManifest } from '../game/territories/catalog';
import { setActiveTerritory, getActivePlayerSpawn } from '../game/worldData';
import { forestAudio } from '../lib/forestAudio';
import {
  BrazilJournal,
  GameSettings,
  TerritoryAdventureState,
  emptyJournal,
  progressRepository,
} from '../lib/progressRepository';

interface Arena3DPreviewProps {
  territoryId?: string;
  onBack: () => void;
  playerName?: string;
  isFirstTimeExplorer?: boolean;
  onAdventureWin?: (xp: number, coins: number) => void;
}

interface ActiveShrineModal {
  shrineId: string;
  name: string;
  topic: string;
  questionIndex: number;
  feedback?: string;
}

export function Arena3DPreview({
  territoryId = 'brasil',
  onBack,
  playerName = 'Explorador',
  isFirstTimeExplorer = false,
  onAdventureWin,
}: Arena3DPreviewProps) {
  const manifest = useMemo(() => setActiveTerritory(territoryId), [territoryId]);
  const bridgeRef = useRef<ForestWorldBridge | null>(null);
  const rewardClaimedRef = useRef(false);

  const initialSnapshot = useMemo<AdventureSnapshot>(() => {
    const spawn = getActivePlayerSpawn();
    return {
      zoneName: `${manifest.name} · ${manifest.regionTitle}`,
      objectiveTitle: `Investigue ${manifest.focusSiteName} (0/3)`,
      objectiveDetail: `Siga o Beija-luz para examinar: ${manifest.clues[0].title}.`,
      objectiveTarget: manifest.clues[0].position,
      playerHp: 100,
      playerMaxHp: 100,
      playerEnergy: 65,
      playerMaxEnergy: 100,
      playerStamina: 100,
      playerMaxStamina: 100,
      playerState: 'Idle',
      playerPosition: { ...spawn },
      cameraYaw: 0,
      lockOnActive: false,
      waterPulseUnlocked: false,
      waterPulseCooldown: 0,
      waterPulseMaxCooldown: 3.2,
      dodgeCooldown: 0,
      comboStep: 0,
      discoveredClues: [],
      springRestored: false,
      completedShrines: [],
      discoveredRelics: [],
      guardianActive: false,
      guardianPurified: false,
      guardianPhase: 1,
      guardianHp: manifest.guardian.maxHp,
      guardianMaxHp: manifest.guardian.maxHp,
      guardianShielded: false,
      guardianVulnerable: false,
      guardianState: 'Rest',
      portalAwakened: false,
      adventureCompleted: false,
      activePrompt: null,
      companionMood: 'Hover',
      companionHint: manifest.narrativeIntro,
      territoryId: manifest.id,
      territoryName: manifest.name,
      territoryLevel: manifest.level,
      abilityName: manifest.abilityName,
      abilityColor: manifest.abilityColor,
      guardianName: manifest.guardian.name,
      guardianTitle: manifest.guardian.title,
      portalName: manifest.portalName,
      physicsMode: manifest.physicsMode,
    };
  }, [manifest]);

  const [settings, setSettings] = useState<GameSettings>(() => {
    const loaded = progressRepository.loadSettings();
    const resolved = resolveDefaultGraphicsProfile(loaded.graphicsProfile);
    return { ...loaded, graphicsProfile: resolved, lowQuality: resolved === 'economic' };
  });
  const [journal, setJournal] = useState<BrazilJournal>(() =>
    playerName ? progressRepository.loadJournal(playerName) : emptyJournal()
  );
  const [initialAdventure] = useState<TerritoryAdventureState>(() =>
    progressRepository.loadTerritoryAdventure(playerName, manifest.id)
  );
  const [snapshot, setSnapshot] = useState<AdventureSnapshot>(initialSnapshot);
  const [paused, setPaused] = useState(false);
  const [journalOpen, setJournalOpen] = useState(false);
  const [toast, setToast] = useState<DiscoveryToast | null>(null);
  const [shrineModal, setShrineModal] = useState<ActiveShrineModal | null>(null);
  const [victoryOpen, setVictoryOpen] = useState(false);
  const [loadingBanner, setLoadingBanner] = useState(true);
  const [tutorialTipOpen, setTutorialTipOpen] = useState(isFirstTimeExplorer && manifest.id === 'brasil');
  const toastTimerRef = useRef<number | null>(null);

  useEffect(() => {
    const t = window.setTimeout(() => setLoadingBanner(false), 950);
    return () => window.clearTimeout(t);
  }, [manifest.id]);

  useEffect(() => {
    forestAudio.configure(settings.audioMuted, settings.masterVolume);
    return () => {
      forestAudio.stop();
    };
  }, [settings.audioMuted, settings.masterVolume]);

  const updateSettings = useCallback((patch: Partial<GameSettings>) => {
    setSettings((prev) => {
      const next: GameSettings = { ...prev, ...patch };
      if (patch.graphicsProfile) {
        next.lowQuality = patch.graphicsProfile === 'economic';
      }
      progressRepository.saveSettings(next);
      forestAudio.configure(next.audioMuted, next.masterVolume);
      return next;
    });
  }, []);

  const showDiscovery = useCallback(
    (title: string, body: string, accent: 'emerald' | 'cyan' | 'amber') => {
      setToast({ title, body, accent });
      if (toastTimerRef.current) window.clearTimeout(toastTimerRef.current);
      toastTimerRef.current = window.setTimeout(() => setToast(null), 5800);
    },
    []
  );

  const handlePersistAdventure = useCallback(
    (state: TerritoryAdventureState) => {
      progressRepository.saveTerritoryAdventure(playerName, manifest.id, state);
      setJournal((prev) => {
        const mergedRelics = Array.from(new Set([...prev.discoveredRelics, ...state.discoveredRelics]));
        const next = { ...prev, discoveredRelics: mergedRelics };
        progressRepository.saveJournal(playerName, next);
        return next;
      });
    },
    [playerName, manifest.id]
  );

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      const k = e.key.toLowerCase();
      if (k === 'escape') {
        if (shrineModal) {
          setShrineModal(null);
        } else if (journalOpen) {
          setJournalOpen(false);
        } else {
          setPaused((prev) => !prev);
        }
      } else if (k === 'j' && !shrineModal && !paused) {
        setJournalOpen((prev) => !prev);
      } else if (k === 'm' && !shrineModal) {
        updateSettings({ audioMuted: !settings.audioMuted });
      }
      if (tutorialTipOpen && ['w', 'a', 's', 'd', ' ', 'e'].includes(k)) {
        setTutorialTipOpen(false);
      }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [journalOpen, paused, shrineModal, settings.audioMuted, tutorialTipOpen, updateSettings]);

  const handleShrineAnswer = (option: string) => {
    if (!shrineModal) return;
    const shrine = manifest.shrines[shrineModal.questionIndex % manifest.shrines.length];
    if (option === shrine.correctAnswer) {
      bridgeRef.current?.completeShrine(shrineModal.shrineId);
      setJournal((prev) => {
        const entryId = `shrine-${shrineModal.shrineId}`;
        const exists = prev.learnedEntries.some((item) => item.id === entryId);
        const next: BrazilJournal = {
          ...prev,
          totalAttempts: prev.totalAttempts + 1,
          totalCorrect: prev.totalCorrect + 1,
          bestStreak: Math.max(prev.bestStreak, prev.totalCorrect + 1),
          learnedEntries: exists
            ? prev.learnedEntries
            : [
                {
                  id: entryId,
                  territoryId: manifest.id,
                  topic: shrine.topic,
                  prompt: shrine.prompt,
                  explanation: shrine.explanation,
                  discoveredAt: new Date().toISOString(),
                },
                ...prev.learnedEntries,
              ],
        };
        progressRepository.saveJournal(playerName, next);
        return next;
      });
      showDiscovery(`${shrineModal.name} Desperto!`, shrine.explanation, 'emerald');
      setShrineModal(null);
    } else {
      setShrineModal({ ...shrineModal, feedback: 'Observe as pistas do território com calma e tente outra opção.' });
    }
  };

  const handleClaimVictory = () => {
    if (!rewardClaimedRef.current) {
      rewardClaimedRef.current = true;
      onAdventureWin?.(manifest.rewards.xp, manifest.rewards.coins);
    }
    setVictoryOpen(false);
    onBack();
  };

  const isGrandFinale = manifest.id === 'templodosaber';

  return (
    <div className="relative h-[100dvh] w-screen overflow-hidden bg-[#0e1e1c]">
      <Forest3D
        territoryId={manifest.id}
        profileId={settings.graphicsProfile}
        cameraSensitivity={settings.cameraSensitivity}
        reducedMotion={settings.reducedMotion}
        paused={paused || Boolean(shrineModal) || victoryOpen}
        initialAdventure={initialAdventure}
        bridgeRef={bridgeRef}
        onSnapshot={setSnapshot}
        onDiscovery={showDiscovery}
        onOpenShrineChallenge={(shrineId, questionIndex, name, topic) =>
          setShrineModal({ shrineId, questionIndex, name, topic })
        }
        onPersistAdventure={handlePersistAdventure}
        onAdventureComplete={() => setVictoryOpen(true)}
      />

      {/* Tela de chegada contextual com curiosidade cultural/cientifica do territorio (Secao 18) */}
      {loadingBanner && (
        <div className="pointer-events-none fixed inset-x-0 top-1/2 z-30 mx-auto max-w-lg -translate-y-1/2 px-4">
          <div className="rounded-3xl border border-emerald-200/35 bg-slate-950/85 px-6 py-5 text-center shadow-2xl backdrop-blur-md">
            <p className="text-[11px] font-black uppercase tracking-[0.26em] text-amber-300">
              Nível {manifest.level} · {manifest.regionTitle}
            </p>
            <h2 className="mt-1 text-2xl font-black text-white">
              {manifest.emoji} {manifest.name}
            </h2>
            <p className="mt-2 text-xs leading-relaxed text-emerald-100/90">{manifest.loadingFact}</p>
          </div>
        </div>
      )}

      {/* Tutorial inicial integrado na primeira aventura (sem laboratorio separado!) */}
      {tutorialTipOpen && !loadingBanner && !paused && !shrineModal && !victoryOpen && (
        <div className="pointer-events-auto fixed left-1/2 top-24 z-30 w-[min(92vw,440px)] -translate-x-1/2 rounded-2xl border border-cyan-300/45 bg-slate-950/85 px-4 py-3 text-white shadow-2xl backdrop-blur">
          <div className="flex items-start justify-between gap-2">
            <div>
              <p className="text-[11px] font-black uppercase tracking-wider text-cyan-200">
                Guia Rápido do Explorador
              </p>
              <p className="mt-1 text-xs leading-relaxed text-slate-200">
                Use <strong>WASD</strong> para mover, <strong>Shift</strong> para correr, <strong>arraste o mouse</strong> para girar a câmera 360°,{' '}
                <strong>Espaço</strong> para saltar, <strong>C/Alt</strong> para esquivar e <strong>E</strong> para investigar pistas com o Beija-luz.
              </p>
            </div>
            <button
              type="button"
              onClick={() => setTutorialTipOpen(false)}
              aria-label="Fechar guia rápido"
              className="rounded-full bg-white/10 p-1 text-slate-200 hover:bg-white/20"
            >
              <X className="h-3.5 w-3.5" />
            </button>
          </div>
        </div>
      )}

      <GameHUD
        snapshot={snapshot}
        settings={settings}
        journal={journal}
        paused={paused}
        journalOpen={journalOpen}
        toast={toast}
        onTogglePause={() => setPaused((p) => !p)}
        onToggleJournal={() => setJournalOpen((j) => !j)}
        onUpdateSettings={updateSettings}
        onAction={(act) => bridgeRef.current?.triggerAction(act)}
        onTouchMove={(x, z) => bridgeRef.current?.setTouchMove(x, z)}
        onLeave={onBack}
      />

      {/* Modal de Marco do Saber (100% offline com conteudo revisado do territorio!) */}
      {shrineModal && (
        <div className="fixed inset-0 z-40 grid place-items-center bg-slate-950/80 p-4 backdrop-blur-sm">
          <div className="w-full max-w-lg rounded-3xl border border-amber-300/40 bg-[#0d1d1c] p-6 text-white shadow-2xl">
            <div className="flex items-start justify-between gap-3">
              <div>
                <p className="text-[11px] font-black uppercase tracking-[0.22em] text-amber-300">
                  {shrineModal.name} · {shrineModal.topic}
                </p>
                <h3 className="mt-1 text-lg font-black text-white">
                  {manifest.shrines[shrineModal.questionIndex % manifest.shrines.length].prompt}
                </h3>
              </div>
              <button
                type="button"
                onClick={() => setShrineModal(null)}
                aria-label="Fechar Marco"
                className="rounded-full border border-white/15 bg-white/10 p-1.5"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
            <div className="mt-4 space-y-2.5">
              {manifest.shrines[shrineModal.questionIndex % manifest.shrines.length].options.map((opt) => (
                <button
                  key={opt}
                  type="button"
                  onClick={() => handleShrineAnswer(opt)}
                  className="w-full rounded-2xl border border-white/15 bg-white/5 px-4 py-3 text-left text-sm font-semibold text-slate-100 transition hover:border-emerald-300/60 hover:bg-emerald-500/15"
                >
                  {opt}
                </button>
              ))}
            </div>
            {shrineModal.feedback && (
              <p className="mt-3 rounded-xl border border-amber-300/35 bg-amber-500/10 px-3 py-2 text-xs text-amber-100">
                {shrineModal.feedback}
              </p>
            )}
          </div>
        </div>
      )}

      {/* Modal de Conclusao do Territorio (e Tela Epica de Conclusao Final no Templo do Saber!) */}
      {victoryOpen && (
        <div className="fixed inset-0 z-50 grid place-items-center bg-slate-950/88 p-4 backdrop-blur-md">
          <div className="w-full max-w-lg rounded-3xl border border-emerald-300/45 bg-[#0b1b1a] p-6 text-center text-white shadow-2xl">
            <div className="mx-auto grid h-16 w-16 place-items-center rounded-2xl bg-gradient-to-br from-emerald-400 to-amber-300 text-slate-950 shadow-lg">
              {isGrandFinale ? <Award className="h-9 w-9" /> : <Sparkles className="h-8 w-8" />}
            </div>
            <p className="mt-3 text-xs font-black uppercase tracking-[0.24em] text-amber-300">
              {isGrandFinale ? 'JORNADA COMPLETA · 40 TERRITÓRIOS' : `${manifest.portalName} Desperto`}
            </p>
            <h2 className="mt-1 text-2xl font-black text-white">
              {isGrandFinale ? 'Mestre Explorador do TerraVox!' : `${manifest.name} Restaurada!`}
            </h2>
            <p className="mt-2 text-sm leading-relaxed text-slate-200">{manifest.narrativeVictory}</p>
            <div className="mt-4 grid grid-cols-3 gap-2 rounded-2xl border border-white/10 bg-white/5 p-3 text-xs">
              <div>
                <p className="text-slate-400">Recompensa</p>
                <p className="mt-0.5 font-black text-emerald-300">+{manifest.rewards.xp} XP</p>
              </div>
              <div>
                <p className="text-slate-400">Moedas</p>
                <p className="mt-0.5 font-black text-amber-300">+{manifest.rewards.coins}</p>
              </div>
              <div>
                <p className="text-slate-400">Relíquias</p>
                <p className="mt-0.5 font-black text-cyan-200">
                  {snapshot.discoveredRelics.length}/{manifest.relics.length}
                </p>
              </div>
            </div>
            {isGrandFinale && (
              <div className="mt-4 rounded-2xl border border-amber-300/30 bg-amber-500/10 p-3 text-left text-xs text-amber-100">
                <p className="font-black uppercase tracking-wider text-amber-200">Créditos TerraVox V3</p>
                <p className="mt-1 leading-relaxed">
                  Universo TerraVox · Direção de Produto: CMOURASIGA · Engenharia 3D, Pipeline Blender PBR CC0 e 40 Territórios: OS-TVX-003 · Texturas e Modelos Naturais CC0-1.0: Poly Haven.
                </p>
              </div>
            )}
            <div className="mt-5 flex flex-col gap-2.5 sm:flex-row">
              <button
                type="button"
                onClick={handleClaimVictory}
                className="flex flex-1 items-center justify-center gap-2 rounded-2xl bg-gradient-to-r from-emerald-400 to-teal-300 py-3 text-sm font-black text-slate-950 shadow-lg transition hover:brightness-105"
              >
                <Compass className="h-4 w-4" />
                Concluir e Voltar ao Mapa
              </button>
              <button
                type="button"
                onClick={() => setVictoryOpen(false)}
                className="rounded-2xl border border-white/20 bg-white/5 px-4 py-3 text-xs font-bold text-slate-200 hover:bg-white/10"
              >
                Continuar Explorando
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
