import React from 'react';
import { 
  Film, 
  CheckCircle, 
  Clock, 
  Share2, 
  AlertCircle, 
  ArrowUpRight, 
  Sparkles,
  Layers,
  Volume2,
  FileCheck2
} from 'lucide-react';

export default function Dashboard({ setActivePage }) {
  const stats = [
    { label: 'Active Stories', value: '3', sub: 'Target: 3 stories/wk', icon: Layers, color: 'text-indigo-400' },
    { label: 'Episodes Planned', value: '21', sub: '7 eps per story arc', icon: Film, color: 'text-blue-400' },
    { label: 'Tamil Reviews Pending', value: '3', sub: 'Native Quality Gate', icon: Clock, color: 'text-amber-400' },
    { label: 'Completed Renders', value: '2', sub: '1080x1920 9:16 vertical', icon: CheckCircle, color: 'text-emerald-400' },
    { label: 'Queued for Release', value: '4', sub: 'FIFO Interleaving', icon: Share2, color: 'text-purple-400' },
    { label: 'Failed Tasks', value: '0', sub: 'Zero Crash Anomalies', icon: AlertCircle, color: 'text-rose-400' },
  ];

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="p-6 bg-gradient-to-r from-indigo-950/40 via-[#121824] to-[#121824] border border-indigo-500/20 rounded-2xl flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div>
          <span className="text-[11px] font-mono uppercase tracking-wider text-indigo-400 font-bold bg-indigo-500/10 px-2 py-0.5 rounded border border-indigo-500/20">
            MTRX PRODUCTION SYSTEM
          </span>
          <h2 className="text-xl font-bold text-white mt-1">Studio Command Center</h2>
          <p className="text-xs text-slate-400 mt-1 max-w-xl">
            Managing 3 weekly narrative arcs, 21 multi-lingual vertical episodes, layered character consistency, and autonomous multi-platform distribution.
          </p>
        </div>
        <div className="flex gap-2">
          <button 
            onClick={() => setActivePage('weekly')}
            className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg text-xs font-semibold flex items-center gap-1.5 shadow-lg shadow-indigo-600/30 transition-all"
          >
            <span>Weekly Batch (21 Eps)</span>
            <ArrowUpRight className="w-3.5 h-3.5" />
          </button>
          <button 
            onClick={() => setActivePage('stories')}
            className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 rounded-lg text-xs font-semibold transition-all"
          >
            New Story Arc
          </button>
        </div>
      </div>

      {/* KPI Grid */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
        {stats.map((s, idx) => {
          const Icon = s.icon;
          return (
            <div key={idx} className="p-4 bg-[#121824] border border-[#1E293B] rounded-xl hover:border-slate-700 transition-all">
              <div className="flex items-center justify-between">
                <span className="text-[11px] font-medium text-slate-400 truncate">{s.label}</span>
                <Icon className={`w-4 h-4 ${s.color}`} />
              </div>
              <p className="text-2xl font-black text-white mt-2 font-mono tracking-tight">{s.value}</p>
              <p className="text-[10px] text-slate-400 mt-1 truncate">{s.sub}</p>
            </div>
          );
        })}
      </div>

      {/* Two Column Layout: Production Progress & Verified Day 1 Spikes */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Weekly Batch Progress (2 Cols) */}
        <div className="lg:col-span-2 p-5 bg-[#121824] border border-[#1E293B] rounded-xl space-y-4">
          <div className="flex items-center justify-between border-b border-[#1E293B] pb-3">
            <div>
              <h3 className="text-sm font-bold text-white">Current Production Batch: Week 01</h3>
              <p className="text-xs text-slate-400">Target: 21 episodes (3 stories × 7 episodes)</p>
            </div>
            <span className="text-xs font-mono px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-400 font-bold border border-emerald-500/30">
              IN PROGRESS
            </span>
          </div>

          <div className="space-y-3">
            <div className="p-3 bg-[#0B0F17]/60 border border-[#1E293B] rounded-lg">
              <div className="flex justify-between text-xs mb-1">
                <span className="font-semibold text-white">Story 1: Chola Chronicles (Historical Sci-Fi)</span>
                <span className="font-mono text-indigo-400">7 / 7 Planned</span>
              </div>
              <div className="w-full h-2 bg-slate-800 rounded-full overflow-hidden">
                <div className="h-full bg-indigo-500 rounded-full" style={{ width: '42%' }}></div>
              </div>
              <div className="flex justify-between text-[10px] text-slate-400 mt-1 font-mono">
                <span>Episodes 1-3 Rendered</span>
                <span>Language: Tamil / English</span>
              </div>
            </div>

            <div className="p-3 bg-[#0B0F17]/60 border border-[#1E293B] rounded-lg">
              <div className="flex justify-between text-xs mb-1">
                <span className="font-semibold text-white">Story 2: Neon Madurai 2099 (Cyberpunk Mystery)</span>
                <span className="font-mono text-indigo-400">7 / 7 Planned</span>
              </div>
              <div className="w-full h-2 bg-slate-800 rounded-full overflow-hidden">
                <div className="h-full bg-indigo-500 rounded-full" style={{ width: '28%' }}></div>
              </div>
              <div className="flex justify-between text-[10px] text-slate-400 mt-1 font-mono">
                <span>Episodes 1-2 Scripted</span>
                <span>Tamil Review Gate Pending</span>
              </div>
            </div>

            <div className="p-3 bg-[#0B0F17]/60 border border-[#1E293B] rounded-lg">
              <div className="flex justify-between text-xs mb-1">
                <span className="font-semibold text-white">Story 3: Kurunji Spirits (Mythological Fantasy)</span>
                <span className="font-mono text-indigo-400">7 / 7 Planned</span>
              </div>
              <div className="w-full h-2 bg-slate-800 rounded-full overflow-hidden">
                <div className="h-full bg-indigo-500 rounded-full" style={{ width: '14%' }}></div>
              </div>
              <div className="flex justify-between text-[10px] text-slate-400 mt-1 font-mono">
                <span>Story Bible Locked (v1.0)</span>
                <span>Character Dossiers Active</span>
              </div>
            </div>
          </div>
        </div>

        {/* Day 1 Spikes & Architecture Verifications (1 Col) */}
        <div className="p-5 bg-[#121824] border border-[#1E293B] rounded-xl space-y-4">
          <div className="border-b border-[#1E293B] pb-3">
            <h3 className="text-sm font-bold text-white">Day 1 Architecture Spikes</h3>
            <p className="text-xs text-slate-400">Verified workstation capabilities</p>
          </div>

          <div className="space-y-2.5 text-xs">
            <div className="p-2.5 bg-[#0B0F17] border border-[#1E293B] rounded-lg flex items-center justify-between">
              <div className="flex items-center gap-2">
                <FileCheck2 className="w-4 h-4 text-emerald-400" />
                <div>
                  <p className="font-semibold text-slate-200">FFmpeg 9.0.2 + QSV</p>
                  <p className="text-[10px] text-slate-400 font-mono">libass & h264_qsv verified</p>
                </div>
              </div>
              <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-300 font-bold">5.86x SPD</span>
            </div>

            <div className="p-2.5 bg-[#0B0F17] border border-[#1E293B] rounded-lg flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Layers className="w-4 h-4 text-emerald-400" />
                <div>
                  <p className="font-semibold text-slate-200">Layered Character Cutouts</p>
                  <p className="text-[10px] text-slate-400 font-mono">6 expressions transparent PNG</p>
                </div>
              </div>
              <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-300 font-bold">PASSED</span>
            </div>

            <div className="p-2.5 bg-[#0B0F17] border border-[#1E293B] rounded-lg flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Volume2 className="w-4 h-4 text-emerald-400" />
                <div>
                  <p className="font-semibold text-slate-200">Tamil Voice Synthesis</p>
                  <p className="text-[10px] text-slate-400 font-mono">Edge-TTS & gTTS + Native Audio</p>
                </div>
              </div>
              <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-300 font-bold">PASSED</span>
            </div>

            <div className="p-2.5 bg-[#0B0F17] border border-[#1E293B] rounded-lg flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Share2 className="w-4 h-4 text-amber-400" />
                <div>
                  <p className="font-semibold text-slate-200">Publishing Fallback</p>
                  <p className="text-[10px] text-slate-400 font-mono">1-Click Manual Publish Pack</p>
                </div>
              </div>
              <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-amber-500/20 text-amber-300 font-bold">PRIMARY</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
