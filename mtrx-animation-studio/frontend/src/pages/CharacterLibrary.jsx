import React, { useState } from 'react';
import { Users, Smile, Frown, Angry, Eye, MessageSquare, Plus, Layers, Image as ImageIcon } from 'lucide-react';

export default function CharacterLibrary() {
  const [selectedChar, setSelectedChar] = useState('c1');
  const [activeExpression, setActiveExpression] = useState('happy');

  const characters = [
    {
      id: 'c1',
      storyTitle: 'Chola Chronicles',
      name: 'Kavya',
      role: 'Protagonist',
      personality: 'Brilliant engineer, stubborn, devoted to the Chola bronze guild.',
      appearanceDna: 'Bronze skin, dark braided hair tied with gold rings, keen amber eyes, sharp athletic frame.',
      clothingDna: 'Cobalt silk tunic reinforced with leather straps, bronze utility belt, oiled boots.',
      voiceProfile: 'ta-IN-PallaviNeural (Clear, energetic, authoritative)',
      expressions: ['neutral', 'happy', 'angry', 'sad', 'surprised', 'talking']
    },
    {
      id: 'c2',
      storyTitle: 'Neon Madurai 2099',
      name: 'Detective Arjun',
      role: 'Protagonist',
      personality: 'Cynical, observant, burdened by lost cyber-memories.',
      appearanceDna: 'Tired cybernetic left eye with cyan glow, messy black hair, scarred jawline.',
      clothingDna: 'Translucent rain trenchcoat over dark tactical vest with fiber-optic wiring.',
      voiceProfile: 'ta-IN-ValluvarNeural (Deep, resonant, measured pace)',
      expressions: ['neutral', 'happy', 'angry', 'sad', 'surprised', 'talking']
    },
    {
      id: 'c3',
      storyTitle: 'Kurunji Spirits',
      name: 'Velan',
      role: 'Protagonist',
      personality: 'Quiet mountain tracker who understands the language of forest winds.',
      appearanceDna: 'Sun-tanned mountain youth, wild curly dark hair adorned with Kurunji leaves.',
      clothingDna: 'Woven hemp shawl dyed with herbal indigo, wooden talismans.',
      voiceProfile: 'ta-IN-ValluvarNeural (Youthful, gentle)',
      expressions: ['neutral', 'happy', 'angry', 'sad', 'surprised', 'talking']
    }
  ];

  const current = characters.find(c => c.id === selectedChar) || characters[0];

  const getExpressionIcon = (exp) => {
    switch (exp) {
      case 'happy': return <Smile className="w-4 h-4 text-emerald-400" />;
      case 'angry': return <Angry className="w-4 h-4 text-rose-400" />;
      case 'sad': return <Frown className="w-4 h-4 text-blue-400" />;
      case 'surprised': return <Eye className="w-4 h-4 text-amber-400" />;
      case 'talking': return <MessageSquare className="w-4 h-4 text-purple-400" />;
      default: return <Smile className="w-4 h-4 text-slate-400" />;
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between p-5 bg-[#121824] border border-[#1E293B] rounded-2xl">
        <div>
          <div className="flex items-center gap-2">
            <h2 className="text-lg font-bold text-white">Character Dossiers & Expression Cutouts</h2>
            <span className="text-xs font-mono px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-300 font-bold border border-emerald-500/30">
              LAYERED COMPOSITING READY
            </span>
          </div>
          <p className="text-xs text-slate-400 mt-1">
            Deterministic character consistency via transparent PNG expression sets overlaid onto generated background plates.
          </p>
        </div>
        <button className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg text-xs font-semibold flex items-center gap-2 shadow-lg shadow-indigo-600/30 transition-all">
          <Plus className="w-3.5 h-3.5" />
          <span>Add Character</span>
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Character List */}
        <div className="space-y-3">
          <h3 className="text-xs font-bold font-mono text-slate-400 uppercase tracking-wider px-1">
            Character Roster
          </h3>
          {characters.map(c => (
            <div
              key={c.id}
              onClick={() => setSelectedChar(c.id)}
              className={`p-4 rounded-xl border cursor-pointer transition-all ${
                selectedChar === c.id
                  ? 'bg-indigo-950/20 border-indigo-500/50 shadow-md shadow-indigo-950/50'
                  : 'bg-[#121824] border-[#1E293B] hover:border-slate-700'
              }`}
            >
              <div className="flex items-center justify-between">
                <span className="text-[10px] font-mono font-bold text-indigo-400 uppercase">{c.storyTitle}</span>
                <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-slate-800 text-slate-300">
                  {c.role}
                </span>
              </div>
              <h4 className="font-bold text-sm text-white mt-1">{c.name}</h4>
              <p className="text-xs text-slate-400 mt-0.5 line-clamp-1">{c.personality}</p>
            </div>
          ))}
        </div>

        {/* Character Dossier & Expression Switcher (2 Cols) */}
        <div className="lg:col-span-2 p-6 bg-[#121824] border border-[#1E293B] rounded-2xl space-y-5">
          <div className="flex items-center justify-between border-b border-[#1E293B] pb-4">
            <div>
              <div className="flex items-center gap-2">
                <h3 className="text-base font-bold text-white">{current.name}</h3>
                <span className="text-xs font-mono text-slate-400 bg-slate-800 px-2 py-0.5 rounded">
                  {current.role}
                </span>
              </div>
              <p className="text-xs text-slate-400 mt-1">Story Arc: {current.storyTitle}</p>
            </div>

            <div className="flex items-center gap-2 text-xs font-mono text-indigo-400 bg-indigo-500/10 px-3 py-1.5 rounded-lg border border-indigo-500/20">
              <Layers className="w-3.5 h-3.5" />
              <span>6 Locked Expressions</span>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {/* Visual Expression Preview Canvas */}
            <div className="p-4 bg-[#0B0F17] border border-[#1E293B] rounded-xl flex flex-col items-center justify-between">
              <div className="w-full flex items-center justify-between text-xs text-slate-400 mb-2">
                <span className="font-mono text-[10px] uppercase font-bold text-indigo-400">
                  COMPOSITED CUTOUT PREVIEW
                </span>
                <span className="font-mono text-[10px] text-emerald-400 capitalize">{activeExpression}</span>
              </div>

              {/* Character Visual Box */}
              <div className="w-48 h-64 bg-slate-900/80 rounded-lg border border-slate-800 flex items-center justify-center relative overflow-hidden shadow-inner">
                {/* SVG/Vector Character Render */}
                <div className="text-center p-4">
                  <div className="w-24 h-24 mx-auto rounded-full bg-indigo-950 border-2 border-indigo-500/40 flex items-center justify-center text-3xl shadow-lg">
                    {activeExpression === 'happy' && '😊'}
                    {activeExpression === 'angry' && '😠'}
                    {activeExpression === 'sad' && '😢'}
                    {activeExpression === 'surprised' && '😲'}
                    {activeExpression === 'talking' && '🗣️'}
                    {activeExpression === 'neutral' && '😐'}
                  </div>
                  <p className="text-xs font-bold text-white mt-3">{current.name}</p>
                  <p className="text-[10px] text-slate-400 font-mono mt-0.5">expression_{activeExpression}.png</p>
                </div>
              </div>

              {/* Expression Selector Buttons */}
              <div className="grid grid-cols-6 gap-1 w-full mt-3">
                {current.expressions.map((exp) => (
                  <button
                    key={exp}
                    onClick={() => setActiveExpression(exp)}
                    className={`py-1.5 px-1 rounded flex flex-col items-center gap-1 text-[10px] font-mono transition-all ${
                      activeExpression === exp
                        ? 'bg-indigo-600 text-white font-bold shadow-sm'
                        : 'bg-[#121824] text-slate-400 hover:text-white border border-[#1E293B]'
                    }`}
                  >
                    {getExpressionIcon(exp)}
                    <span className="capitalize">{exp.slice(0, 3)}</span>
                  </button>
                ))}
              </div>
            </div>

            {/* Character DNA Specifications */}
            <div className="space-y-3 text-xs">
              <div className="p-3 bg-[#0B0F17] border border-[#1E293B] rounded-lg">
                <span className="font-mono text-[10px] uppercase font-bold text-indigo-400 tracking-wider">
                  PHYSICAL APPEARANCE DNA
                </span>
                <p className="text-slate-300 mt-1 leading-relaxed">{current.appearanceDna}</p>
              </div>

              <div className="p-3 bg-[#0B0F17] border border-[#1E293B] rounded-lg">
                <span className="font-mono text-[10px] uppercase font-bold text-indigo-400 tracking-wider">
                  RECURRING WARDROBE DNA
                </span>
                <p className="text-slate-300 mt-1 leading-relaxed">{current.clothingDna}</p>
              </div>

              <div className="p-3 bg-[#0B0F17] border border-[#1E293B] rounded-lg">
                <span className="font-mono text-[10px] uppercase font-bold text-emerald-400 tracking-wider">
                  VOICE PROFILE SYNTHESIS
                </span>
                <p className="text-slate-300 mt-1 font-mono text-[11px]">{current.voiceProfile}</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
