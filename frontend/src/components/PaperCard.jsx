import { useState } from 'react';
import { truncateText, formatRelativeTime } from '../utils/formatters';
import { getTopicColor } from '../utils/classifier';

export default function PaperCard({ paper, onReadLater, isSaved, index = 0 }) {
  const color = getTopicColor(paper.topic);
  const [aiSummary, setAiSummary] = useState(paper.ai_summary || null);
  const [summaryLoading, setSummaryLoading] = useState(false);
  const [summaryError, setSummaryError] = useState(null);

  const handleOpen = () => window.open(paper.url, '_blank', 'noopener');

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      handleOpen();
    }
  };

  const handleGenerateSummary = async (e) => {
    e.stopPropagation();
    setSummaryLoading(true);
    setSummaryError(null);
    try {
      const res = await fetch('/api/summarize', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          title: paper.title || '',
          abstract: paper.abstract || '',
        }),
      });
      const data = await res.json();
      if (data.ai_summary) {
        setAiSummary(data.ai_summary);
      } else {
        setSummaryError(data.error || 'No summary returned');
      }
    } catch (err) {
      setSummaryError('Failed to connect to server');
    } finally {
      setSummaryLoading(false);
    }
  };

  return (
    <div
      className="bg-[#111827] rounded-xl p-5 border-t-[3px] transition-all hover:-translate-y-0.5 hover:bg-[#1a2332] hover:shadow-lg animate-fade-in-up"
      style={{
        borderTopColor: color,
        animationDelay: `${index * 0.04}s`,
        animationFillMode: 'backwards',
      }}
      role="article"
      aria-label={paper.title}
      tabIndex={0}
      onKeyDown={handleKeyDown}
    >
      {/* Source + Topic badges */}
      <div className="flex items-center gap-2 mb-3">
        {paper.source && (
          <span
            className="text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded"
            style={{ backgroundColor: `${color}22`, color }}
          >
            {paper.source}
          </span>
        )}
        {paper.topic && (
          <span
            className="text-[10px] font-medium px-2 py-0.5 rounded-full border"
            style={{ borderColor: `${color}44`, color }}
          >
            {paper.topic}
          </span>
        )}
      </div>

      {/* Title */}
      <a
        href={paper.url}
        target="_blank"
        rel="noopener noreferrer"
        className="block text-white font-semibold leading-snug mb-2 hover:text-cyan-400 transition-colors"
        tabIndex={-1}
      >
        {paper.title}
      </a>

      {/* Authors */}
      {paper.authors && (
        <p className="text-xs text-gray-500 italic truncate mb-3">
          {Array.isArray(paper.authors) ? paper.authors.join(', ') : paper.authors}
        </p>
      )}

      {/* Summary / Abstract */}
      <div className="mb-4">
        {aiSummary ? (
          <>
            <span className="text-[10px] text-cyan-400/70 font-medium tracking-wide">
              ✨ AI Summary
            </span>
            <p className="text-sm text-gray-300 leading-relaxed mt-1">
              {aiSummary}
            </p>
          </>
        ) : (
          <>
            <p className="text-sm text-gray-400 leading-relaxed">
              {truncateText(paper.abstract, 200)}
            </p>
            <button
              onClick={handleGenerateSummary}
              disabled={summaryLoading}
              className="mt-2 text-[11px] font-medium px-3 py-1 rounded-full transition-colors bg-cyan-400/10 text-cyan-400 hover:bg-cyan-400/20 disabled:opacity-50 disabled:cursor-wait"
            >
              {summaryLoading ? 'Generating…' : '✨ Generate AI Summary'}
            </button>
            {summaryError && (
              <p className="text-[10px] text-red-400/70 mt-1">{summaryError}</p>
            )}
          </>
        )}
      </div>

      {/* Bottom row */}
      <div className="flex items-center justify-between text-xs text-gray-500">
        <div className="flex items-center gap-3">
          {paper.upvotes != null && paper.upvotes > 0 && (
            <span className="flex items-center gap-1" title="Upvotes">
              <span className="text-cyan-400">▲</span> {paper.upvotes}
            </span>
          )}
          {paper.published_date && (
            <span>{formatRelativeTime(paper.published_date)}</span>
          )}
        </div>

        <button
          onClick={(e) => {
            e.stopPropagation();
            onReadLater(paper);
          }}
          className="p-1.5 rounded-lg transition-colors hover:bg-white/5"
          aria-label={isSaved ? 'Remove from Read Later' : 'Save for Read Later'}
          title={isSaved ? 'Saved' : 'Read Later'}
        >
          <span className="text-base">{isSaved ? '📑' : '🔖'}</span>
        </button>
      </div>
    </div>
  );
}
