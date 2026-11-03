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
  Package
} from 'lucide-react';

export default function Analytics() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  const fetchAnalytics = async () => {
    try {
      setLoading(true);
      const res = await fetch('http://localhost:8000/api/publish/analytics/overview');
      if (res.ok) {
        const json = await res.json();
        setData(json);
      }
    } catch (err) {
      console.error('Failed to load analytics:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAnalytics();
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center p-24 text-slate-400 text-xs gap-2">
        <RefreshCw className="w-4 h-4 animate-spin text-indigo-400" />
        Loading studio analytics...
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
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-black text-white tracking-wide">Studio Performance & Analytics</h2>
          <p className="text-xs text-slate-400 mt-1">
            Authentic platform metrics directly retrieved from YouTube and Instagram. Zero simulated or fabricated vanity metrics.
          </p>
        </div>
        <button
          onClick={fetchAnalytics}
          className="flex items-center gap-2 px-3 py-1.5 bg-[#1E293B] hover:bg-slate-700 text-slate-200 rounded-lg text-xs font-semibold transition"
        >
          <RefreshCw className="w-3.5 h-3.5" /> Refresh
        </button>
      </div>

      {/* Honest Empty State Notice Banner */}
      {!hasData && (
        <div className="p-4 bg-amber-500/10 border border-amber-500/30 rounded-xl flex items-start gap-3 text-xs">
          <AlertCircle className="w-5 h-5 text-amber-400 shrink-0 mt-0.5" />
          <div className="space-y-1">
            <h4 className="font-bold text-amber-300">Authentic "No External Data" State</h4>
            <p className="text-slate-300">
              {data?.message || 'No external posts published yet. Connect YouTube/Instagram accounts or export Manual Publish Packs to begin recording genuine performance metrics.'}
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
            {hasData ? 'Across all channels' : 'No data recorded'}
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
            {summary.avg_watch_time ? `${summary.avg_watch_time}s` : '0.0s'}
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

      {/* Platform & Queue Breakdown */}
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
    </div>
  );
}
