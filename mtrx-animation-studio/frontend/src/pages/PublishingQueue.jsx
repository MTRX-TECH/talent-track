import React, { useState, useEffect } from 'react';
import { 
  Share2, 
  Download, 
  CheckCircle2, 
  Clock, 
  ExternalLink, 
  FileText, 
  AlertTriangle, 
  Copy, 
  Check, 
  Sparkles, 
  ShieldCheck,
  RefreshCw,
  Send,
  Layers
} from 'lucide-react';

export default function PublishingQueue() {
  const [queue, setQueue] = useState([]);
  const [auditLogs, setAuditLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedJob, setSelectedJob] = useState(null);
  const [inspectModalOpen, setInspectModalOpen] = useState(false);
  const [markModalOpen, setMarkModalOpen] = useState(false);
  const [externalUrl, setExternalUrl] = useState('');
  const [copiedText, setCopiedText] = useState(false);
  const [exportingId, setExportingId] = useState(null);
  const [cadenceFilter, setCadenceFilter] = useState('all');

  const fetchQueueAndLogs = async () => {
    try {
      setLoading(true);
      const [qRes, aRes] = await Promise.all([
        fetch('http://localhost:8000/api/publish/queue'),
        fetch('http://localhost:8000/api/publish/audit-logs?limit=20')
      ]);

      if (qRes.ok) {
        const qData = await qRes.json();
        setQueue(qData);
      }
      if (aRes.ok) {
        const aData = await aRes.json();
        setAuditLogs(aData);
      }
    } catch (err) {
      console.error('Failed to fetch publishing queue:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchQueueAndLogs();
  }, []);

  const handleExportManualPack = async (jobId) => {
    try {
      setExportingId(jobId);
      const res = await fetch(`http://localhost:8000/api/publish/queue/${jobId}/manual-pack`, {
        method: 'POST'
      });
      if (res.ok) {
        // Trigger download
        window.open(`http://localhost:8000/api/publish/queue/${jobId}/manual-pack/download`, '_blank');
        fetchQueueAndLogs();
      } else {
        const err = await res.json();
        alert(`Export failed: ${err.detail || 'Unknown error'}`);
      }
    } catch (err) {
      alert(`Export request error: ${err.message}`);
    } finally {
      setExportingId(null);
    }
  };

  const handleMarkPublished = async () => {
    if (!selectedJob) return;
    try {
      const res = await fetch(`http://localhost:8000/api/publish/queue/${selectedJob.id}/mark-published`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          external_id: externalUrl.split('/').pop() || 'manual_post',
          permalink: externalUrl || null
        })
      });
      if (res.ok) {
        setMarkModalOpen(false);
        setExternalUrl('');
        setSelectedJob(null);
        fetchQueueAndLogs();
      } else {
        const err = await res.json();
        alert(`Failed to mark published: ${err.detail}`);
      }
    } catch (err) {
      alert(`Network error: ${err.message}`);
    }
  };

  const copyAttribution = (text) => {
    navigator.clipboard.writeText(text);
    setCopiedText(true);
    setTimeout(() => setCopiedText(false), 2000);
  };

  const queuedCount = queue.filter(q => q.status === 'queued').length;
  const manualCount = queue.filter(q => q.status === 'needs_manual').length;
  const publishedCount = queue.filter(q => q.status === 'published').length;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-black text-white tracking-wide">Publishing & Distribution Hub</h2>
          <p className="text-xs text-slate-400 mt-1">
            FIFO Dispatcher across YouTube Shorts, Instagram Reels & Manual Publish Packs with strict sequence validation.
          </p>
        </div>
        <button
          onClick={fetchQueueAndLogs}
          className="flex items-center gap-2 px-3 py-1.5 bg-[#1E293B] hover:bg-slate-700 text-slate-200 rounded-lg text-xs font-semibold transition"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
          Refresh Queue
        </button>
      </div>

      {/* Cadence & Quota Overview Banner */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="p-4 bg-[#121824] border border-[#1E293B] rounded-xl space-y-1">
          <span className="text-[11px] font-medium text-slate-400 uppercase tracking-wider">Scheduled Queue</span>
          <div className="flex items-baseline gap-2">
            <span className="text-2xl font-black text-indigo-400">{queuedCount}</span>
            <span className="text-xs text-slate-500">awaiting release</span>
          </div>
        </div>

        <div className="p-4 bg-[#121824] border border-[#1E293B] rounded-xl space-y-1">
          <span className="text-[11px] font-medium text-slate-400 uppercase tracking-wider">Manual Export Packs</span>
          <div className="flex items-baseline gap-2">
            <span className="text-2xl font-black text-amber-400">{manualCount}</span>
            <span className="text-xs text-slate-500">ready for upload</span>
          </div>
        </div>

        <div className="p-4 bg-[#121824] border border-[#1E293B] rounded-xl space-y-1">
          <span className="text-[11px] font-medium text-slate-400 uppercase tracking-wider">Live Published</span>
          <div className="flex items-baseline gap-2">
            <span className="text-2xl font-black text-emerald-400">{publishedCount}</span>
            <span className="text-xs text-slate-500">episodes live</span>
          </div>
        </div>

        <div className="p-4 bg-[#121824] border border-[#1E293B] rounded-xl space-y-1">
          <span className="text-[11px] font-medium text-slate-400 uppercase tracking-wider">Publish Cadence</span>
          <div className="flex items-baseline gap-2">
            <span className="text-sm font-bold text-slate-200">1–2 / day</span>
            <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-300 font-bold">Standard</span>
          </div>
          <p className="text-[10px] text-slate-500">Slots: 09:00 & 18:00 UTC</p>
        </div>
      </div>

      {/* Main Publishing Queue Table */}
      <div className="bg-[#121824] border border-[#1E293B] rounded-2xl overflow-hidden shadow-xl">
        <div className="p-4 border-b border-[#1E293B] flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Layers className="w-4 h-4 text-indigo-400" />
            <h3 className="text-sm font-bold text-white">Chronological Distribution Queue</h3>
          </div>
          <div className="text-[11px] text-slate-400 font-mono">
            Strict Ordering: Episode N-1 precedes Episode N
          </div>
        </div>

        {queue.length === 0 ? (
          <div className="p-12 text-center space-y-3">
            <Share2 className="w-10 h-10 text-slate-600 mx-auto" />
            <h4 className="text-sm font-bold text-slate-300">No Episodes in Publishing Queue</h4>
            <p className="text-xs text-slate-500 max-w-sm mx-auto">
              Once episode renders pass the Tamil Review Gate and final director sign-off, dispatch them to this queue.
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-[#0B0F17] text-slate-400 font-mono border-b border-[#1E293B]">
                <tr>
                  <th className="py-3 px-4">Episode & Story</th>
                  <th className="py-3 px-4">Language</th>
                  <th className="py-3 px-4">Platform</th>
                  <th className="py-3 px-4">Scheduled Slot</th>
                  <th className="py-3 px-4">Compliance Badges</th>
                  <th className="py-3 px-4">Status</th>
                  <th className="py-3 px-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#1E293B]">
                {queue.map((item) => (
                  <tr key={item.id} className="hover:bg-[#1E293B]/20 transition">
                    <td className="py-3.5 px-4">
                      <div className="font-bold text-white">{item.story_title}</div>
                      <div className="text-[11px] text-slate-400">
                        Ep {item.episode_number}: {item.episode_title}
                      </div>
                    </td>

                    <td className="py-3.5 px-4">
                      <span className={`inline-flex px-2 py-0.5 rounded text-[10px] font-bold ${
                        item.language === 'ta' 
                          ? 'bg-orange-500/10 text-orange-400 border border-orange-500/20' 
                          : 'bg-blue-500/10 text-blue-400 border border-blue-500/20'
                      }`}>
                        {item.language === 'ta' ? 'தமிழ் (TA)' : 'English (EN)'}
                      </span>
                    </td>

                    <td className="py-3.5 px-4">
                      <span className="capitalize font-mono text-slate-300 font-semibold">
                        {item.platform === 'manual' ? 'Manual Pack (ZIP)' : item.platform}
                      </span>
                    </td>

                    <td className="py-3.5 px-4 font-mono text-[11px] text-slate-400">
                      {item.scheduled_for ? new Date(item.scheduled_for).toLocaleString() : 'Immediate'}
                    </td>

                    <td className="py-3.5 px-4">
                      <div className="flex flex-wrap gap-1">
                        <span className="inline-flex items-center gap-1 text-[9px] font-mono px-1.5 py-0.5 rounded bg-purple-500/15 text-purple-300 border border-purple-500/20">
                          <Sparkles className="w-2.5 h-2.5" /> AI Synthetic
                        </span>
                        <span className="inline-flex items-center gap-1 text-[9px] font-mono px-1.5 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700">
                          {item.made_for_kids ? 'Made for Kids' : 'Not for Kids'}
                        </span>
                        <span className="inline-flex items-center gap-1 text-[9px] font-mono px-1.5 py-0.5 rounded bg-emerald-500/15 text-emerald-300 border border-emerald-500/20">
                          CC-BY-4.0
                        </span>
                      </div>
                    </td>

                    <td className="py-3.5 px-4">
                      <span className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full text-[10px] font-mono font-bold ${
                        item.status === 'published'
                          ? 'bg-emerald-500/15 text-emerald-400 border border-emerald-500/30'
                          : item.status === 'needs_manual'
                          ? 'bg-amber-500/15 text-amber-400 border border-amber-500/30'
                          : 'bg-indigo-500/15 text-indigo-400 border border-indigo-500/30'
                      }`}>
                        <span className={`w-1.5 h-1.5 rounded-full ${
                          item.status === 'published' ? 'bg-emerald-400' : item.status === 'needs_manual' ? 'bg-amber-400' : 'bg-indigo-400'
                        }`} />
                        {item.status.toUpperCase()}
                      </span>
                    </td>

                    <td className="py-3.5 px-4 text-right">
                      <div className="flex items-center justify-end gap-1.5">
                        <button
                          onClick={() => handleExportManualPack(item.id)}
                          disabled={exportingId === item.id}
                          className="px-2.5 py-1 bg-indigo-600/20 hover:bg-indigo-600/30 text-indigo-300 border border-indigo-500/30 rounded text-[11px] font-semibold flex items-center gap-1 transition"
                          title="Generate and download self-contained ZIP pack with video, thumbnail & metadata"
                        >
                          <Download className={`w-3 h-3 ${exportingId === item.id ? 'animate-bounce' : ''}`} />
                          {exportingId === item.id ? 'Packaging...' : 'Publish Pack'}
                        </button>

                        <button
                          onClick={() => { setSelectedJob(item); setInspectModalOpen(true); }}
                          className="px-2 py-1 bg-[#1E293B] hover:bg-slate-700 text-slate-300 rounded text-[11px] font-medium transition"
                          title="View metadata and attribution text"
                        >
                          <FileText className="w-3 h-3" />
                        </button>

                        {item.status !== 'published' && (
                          <button
                            onClick={() => { setSelectedJob(item); setMarkModalOpen(true); }}
                            className="px-2 py-1 bg-emerald-600/20 hover:bg-emerald-600/30 text-emerald-300 border border-emerald-500/30 rounded text-[11px] font-semibold transition flex items-center gap-1"
                            title="Mark as live on YouTube or Instagram"
                          >
                            <CheckCircle2 className="w-3 h-3" /> Live
                          </button>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Append-Only Distribution Audit Trail */}
      <div className="bg-[#121824] border border-[#1E293B] rounded-2xl p-4 shadow-xl space-y-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <ShieldCheck className="w-4 h-4 text-emerald-400" />
            <h3 className="text-sm font-bold text-white">Append-Only Distribution Audit Log</h3>
          </div>
          <span className="text-[10px] font-mono text-slate-500">
            Protected by SQLite BEFORE UPDATE/DELETE Triggers
          </span>
        </div>

        {auditLogs.length === 0 ? (
          <p className="text-xs text-slate-500 py-4 text-center">No audit records logged yet.</p>
        ) : (
          <div className="space-y-2 max-h-56 overflow-y-auto pr-1">
            {auditLogs.map((log) => (
              <div key={log.id} className="p-2.5 bg-[#0B0F17] border border-[#1E293B] rounded-lg text-xs flex items-center justify-between">
                <div className="flex items-center gap-2.5">
                  <span className={`px-2 py-0.5 rounded text-[9px] font-mono font-bold uppercase ${
                    log.action === 'published' ? 'bg-emerald-500/20 text-emerald-400' :
                    log.action === 'manual_export' ? 'bg-amber-500/20 text-amber-400' :
                    'bg-indigo-500/20 text-indigo-400'
                  }`}>
                    {log.action}
                  </span>
                  <span className="text-slate-300 font-semibold">{log.platform.toUpperCase()}</span>
                  <span className="text-slate-500 text-[11px]">Actor: {log.actor}</span>
                </div>
                <div className="text-[10px] font-mono text-slate-500">
                  {new Date(log.timestamp).toLocaleTimeString()} · {new Date(log.timestamp).toLocaleDateString()}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Modal: Metadata & Attribution Inspector */}
      {inspectModalOpen && selectedJob && (
        <div className="fixed inset-0 bg-black/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-[#121824] border border-[#1E293B] rounded-2xl max-w-lg w-full p-6 space-y-4 shadow-2xl">
            <div className="flex items-center justify-between border-b border-[#1E293B] pb-3">
              <h3 className="text-sm font-bold text-white flex items-center gap-2">
                <FileText className="w-4 h-4 text-indigo-400" />
                Publish Metadata & CC-BY-4.0 Attribution
              </h3>
              <button onClick={() => setInspectModalOpen(false)} className="text-slate-400 hover:text-white">✕</button>
            </div>

            <div className="space-y-3 text-xs">
              <div>
                <span className="text-slate-500 font-medium">Video Title:</span>
                <p className="text-white font-semibold mt-0.5">
                  {selectedJob.story_title} - Ep {selectedJob.episode_number}: {selectedJob.episode_title} ({selectedJob.language === 'ta' ? 'Tamil' : 'English'})
                </p>
              </div>

              <div>
                <span className="text-slate-500 font-medium">Mandatory CC-BY-4.0 Attribution:</span>
                <div className="mt-1 p-2 bg-[#0B0F17] border border-[#1E293B] rounded text-slate-300 font-mono text-[11px] flex items-center justify-between">
                  <span>Voice synthesized using Piper TTS (Rasa dataset, AI4Bharat, CC-BY-4.0)</span>
                  <button 
                    onClick={() => copyAttribution("Voice synthesized using Piper TTS (Rasa dataset, AI4Bharat, CC-BY-4.0)")}
                    className="p-1 hover:text-white text-slate-400"
                    title="Copy attribution"
                  >
                    {copiedText ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                  </button>
                </div>
              </div>

              <div>
                <span className="text-slate-500 font-medium">Mandatory AI Disclosure:</span>
                <p className="text-slate-300 mt-0.5">
                  Altered or synthetic content: Sound and visuals were digitally generated (Pollinations AI, Piper TTS).
                </p>
              </div>

              <div>
                <span className="text-slate-500 font-medium">Render Asset Hash:</span>
                <p className="font-mono text-slate-400 text-[10px] break-all mt-0.5">{selectedJob.render_hash}</p>
              </div>
            </div>

            <div className="flex justify-end pt-2">
              <button
                onClick={() => setInspectModalOpen(false)}
                className="px-4 py-1.5 bg-[#1E293B] hover:bg-slate-700 text-slate-200 rounded-lg text-xs font-semibold"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Modal: Mark as Published */}
      {markModalOpen && selectedJob && (
        <div className="fixed inset-0 bg-black/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-[#121824] border border-[#1E293B] rounded-2xl max-w-md w-full p-6 space-y-4 shadow-2xl">
            <div className="flex items-center justify-between border-b border-[#1E293B] pb-3">
              <h3 className="text-sm font-bold text-white flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                Confirm Live Publication
              </h3>
              <button onClick={() => setMarkModalOpen(false)} className="text-slate-400 hover:text-white">✕</button>
            </div>

            <div className="space-y-3 text-xs">
              <p className="text-slate-400">
                Marking Episode {selectedJob.episode_number} of <strong className="text-white">{selectedJob.story_title}</strong> as published will record the event in the append-only compliance audit trail.
              </p>

              <div>
                <label className="text-slate-300 font-medium block mb-1">
                  Public Video URL (YouTube Shorts or Instagram Reel):
                </label>
                <input
                  type="url"
                  placeholder="https://youtube.com/shorts/..."
                  value={externalUrl}
                  onChange={(e) => setExternalUrl(e.target.value)}
                  className="w-full px-3 py-2 bg-[#0B0F17] border border-[#1E293B] rounded-lg text-white focus:outline-none focus:border-indigo-500"
                />
              </div>
            </div>

            <div className="flex justify-end gap-2 pt-2">
              <button
                onClick={() => setMarkModalOpen(false)}
                className="px-3 py-1.5 bg-[#1E293B] hover:bg-slate-700 text-slate-300 rounded-lg text-xs"
              >
                Cancel
              </button>
              <button
                onClick={handleMarkPublished}
                className="px-4 py-1.5 bg-emerald-600 hover:bg-emerald-500 text-white rounded-lg text-xs font-semibold flex items-center gap-1.5"
              >
                <Check className="w-3.5 h-3.5" /> Save & Record Audit
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
