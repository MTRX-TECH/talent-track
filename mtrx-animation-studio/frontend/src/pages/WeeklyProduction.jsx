import React, { useState } from 'react';
import { 
  CheckCircle2, 
  Clock, 
  AlertTriangle, 
  Film, 
  Share2, 
  Sliders, 
  Languages, 
  Play,
  FileCheck
} from 'lucide-react';

export default function WeeklyProduction() {
  const [selectedLang, setSelectedLang] = useState('ta');
  const [scheduleMode, setScheduleMode] = useState('standard'); // 'standard' (1-2/day) or 'turbo' (3/day)

  const stories = [
    {
      id: 's1',
      title: 'Story 1: Chola Chronicles',
      genre: 'Historical Sci-Fi',
      style: 'Cel Anime',
      episodes: [
        { ep: 1, title: 'The Bronze Automaton', status: 'approved', degraded: false, renderHash: 'a1b2c3' },
        { ep: 2, title: 'Secrets of the Vault', status: 'approved', degraded: false, renderHash: 'd4e5f6' },
        { ep: 3, title: 'The Royal Saboteur', status: 'needs_review', degraded: false },
        { ep: 4, title: 'Wings of Iron', status: 'rendering', degraded: false },
        { ep: 5, title: 'Siege on the Cauvery', status: 'generating_assets', degraded: false },
        { ep: 6, title: 'The Emperor’s Dilemma', status: 'script_needs_review', degraded: false },
        { ep: 7, title: 'Rise of Thanjavur (Finale)', status: 'draft', isFinale: true, degraded: false }
      ]
    },
    {
      id: 's2',
      title: 'Story 2: Neon Madurai 2099',
      genre: 'Cyberpunk Mystery',
      style: 'Neo-Noir',
      episodes: [
        { ep: 1, title: 'Rain over the Meenakshi Spire', status: 'approved', degraded: false, renderHash: 'g7h8i9' },
        { ep: 2, title: 'The Memory Blackmarket', status: 'tamil_review_pending', degraded: false },
        { ep: 3, title: 'Hologram Lies', status: 'scripting', degraded: false },
        { ep: 4, title: 'Ghost in the Grid', status: 'draft', degraded: false },
        { ep: 5, title: 'Underbelly Protocol', status: 'draft', degraded: false },
        { ep: 6, title: 'The Neural Link', status: 'draft', degraded: false },
        { ep: 7, title: 'Dawn over the Spire (Finale)', status: 'draft', isFinale: true, degraded: false }
      ]
    },
    {
      id: 's3',
      title: 'Story 3: Kurunji Spirits',
      genre: 'Mythological Fantasy',
      style: 'Gouache Watercolor',
      episodes: [
        { ep: 1, title: 'Bloom of the Blue Mountain', status: 'needs_review', degraded: true, degradedReason: 'Offline SVG Canvas fallback used' },
        { ep: 2, title: 'Whispering Mists', status: 'tamil_review_pending', degraded: false },
        { ep: 3, title: 'Song of the Waterfall', status: 'draft', degraded: false },
        { ep: 4, title: 'The Sacred Grove', status: 'draft', degraded: false },
        { ep: 5, title: 'Shadows in the Mist', status: 'draft', degraded: false },
        { ep: 6, title: 'The Mountain God Awakens', status: 'draft', degraded: false },
        { ep: 7, title: 'Eternal Blossom (Finale)', status: 'draft', isFinale: true, degraded: false }
      ]
    }
  ];

  const getStatusBadge = (status, degraded) => {
    if (degraded) {
      return (
        <span className="flex items-center gap-1 text-[9px] font-mono px-1.5 py-0.5 rounded bg-amber-500/20 text-amber-300 font-bold border border-amber-500/40">
          <AlertTriangle className="w-2.5 h-2.5 text-amber-400" />
          DEGRADED
        </span>
      );
    }
    switch (status) {
      case 'approved':
        return <span className="text-[9px] font-mono px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-300 font-bold border border-emerald-500/30">APPROVED</span>;
      case 'needs_review':
        return <span className="text-[9px] font-mono px-1.5 py-0.5 rounded bg-blue-500/20 text-blue-300 font-bold border border-blue-500/30">REVIEW</span>;
      case 'tamil_review_pending':
        return <span className="text-[9px] font-mono px-1.5 py-0.5 rounded bg-amber-500/20 text-amber-300 font-bold border border-amber-500/30">TAMIL GATE</span>;
      case 'rendering':
        return <span className="text-[9px] font-mono px-1.5 py-0.5 rounded bg-purple-500/20 text-purple-300 font-bold animate-pulse">RENDERING</span>;
      case 'generating_assets':
        return <span className="text-[9px] font-mono px-1.5 py-0.5 rounded bg-indigo-500/20 text-indigo-300 font-bold">ASSETS</span>;
      case 'scripting':
      case 'script_needs_review':
        return <span className="text-[9px] font-mono px-1.5 py-0.5 rounded bg-slate-700 text-slate-300 font-bold">SCRIPTING</span>;
      default:
        return <span className="text-[9px] font-mono px-1.5 py-0.5 rounded bg-slate-800 text-slate-500">DRAFT</span>;
    }
  };

  return (
    <div className="space-y-6">
      {/* Matrix Controls Header */}
      <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4 p-5 bg-[#121824] border border-[#1E293B] rounded-2xl">
        <div>
          <div className="flex items-center gap-2">
            <h2 className="text-lg font-bold text-white">Weekly Production Matrix (Batch #01)</h2>
            <span className="text-xs font-mono px-2 py-0.5 rounded bg-indigo-500/20 text-indigo-300 font-bold">
              21 UNIQUE EPISODES
            </span>
          </div>
          <p className="text-xs text-slate-400 mt-1">
            Strict per-story continuity memory. 7 episodes per story arc with definitive conclusions.
          </p>
        </div>

        <div className="flex items-center gap-3">
          {/* Language Selector */}
          <div className="flex items-center bg-[#0B0F17] p-1 rounded-lg border border-[#1E293B]">
            <button
              onClick={() => setSelectedLang('ta')}
              className={`px-3 py-1 rounded text-xs font-semibold flex items-center gap-1.5 transition-all ${
                selectedLang === 'ta' ? 'bg-indigo-600 text-white shadow-sm' : 'text-slate-400 hover:text-white'
              }`}
            >
              <Languages className="w-3.5 h-3.5" />
              <span>Tamil (தமிழ்)</span>
            </button>
            <button
              onClick={() => setSelectedLang('en')}
              className={`px-3 py-1 rounded text-xs font-semibold flex items-center gap-1.5 transition-all ${
                selectedLang === 'en' ? 'bg-indigo-600 text-white shadow-sm' : 'text-slate-400 hover:text-white'
              }`}
            >
              <span>English</span>
            </button>
          </div>

          {/* Release Cadence Toggle */}
          <div className="flex items-center bg-[#0B0F17] p-1 rounded-lg border border-[#1E293B]">
            <button
              onClick={() => setScheduleMode('standard')}
              className={`px-3 py-1 rounded text-xs font-semibold transition-all ${
                scheduleMode === 'standard' ? 'bg-slate-700 text-white' : 'text-slate-400 hover:text-white'
              }`}
            >
              1-2 / day (Queued)
            </button>
            <button
              onClick={() => setScheduleMode('turbo')}
              className={`px-3 py-1 rounded text-xs font-semibold transition-all ${
                scheduleMode === 'turbo' ? 'bg-purple-600 text-white shadow-sm' : 'text-slate-400 hover:text-white'
              }`}
            >
              3 / day (Turbo 21/wk)
            </button>
          </div>
        </div>
      </div>

      {/* The 3 x 7 Production Matrix */}
      <div className="space-y-4">
        {stories.map((story) => (
          <div key={story.id} className="p-5 bg-[#121824] border border-[#1E293B] rounded-xl space-y-3">
            <div className="flex items-center justify-between border-b border-[#1E293B] pb-2">
              <div>
                <h3 className="text-sm font-bold text-white">{story.title}</h3>
                <div className="flex items-center gap-2 text-[11px] text-slate-400 mt-0.5">
                  <span>Genre: {story.genre}</span>
                  <span>•</span>
                  <span>Art Style: {story.style}</span>
                  <span>•</span>
                  <span className="text-indigo-400 font-mono">Isolated Canon Memory</span>
                </div>
              </div>
              <button className="text-xs text-indigo-400 hover:text-indigo-300 font-semibold flex items-center gap-1">
                <span>Story Bible (Locked v1.0)</span>
              </button>
            </div>

            {/* 7-Episode Grid */}
            <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-7 gap-2.5">
              {story.episodes.map((ep) => (
                <div 
                  key={ep.ep}
                  className={`p-3 rounded-lg border text-xs flex flex-col justify-between h-32 transition-all ${
                    ep.degraded 
                      ? 'bg-amber-950/20 border-amber-500/40' 
                      : ep.status === 'approved' 
                      ? 'bg-emerald-950/10 border-emerald-500/30' 
                      : 'bg-[#0B0F17]/60 border-[#1E293B] hover:border-slate-700'
                  }`}
                >
                  <div>
                    <div className="flex items-center justify-between">
                      <span className="font-mono text-[10px] text-slate-400 font-bold">
                        EP {ep.ep} {ep.isFinale && '★'}
                      </span>
                      {getStatusBadge(ep.status, ep.degraded)}
                    </div>
                    <p className="font-medium text-slate-200 mt-2 line-clamp-2 text-[11px] leading-snug">
                      {ep.title}
                    </p>
                  </div>

                  <div className="pt-2 border-t border-[#1E293B]/60 flex items-center justify-between text-[10px]">
                    {ep.status === 'approved' ? (
                      <span className="text-emerald-400 font-mono flex items-center gap-1">
                        <CheckCircle2 className="w-3 h-3" />
                        <span>Ready</span>
                      </span>
                    ) : ep.status === 'tamil_review_pending' ? (
                      <span className="text-amber-400 font-semibold cursor-pointer hover:underline">
                        Review Script
                      </span>
                    ) : ep.degraded ? (
                      <span className="text-amber-400 font-bold">Override Req.</span>
                    ) : (
                      <span className="text-slate-500 font-mono">In Queue</span>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
