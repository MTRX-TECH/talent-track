import React from 'react';
import { 
  LayoutDashboard, 
  CalendarRange, 
  BookOpen, 
  Film, 
  Users, 
  Sparkles, 
  PlaySquare, 
  Share2, 
  BarChart3, 
  Settings,
  ShieldAlert
} from 'lucide-react';

const NAV_ITEMS = [
  { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { id: 'weekly', label: 'Weekly Production', icon: CalendarRange, badge: '21 eps' },
  { id: 'stories', label: 'Story Manager', icon: BookOpen },
  { id: 'episodes', label: 'Episode Studio', icon: Film },
  { id: 'characters', label: 'Character Library', icon: Users },
  { id: 'ai-gen', label: 'AI Generation Hub', icon: Sparkles },
  { id: 'preview', label: 'Video Preview', icon: PlaySquare },
  { id: 'publishing', label: 'Publishing Queue', icon: Share2 },
  { id: 'analytics', label: 'Analytics', icon: BarChart3 },
  { id: 'settings', label: 'Studio Settings', icon: Settings },
];

export default function Sidebar({ activePage, setActivePage }) {
  return (
    <aside className="w-64 bg-[#121824] border-r border-[#1E293B] flex flex-col justify-between shrink-0">
      <div>
        {/* Brand */}
        <div className="h-16 flex items-center px-6 border-b border-[#1E293B] gap-3">
          <div className="w-8 h-8 rounded-lg bg-indigo-600 flex items-center justify-center font-black text-white text-lg tracking-wider shadow-lg shadow-indigo-500/30">
            M
          </div>
          <div>
            <h1 className="font-bold text-sm tracking-wide text-white leading-none">MTRX STUDIO</h1>
            <p className="text-[10px] text-slate-400 font-mono mt-0.5">ANIMATION PIPELINE</p>
          </div>
        </div>

        {/* Navigation */}
        <nav className="p-3 space-y-1">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const isActive = activePage === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setActivePage(item.id)}
                className={`w-full flex items-center justify-between px-3 py-2.5 rounded-lg text-xs font-medium transition-all ${
                  isActive
                    ? 'bg-indigo-600/15 text-indigo-400 border border-indigo-500/30 shadow-sm'
                    : 'text-slate-400 hover:text-slate-200 hover:bg-[#1E293B]/40'
                }`}
              >
                <div className="flex items-center gap-3">
                  <Icon className={`w-4 h-4 ${isActive ? 'text-indigo-400' : 'text-slate-400'}`} />
                  <span>{item.label}</span>
                </div>
                {item.badge && (
                  <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-indigo-500/20 text-indigo-300 font-bold">
                    {item.badge}
                  </span>
                )}
              </button>
            );
          })}
        </nav>
      </div>

      {/* Hardware / Engine Status Footer */}
      <div className="p-4 border-t border-[#1E293B] bg-[#0B0F17]/50 m-2 rounded-xl text-xs space-y-2">
        <div className="flex items-center justify-between text-[11px] text-slate-400">
          <span>Engine Status</span>
          <span className="flex items-center gap-1.5 text-emerald-400 font-mono">
            <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
            ACTIVE
          </span>
        </div>
        <div className="text-[10px] text-slate-400 space-y-1 font-mono">
          <p>HW: Intel i7-1255U (QSV Ready)</p>
          <p>DB: SQLite WAL (Isolated)</p>
          <p>Budget: ₹0 Target</p>
        </div>
      </div>
    </aside>
  );
}
