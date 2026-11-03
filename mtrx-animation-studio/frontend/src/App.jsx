import React, { useState } from 'react';
import Sidebar from './components/layout/Sidebar';
import Header from './components/layout/Header';
import Dashboard from './pages/Dashboard';
import WeeklyProduction from './pages/WeeklyProduction';
import StoryManager from './pages/StoryManager';
import CharacterLibrary from './pages/CharacterLibrary';
import EpisodeStudio from './pages/EpisodeStudio';
import VideoPreview from './pages/VideoPreview';
import PublishingQueue from './pages/PublishingQueue';
import Analytics from './pages/Analytics';

export default function App() {
  const [activePage, setActivePage] = useState('dashboard');
  const [degradedCount, setDegradedCount] = useState(1); // 1 degraded asset for demonstration of approval lock

  const renderPage = () => {
    switch (activePage) {
      case 'dashboard':
        return <Dashboard setActivePage={setActivePage} />;
      case 'weekly':
        return <WeeklyProduction />;
      case 'stories':
        return <StoryManager />;
      case 'characters':
        return <CharacterLibrary />;
      case 'episodes':
        return <EpisodeStudio setActivePage={setActivePage} />;
      case 'preview':
        return <VideoPreview />;
      case 'publishing':
        return <PublishingQueue />;
      case 'analytics':
        return <Analytics />;
      default:
        return (
          <div className="p-8 bg-[#121824] border border-[#1E293B] rounded-2xl text-center space-y-3">
            <h3 className="text-base font-bold text-white capitalize">{activePage.replace('-', ' ')} Studio</h3>
            <p className="text-xs text-slate-400 max-w-md mx-auto">
              This module is scheduled for Day 3 in the vertical slice implementation.
            </p>
            <button
              onClick={() => setActivePage('dashboard')}
              className="px-4 py-2 bg-indigo-600 text-white rounded-lg text-xs font-semibold"
            >
              Back to Dashboard
            </button>
          </div>
        );
    }
  };

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-[#0B0F17]">
      {/* 10-Page Sidebar Navigation */}
      <Sidebar activePage={activePage} setActivePage={setActivePage} />

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        <Header degradedCount={degradedCount} />
        <main className="flex-1 overflow-y-auto p-6">
          <div className="max-w-7xl mx-auto">
            {renderPage()}
          </div>
        </main>
      </div>
    </div>
  );
}
