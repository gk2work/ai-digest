const PRESETS = [
  { id: 'all',   label: 'All Time' },
  { id: 'today', label: 'Today' },
  { id: 'week',  label: 'This Week' },
  { id: 'month', label: 'This Month' },
  { id: 'year',  label: 'This Year' },
];

const YEARS = ['2024', '2025', '2026'];

const ACTIVE_COLOR = '#00d4ff';
const INACTIVE_COLOR = '#6b7280';

export default function DateFilter({ dateFilter, onDateFilterChange }) {
  return (
    <nav
      className="flex items-center gap-1.5 overflow-x-auto py-2 scrollbar-none"
      role="tablist"
      aria-label="Filter by date"
    >
      {PRESETS.map(({ id, label }) => {
        const isActive = dateFilter === id;
        return (
          <button
            key={id}
            role="tab"
            aria-selected={isActive}
            tabIndex={isActive ? 0 : -1}
            onClick={() => onDateFilterChange(id)}
            className="shrink-0 rounded-full px-2.5 py-0.5 font-mono text-xs font-medium transition-all duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-offset-[#0a0e1a]"
            style={
              isActive
                ? { background: ACTIVE_COLOR, color: '#0a0e1a', boxShadow: `0 0 12px ${ACTIVE_COLOR}44` }
                : { border: `1px solid ${INACTIVE_COLOR}55`, color: INACTIVE_COLOR, background: 'transparent' }
            }
          >
            {label}
          </button>
        );
      })}

      {/* Separator */}
      <div className="mx-1 h-4 w-px bg-gray-700 shrink-0" />

      {YEARS.map((yr) => {
        const isActive = dateFilter === yr;
        return (
          <button
            key={yr}
            role="tab"
            aria-selected={isActive}
            tabIndex={isActive ? 0 : -1}
            onClick={() => onDateFilterChange(yr)}
            className="shrink-0 rounded-full px-2.5 py-0.5 font-mono text-xs font-medium transition-all duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-offset-[#0a0e1a]"
            style={
              isActive
                ? { background: ACTIVE_COLOR, color: '#0a0e1a', boxShadow: `0 0 12px ${ACTIVE_COLOR}44` }
                : { border: `1px solid ${INACTIVE_COLOR}55`, color: INACTIVE_COLOR, background: 'transparent' }
            }
          >
            {yr}
          </button>
        );
      })}
    </nav>
  );
}
