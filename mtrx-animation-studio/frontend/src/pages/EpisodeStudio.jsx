import React, { useState, useEffect } from 'react';
import { 
  Film, 
  Sparkles, 
  Image as ImageIcon, 
  Volume2, 
  CheckCircle2, 
  AlertCircle, 
  Play, 
  RefreshCw, 
  ArrowRight,
  Layers,
  Eye,
  Sliders,
  Check,
  X,
  FileText
} from 'lucide-react';

const API_BASE = 'http://localhost:8000/api';

export default function EpisodeStudio({ setActivePage }) {
  const [stories, setStories] = useState([]);
  const [selectedStory, setSelectedStory] = useState(null);
  const [episodes, setEpisodes] = useState([]);
  const [selectedEpisode, setSelectedEpisode] = useState(null);
  const [scenes, setScenes] = useState([]);
  const [loading, setLoading] = useState(false);
  const [actionMessage, setActionMessage] = useState(null);

  // Modal for Image Replacement
  const [replaceModalOpen, setReplaceModalOpen] = useState(false);
  const [targetScene, setTargetScene] = useState(null);
  const [customPrompt, setCustomPrompt] = useState('');

  // Tamil Review Gate state
  const [reviewModalOpen, setReviewModalOpen] = useState(false);
  const [reviewerName, setReviewerName] = useState('Maran');
  const [reviewNotes, setReviewNotes] = useState('');
  const [activeVariant, setActiveVariant] = useState(null);

  // Script Import state
  const [importModalOpen, setImportModalOpen] = useState(false);
  const [scriptJsonText, setScriptJsonText] = useState('');
  const [importError, setImportError] = useState(null);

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
      fetchScenes(selectedEpisode.id);
    }
  }, [selectedEpisode]);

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

  const fetchScenes = async (episodeId) => {
    try {
      const res = await fetch(`${API_BASE}/episodes/${episodeId}/scenes`);
      const data = await res.json();
      setScenes(data);
    } catch (err) {
      console.error('Failed to fetch scenes', err);
    }
  };

  const handleGenerateArc = async () => {
    if (!selectedStory) return;
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/stories/${selectedStory.id}/generate-arc`, {
        method: 'POST'
      });
      const data = await res.json();
      setActionMessage(`Generated 7 interconnected episodes for ${selectedStory.title}!`);
      fetchEpisodes(selectedStory.id);
    } catch (err) {
      setActionMessage(`Error: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleGenerateScenes = async () => {
    if (!selectedEpisode) return;
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/episodes/${selectedEpisode.id}/generate-scenes`, {
        method: 'POST'
      });
      const data = await res.json();
      setScenes(data);
      setActionMessage(`Generated ${data.length} scenes with character layers & bilingual narration.`);
    } catch (err) {
      setActionMessage(`Error: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleImportScript = async () => {
    if (!selectedEpisode) return;
    setImportError(null);
    try {
      const payload = JSON.parse(scriptJsonText);
      const res = await fetch(`${API_BASE}/episodes/${selectedEpisode.id}/import-script`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.detail || 'Script import failed');
      }
      setImportModalOpen(false);
      setActionMessage(`Imported ${data.scenes_imported} scenes successfully! Tamil review gate reset.`);
      fetchScenes(selectedEpisode.id);
      if (selectedStory) fetchEpisodes(selectedStory.id);
    } catch (err) {
      setImportError(err.message);
    }
  };

  const handleOpenTamilReview = (variant) => {
    setActiveVariant(variant);
    setReviewModalOpen(true);
  };

  const handleSubmitReview = async (decision) => {
    if (!activeVariant) return;
    try {
      const res = await fetch(`${API_BASE}/episodes/variants/${activeVariant.id}/review`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          stage: 'tamil_review',
          reviewer: reviewerName,
          decision: decision,
          notes: reviewNotes || 'Tamil pronunciation checked via offline Piper Roja model.'
        })
      });
      const data = await res.json();
      setReviewModalOpen(false);
      setActionMessage(`Tamil Review decision recorded: ${decision.toUpperCase()} by ${reviewerName}.`);
      if (selectedStory) fetchEpisodes(selectedStory.id);
    } catch (err) {
      setActionMessage(`Review submission error: ${err.message}`);
    }
  };

  const handleProduceVariant = async (variantId) => {
    setLoading(true);
    setActionMessage('Rendering 1080x1920 vertical video with FFmpeg & Intel QuickSync...');
    try {
      const res = await fetch(`${API_BASE}/episodes/variants/${variantId}/produce`, {
        method: 'POST'
      });
      const data = await res.json();
      if (data.status === 'tamil_review_pending') {
        setActionMessage('Production paused: Tamil Review Gate approval required first!');
      } else {
        setActionMessage(`Video rendered successfully! Resolution: 1080x1920 @ 30 FPS. Status: Needs Review.`);
        if (selectedStory) fetchEpisodes(selectedStory.id);
      }
    } catch (err) {
      setActionMessage(`Production failed: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleReplaceImage = async () => {
    if (!targetScene || !customPrompt) return;
    try {
      const res = await fetch(`${API_BASE}/episodes/scenes/${targetScene.id}/replace-image`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ new_prompt: customPrompt })
      });
      setReplaceModalOpen(false);
      setCustomPrompt('');
      setActionMessage(`Background image prompt updated! Downstream renders invalidated.`);
      if (selectedEpisode) fetchScenes(selectedEpisode.id);
    } catch (err) {
      setActionMessage(`Image update error: ${err.message}`);
    }
  };

  return (
    <div className="space-y-6">
      {/* Top Banner & Story Selector */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 bg-[#121824] border border-[#1E293B] p-5 rounded-2xl">
        <div className="flex items-center gap-4">
          <div className="w-12 h-12 rounded-xl bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center text-indigo-400">
            <Film className="w-6 h-6" />
          </div>
          <div>
            <h2 className="text-lg font-bold text-white flex items-center gap-2">
              Episode Production Studio
              <span className="text-[10px] font-mono uppercase bg-indigo-500/20 text-indigo-400 border border-indigo-500/30 px-2 py-0.5 rounded-full">
                Day 2 Engine
              </span>
            </h2>
            <p className="text-xs text-slate-400">
              Manage 7-episode arcs, layered character compositing, offline Piper Tamil voice, and 9:16 vertical rendering.
            </p>
          </div>
        </div>

        {/* Story Selector Dropdown */}
        <div className="flex items-center gap-3">
          <select
            value={selectedStory ? selectedStory.id : ''}
            onChange={(e) => {
              const s = stories.find(st => st.id === e.target.value);
              setSelectedStory(s);
            }}
            className="bg-[#0B0F17] border border-[#1E293B] text-slate-200 text-xs px-3 py-2 rounded-lg focus:outline-none focus:border-indigo-500"
          >
            {stories.map(s => (
              <option key={s.id} value={s.id}>{s.title} ({s.visual_style})</option>
            ))}
          </select>

          <button
            onClick={handleGenerateArc}
            disabled={loading}
            className="flex items-center gap-2 px-3.5 py-2 bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white rounded-lg text-xs font-semibold shadow-md transition-all"
          >
            <Sparkles className="w-3.5 h-3.5" />
            Generate 7-Ep Arc
          </button>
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

      {/* Episode Progress & Selection Bar */}
      <div className="grid grid-cols-2 sm:grid-cols-4 md:grid-cols-7 gap-3">
        {Array.from({ length: 7 }).map((_, idx) => {
          const epNum = idx + 1;
          const ep = episodes.find(e => e.episode_number === epNum);
          const isSelected = selectedEpisode && selectedEpisode.episode_number === epNum;
          return (
            <button
              key={epNum}
              onClick={() => ep && setSelectedEpisode(ep)}
              disabled={!ep}
              className={`p-3 rounded-xl border text-left transition-all ${
                isSelected
                  ? 'bg-indigo-600/20 border-indigo-500 shadow-md shadow-indigo-500/10'
                  : ep
                  ? 'bg-[#121824] border-[#1E293B] hover:border-slate-600'
                  : 'bg-[#121824]/40 border-[#1E293B]/40 opacity-50 cursor-not-allowed'
              }`}
            >
              <div className="flex items-center justify-between text-[11px] mb-1 font-mono">
                <span className={isSelected ? 'text-indigo-400 font-bold' : 'text-slate-400'}>
                  EPISODE {epNum}
                </span>
                {epNum === 7 && (
                  <span className="bg-amber-500/20 text-amber-400 text-[9px] px-1.5 py-0.2 rounded font-semibold">
                    FINALE
                  </span>
                )}
              </div>
              <p className="text-xs font-bold text-white truncate">
                {ep ? ep.title : 'Unplanned'}
              </p>
              {ep && ep.variants && (
                <div className="flex items-center gap-1.5 mt-2">
                  {ep.variants.map(v => (
                    <span
                      key={v.id}
                      className={`text-[9px] font-mono px-1.5 py-0.5 rounded uppercase font-semibold ${
                        v.status === 'approved'
                          ? 'bg-emerald-500/20 text-emerald-400'
                          : v.status === 'tamil_review_pending'
                          ? 'bg-amber-500/20 text-amber-400'
                          : 'bg-slate-800 text-slate-300'
                      }`}
                    >
                      {v.language}
                    </span>
                  ))}
                </div>
              )}
            </button>
          );
        })}
      </div>

      {/* Selected Episode Workspace */}
      {selectedEpisode ? (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left 2 Cols: Scene Breakdown & Layering */}
          <div className="lg:col-span-2 space-y-4">
            <div className="flex items-center justify-between bg-[#121824] border border-[#1E293B] p-4 rounded-xl">
              <div>
                <h3 className="text-sm font-bold text-white flex items-center gap-2">
                  <span>Scene Breakdown: Episode {selectedEpisode.episode_number}</span>
                  <span className="text-xs text-slate-400 font-normal font-mono">
                    ({scenes.length} scenes)
                  </span>
                </h3>
                <p className="text-xs text-slate-400 mt-0.5 line-clamp-1">
                  {selectedEpisode.summary}
                </p>
              </div>

              <div className="flex items-center gap-2">
                <button
                  onClick={() => {
                    if (!scriptJsonText) {
                      setScriptJsonText(JSON.stringify({
                        episode_title: selectedEpisode.title,
                        episode_summary: selectedEpisode.summary,
                        scenes: [
                          {
                            scene_number: 1,
                            narration_text_ta: "சூரியன் தஞ்சாவூர் கோபுரத்தின் மீது உதித்தது.",
                            narration_text_en: "The morning sun rose over the towers of Thanjavur.",
                            background_prompt: "Brihadisvara temple at sunrise, anime style",
                            camera_motion: "zoom_in",
                            duration_seconds: 7.5,
                            character_layers: [
                              {
                                character_name: "Kavya",
                                expression_name: "surprised",
                                position_x: 540,
                                position_y: 1400,
                                scale: 1.0,
                                z_index: 1
                              }
                            ]
                          }
                        ]
                      }, null, 2));
                    }
                    setImportModalOpen(true);
                  }}
                  className="flex items-center gap-1.5 px-3 py-1.5 bg-indigo-950/40 hover:bg-indigo-900/60 text-indigo-300 rounded-lg text-xs font-semibold border border-indigo-500/30 transition-all"
                >
                  <FileText className="w-3.5 h-3.5" />
                  Import Script
                </button>
                <button
                  onClick={handleGenerateScenes}
                  disabled={loading}
                  className="flex items-center gap-2 px-3 py-1.5 bg-[#1E293B] hover:bg-slate-700 text-white rounded-lg text-xs font-semibold border border-slate-700 transition-all"
                >
                  <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
                  {scenes.length > 0 ? 'Regenerate Scenes' : 'Generate Scenes'}
                </button>
              </div>
            </div>

            {/* Scenes List */}
            {scenes.length === 0 ? (
              <div className="p-12 text-center bg-[#121824] border border-[#1E293B] rounded-xl space-y-3">
                <Layers className="w-8 h-8 text-slate-500 mx-auto" />
                <p className="text-xs text-slate-400">No scenes generated for this episode yet.</p>
                <button
                  onClick={handleGenerateScenes}
                  className="px-4 py-2 bg-indigo-600 text-white rounded-lg text-xs font-semibold"
                >
                  Generate 12-Scene Breakdown
                </button>
              </div>
            ) : (
              <div className="space-y-3">
                {scenes.map((sc) => (
                  <div
                    key={sc.id}
                    className="p-4 bg-[#121824] border border-[#1E293B] rounded-xl flex flex-col md:flex-row gap-4 hover:border-slate-700 transition-all"
                  >
                    {/* Scene Thumbnail / Canvas */}
                    <div className="w-24 h-40 bg-[#0B0F17] rounded-lg border border-[#1E293B] overflow-hidden shrink-0 relative group flex items-center justify-center">
                      {sc.background_image_path ? (
                        <div className="text-[10px] text-slate-500 font-mono text-center p-1">
                          <span className="text-emerald-400">Plate Ready</span>
                          <p className="text-[8px] text-slate-600 mt-1 truncate">1080x1920</p>
                        </div>
                      ) : (
                        <div className="text-[10px] text-slate-500 font-mono text-center p-1">
                          Canvas Pending
                        </div>
                      )}
                      <button
                        onClick={() => {
                          setTargetScene(sc);
                          setCustomPrompt(sc.background_prompt);
                          setReplaceModalOpen(true);
                        }}
                        className="absolute inset-0 bg-black/60 opacity-0 group-hover:opacity-100 flex flex-col items-center justify-center text-white text-[10px] transition-all"
                      >
                        <ImageIcon className="w-4 h-4 mb-1 text-indigo-400" />
                        Swap Image
                      </button>
                    </div>

                    {/* Scene Details */}
                    <div className="flex-1 space-y-2">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-2">
                          <span className="text-xs font-mono font-bold text-indigo-400">
                            SCENE {sc.scene_number}
                          </span>
                          <span className="text-[10px] font-mono bg-slate-800 text-slate-300 px-2 py-0.5 rounded">
                            {sc.camera_motion}
                          </span>
                          <span className="text-[10px] font-mono text-slate-400">
                            {sc.duration_seconds}s
                          </span>
                        </div>

                        {sc.character_layers && sc.character_layers.length > 0 && (
                          <div className="flex items-center gap-1.5">
                            {sc.character_layers.map((l, lIdx) => (
                              <span
                                key={lIdx}
                                className="text-[9px] font-mono bg-indigo-500/10 text-indigo-300 border border-indigo-500/20 px-2 py-0.5 rounded"
                              >
                                Layer: {l.expression_name}
                              </span>
                            ))}
                          </div>
                        )}
                      </div>

                      {/* Bilingual Narration */}
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-2 text-xs">
                        <div className="bg-[#0B0F17] p-2.5 rounded-lg border border-[#1E293B]">
                          <div className="text-[9px] font-bold text-amber-400 font-mono uppercase mb-1">
                            Tamil Narration (தமிழ்)
                          </div>
                          <p className="text-slate-300 leading-relaxed font-sans text-xs">
                            {sc.narration_text_ta || 'No Tamil text'}
                          </p>
                        </div>
                        <div className="bg-[#0B0F17] p-2.5 rounded-lg border border-[#1E293B]">
                          <div className="text-[9px] font-bold text-indigo-400 font-mono uppercase mb-1">
                            English Narration
                          </div>
                          <p className="text-slate-300 leading-relaxed font-sans text-xs">
                            {sc.narration_text_en || 'No English text'}
                          </p>
                        </div>
                      </div>

                      <div className="text-[10px] text-slate-500 font-mono truncate">
                        Prompt: {sc.background_prompt}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Right Col: Quality Gates & Rendering Actions */}
          <div className="space-y-4">
            {/* Tamil Quality Gate Card */}
            <div className="bg-[#121824] border border-[#1E293B] p-5 rounded-xl space-y-4">
              <div className="flex items-center gap-3">
                <div className="w-9 h-9 rounded-lg bg-amber-500/20 border border-amber-500/30 flex items-center justify-center text-amber-400">
                  <Volume2 className="w-5 h-5" />
                </div>
                <div>
                  <h4 className="text-xs font-bold text-white uppercase tracking-wider">
                    Tamil Quality Gate
                  </h4>
                  <p className="text-[11px] text-slate-400">
                    Offline Piper Roja verification & pronunciation check
                  </p>
                </div>
              </div>

              {selectedEpisode.variants && selectedEpisode.variants.map((v) => {
                if (v.language !== 'ta') return null;
                const isPending = v.status === 'tamil_review_pending';
                const isApproved = v.status === 'approved' || v.status === 'generating_assets' || v.status === 'needs_review';

                return (
                  <div key={v.id} className="space-y-3 pt-2 border-t border-[#1E293B]">
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-slate-300 font-medium">Tamil Review Status:</span>
                      <span
                        className={`font-mono text-[10px] px-2 py-0.5 rounded font-bold uppercase ${
                          isApproved
                            ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30'
                            : 'bg-amber-500/20 text-amber-400 border border-amber-500/30'
                        }`}
                      >
                        {v.status.replace(/_/g, ' ')}
                      </span>
                    </div>

                    <button
                      onClick={() => handleOpenTamilReview(v)}
                      className="w-full flex items-center justify-center gap-2 py-2 bg-[#1E293B] hover:bg-slate-700 text-white rounded-lg text-xs font-semibold border border-slate-700 transition-all"
                    >
                      <CheckCircle2 className="w-3.5 h-3.5 text-amber-400" />
                      Open Tamil Gate Review
                    </button>
                  </div>
                );
              })}
            </div>

            {/* Video Production Card */}
            <div className="bg-[#121824] border border-[#1E293B] p-5 rounded-xl space-y-4">
              <div className="flex items-center gap-3">
                <div className="w-9 h-9 rounded-lg bg-indigo-500/20 border border-indigo-500/30 flex items-center justify-center text-indigo-400">
                  <Film className="w-5 h-5" />
                </div>
                <div>
                  <h4 className="text-xs font-bold text-white uppercase tracking-wider">
                    Video Render Pipeline
                  </h4>
                  <p className="text-[11px] text-slate-400">
                    Intel QuickSync 1080x1920 9:16 vertical render
                  </p>
                </div>
              </div>

              {selectedEpisode.variants && selectedEpisode.variants.map((v) => (
                <div key={v.id} className="p-3 bg-[#0B0F17] rounded-lg border border-[#1E293B] space-y-2">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-bold text-white uppercase">
                      {v.language === 'ta' ? 'Tamil Variant (தமிழ்)' : 'English Variant'}
                    </span>
                    <span className="font-mono text-[9px] text-slate-400 uppercase">
                      {v.status}
                    </span>
                  </div>

                  <div className="flex items-center gap-2 pt-1">
                    <button
                      onClick={() => handleProduceVariant(v.id)}
                      disabled={loading || v.status === 'tamil_review_pending'}
                      className="flex-1 py-1.5 bg-indigo-600 hover:bg-indigo-500 disabled:opacity-40 text-white rounded-md text-xs font-semibold flex items-center justify-center gap-1.5"
                    >
                      <Play className="w-3 h-3" />
                      Produce Video
                    </button>

                    <button
                      onClick={() => setActivePage('preview')}
                      className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-md text-xs font-semibold flex items-center gap-1"
                    >
                      <Eye className="w-3 h-3" />
                      Preview
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      ) : (
        <div className="p-12 text-center bg-[#121824] border border-[#1E293B] rounded-2xl">
          <p className="text-xs text-slate-400">Select or generate an episode to begin production.</p>
        </div>
      )}

      {/* Tamil Review Gate Modal */}
      {reviewModalOpen && (
        <div className="fixed inset-0 z-50 bg-black/75 flex items-center justify-center p-4">
          <div className="bg-[#121824] border border-[#1E293B] w-full max-w-lg rounded-2xl p-6 space-y-4 shadow-2xl">
            <div className="flex items-center justify-between border-b border-[#1E293B] pb-3">
              <h3 className="text-sm font-bold text-white flex items-center gap-2">
                <Volume2 className="w-4 h-4 text-amber-400" />
                Tamil Script & Audio Review Gate
              </h3>
              <button onClick={() => setReviewModalOpen(false)} className="text-slate-400 hover:text-white">✕</button>
            </div>

            <p className="text-xs text-slate-300">
              Verify script phrasing, grammar, and pronunciation accuracy synthesized by the offline Piper Roja model before video assets are rendered.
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
                <label className="text-[11px] font-mono text-slate-400 uppercase">Review Feedback / Notes</label>
                <textarea
                  value={reviewNotes}
                  onChange={(e) => setReviewNotes(e.target.value)}
                  placeholder="Notes on pronunciation, inflection, or script adjustments..."
                  rows={3}
                  className="w-full mt-1 bg-[#0B0F17] border border-[#1E293B] text-white text-xs p-3 rounded-lg focus:outline-none focus:border-indigo-500"
                />
              </div>
            </div>

            <div className="flex items-center justify-end gap-2 pt-3 border-t border-[#1E293B]">
              <button
                onClick={() => handleSubmitReview('rejected')}
                className="px-3 py-1.5 bg-rose-600/20 text-rose-300 hover:bg-rose-600/30 rounded-lg text-xs font-semibold border border-rose-500/30"
              >
                Reject
              </button>
              <button
                onClick={() => handleSubmitReview('changes_requested')}
                className="px-3 py-1.5 bg-amber-600/20 text-amber-300 hover:bg-amber-600/30 rounded-lg text-xs font-semibold border border-amber-500/30"
              >
                Request Changes
              </button>
              <button
                onClick={() => handleSubmitReview('approved')}
                className="px-4 py-1.5 bg-emerald-600 hover:bg-emerald-500 text-white rounded-lg text-xs font-semibold shadow-md flex items-center gap-1.5"
              >
                <Check className="w-3.5 h-3.5" />
                Sign Off & Approve
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Image Swap Modal */}
      {replaceModalOpen && targetScene && (
        <div className="fixed inset-0 z-50 bg-black/75 flex items-center justify-center p-4">
          <div className="bg-[#121824] border border-[#1E293B] w-full max-w-lg rounded-2xl p-6 space-y-4 shadow-2xl">
            <div className="flex items-center justify-between border-b border-[#1E293B] pb-3">
              <h3 className="text-sm font-bold text-white flex items-center gap-2">
                <ImageIcon className="w-4 h-4 text-indigo-400" />
                Replace Scene {targetScene.scene_number} Background
              </h3>
              <button onClick={() => setReplaceModalOpen(false)} className="text-slate-400 hover:text-white">✕</button>
            </div>

            <div className="p-3 bg-amber-500/10 border border-amber-500/20 rounded-lg text-[11px] text-amber-300">
              ⚠️ Modifying or replacing this image will immediately invalidate any existing approved video render.
            </div>

            <div className="space-y-2">
              <label className="text-[11px] font-mono text-slate-400 uppercase">Image Prompt</label>
              <textarea
                value={customPrompt}
                onChange={(e) => setCustomPrompt(e.target.value)}
                rows={4}
                className="w-full bg-[#0B0F17] border border-[#1E293B] text-white text-xs p-3 rounded-lg focus:outline-none focus:border-indigo-500"
              />
            </div>

            <div className="flex items-center justify-end gap-2 pt-3 border-t border-[#1E293B]">
              <button
                onClick={() => setReplaceModalOpen(false)}
                className="px-3 py-1.5 text-slate-400 hover:text-white text-xs font-semibold"
              >
                Cancel
              </button>
              <button
                onClick={handleReplaceImage}
                className="px-4 py-1.5 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg text-xs font-semibold shadow-md"
              >
                Update Image Plate
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Script Import Modal */}
      {importModalOpen && selectedEpisode && (
        <div className="fixed inset-0 z-50 bg-black/75 flex items-center justify-center p-4">
          <div className="bg-[#121824] border border-[#1E293B] w-full max-w-2xl rounded-2xl p-6 space-y-4 shadow-2xl">
            <div className="flex items-center justify-between border-b border-[#1E293B] pb-3">
              <h3 className="text-sm font-bold text-white flex items-center gap-2">
                <FileText className="w-4 h-4 text-indigo-400" />
                Import External Script: Episode {selectedEpisode.episode_number}
              </h3>
              <button onClick={() => setImportModalOpen(false)} className="text-slate-400 hover:text-white">✕</button>
            </div>

            <p className="text-xs text-slate-400">
              Paste bilingual story scenes generated externally (ChatGPT, Claude, manual authoring).
              Characters and canonical expressions are automatically bound, and the Tamil Review Gate will be set to pending.
            </p>

            {importError && (
              <div className="p-3 bg-rose-500/10 border border-rose-500/20 rounded-lg text-xs text-rose-300">
                ❌ {importError}
              </div>
            )}

            <div className="space-y-2">
              <label className="text-[11px] font-mono text-slate-400 uppercase">Script JSON Payload</label>
              <textarea
                value={scriptJsonText}
                onChange={(e) => setScriptJsonText(e.target.value)}
                rows={12}
                className="w-full font-mono text-xs bg-[#0B0F17] border border-[#1E293B] text-slate-200 p-3 rounded-lg focus:outline-none focus:border-indigo-500 leading-relaxed"
                placeholder='{"episode_title": "...", "scenes": [...]}'
              />
            </div>

            <div className="flex items-center justify-between pt-3 border-t border-[#1E293B]">
              <span className="text-[11px] text-slate-500 font-mono">
                Supports: zoom_in, pan_left, pan_right, zoom_out, static
              </span>
              <div className="flex items-center gap-2">
                <button
                  onClick={() => setImportModalOpen(false)}
                  className="px-3 py-1.5 text-slate-400 hover:text-white text-xs font-semibold"
                >
                  Cancel
                </button>
                <button
                  onClick={handleImportScript}
                  className="px-4 py-1.5 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg text-xs font-semibold shadow-md flex items-center gap-1.5"
                >
                  <Check className="w-3.5 h-3.5" />
                  Import & Bind Scenes
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
