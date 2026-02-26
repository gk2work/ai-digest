const TABS = [
  { id: 'Papers',      icon: '📄', label: 'Papers',      countKey: 'papers' },
  { id: 'GitHub',      icon: '⭐', label: 'GitHub',      countKey: 'repos' },
  { id: 'News',        icon: '📰', label: 'News',        countKey: 'news' },
  { id: 'Milestones',  icon: '🏆', label: 'Milestones',  countKey: 'milestones' },
  { id: 'Ask AI',      icon: '✨', label: 'Ask AI',      countKey: null },
  { id: 'Read Later',  icon: '🔖', label: 'Read Later',  countKey: 'readLater' },
];

export default function TabNav({ activeTab, onTabChange, counts = {} }) {
  return (
    <nav
      className="flex gap-1 overflow-x-auto py-1"
      role="tablist"
      aria-label="Content sections"
    >
      {TABS.map(({ id, icon, label, countKey }) => {
        const isActive = activeTab === id;
        const count = countKey ? counts[countKey] : null;
        const showCount = count != null && count > 0;

        return (
          <button
            key={id}
            role="tab"
            aria-selected={isActive}
            aria-controls={`panel-${id}`}
            tabIndex={isActive ? 0 : -1}
            onClick={() => onTabChange(id)}
            onKeyDown={(e) => {
              const idx = TABS.findIndex((t) => t.id === id);
              if (e.key === 'ArrowRight') {
                e.preventDefault();
                const next = TABS[(idx + 1) % TABS.length];
                onTabChange(next.id);
              } else if (e.key === 'ArrowLeft') {
                e.preventDefault();
                const prev = TABS[(idx - 1 + TABS.length) % TABS.length];
                onTabChange(prev.id);
              }
            }}
            className={[
              'relative flex shrink-0 items-center gap-1.5 px-4 py-3 text-xs font-medium transition-colors duration-150',
              'focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#00d4ff]/50',
              isActive
                ? 'border-b-2 border-[#00d4ff] text-white'
                : 'border-b-2 border-transparent text-gray-500 hover:text-gray-300',
            ].join(' ')}
          >
            <span aria-hidden="true">{icon}</span>
            <span>{label}</span>
            {showCount && (
              <span
                className={[
                  'ml-1 inline-flex h-4 min-w-[16px] items-center justify-center rounded-full px-1 text-[10px] font-bold leading-none',
                  id === 'Read Later'
                    ? 'text-[#0a0e1a] bg-[#00d4ff]'
                    : 'text-gray-400 bg-gray-700/50',
                ].join(' ')}
                aria-label={`${count} items`}
              >
                {count > 999 ? `${(count / 1000).toFixed(1)}K` : count}
              </span>
            )}
          </button>
        );
      })}
    </nav>
  );
}
