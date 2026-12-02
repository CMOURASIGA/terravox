import { useCallback, useEffect, useRef, useState } from 'react';
import { Sparkles, X } from 'lucide-react';
import { Forest3D, ForestWorldBridge } from './Forest3D';
import { DiscoveryToast, GameHUD } from './GameHUD';
import { AdventureSnapshot } from '../game/types';
import { resolveDefaultGraphicsProfile } from '../game/graphicsProfiles';
import { ECOLOGY_CLUES, PLAYER_SPAWN } from '../game/worldData';
import { forestAudio } from '../lib/forestAudio';
import {
  BrazilAdventureState,
  BrazilJournal,
  GameSettings,
  emptyJournal,
  progressRepository,
} from '../lib/progressRepository';
import { brazilTrailQuestions } from '../lib/brazilTrailQuestions';

const SHRINE_QUESTIONS = brazilTrailQuestions();

interface Arena3DPreviewProps {
  onBack: () => void;
  playerName?: string;
  onAdventureWin?: (xp: number, coins: number) => void;
}

const INITIAL_SNAPSHOT: AdventureSnapshot = {
  zoneName: 'Clareira da Mata Atlântica',
  objectiveTitle: `Investigue a Nascente (0/${ECOLOGY_CLUES.length})`,
  objectiveDetail: 'Siga o Beija-luz para examinar as pistas ecológicas da nascente.',
  objectiveTarget: ECOLOGY_CLUES[0].position,
  playerHp: 100,
  playerMaxHp: 100,
  playerEnergy: 65,
  playerMaxEnergy: 100,
  playerStamina: 100,
  playerMaxStamina: 100,
  playerState: 'Idle',
  playerPosition: { ...PLAYER_SPAWN },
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
  guardianHp: 240,
  guardianMaxHp: 240,
  guardianShielded: false,
  guardianVulnerable: false,
  guardianState: 'Rest',
  portalAwakened: false,
  adventureCompleted: false,
  activePrompt: null,
  companionMood: 'Hover',
  companionHint: 'Siga o Beija-luz até a Nascente Comprometida ao leste.',
};

interface ActiveShrineModal {
  shrineId: string;
  name: string;
  topic: string;
  questionIndex: number;
  feedback?: string;
}

