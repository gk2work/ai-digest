const TOPICS = [
  { id: 'All',              label: 'All',              color: '#00d4ff' },
  { id: 'LLMs',             label: 'LLMs',             color: '#00d4ff' },
  { id: 'Computer Vision',  label: 'Computer Vision',  color: '#a855f7' },
  { id: 'AI Agents',        label: 'AI Agents',        color: '#ff6b35' },
  { id: 'ML Research',      label: 'ML Research',      color: '#39ff14' },
  { id: 'Products',         label: 'Products',         color: '#ffd700' },
  { id: 'RAG',              label: 'RAG',              color: '#ec4899' },
];

export default function TopicFilter({ activeTopic, onTopicChange }) {
  return (
    <nav
      className="flex gap-2 overflow-x-auto py-3 scrollbar-none"
      role="tablist"
      aria-label="Filter by topic"
    >
      {TOPICS.map(({ id, label, color }) => {
        const isActive = activeTopic === id;
        return (
          <button
            key={id}
            role="tab"
            aria-selected={isActive}
            tabIndex={isActive ? 0 : -1}
            onClick={() => onTopicChange(id)}
            onKeyDown={(e) => {
              const idx = TOPICS.findIndex((t) => t.id === id);
              if (e.key === 'ArrowRight') {
                e.preventDefault();
                const next = TOPICS[(idx + 1) % TOPICS.length];
                onTopicChange(next.id);
              } else if (e.key === 'ArrowLeft') {
                e.preventDefault();
                const prev = TOPICS[(idx - 1 + TOPICS.length) % TOPICS.length];
                onTopicChange(prev.id);
              }
            }}
            className="shrink-0 rounded-full px-4 py-1.5 font-mono text-xs font-medium transition-all duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-offset-[#0a0e1a]"
            style={
              isActive
                ? { background: color, color: '#0a0e1a', boxShadow: `0 0 12px ${color}44` }
                : { border: `1px solid ${color}55`, color, background: 'transparent' }
            }
          >
            {label}
          </button>
        );
      })}
    </nav>
  );
}
