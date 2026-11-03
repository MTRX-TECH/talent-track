import React, { useState } from 'react';
import { BookOpen, Lock, Plus, Sparkles, ShieldCheck, AlertCircle } from 'lucide-react';

export default function StoryManager() {
  const [activeStory, setActiveStory] = useState('s1');

  const stories = [
    {
      id: 's1',
      title: 'Chola Chronicles',
      genre: 'Historical Sci-Fi',
      style: 'Cel-Shaded Anime',
      lang: 'Tamil / English',
      bibleVersion: 1,
      isLocked: true,
      description: 'Steam-powered bronze automatons coexist with 11th century Chola temple architecture and naval conquest.',
      worldRules: 'All technology uses steam and pressurized mercury conduits. Temples serve as power hubs. No modern plastics or firearms.',
      forbiddenTropes: 'No European medieval heraldry; no generic magic spells; strictly mechanical science fiction.',
      styleGuide: 'Deep saffron, temple bronze, lapis lazuli inks, dynamic chiaroscuro shadows.'
    },
    {
      id: 's2',
      title: 'Neon Madurai 2099',
      genre: 'Cyberpunk Mystery',
      style: 'Neo-Noir',
      lang: 'Tamil / English',
      bibleVersion: 1,
      isLocked: true,
      description: 'Detective Arjun investigates illicit memory merchants beneath holographic spires in a submerged dystopian Madurai.',
      worldRules: 'Neural memory implants are regulated by the Temple Cyber-guild. Constant tropical monsoon rains.',
      forbiddenTropes: 'No flying cars without jet-thruster exhaust; no alien species.',
      styleGuide: 'Fluorescent magenta, cyan reflections, wet asphalt, heavy grain.'
    },
    {
      id: 's3',
      title: 'Kurunji Spirits',
      genre: 'Mythological Fantasy',
      style: 'Gouache Watercolor',
      lang: 'Tamil / English',
      bibleVersion: 1,
      isLocked: false,
      description: 'A young guardian awakens the ancient spirit of the Western Ghats when the Kurunji flower blooms after 12 years.',
      worldRules: 'Flora and fauna communicate through harmonic frequencies. Spirits take physical animal forms.',
      forbiddenTropes: 'No urban technology; no grimdark violence.',
      styleGuide: 'Soft violet washes, moss green, atmospheric morning fog.'
    }
  ];

  const current = stories.find(s => s.id === activeStory) || stories[0];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between p-5 bg-[#121824] border border-[#1E293B] rounded-2xl">
        <div>
          <h2 className="text-lg font-bold text-white">Story & Bible Studio</h2>
          <p className="text-xs text-slate-400 mt-1">
            Manages isolated world bibles, immutable canon rules, and 7-episode narrative progression.
          </p>
        </div>
        <button className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg text-xs font-semibold flex items-center gap-2 shadow-lg shadow-indigo-600/30 transition-all">
          <Plus className="w-3.5 h-3.5" />
          <span>New Story Arc</span>
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Story Selector List */}
        <div className="space-y-3">
          <h3 className="text-xs font-bold font-mono text-slate-400 uppercase tracking-wider px-1">
            Active Weekly Stories (3 Arcs)
          </h3>
          {stories.map(s => (
            <div
              key={s.id}
              onClick={() => setActiveStory(s.id)}
              className={`p-4 rounded-xl border cursor-pointer transition-all ${
                activeStory === s.id
                  ? 'bg-indigo-950/20 border-indigo-500/50 shadow-md shadow-indigo-950/50'
                  : 'bg-[#121824] border-[#1E293B] hover:border-slate-700'
              }`}
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-mono font-bold text-indigo-400 uppercase">{s.genre}</span>
                {s.isLocked ? (
                  <span className="flex items-center gap-1 text-[10px] font-mono text-emerald-400 bg-emerald-500/10 px-2 py-0.5 rounded border border-emerald-500/20">
                    <Lock className="w-2.5 h-2.5" />
                    <span>LOCKED v{s.bibleVersion}.0</span>
                  </span>
                ) : (
                  <span className="text-[10px] font-mono text-amber-400 bg-amber-500/10 px-2 py-0.5 rounded border border-amber-500/20">
                    DRAFT v{s.bibleVersion}.0
                  </span>
                )}
              </div>
              <h4 className="font-bold text-sm text-white mt-1.5">{s.title}</h4>
              <p className="text-xs text-slate-400 mt-1 line-clamp-2">{s.description}</p>
            </div>
          ))}
        </div>

        {/* Story Bible Detail Panel (2 Cols) */}
        <div className="lg:col-span-2 p-6 bg-[#121824] border border-[#1E293B] rounded-2xl space-y-5">
          <div className="flex items-center justify-between border-b border-[#1E293B] pb-4">
            <div>
              <div className="flex items-center gap-2">
                <h3 className="text-base font-bold text-white">{current.title} — Story Bible</h3>
                <span className="text-xs font-mono text-indigo-400 bg-indigo-500/10 px-2 py-0.5 rounded">
                  v{current.bibleVersion}.0
                </span>
              </div>
              <p className="text-xs text-slate-400 mt-1">Art Style: {current.style} | Languages: {current.lang}</p>
            </div>

            {current.isLocked ? (
              <div className="flex items-center gap-2 text-xs font-medium text-emerald-400 bg-emerald-500/10 px-3 py-1.5 rounded-lg border border-emerald-500/20">
                <ShieldCheck className="w-4 h-4" />
                <span>Canon Locked (Ep 1 Approved)</span>
              </div>
            ) : (
              <button className="px-3 py-1.5 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg text-xs font-semibold flex items-center gap-1.5 transition-all">
                <Lock className="w-3.5 h-3.5" />
                <span>Lock Version 1.0</span>
              </button>
            )}
          </div>

          <div className="space-y-4 text-xs">
            <div className="p-4 bg-[#0B0F17] border border-[#1E293B] rounded-xl space-y-1.5">
              <span className="font-mono text-[10px] uppercase font-bold text-indigo-400 tracking-wider">
                CORE WORLD RULES & PHYSICS
              </span>
              <p className="text-slate-300 leading-relaxed">{current.worldRules}</p>
            </div>

            <div className="p-4 bg-[#0B0F17] border border-[#1E293B] rounded-xl space-y-1.5">
              <span className="font-mono text-[10px] uppercase font-bold text-rose-400 tracking-wider">
                FORBIDDEN TROPES & ANTI-PATTERNS
              </span>
              <p className="text-slate-300 leading-relaxed">{current.forbiddenTropes}</p>
            </div>

            <div className="p-4 bg-[#0B0F17] border border-[#1E293B] rounded-xl space-y-1.5">
              <span className="font-mono text-[10px] uppercase font-bold text-amber-400 tracking-wider">
                VISUAL STYLE & PALETTE GUIDE
              </span>
              <p className="text-slate-300 leading-relaxed">{current.styleGuide}</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
