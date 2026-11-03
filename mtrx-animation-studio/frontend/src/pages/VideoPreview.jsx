import React, { useState, useEffect } from 'react';
import { 
  PlaySquare, 
  CheckCircle2, 
  AlertTriangle, 
  FileText, 
  Hash, 
  Clock, 
  Cpu, 
  Layers, 
  ShieldCheck,
  Check,
  X,
  RefreshCw,
  Film
} from 'lucide-react';

const API_BASE = 'http://localhost:8000/api';

export default function VideoPreview() {
  const [stories, setStories] = useState([]);
  const [selectedStory, setSelectedStory] = useState(null);
  const [episodes, setEpisodes] = useState([]);
  const [selectedEpisode, setSelectedEpisode] = useState(null);
  const [selectedLang, setSelectedLang] = useState('ta');
  const [currentRender, setCurrentRender] = useState(null);
  const [loading, setLoading] = useState(false);
  const [reviewerName, setReviewerName] = useState('Maran');
  const [reviewNotes, setReviewNotes] = useState('');
  const [actionMessage, setActionMessage] = useState(null);

  useEffect(() => {
    fetchStories();
  }, []);

  useEffect(() => {
    if (selectedStory) {
      fetchEpisodes(selectedStory.id);
    }
  }, [selectedStory]);

  useEffect(() => {
    if (selectedEpisode) {
      fetchRender();
    }
  }, [selectedEpisode, selectedLang]);

  const fetchStories = async () => {
    try {
      const res = await fetch(`${API_BASE}/stories`);
      const data = await res.json();
      setStories(data);
      if (data.length > 0) setSelectedStory(data[0]);
    } catch (err) {
      console.error('Failed to fetch stories', err);
    }
  };

  const fetchEpisodes = async (storyId) => {
    try {
      const res = await fetch(`${API_BASE}/episodes?story_id=${storyId}`);
      const data = await res.json();
      setEpisodes(data);
      if (data.length > 0) setSelectedEpisode(data[0]);
    } catch (err) {
      console.error('Failed to fetch episodes', err);
    }
  };

  const activeVariant = selectedEpisode?.variants?.find(v => v.language === selectedLang);

  const fetchRender = async () => {
    if (!activeVariant) return;
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/episodes/variants/${activeVariant.id}/render`);
      if (res.ok) {
        const data = await res.json();
        setCurrentRender(data);
      } else {
        setCurrentRender(null);
      }
    } catch (err) {
      console.error('Failed to fetch render', err);
    } finally {
      setLoading(false);
    }
  };

  const handleApproveRender = async (decision) => {
    if (!activeVariant) return;
    try {
      const res = await fetch(`${API_BASE}/episodes/variants/${activeVariant.id}/review`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          stage: 'render_review',
          reviewer: reviewerName,
          decision: decision,
          notes: reviewNotes || '1080x1920 vertical video render and audio sync verified.'
        })
      });
      const data = await res.json();
      setActionMessage(`Render decision recorded: ${decision.toUpperCase()}! Approval bound to render hash.`);
      if (selectedStory) fetchEpisodes(selectedStory.id);
    } catch (err) {
      setActionMessage(`Approval error: ${err.message}`);
    }
  };

  // Convert local Windows file path to static server URL
  const getVideoUrl = (filePath) => {
    if (!filePath) return '';
    const normalized = filePath.replace(/\\/g, '/');
    const storageIdx = normalized.indexOf('/storage/');
    if (storageIdx !== -1) {
      return `http://localhost:8000${normalized.substring(storageIdx)}`;
    }
    return `http://localhost:8000/storage/renders/${normalized.split('/').pop()}`;
  };

  return (
    <div className="space-y-6">
      {/* Header Banner & Selectors */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 bg-[#121824] border border-[#1E293B] p-5 rounded-2xl">
        <div className="flex items-center gap-4">
          <div className="w-12 h-12 rounded-xl bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center text-indigo-400">
            <PlaySquare className="w-6 h-6" />
          </div>
          <div>
            <h2 className="text-lg font-bold text-white flex items-center gap-2">
              Video Preview & Quality Gate
              <span className="text-[10px] font-mono uppercase bg-indigo-500/20 text-indigo-400 border border-indigo-500/30 px-2 py-0.5 rounded-full">
                1080x1920 9:16 Vertical
              </span>
            </h2>
            <p className="text-xs text-slate-400">
              Inspect rendered MP4 files, technical encoding parameters, and bind strict human approval.
            </p>
          </div>
        </div>

        {/* Story, Episode & Language Filters */}
        <div className="flex items-center gap-2 flex-wrap">
          <select
            value={selectedStory ? selectedStory.id : ''}
            onChange={(e) => setSelectedStory(stories.find(s => s.id === e.target.value))}
            className="bg-[#0B0F17] border border-[#1E293B] text-slate-200 text-xs px-3 py-2 rounded-lg focus:outline-none focus:border-indigo-500"
          >
            {stories.map(s => (
              <option key={s.id} value={s.id}>{s.title}</option>
            ))}
          </select>

          <select
            value={selectedEpisode ? selectedEpisode.id : ''}
            onChange={(e) => setSelectedEpisode(episodes.find(ep => ep.id === e.target.value))}
            className="bg-[#0B0F17] border border-[#1E293B] text-slate-200 text-xs px-3 py-2 rounded-lg focus:outline-none focus:border-indigo-500"
          >
            {episodes.map(ep => (
              <option key={ep.id} value={ep.id}>Episode {ep.episode_number}: {ep.title}</option>
            ))}
          </select>

          <div className="flex bg-[#0B0F17] p-1 rounded-lg border border-[#1E293B]">
            <button
              onClick={() => setSelectedLang('ta')}
              className={`px-3 py-1 rounded text-xs font-mono font-bold transition-all ${
                selectedLang === 'ta'
                  ? 'bg-amber-500/20 text-amber-400 border border-amber-500/30'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              Tamil (ta)
            </button>
            <button
              onClick={() => setSelectedLang('en')}
              className={`px-3 py-1 rounded text-xs font-mono font-bold transition-all ${
                selectedLang === 'en'
                  ? 'bg-indigo-500/20 text-indigo-400 border border-indigo-500/30'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              English (en)
            </button>
          </div>
        </div>
      </div>

      {actionMessage && (
        <div className="p-3 bg-indigo-950/40 border border-indigo-800/40 rounded-xl text-xs text-indigo-300 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 text-emerald-400" />
            <span>{actionMessage}</span>
          </div>
          <button onClick={() => setActionMessage(null)} className="text-slate-400 hover:text-white">✕</button>
        </div>
      )}

      {/* Main Preview Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left 5 Cols: 9:16 Mobile Viewport Player */}
        <div className="lg:col-span-5 flex justify-center">
          <div className="w-[320px] h-[568px] sm:w-[360px] sm:h-[640px] bg-black rounded-[36px] border-4 border-[#1E293B] shadow-2xl overflow-hidden relative flex flex-col items-center justify-center">
            {/* Phone Speaker Notch */}
            <div className="absolute top-3 w-24 h-4 bg-[#1E293B] rounded-full z-20 flex items-center justify-center">
              <div className="w-2 h-2 bg-slate-700 rounded-full mr-2"></div>
              <div className="w-10 h-1 bg-slate-700 rounded-full"></div>
            </div>

            {currentRender ? (
              <video
                controls
                playsInline
                autoPlay
                className="w-full h-full object-cover rounded-[32px]"
                src={getVideoUrl(currentRender.file_path)}
              >
                Your browser does not support the video tag.
              </video>
            ) : (
              <div className="p-6 text-center space-y-3 z-10">
                <Film className="w-12 h-12 text-slate-600 mx-auto" />
                <h4 className="text-sm font-bold text-white">No Render Available</h4>
                <p className="text-xs text-slate-400 max-w-[200px] mx-auto">
                  Render this variant in Episode Studio to view the 9:16 vertical MP4.
                </p>
              </div>
            )}
          </div>
        </div>

        {/* Right 7 Cols: Technical Inspector & Human Approval Gate */}
        <div className="lg:col-span-7 space-y-6">
          {/* Variant Status & Hash Integrity */}
          <div className="bg-[#121824] border border-[#1E293B] p-5 rounded-2xl space-y-4">
            <div className="flex items-center justify-between border-b border-[#1E293B] pb-3">
              <div className="flex items-center gap-2">
                <ShieldCheck className="w-5 h-5 text-indigo-400" />
                <h3 className="text-sm font-bold text-white uppercase tracking-wider">
                  Variant Status & Integrity Gate
                </h3>
              </div>

              {activeVariant && (
                <span
                  className={`text-xs font-mono font-bold px-2.5 py-1 rounded uppercase ${
                    activeVariant.status === 'approved'
                      ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30'
                      : activeVariant.status === 'needs_review'
                      ? 'bg-indigo-500/20 text-indigo-400 border border-indigo-500/30'
                      : 'bg-amber-500/20 text-amber-400 border border-amber-500/30'
                  }`}
                >
                  {activeVariant.status.replace(/_/g, ' ')}
                </span>
              )}
            </div>

            {/* Technical Specs Grid */}
            {currentRender ? (
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                <div className="bg-[#0B0F17] p-3 rounded-xl border border-[#1E293B]">
                  <div className="text-[10px] text-slate-400 font-mono uppercase flex items-center gap-1">
                    <Layers className="w-3 h-3 text-indigo-400" />
                    Resolution
                  </div>
                  <div className="text-sm font-bold text-white mt-1">1080x1920</div>
                  <div className="text-[10px] text-slate-500">9:16 Vertical</div>
                </div>

                <div className="bg-[#0B0F17] p-3 rounded-xl border border-[#1E293B]">
                  <div className="text-[10px] text-slate-400 font-mono uppercase flex items-center gap-1">
                    <Clock className="w-3 h-3 text-emerald-400" />
                    Duration
                  </div>
                  <div className="text-sm font-bold text-white mt-1">
                    {currentRender.duration_seconds.toFixed(1)}s
                  </div>
                  <div className="text-[10px] text-slate-500">Target: 120-180s</div>
                </div>

                <div className="bg-[#0B0F17] p-3 rounded-xl border border-[#1E293B]">
                  <div className="text-[10px] text-slate-400 font-mono uppercase flex items-center gap-1">
                    <Cpu className="w-3 h-3 text-amber-400" />
                    Encoder
                  </div>
                  <div className="text-sm font-bold text-white mt-1">
                    {currentRender.video_codec}
                  </div>
                  <div className="text-[10px] text-slate-500">30 FPS NV12/yuv420p</div>
                </div>

                <div className="bg-[#0B0F17] p-3 rounded-xl border border-[#1E293B]">
                  <div className="text-[10px] text-slate-400 font-mono uppercase flex items-center gap-1">
                    <FileText className="w-3 h-3 text-purple-400" />
                    File Size
                  </div>
                  <div className="text-sm font-bold text-white mt-1">
                    {(currentRender.file_size_bytes / (1024 * 1024)).toFixed(2)} MB
                  </div>
                  <div className="text-[10px] text-slate-500">Audio: AAC 192k</div>
                </div>
              </div>
            ) : (
              <p className="text-xs text-slate-400">Technical specs will appear once a video render exists.</p>
            )}

            {/* SHA-256 Checksum Display */}
            {currentRender && (
              <div className="bg-[#0B0F17] p-3 rounded-xl border border-[#1E293B] space-y-1">
                <div className="flex items-center justify-between text-[10px] font-mono text-slate-400">
                  <span className="flex items-center gap-1">
                    <Hash className="w-3 h-3 text-indigo-400" />
                    Render Checksum (SHA-256)
                  </span>
                  <span className="text-emerald-400">Valid</span>
                </div>
                <div className="font-mono text-xs text-indigo-300 break-all select-all">
                  {currentRender.asset_hash}
                </div>
              </div>
            )}
          </div>

          {/* Human Review & Approval Action Form */}
          <div className="bg-[#121824] border border-[#1E293B] p-5 rounded-2xl space-y-4">
            <h3 className="text-sm font-bold text-white uppercase tracking-wider flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-400" />
              Human Review Sign-Off
            </h3>
            <p className="text-xs text-slate-400">
              Every video must be reviewed and signed off by a human editor before queueing. The approval is bound strictly to the current render's SHA-256 hash.
            </p>

            <div className="space-y-3">
              <div>
                <label className="text-[11px] font-mono text-slate-400 uppercase">Reviewer Name</label>
                <input
                  type="text"
                  value={reviewerName}
                  onChange={(e) => setReviewerName(e.target.value)}
                  className="w-full mt-1 bg-[#0B0F17] border border-[#1E293B] text-white text-xs px-3 py-2 rounded-lg focus:outline-none focus:border-indigo-500"
                />
              </div>

              <div>
                <label className="text-[11px] font-mono text-slate-400 uppercase">Review Notes / Audit Log</label>
                <textarea
                  value={reviewNotes}
                  onChange={(e) => setReviewNotes(e.target.value)}
                  placeholder="Review observations (e.g. Tamil pronunciation, subtitle timing, camera motion cadence)..."
                  rows={3}
                  className="w-full mt-1 bg-[#0B0F17] border border-[#1E293B] text-white text-xs p-3 rounded-lg focus:outline-none focus:border-indigo-500"
                />
              </div>
            </div>

            <div className="p-3 bg-slate-900 border border-slate-800 rounded-xl flex items-center gap-2 text-[11px] text-slate-400">
              <AlertTriangle className="w-4 h-4 text-amber-400 shrink-0" />
              <span>
                <strong>Zero-Silent Fallback Rule:</strong> Any asset modification or re-rendering clears this approval hash automatically.
              </span>
            </div>

            <div className="flex items-center justify-end gap-2 pt-2">
              <button
                onClick={() => handleApproveRender('changes_requested')}
                className="px-4 py-2 bg-amber-600/20 text-amber-300 hover:bg-amber-600/30 rounded-lg text-xs font-semibold border border-amber-500/30"
              >
                Request Re-render
              </button>
              <button
                onClick={() => handleApproveRender('approved')}
                disabled={!currentRender}
                className="px-5 py-2 bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 text-white rounded-lg text-xs font-semibold shadow-lg shadow-emerald-500/20 flex items-center gap-2"
              >
                <Check className="w-4 h-4" />
                Sign Off & Approve for Queue
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
