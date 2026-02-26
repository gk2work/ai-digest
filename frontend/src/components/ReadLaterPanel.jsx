import { useState } from 'react';
import { formatDate } from '../utils/formatters';

const TYPE_META = {
  paper: { icon: '📄', borderColor: '#06b6d4' },
  repo:  { icon: '⭐', borderColor: '#22c55e' },
  news:  { icon: '📰', borderColor: '#a855f7' },
};

const FILTERS = [
  { key: 'all', label: 'All' },
  { key: 'unread', label: 'Unread' },
  { key: 'read', label: 'Read' },
];

function SavedItemCard({ item, onRemove, onUpdateNotes, onToggleRead }) {
  const [notes, setNotes] = useState(item.notes || '');
  const meta = TYPE_META[item.type] || TYPE_META.paper;

  return (
    <div
      className="bg-[#111827] rounded-xl p-4 border-l-[3px] transition-all hover:bg-[#0f1f2e] animate-fade-in-up"
      style={{
        borderLeftColor: meta.borderColor,
        opacity: item.isRead ? 0.6 : 1,
      }}
    >
      {/* Top row: type icon + title + remove */}
      <div className="flex items-start gap-2 mb-2">
        <span className="text-base mt-0.5 shrink-0" aria-hidden="true">
          {meta.icon}
        </span>
        <div className="flex-1 min-w-0">
          <a
            href={item.url}
            target="_blank"
            rel="noopener noreferrer"
            className={`block text-sm font-semibold leading-snug transition-colors ${
              item.isRead
                ? 'text-gray-500 line-through hover:text-gray-400'
                : 'text-white hover:text-cyan-400'
            }`}
          >
            {item.title}
          </a>
        </div>
        <button
          onClick={() => onRemove(item.id)}
          className="shrink-0 text-xs text-red-400/60 hover:text-red-400 transition-colors px-1.5 py-0.5 rounded hover:bg-red-400/10"
          aria-label={`Remove "${item.title}"`}
          title="Remove"
        >
          ✕
        </button>
      </div>

      {/* Meta row: source + saved date */}
      <div className="flex items-center gap-2 mb-3 text-[10px] text-gray-500">
        {item.source && (
          <span className="font-bold uppercase tracking-wider px-1.5 py-0.5 rounded bg-cyan-400/10 text-cyan-400">
            {item.source}
          </span>
        )}
        {item.savedAt && (
          <span>Saved {formatDate(item.savedAt)}</span>
        )}
      </div>

      {/* Notes */}
      <textarea
        value={notes}
        onChange={(e) => setNotes(e.target.value)}
        onBlur={() => onUpdateNotes(item.id, notes)}
        placeholder="Add personal notes…"
        rows={2}
        className="w-full text-xs text-gray-300 bg-[#0a0e1a] border border-gray-700/50 rounded-lg px-3 py-2 resize-none focus:outline-none focus:border-cyan-500/50 placeholder-gray-600 transition-colors mb-3"
      />

      {/* Actions */}
      <div className="flex items-center justify-between">
        <button
          onClick={() => onToggleRead(item.id)}
          className={`text-[11px] font-medium px-2.5 py-1 rounded-full transition-colors ${
            item.isRead
              ? 'bg-teal-500/15 text-teal-400'
              : 'bg-gray-700/40 text-gray-400 hover:bg-teal-500/10 hover:text-teal-400'
          }`}
        >
          {item.isRead ? '✓ Read' : 'Mark as Read'}
        </button>
      </div>
    </div>
  );
}

export default function ReadLaterPanel({ items = [], onRemove, onUpdateNotes, onToggleRead, onExport }) {
  const [filter, setFilter] = useState('all');
  const [exportOpen, setExportOpen] = useState(false);

  const filtered = items.filter((item) => {
    if (filter === 'unread') return !item.isRead;
    if (filter === 'read') return item.isRead;
    return true;
  });

  return (
    <div className="space-y-5">
      {/* Header bar */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <h2 className="text-lg font-heading font-bold text-teal-400 tracking-tight">
            Read Later
          </h2>
          <span className="text-xs font-mono text-gray-500 bg-gray-700/30 px-2 py-0.5 rounded-full">
            {items.length}
          </span>
        </div>

        <div className="flex items-center gap-2">
          {/* Filter pills */}
          {FILTERS.map((f) => (
            <button
              key={f.key}
              onClick={() => setFilter(f.key)}
              className={`text-[11px] font-medium px-3 py-1 rounded-full transition-colors ${
                filter === f.key
                  ? 'bg-teal-500/20 text-teal-400'
                  : 'text-gray-500 hover:text-gray-300 hover:bg-gray-700/30'
              }`}
            >
              {f.label}
            </button>
          ))}

          {/* Export dropdown */}
          <div className="relative ml-2">
            <button
              onClick={() => setExportOpen((p) => !p)}
              className="text-[11px] font-medium px-3 py-1 rounded-full text-gray-400 hover:text-teal-400 hover:bg-teal-500/10 transition-colors"
              aria-label="Export saved items"
            >
              Export ▾
            </button>
            {exportOpen && (
              <div className="absolute right-0 mt-1 bg-[#111827] border border-gray-700/50 rounded-lg shadow-xl z-20 py-1 min-w-[120px]">
                <button
                  onClick={() => { onExport('json'); setExportOpen(false); }}
                  className="w-full text-left text-xs text-gray-300 hover:bg-teal-500/10 hover:text-teal-400 px-3 py-1.5 transition-colors"
                >
                  JSON
                </button>
                <button
                  onClick={() => { onExport('markdown'); setExportOpen(false); }}
                  className="w-full text-left text-xs text-gray-300 hover:bg-teal-500/10 hover:text-teal-400 px-3 py-1.5 transition-colors"
                >
                  Markdown
                </button>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Content */}
      {filtered.length === 0 ? (
        <div className="flex flex-col items-center justify-center py-16 text-center">
          <span className="text-4xl mb-4">🔖</span>
          <p className="text-gray-500 text-sm max-w-xs leading-relaxed">
            No saved items yet. Click the <span className="text-base align-middle">📑</span> button
            on any paper, repo, or news item to save it for later.
          </p>
        </div>
      ) : (
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {filtered.map((item) => (
            <SavedItemCard
              key={item.id}
              item={item}
              onRemove={onRemove}
              onUpdateNotes={onUpdateNotes}
              onToggleRead={onToggleRead}
            />
          ))}
        </div>
      )}
    </div>
  );
}
