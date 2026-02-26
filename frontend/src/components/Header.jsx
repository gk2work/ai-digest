import { useState } from 'react';
import { useISTClock } from '../hooks/useISTClock';

const STAT_ITEMS = [
  { key: 'papers', icon: '📄', label: 'Papers' },
  { key: 'repos', icon: '⭐', label: 'Repos' },
  { key: 'news', icon: '📰', label: 'News' },
];

export default function Header({ searchQuery, onSearchChange, stats, lastFetched, onRunPipeline }) {
  const { time, date } = useISTClock();
  const [pipelineStatus, setPipelineStatus] = useState('idle');

  const handleRunPipeline = async () => {
    setPipelineStatus('running');
    try {
      const res = await fetch('/api/run', { method: 'POST' });
      const data = await res.json();
      if (data.status === 'started' || data.status === 'already_running') {
        const poll = setInterval(async () => {
          try {
            const statusRes = await fetch('/api/run/status');
            const statusData = await statusRes.json();
            if (!statusData.running) {
              clearInterval(poll);
              if (statusData.last_error) {
                setPipelineStatus('error');
              } else {
                setPipelineStatus('done');
                onRunPipeline?.();
              }
              setTimeout(() => setPipelineStatus('idle'), 4000);
            }
          } catch {
            clearInterval(poll);
            setPipelineStatus('error');
            setTimeout(() => setPipelineStatus('idle'), 4000);
          }
        }, 3000);
      } else {
        setPipelineStatus('error');
        setTimeout(() => setPipelineStatus('idle'), 4000);
      }
    } catch {
      setPipelineStatus('error');
      setTimeout(() => setPipelineStatus('idle'), 4000);
    }
  };

  return (
    <header
      className="sticky top-0 z-50 border-b border-white/5 backdrop-blur-md"
      style={{ background: 'rgba(15, 22, 41, 0.92)' }}
      role="banner"
    >
      <div className="mx-auto flex max-w-7xl items-center justify-between gap-4 px-4 py-3 sm:px-6">
        {/* Branding */}
        <a
          href="/"
          className="flex shrink-0 items-center gap-2 text-lg font-bold tracking-tight text-white sm:text-xl"
          style={{ fontFamily: "'Syne', sans-serif" }}
          aria-label="AI Daily Digest home"
        >
          <span className="text-2xl" role="img" aria-hidden="true">🤖</span>
          <span className="hidden sm:inline">AI Daily Digest</span>
        </a>

        {/* Live Clock */}
        <div
          className="hidden flex-col items-center font-mono text-xs md:flex"
          aria-live="polite"
          aria-label="Current IST time"
        >
          <span className="text-sm font-semibold" style={{ color: '#00d4ff' }}>
            {time} <span className="text-[10px] text-gray-500">IST</span>
          </span>
          <span className="text-gray-500">{date}</span>
        </div>

        {/* Search + Pipeline + Stats */}
        <div className="flex items-center gap-3">
          <div className="relative">
            <input
              type="search"
              value={searchQuery}
              onChange={(e) => onSearchChange(e.target.value)}
              placeholder="Search…"
              aria-label="Search papers, repos, and news"
              className="w-36 rounded-lg border border-white/10 bg-white/5 px-3 py-1.5 pl-8 font-mono text-xs text-gray-200 outline-none transition-all placeholder:text-gray-600 focus:w-52 focus:border-[#00d4ff]/40 focus:ring-1 focus:ring-[#00d4ff]/30 sm:w-44"
            />
            <svg
              className="pointer-events-none absolute left-2.5 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-gray-500"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
              strokeWidth={2}
              aria-hidden="true"
            >
              <path strokeLinecap="round" strokeLinejoin="round" d="M21 21l-4.35-4.35M11 19a8 8 0 100-16 8 8 0 000 16z" />
            </svg>
          </div>

          {/* Run Pipeline Button + Auto-schedule tag */}
          <div className="flex items-center gap-1.5">
            <button
              onClick={handleRunPipeline}
              disabled={pipelineStatus === 'running'}
              className={[
                'flex items-center gap-1.5 rounded-lg px-3 py-1.5 font-mono text-xs font-medium transition-all',
                pipelineStatus === 'running'
                  ? 'bg-cyan-400/10 text-cyan-400/60 cursor-wait'
                  : pipelineStatus === 'done'
                    ? 'bg-green-400/15 text-green-400'
                    : pipelineStatus === 'error'
                      ? 'bg-red-400/15 text-red-400'
                      : 'bg-cyan-400/10 text-cyan-400 hover:bg-cyan-400/20',
              ].join(' ')}
              title="Fetch latest papers, repos, and news from all sources"
            >
              {pipelineStatus === 'running' && (
                <svg className="h-3 w-3 animate-spin" viewBox="0 0 24 24" fill="none">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                </svg>
              )}
              {pipelineStatus === 'idle' && '▶'}
              {pipelineStatus === 'done' && '✓'}
              {pipelineStatus === 'error' && '✕'}
              <span className="hidden sm:inline">
                {pipelineStatus === 'running' ? 'Fetching…' : pipelineStatus === 'done' ? 'Done!' : pipelineStatus === 'error' ? 'Failed' : 'Run Pipeline'}
              </span>
            </button>
            <span
              className="hidden items-center gap-1 rounded-md bg-emerald-400/10 px-2 py-1 font-mono text-[10px] text-emerald-400 sm:flex"
              title="Pipeline auto-runs daily at 8:00 PM IST"
            >
              <span className="relative flex h-1.5 w-1.5">
                <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-emerald-400 opacity-60" />
                <span className="relative inline-flex h-1.5 w-1.5 rounded-full bg-emerald-400" />
              </span>
              Auto 8 PM IST
            </span>
          </div>

          <div className="hidden items-center gap-3 text-xs lg:flex" role="status" aria-label="Content statistics">
            {STAT_ITEMS.map(({ key, icon, label }) => (
              <span key={key} className="flex items-center gap-1 font-mono text-gray-400">
                <span aria-hidden="true">{icon}</span>
                <span className="font-semibold text-white">{stats?.[key] ?? 0}</span>
                <span className="text-gray-600">{label}</span>
              </span>
            ))}
          </div>

          {lastFetched && (
            <span className="hidden text-[10px] text-gray-600 xl:block" aria-label={`Last updated ${lastFetched}`}>
              ↻ {lastFetched}
            </span>
          )}
        </div>
      </div>
    </header>
  );
}
