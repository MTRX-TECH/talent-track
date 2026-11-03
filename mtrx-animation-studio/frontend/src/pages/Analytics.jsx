import React, { useState, useEffect } from 'react';
import { 
  BarChart3, 
  Eye, 
  Heart, 
  MessageSquare, 
  Share2, 
  Clock, 
  TrendingUp, 
  AlertCircle, 
  RefreshCw,
  ShieldAlert,
  Youtube,
  Instagram,
  Package,
  PlusCircle,
  Users,
  Check,
  Palette,
  Globe2
} from 'lucide-react';

export default function Analytics() {
  const [data, setData] = useState(null);
  const [comparisons, setComparisons] = useState(null);
  const [snapshots, setSnapshots] = useState([]);
  const [loading, setLoading] = useState(true);

  // Manual Metric Modal state
  const [metricModalOpen, setMetricModalOpen] = useState(false);
  const [metricForm, setMetricForm] = useState({
    publishing_job_id: '',
    views: 1000,
    likes: 100,
    comments: 10,
    shares: 20,
    avg_watch_time: 45.0,
    retention_rate: 80.0
  });

  // Channel Snapshot Modal state
  const [snapshotModalOpen, setSnapshotModalOpen] = useState(false);
  const [snapshotForm, setSnapshotForm] = useState({
    platform: 'youtube',
    account_name: 'MTRX_Animation_Studio_Tamil',
    subscribers_or_followers: 1250,
    total_lifetime_views: 15000,
    total_lifetime_posts: 7
  });

  const [actionMessage, setActionMessage] = useState(null);

  const fetchAllAnalytics = async () => {
    try {
      setLoading(true);
      const [resOverview, resComp, resSnap] = await Promise.all([
        fetch('http://localhost:8000/api/publish/analytics/overview'),
        fetch('http://localhost:8000/api/publish/analytics/comparisons'),
        fetch('http://localhost:8000/api/publish/analytics/channel-snapshots')
      ]);

      if (resOverview.ok) {
        setData(await resOverview.json());
      }
      if (resComp.ok) {
        setComparisons(await resComp.json());
      }
      if (resSnap.ok) {
        setSnapshots(await resSnap.json());
      }
    } catch (err) {
      console.error('Failed to load analytics:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAllAnalytics();
  }, []);

  const handleLogMetric = async () => {
    if (!metricForm.publishing_job_id) {
      setActionMessage('Error: Publishing Job ID is required.');
      return;
    }
    try {
      const res = await fetch('http://localhost:8000/api/publish/analytics/manual-entry', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(metricForm)
      });
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || 'Failed to record metric');
      }
      setMetricModalOpen(false);
      setActionMessage('Logged genuine manual performance metrics!');
      fetchAllAnalytics();
    } catch (err) {
      setActionMessage(`Error: ${err.message}`);
    }
  };

  const handleLogSnapshot = async () => {
    try {
      const res = await fetch('http://localhost:8000/api/publish/analytics/channel-snapshot', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(snapshotForm)
      });
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || 'Failed to record snapshot');
      }
      setSnapshotModalOpen(false);
      setActionMessage('Recorded channel audience growth snapshot!');
      fetchAllAnalytics();
    } catch (err) {
      setActionMessage(`Error: ${err.message}`);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center p-24 text-slate-400 text-xs gap-2">
        <RefreshCw className="w-4 h-4 animate-spin text-indigo-400" />
        Loading studio analytics & channel snapshots...
      </div>
    );
  }

  const summary = data?.summary || {};
  const queueSummary = data?.queue_summary || {};
  const perPlatform = data?.per_platform || {};
  const hasData = data?.has_data;

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-black text-white tracking-wide">Studio Performance & Audience Analytics</h2>
          <p className="text-xs text-slate-400 mt-1">
            Authentic platform metrics directly retrieved or manually verified. Zero simulated or fabricated vanity metrics.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={() => setSnapshotModalOpen(true)}
            className="flex items-center gap-1.5 px-3 py-1.5 bg-[#1E293B] hover:bg-slate-700 text-slate-200 rounded-lg text-xs font-semibold border border-slate-700 transition"
          >
            <Users className="w-3.5 h-3.5 text-indigo-400" /> Log Growth Snapshot
          </button>
          <button
            onClick={() => setMetricModalOpen(true)}
            className="flex items-center gap-1.5 px-3 py-1.5 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg text-xs font-semibold transition shadow-md"
          >
            <PlusCircle className="w-3.5 h-3.5" /> Log Manual Metric
          </button>
          <button
            onClick={fetchAllAnalytics}
            className="flex items-center gap-1.5 px-3 py-1.5 bg-[#1E293B] hover:bg-slate-700 text-slate-200 rounded-lg text-xs font-semibold transition"
          >
            <RefreshCw className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      {actionMessage && (
        <div className="p-3 bg-indigo-500/10 border border-indigo-500/20 rounded-xl text-xs text-indigo-300 flex items-center justify-between">
          <span>{actionMessage}</span>
          <button onClick={() => setActionMessage(null)} className="text-slate-400 hover:text-white">✕</button>
        </div>
      )}

      {/* Honest Empty State Notice Banner */}
      {!hasData && (
        <div className="p-4 bg-amber-500/10 border border-amber-500/30 rounded-xl flex items-start gap-3 text-xs">
          <AlertCircle className="w-5 h-5 text-amber-400 shrink-0 mt-0.5" />
          <div className="space-y-1">
            <h4 className="font-bold text-amber-300">Authentic "No External Data" State</h4>
            <p className="text-slate-300">
              {data?.message || 'No external posts published yet. Connect YouTube/Instagram accounts, log verified manual metrics, or export Manual Publish Packs.'}
            </p>
            <p className="text-[11px] text-slate-400 font-mono">
              Policy Compliance: MTRX Studio never displays randomized or fake vanity metrics.
            </p>
          </div>
        </div>
      )}

      {/* High-Level Metric Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="p-4 bg-[#121824] border border-[#1E293B] rounded-xl space-y-2">
          <div className="flex items-center justify-between text-slate-400">
            <span className="text-xs font-medium">Total Views</span>
            <Eye className="w-4 h-4 text-indigo-400" />
          </div>
          <div className="text-2xl font-black text-white">
            {summary.total_views ? summary.total_views.toLocaleString() : '0'}
          </div>
          <span className="text-[10px] text-slate-500 font-mono">
            {hasData ? 'Verified genuine views' : 'No data recorded'}
          </span>
        </div>

        <div className="p-4 bg-[#121824] border border-[#1E293B] rounded-xl space-y-2">
          <div className="flex items-center justify-between text-slate-400">
            <span className="text-xs font-medium">Total Likes</span>
            <Heart className="w-4 h-4 text-rose-400" />
          </div>
          <div className="text-2xl font-black text-white">
            {summary.total_likes ? summary.total_likes.toLocaleString() : '0'}
          </div>
          <span className="text-[10px] text-slate-500 font-mono">
            {hasData ? 'Audience engagement' : 'No data recorded'}
          </span>
        </div>

        <div className="p-4 bg-[#121824] border border-[#1E293B] rounded-xl space-y-2">
          <div className="flex items-center justify-between text-slate-400">
            <span className="text-xs font-medium">Avg Watch Time</span>
            <Clock className="w-4 h-4 text-amber-400" />
          </div>
          <div className="text-2xl font-black text-white">
            {summary.avg_watch_time ? `${summary.avg_watch_time.toFixed(1)}s` : '0.0s'}
          </div>
          <span className="text-[10px] text-slate-500 font-mono">
            Target: 45s+ retention
          </span>
        </div>

        <div className="p-4 bg-[#121824] border border-[#1E293B] rounded-xl space-y-2">
          <div className="flex items-center justify-between text-slate-400">
            <span className="text-xs font-medium">Avg Retention Rate</span>
            <TrendingUp className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="text-2xl font-black text-white">
            {summary.avg_retention_rate ? `${(summary.avg_retention_rate * 100).toFixed(1)}%` : '0.0%'}
          </div>
          <span className="text-[10px] text-slate-500 font-mono">
            Vertical completion rate
          </span>
        </div>
      </div>

      {/* Platform Breakdown */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* YouTube Shorts */}
        <div className="bg-[#121824] border border-[#1E293B] rounded-2xl p-5 space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Youtube className="w-5 h-5 text-red-500" />
              <h3 className="text-sm font-bold text-white">YouTube Shorts</h3>
            </div>
            <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-800 text-slate-400">
              API Spike
            </span>
          </div>

          <div className="space-y-2 text-xs">
            <div className="flex justify-between py-1.5 border-b border-[#1E293B]">
              <span className="text-slate-400">Published Videos</span>
              <span className="font-bold text-white font-mono">{perPlatform.youtube?.published || 0}</span>
            </div>
            <div className="flex justify-between py-1.5 border-b border-[#1E293B]">
              <span className="text-slate-400">Total Views</span>
              <span className="font-bold text-white font-mono">{perPlatform.youtube?.views || 0}</span>
            </div>
            <div className="flex justify-between py-1.5">
              <span className="text-slate-400">Total Likes</span>
              <span className="font-bold text-white font-mono">{perPlatform.youtube?.likes || 0}</span>
            </div>
          </div>
        </div>

        {/* Instagram Reels */}
        <div className="bg-[#121824] border border-[#1E293B] rounded-2xl p-5 space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Instagram className="w-5 h-5 text-pink-500" />
              <h3 className="text-sm font-bold text-white">Instagram Reels</h3>
            </div>
            <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-800 text-slate-400">
              Graph API
            </span>
          </div>

          <div className="space-y-2 text-xs">
            <div className="flex justify-between py-1.5 border-b border-[#1E293B]">
              <span className="text-slate-400">Published Reels</span>
              <span className="font-bold text-white font-mono">{perPlatform.instagram?.published || 0}</span>
            </div>
            <div className="flex justify-between py-1.5 border-b border-[#1E293B]">
              <span className="text-slate-400">Total Views</span>
              <span className="font-bold text-white font-mono">{perPlatform.instagram?.views || 0}</span>
            </div>
            <div className="flex justify-between py-1.5">
              <span className="text-slate-400">Total Likes</span>
              <span className="font-bold text-white font-mono">{perPlatform.instagram?.likes || 0}</span>
            </div>
          </div>
        </div>

        {/* Manual Publish Packs */}
        <div className="bg-[#121824] border border-[#1E293B] rounded-2xl p-5 space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Package className="w-5 h-5 text-amber-400" />
              <h3 className="text-sm font-bold text-white">Manual Publish Packs</h3>
            </div>
            <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-300 font-bold">
              Active MVP
            </span>
          </div>

          <div className="space-y-2 text-xs">
            <div className="flex justify-between py-1.5 border-b border-[#1E293B]">
              <span className="text-slate-400">Exported ZIP Bundles</span>
              <span className="font-bold text-white font-mono">{queueSummary.needs_manual_count || 0}</span>
            </div>
            <div className="flex justify-between py-1.5 border-b border-[#1E293B]">
              <span className="text-slate-400">Verified Published</span>
              <span className="font-bold text-white font-mono">{queueSummary.published_count || 0}</span>
            </div>
            <div className="flex justify-between py-1.5">
              <span className="text-slate-400">Queue Backlog</span>
              <span className="font-bold text-white font-mono">{queueSummary.queued_count || 0}</span>
            </div>
          </div>
        </div>
      </div>

      {/* Comparative Performance: Style & Language Breakdown */}
      {comparisons && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* By Animation Style */}
          <div className="bg-[#121824] border border-[#1E293B] rounded-2xl p-5 space-y-4">
            <h3 className="text-sm font-bold text-white flex items-center gap-2">
              <Palette className="w-4 h-4 text-indigo-400" />
              Comparative Performance by Visual Style
            </h3>
            <div className="space-y-2 text-xs">
              {comparisons.by_style?.map((st) => (
                <div key={st.style} className="p-3 bg-[#0B0F17] rounded-lg border border-[#1E293B] flex items-center justify-between">
                  <div>
                    <p className="font-bold text-white">{st.style}</p>
                    <span className="text-[10px] text-slate-400 font-mono">{st.renders_count} renders</span>
                  </div>
                  <div className="text-right">
                    <p className="font-mono font-bold text-indigo-300">{st.total_views.toLocaleString()} views</p>
                    <span className="text-[10px] text-emerald-400 font-mono">{(st.avg_retention_rate * 100).toFixed(1)}% retention</span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* By Language */}
          <div className="bg-[#121824] border border-[#1E293B] rounded-2xl p-5 space-y-4">
            <h3 className="text-sm font-bold text-white flex items-center gap-2">
              <Globe2 className="w-4 h-4 text-emerald-400" />
              Performance by Language
            </h3>
            <div className="space-y-2 text-xs">
              {comparisons.by_language?.map((lang) => (
                <div key={lang.language} className="p-3 bg-[#0B0F17] rounded-lg border border-[#1E293B] flex items-center justify-between">
                  <div>
                    <p className="font-bold text-white">{lang.language === 'ta' ? 'Tamil (தமிழ்)' : 'English'}</p>
                    <span className="text-[10px] text-slate-400 font-mono">{lang.renders_count} renders</span>
                  </div>
                  <div className="text-right">
                    <p className="font-mono font-bold text-emerald-300">{lang.total_views.toLocaleString()} views</p>
                    <span className="text-[10px] text-indigo-400 font-mono">{lang.total_likes.toLocaleString()} likes</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Channel Growth Snapshots */}
      {snapshots.length > 0 && (
        <div className="bg-[#121824] border border-[#1E293B] rounded-2xl p-5 space-y-4">
          <h3 className="text-sm font-bold text-white flex items-center gap-2">
            <Users className="w-4 h-4 text-amber-400" />
            Channel Audience Growth History
          </h3>
          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead className="bg-[#0B0F17] text-slate-400 font-mono text-[10px] uppercase">
                <tr>
                  <th className="p-3">Platform</th>
                  <th className="p-3">Account Name</th>
                  <th className="p-3">Subscribers / Followers</th>
                  <th className="p-3">Lifetime Views</th>
                  <th className="p-3">Source</th>
                  <th className="p-3">Recorded At</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#1E293B]">
                {snapshots.map((s) => (
                  <tr key={s.id} className="hover:bg-slate-800/30">
                    <td className="p-3 font-semibold text-white uppercase font-mono">{s.platform}</td>
                    <td className="p-3 text-slate-300">{s.account_name}</td>
                    <td className="p-3 font-mono font-bold text-emerald-400">{s.subscribers_or_followers.toLocaleString()}</td>
                    <td className="p-3 font-mono text-indigo-300">{s.total_lifetime_views?.toLocaleString() || '-'}</td>
                    <td className="p-3 font-mono text-slate-500 text-[10px]">{s.source}</td>
                    <td className="p-3 font-mono text-slate-500 text-[10px]">
                      {new Date(s.recorded_at).toLocaleDateString()} {new Date(s.recorded_at).toLocaleTimeString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Manual Metric Entry Modal */}
      {metricModalOpen && (
        <div className="fixed inset-0 z-50 bg-black/75 flex items-center justify-center p-4">
          <div className="bg-[#121824] border border-[#1E293B] w-full max-w-md rounded-2xl p-6 space-y-4 shadow-2xl">
            <div className="flex items-center justify-between border-b border-[#1E293B] pb-3">
              <h3 className="text-sm font-bold text-white flex items-center gap-2">
                <PlusCircle className="w-4 h-4 text-indigo-400" />
                Log Manual Performance Metric
              </h3>
              <button onClick={() => setMetricModalOpen(false)} className="text-slate-400 hover:text-white">✕</button>
            </div>

            <div className="space-y-3">
              <div>
                <label className="text-[11px] font-mono text-slate-400 uppercase">Publishing Job ID *</label>
                <input
                  type="text"
                  value={metricForm.publishing_job_id}
                  onChange={(e) => setMetricForm({ ...metricForm, publishing_job_id: e.target.value })}
                  placeholder="UUID from Publishing Queue"
                  className="w-full mt-1 bg-[#0B0F17] border border-[#1E293B] text-white text-xs px-3 py-2 rounded-lg font-mono focus:outline-none focus:border-indigo-500"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="text-[11px] font-mono text-slate-400 uppercase">Views</label>
                  <input
                    type="number"
                    value={metricForm.views}
                    onChange={(e) => setMetricForm({ ...metricForm, views: parseInt(e.target.value) || 0 })}
                    className="w-full mt-1 bg-[#0B0F17] border border-[#1E293B] text-white text-xs px-3 py-2 rounded-lg font-mono focus:outline-none focus:border-indigo-500"
                  />
                </div>
                <div>
                  <label className="text-[11px] font-mono text-slate-400 uppercase">Likes</label>
                  <input
                    type="number"
                    value={metricForm.likes}
                    onChange={(e) => setMetricForm({ ...metricForm, likes: parseInt(e.target.value) || 0 })}
                    className="w-full mt-1 bg-[#0B0F17] border border-[#1E293B] text-white text-xs px-3 py-2 rounded-lg font-mono focus:outline-none focus:border-indigo-500"
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="text-[11px] font-mono text-slate-400 uppercase">Comments</label>
                  <input
                    type="number"
                    value={metricForm.comments}
                    onChange={(e) => setMetricForm({ ...metricForm, comments: parseInt(e.target.value) || 0 })}
                    className="w-full mt-1 bg-[#0B0F17] border border-[#1E293B] text-white text-xs px-3 py-2 rounded-lg font-mono focus:outline-none focus:border-indigo-500"
                  />
                </div>
                <div>
                  <label className="text-[11px] font-mono text-slate-400 uppercase">Shares</label>
                  <input
                    type="number"
                    value={metricForm.shares}
                    onChange={(e) => setMetricForm({ ...metricForm, shares: parseInt(e.target.value) || 0 })}
                    className="w-full mt-1 bg-[#0B0F17] border border-[#1E293B] text-white text-xs px-3 py-2 rounded-lg font-mono focus:outline-none focus:border-indigo-500"
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="text-[11px] font-mono text-slate-400 uppercase">Avg Watch Time (s)</label>
                  <input
                    type="number"
                    step="0.1"
                    value={metricForm.avg_watch_time}
                    onChange={(e) => setMetricForm({ ...metricForm, avg_watch_time: parseFloat(e.target.value) || 0 })}
                    className="w-full mt-1 bg-[#0B0F17] border border-[#1E293B] text-white text-xs px-3 py-2 rounded-lg font-mono focus:outline-none focus:border-indigo-500"
                  />
                </div>
                <div>
                  <label className="text-[11px] font-mono text-slate-400 uppercase">Retention Rate (%)</label>
                  <input
                    type="number"
                    step="0.1"
                    value={metricForm.retention_rate}
                    onChange={(e) => setMetricForm({ ...metricForm, retention_rate: parseFloat(e.target.value) || 0 })}
                    className="w-full mt-1 bg-[#0B0F17] border border-[#1E293B] text-white text-xs px-3 py-2 rounded-lg font-mono focus:outline-none focus:border-indigo-500"
                  />
                </div>
              </div>
            </div>

            <div className="flex items-center justify-end gap-2 pt-3 border-t border-[#1E293B]">
              <button
                onClick={() => setMetricModalOpen(false)}
                className="px-3 py-1.5 text-slate-400 hover:text-white text-xs font-semibold"
              >
                Cancel
              </button>
              <button
                onClick={handleLogMetric}
                className="px-4 py-1.5 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg text-xs font-semibold shadow-md flex items-center gap-1.5"
              >
                <Check className="w-3.5 h-3.5" />
                Submit Metric Record
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Channel Growth Snapshot Modal */}
      {snapshotModalOpen && (
        <div className="fixed inset-0 z-50 bg-black/75 flex items-center justify-center p-4">
          <div className="bg-[#121824] border border-[#1E293B] w-full max-w-md rounded-2xl p-6 space-y-4 shadow-2xl">
            <div className="flex items-center justify-between border-b border-[#1E293B] pb-3">
              <h3 className="text-sm font-bold text-white flex items-center gap-2">
                <Users className="w-4 h-4 text-amber-400" />
                Record Channel Growth Snapshot
              </h3>
              <button onClick={() => setSnapshotModalOpen(false)} className="text-slate-400 hover:text-white">✕</button>
            </div>

            <div className="space-y-3">
              <div>
                <label className="text-[11px] font-mono text-slate-400 uppercase">Platform</label>
                <select
                  value={snapshotForm.platform}
                  onChange={(e) => setSnapshotForm({ ...snapshotForm, platform: e.target.value })}
                  className="w-full mt-1 bg-[#0B0F17] border border-[#1E293B] text-white text-xs px-3 py-2 rounded-lg focus:outline-none focus:border-indigo-500"
                >
                  <option value="youtube">YouTube</option>
                  <option value="instagram">Instagram</option>
                </select>
              </div>

              <div>
                <label className="text-[11px] font-mono text-slate-400 uppercase">Account Name</label>
                <input
                  type="text"
                  value={snapshotForm.account_name}
                  onChange={(e) => setSnapshotForm({ ...snapshotForm, account_name: e.target.value })}
                  className="w-full mt-1 bg-[#0B0F17] border border-[#1E293B] text-white text-xs px-3 py-2 rounded-lg focus:outline-none focus:border-indigo-500"
                />
              </div>

              <div>
                <label className="text-[11px] font-mono text-slate-400 uppercase">Subscribers / Followers *</label>
                <input
                  type="number"
                  value={snapshotForm.subscribers_or_followers}
                  onChange={(e) => setSnapshotForm({ ...snapshotForm, subscribers_or_followers: parseInt(e.target.value) || 0 })}
                  className="w-full mt-1 bg-[#0B0F17] border border-[#1E293B] text-white text-xs px-3 py-2 rounded-lg font-mono focus:outline-none focus:border-indigo-500"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="text-[11px] font-mono text-slate-400 uppercase">Total Lifetime Views</label>
                  <input
                    type="number"
                    value={snapshotForm.total_lifetime_views}
                    onChange={(e) => setSnapshotForm({ ...snapshotForm, total_lifetime_views: parseInt(e.target.value) || 0 })}
                    className="w-full mt-1 bg-[#0B0F17] border border-[#1E293B] text-white text-xs px-3 py-2 rounded-lg font-mono focus:outline-none focus:border-indigo-500"
                  />
                </div>
                <div>
                  <label className="text-[11px] font-mono text-slate-400 uppercase">Lifetime Posts</label>
                  <input
                    type="number"
                    value={snapshotForm.total_lifetime_posts}
                    onChange={(e) => setSnapshotForm({ ...snapshotForm, total_lifetime_posts: parseInt(e.target.value) || 0 })}
                    className="w-full mt-1 bg-[#0B0F17] border border-[#1E293B] text-white text-xs px-3 py-2 rounded-lg font-mono focus:outline-none focus:border-indigo-500"
                  />
                </div>
              </div>
            </div>

            <div className="flex items-center justify-end gap-2 pt-3 border-t border-[#1E293B]">
              <button
                onClick={() => setSnapshotModalOpen(false)}
                className="px-3 py-1.5 text-slate-400 hover:text-white text-xs font-semibold"
              >
                Cancel
              </button>
              <button
                onClick={handleLogSnapshot}
                className="px-4 py-1.5 bg-amber-600 hover:bg-amber-500 text-white rounded-lg text-xs font-semibold shadow-md flex items-center gap-1.5"
              >
                <Check className="w-3.5 h-3.5" />
                Record Snapshot
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
