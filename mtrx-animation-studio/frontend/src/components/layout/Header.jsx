import React from 'react';
import { AlertTriangle, Cpu, HardDrive, CheckCircle2 } from 'lucide-react';

export default function Header({ degradedCount = 0 }) {
  return (
    <header className="h-16 bg-[#121824] border-b border-[#1E293B] flex items-center justify-between px-6 shrink-0">
      <div className="flex items-center gap-4">
        <div className="flex items-center gap-2">
          <span className="text-xs font-mono text-slate-400">BATCH:</span>
          <span className="text-xs font-bold text-white bg-slate-800 px-2 py-1 rounded border border-slate-700 font-mono">
            WEEK-01 (21 EPS)
          </span>
        </div>

        {/* Degraded Output Warning Banner if fallbacks were triggered */}
        {degradedCount > 0 && (
          <div className="flex items-center gap-2 bg-amber-500/15 border border-amber-500/30 text-amber-300 px-3 py-1 rounded-lg text-xs font-medium animate-pulse">
            <AlertTriangle className="w-3.5 h-3.5 text-amber-400" />
            <span>{degradedCount} Degraded Asset(s) Generated — Review Required Before Approval</span>
          </div>
        )}
      </div>

      <div className="flex items-center gap-3 text-xs">
        <div className="flex items-center gap-2 px-2.5 py-1 bg-[#1E293B]/60 rounded-md text-slate-300 font-mono text-[11px]">
          <Cpu className="w-3.5 h-3.5 text-indigo-400" />
          <span>Iris Xe / QSV: 2.61x</span>
        </div>
        <div className="flex items-center gap-2 px-2.5 py-1 bg-[#1E293B]/60 rounded-md text-slate-300 font-mono text-[11px]">
          <HardDrive className="w-3.5 h-3.5 text-emerald-400" />
          <span>SSD: 239 GB Free</span>
        </div>
        <div className="flex items-center gap-1.5 px-3 py-1 bg-emerald-500/15 text-emerald-300 border border-emerald-500/30 rounded-md text-xs font-semibold">
          <CheckCircle2 className="w-3.5 h-3.5" />
          <span>Day 1 Verified</span>
        </div>
      </div>
    </header>
  );
}