export function Arena3DPreview({ onBack, playerName = 'Explorador', onAdventureWin }: Arena3DPreviewProps) {
  const bridgeRef = useRef<ForestWorldBridge | null>(null);
  const rewardClaimedRef = useRef(false);

  const [settings, setSettings] = useState<GameSettings>(() => {
    const loaded = progressRepository.loadSettings();
    const resolved = resolveDefaultGraphicsProfile(loaded.graphicsProfile);
    return { ...loaded, graphicsProfile: resolved, lowQuality: resolved === 'economic' };
  });
  const [journal, setJournal] = useState<BrazilJournal>(() =>
    playerName ? progressRepository.loadJournal(playerName) : emptyJournal()
  );
  const [initialAdventure] = useState<BrazilAdventureState>(() =>
    progressRepository.loadBrazilAdventure(playerName)
  );
  const [snapshot, setSnapshot] = useState<AdventureSnapshot>(INITIAL_SNAPSHOT);
  const [paused, setPaused] = useState(false);
  const [journalOpen, setJournalOpen] = useState(false);
  const [toast, setToast] = useState<DiscoveryToast | null>(null);
  const [shrineModal, setShrineModal] = useState<ActiveShrineModal | null>(null);
  const [victoryOpen, setVictoryOpen] = useState(false);
  const toastTimerRef = useRef<number | null>(null);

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
    (state: BrazilAdventureState) => {
      progressRepository.saveBrazilAdventure(playerName, state);
      setJournal((prev) => {
        const mergedRelics = Array.from(new Set([...prev.discoveredRelics, ...state.discoveredRelics]));
        const next = { ...prev, discoveredRelics: mergedRelics };
        progressRepository.saveJournal(playerName, next);
        return next;
      });
    },
    [playerName]
  );

  // Escape (Pause), J (Diario), M (Audio)
  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key.toLowerCase() === 'escape') {
        if (shrineModal) {
          setShrineModal(null);
        } else if (journalOpen) {
          setJournalOpen(false);
        } else {
          setPaused((prev) => !prev);
        }
      } else if (e.key.toLowerCase() === 'j' && !shrineModal && !paused) {
        setJournalOpen((prev) => !prev);
      } else if (e.key.toLowerCase() === 'm' && !shrineModal) {
        updateSettings({ audioMuted: !settings.audioMuted });
      }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [journalOpen, paused, shrineModal, settings.audioMuted, updateSettings]);

  const handleShrineAnswer = (option: string) => {
    if (!shrineModal) return;
    const q = SHRINE_QUESTIONS[shrineModal.questionIndex % SHRINE_QUESTIONS.length];
    if (option === q.correct_answer) {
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
                  territoryId: 'brasil',
                  topic: shrineModal.topic,
                  prompt: q.prompt,
                  explanation: q.explanation || '',
                  discoveredAt: new Date().toISOString(),
                },
                ...prev.learnedEntries,
              ],
        };
        progressRepository.saveJournal(playerName, next);
        return next;
      });
      showDiscovery(`${shrineModal.name} Desperto!`, q.explanation || 'Sabedoria registrada no Diário.', 'emerald');
      setShrineModal(null);
    } else {
      setShrineModal({ ...shrineModal, feedback: 'Observe com calma e tente outra resposta.' });
    }
  };

  const handleClaimVictory = () => {
    if (!rewardClaimedRef.current) {
      rewardClaimedRef.current = true;
      // Regra oficial documentada (NC-010): +150 XP e +40 moedas (novo perfil inicia com 10 -> 50 moedas)
      onAdventureWin?.(150, 40);
    }
    setVictoryOpen(false);
    onBack();
  };

  const activeQuestion = shrineModal
    ? SHRINE_QUESTIONS[shrineModal.questionIndex % SHRINE_QUESTIONS.length]
    : null;

  return (
    <div className="relative h-dvh w-screen overflow-hidden bg-[#0b1918] text-white">
      <Forest3D
        profileId={settings.graphicsProfile}
        cameraSensitivity={settings.cameraSensitivity}
        reducedMotion={settings.reducedMotion}
        paused={paused || journalOpen || Boolean(shrineModal) || victoryOpen}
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

      {/* Ritual Opcional dos Marcos do Saber (Ruinas do Saber - Oeste) */}
      {shrineModal && activeQuestion && (
        <div className="fixed inset-0 z-50 grid place-items-center bg-slate-950/75 p-4 text-white">
          <section
            role="dialog"
            aria-modal="true"
            aria-label={shrineModal.name}
            className="w-full max-w-lg rounded-3xl border border-emerald-300/40 bg-[#0d1f1d] p-6 text-white shadow-2xl"
          >
            <div className="flex items-start justify-between gap-4">
              <div>
                <p className="text-[11px] font-black tracking-[0.2em] text-emerald-300">
                  MARCO DO SABER · {shrineModal.topic.toUpperCase()}
                </p>
                <h2 className="mt-1 text-xl font-black">{shrineModal.name}</h2>
              </div>
              <button
                type="button"
                onClick={() => setShrineModal(null)}
                className="grid h-8 w-8 place-items-center rounded-full bg-white/10 hover:bg-white/20"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
            <p className="mt-4 text-sm font-semibold leading-relaxed text-slate-100">{activeQuestion.prompt}</p>
            {shrineModal.feedback && (
              <p className="mt-3 rounded-xl border border-amber-300/40 bg-amber-950/50 px-3 py-2 text-xs font-bold text-amber-200">
                {shrineModal.feedback}
              </p>
            )}
            <div className="mt-4 grid gap-2.5 sm:grid-cols-2">
              {activeQuestion.options.map((opt) => (
                <button
                  key={opt}
                  type="button"
                  onClick={() => handleShrineAnswer(opt)}
                  className="rounded-xl border border-white/15 bg-white/5 px-3.5 py-3 text-left text-xs font-bold text-white transition hover:border-emerald-300 hover:bg-emerald-400/20"
                >
                  {opt}
                </button>
              ))}
            </div>
          </section>
        </div>
      )}

      {/* Celebracao de Conclusao da Aventura Floresta do Brasil */}
      {victoryOpen && (
        <div className="fixed inset-0 z-50 grid place-items-center bg-slate-950/80 p-4 text-white">
          <section
            role="dialog"
            aria-modal="true"
            aria-label="Floresta do Brasil Restaurada"
            className="w-full max-w-md rounded-3xl border border-emerald-300/50 bg-gradient-to-br from-[#0e2d29] to-[#0a1d2a] p-7 text-center text-white shadow-2xl"
          >
            <Sparkles className="mx-auto h-11 w-11 text-amber-300" />
            <p className="mt-2 text-[11px] font-black tracking-[0.22em] text-emerald-300">
              PORTAL DAS ÁGUAS DESPERTO
            </p>
            <h2 className="mt-1 text-2xl font-black">Floresta do Brasil Restaurada!</h2>
            <p className="mt-3 text-xs leading-relaxed text-slate-200">
              Você restaurou a Nascente, purificou o Guardião das Raízes em combate real e despertou o Portal das Águas.
            </p>
            <div className="mt-4 grid grid-cols-3 gap-2 rounded-2xl bg-black/30 p-3 text-xs">
              <div>
                <p className="text-[10px] font-bold text-cyan-200">PISTAS</p>
                <p className="text-base font-black">{snapshot.discoveredClues.length}/3</p>
              </div>
              <div>
                <p className="text-[10px] font-bold text-emerald-200">SEMENTES</p>
                <p className="text-base font-black">{snapshot.discoveredRelics.length}/5</p>
              </div>
              <div>
                <p className="text-[10px] font-bold text-amber-200">RECOMPENSA</p>
                <p className="text-base font-black">+150 XP · +40</p>
              </div>
            </div>
            <button
              type="button"
              onClick={handleClaimVictory}
              className="mt-5 w-full rounded-xl bg-emerald-400 py-3.5 text-sm font-black text-slate-950 shadow-lg transition hover:bg-emerald-300"
            >
              COLETAR +150 XP E VOLTAR AO MAPA
            </button>
          </section>
        </div>
      )}
    </div>
  );
}
