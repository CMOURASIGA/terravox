import React, { useState } from 'react';
import { PlayerProfile } from '../types';
import { ArrowLeft, Award, BookOpen, Lock, Pencil, RotateCcw, Sparkles, Zap } from 'lucide-react';
import { MAX_LEVEL, TERRITORIES } from './MapScreen';
import { BRAZIL_FOREST_RELICS } from '../lib/brazilRelics';
import { progressRepository } from '../lib/progressRepository';

interface PassportScreenProps {
  profile: PlayerProfile;
  onBack: () => void;
  onEditProfile: () => void;
  onResetProgress?: () => void;
}

const LEVELS = Array.from({ length: MAX_LEVEL }, (_, index) => index + 1);

export function PassportScreen({ profile, onBack, onEditProfile, onResetProgress }: PassportScreenProps) {
  const [confirmReset, setConfirmReset] = useState(false);
  const journal = progressRepository.loadJournal(profile.name);

  return (
    <div className="min-h-screen bg-[radial-gradient(circle_at_top,#123a3a,#071618_56%)] p-5 text-slate-200">
      <div className="mx-auto w-full max-w-2xl pt-4">
        <button onClick={onBack} className="mb-7 flex items-center gap-2 text-sm font-bold text-emerald-200">
          <ArrowLeft size={20} />
          Voltar ao mapa
        </button>
        <h2 className="text-3xl font-black text-white">Passaporte TerraVox</h2>
        <p className="mt-1 text-sm text-emerald-100/80">
          Histórico global dos 10 níveis, 40 territórios 3D, relíquias e saberes conquistados.
        </p>
        <section className="mt-5 rounded-[2rem] border border-emerald-200/20 bg-slate-950/60 p-5 shadow-xl backdrop-blur sm:p-7">
          <div className="flex items-center justify-between gap-3 border-b border-white/10 pb-5">
            <div className="flex min-w-0 items-center gap-4">
              <div className="grid h-16 w-16 shrink-0 place-items-center overflow-hidden rounded-2xl bg-gradient-to-br from-emerald-300 via-teal-400 to-amber-300 text-3xl text-slate-950">
                {profile.avatar.startsWith('data:image') ? (
                  <img src={profile.avatar} alt="Avatar" className="h-full w-full object-cover" />
                ) : (
                  profile.avatar
                )}
              </div>
              <div className="min-w-0">
                <h3 className="truncate text-2xl font-black text-white">{profile.name}</h3>
                <p className="text-sm font-bold text-emerald-200">
                  Explorador TerraVox · {profile.completedMissions.length}/{TERRITORIES.length} territórios
                </p>
              </div>
            </div>
            <button onClick={onEditProfile} aria-label="Editar perfil" className="grid h-10 w-10 place-items-center rounded-xl border border-white/20 bg-white/10">
              <Pencil className="h-4 w-4" />
            </button>
          </div>
          <div className="mt-5 grid grid-cols-3 gap-2">
            <div className="rounded-2xl bg-emerald-400/10 p-3 text-center">
              <Zap className="mx-auto h-5 w-5 text-emerald-300" />
              <p className="mt-1 text-xl font-black text-white">{profile.xp}</p>
              <p className="text-[10px] font-black text-emerald-100">XP TOTAL</p>
            </div>
            <div className="rounded-2xl bg-cyan-400/10 p-3 text-center">
              <Award className="mx-auto h-5 w-5 text-cyan-300" />
              <p className="mt-1 text-xl font-black text-white">
                {profile.level}/{MAX_LEVEL}
              </p>
              <p className="text-[10px] font-black text-cyan-100">NÍVEL</p>
            </div>
            <div className="rounded-2xl bg-amber-400/10 p-3 text-center">
              <span className="text-xl text-amber-300">●</span>
              <p className="mt-1 text-xl font-black text-white">{profile.coins}</p>
              <p className="text-[10px] font-black text-amber-100">MOEDAS</p>
            </div>
          </div>

          <div className="mt-6 rounded-2xl border border-emerald-300/25 bg-emerald-950/35 p-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h4 className="flex items-center gap-2 text-sm font-black text-emerald-200">
                <BookOpen className="h-4 w-4" /> Diário Global do Explorador
              </h4>
              <span className="inline-flex items-center gap-1 rounded-full bg-emerald-400/15 px-2.5 py-0.5 text-[11px] font-bold text-emerald-200">
                <Sparkles className="h-3.5 w-3.5" />
                {journal.discoveredRelics.length} relíquias · {journal.learnedEntries.length} saberes
              </span>
            </div>
            {journal.bestStreak > 0 && (
              <p className="mt-2 text-xs text-slate-300">
                Melhor sequência de sabedoria: <strong className="text-amber-200">{journal.bestStreak}</strong> · Acertos registrados:{' '}
                <strong className="text-cyan-200">{journal.totalCorrect}</strong>
              </p>
            )}
            {journal.learnedEntries.length > 0 ? (
              <ul className="mt-3 space-y-2">
                {journal.learnedEntries.slice(0, 6).map((entry) => (
                  <li key={entry.id} className="rounded-xl bg-slate-950/50 p-2.5 text-xs">
                    <span className="font-bold text-cyan-200">{entry.topic}:</span>{' '}
                    <span className="text-slate-200">{entry.explanation}</span>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="mt-2 text-xs text-slate-300">
                Explore os territórios em 3D, desperte Marcos do Saber e colete relíquias para preencher seu Diário Global.
              </p>
            )}
          </div>

          {/* Territórios agrupados por nível, incluindo os ainda bloqueados —
              assim o jogador enxerga logo de cara quantas fases o jogo tem no
              total (hoje {MAX_LEVEL}), não só o que já desbloqueou. */}
          {LEVELS.map((level) => {
            const levelTerritories = TERRITORIES.filter((territory) => territory.chapter === level);
            const unlocked = level <= profile.level;
            const completedInLevel = levelTerritories.filter((territory) => profile.completedMissions.includes(territory.id)).length;
            return (
              <div key={level} className="mt-7">
                <div className="flex items-center justify-between gap-2">
                  <h4 className="flex items-center gap-2 text-lg font-black text-white">
                    {!unlocked && <Lock className="h-4 w-4 text-slate-500" />}
                    Nível {level}
                  </h4>
                  <span className={`text-xs font-bold ${unlocked ? 'text-cyan-200' : 'text-slate-500'}`}>
                    {unlocked ? `${completedInLevel}/${levelTerritories.length} concluídas` : 'Bloqueado'}
                  </span>
                </div>
                <div className="mt-3 space-y-2">
                  {levelTerritories.map((item) => {
                    const xp = profile.adventureXp[item.id] || 0;
                    const completed = profile.completedMissions.includes(item.id);
                    return (
                      <div
                        key={item.id}
                        className={`flex items-center gap-3 rounded-2xl border border-white/10 p-3 ${unlocked ? 'bg-white/5' : 'bg-white/[0.03] opacity-60'}`}
                      >
                        <span className="text-2xl">{unlocked ? item.emoji : '🔒'}</span>
                        <div className="min-w-0 flex-1">
                          <p className="truncate font-black text-white">{unlocked ? item.name : '???'}</p>
                          <p className="text-xs text-slate-300">
                            {!unlocked ? 'Libere o nível anterior para revelar' : completed ? 'Aventura concluída' : 'Pronta para explorar'}
                          </p>
                        </div>
                        <strong className={xp ? 'text-cyan-200' : 'text-slate-500'}>{unlocked ? `${xp} XP` : '—'}</strong>
                      </div>
                    );
                  })}
                </div>
              </div>
            );
          })}

          {onResetProgress && (
            <div className="mt-8 border-t border-white/10 pt-5">
              {!confirmReset ? (
                <button
                  type="button"
                  onClick={() => setConfirmReset(true)}
                  className="inline-flex items-center gap-2 rounded-xl border border-rose-300/30 bg-rose-950/40 px-4 py-2 text-xs font-bold text-rose-200 hover:bg-rose-900/50"
                >
                  <RotateCcw className="h-4 w-4" /> Reiniciar progresso deste explorador
                </button>
              ) : (
                <div className="rounded-xl border border-rose-300/50 bg-rose-950/60 p-4 text-xs">
                  <p className="font-bold text-rose-100">Confirmar reinício completo de XP, moedas, missões e diário?</p>
                  <div className="mt-3 flex gap-2">
                    <button
                      type="button"
                      onClick={() => {
                        onResetProgress();
                        setConfirmReset(false);
                      }}
                      className="rounded-lg bg-rose-500 px-3 py-2 font-black text-white hover:bg-rose-400"
                    >
                      Sim, reiniciar
                    </button>
                    <button
                      type="button"
                      onClick={() => setConfirmReset(false)}
                      className="rounded-lg border border-white/20 px-3 py-2 font-bold text-slate-200 hover:bg-white/10"
                    >
                      Cancelar
                    </button>
                  </div>
                </div>
              )}
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
