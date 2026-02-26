import { useState } from 'react';

const CATEGORY_COLORS = {
  'Foundation Models': '#f59e0b',
  Architectures: '#fbbf24',
  'Training Techniques': '#d97706',
  Products: '#ffd700',
};

export default function MilestoneCard({ milestone, index = 0 }) {
  const [isHovered, setIsHovered] = useState(false);
  const catColor = CATEGORY_COLORS[milestone.category] || '#f59e0b';

  const handleOpen = () => window.open(milestone.url, '_blank', 'noopener');

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      handleOpen();
    }
  };

  return (
    <div className="relative pl-8">
      {/* Timeline connector dot */}
      <div
        className="absolute left-0 top-6 w-3.5 h-3.5 rounded-full border-2 border-amber-500 bg-[#111827] z-10"
        aria-hidden="true"
      />
      {/* Timeline vertical line */}
      <div
        className="absolute left-[6px] top-10 bottom-0 w-px bg-amber-500/20"
        aria-hidden="true"
      />

      <div
        className="rounded-xl p-5 border-t-[3px] transition-all hover:-translate-y-0.5 hover:shadow-lg hover:shadow-amber-900/10 animate-fade-in-up"
        style={{
          borderTopColor: '#f59e0b',
          backgroundColor: isHovered ? '#1a1a10' : '#111827',
          animationDelay: `${index * 0.05}s`,
          animationFillMode: 'backwards',
        }}
        role="article"
        aria-label={milestone.title}
        tabIndex={0}
        onKeyDown={handleKeyDown}
        onMouseEnter={() => setIsHovered(true)}
        onMouseLeave={() => setIsHovered(false)}
      >
        {/* Year + Category row */}
        <div className="flex items-center gap-3 mb-3">
          <span className="text-xl font-bold font-mono text-amber-400 bg-amber-400/10 px-3 py-0.5 rounded-full">
            {milestone.year}
          </span>
          {milestone.category && (
            <span
              className="text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full"
              style={{ backgroundColor: `${catColor}18`, color: catColor }}
            >
              {milestone.category}
            </span>
          )}
        </div>

        {/* Title */}
        <a
          href={milestone.url}
          target="_blank"
          rel="noopener noreferrer"
          className="block text-lg text-white font-semibold leading-snug mb-1.5 hover:text-amber-400 transition-colors"
          tabIndex={-1}
        >
          {milestone.title}
        </a>

        {/* Authors */}
        {milestone.authors && (
          <p className="text-xs text-gray-500 italic truncate mb-4">
            {milestone.authors}
          </p>
        )}

        {/* Why It Mattered */}
        {milestone.whyItMatters && (
          <div className="mb-4">
            <span className="text-[10px] text-amber-400/70 font-medium uppercase tracking-wide">
              Why It Mattered
            </span>
            <p className="text-sm text-gray-300 leading-relaxed mt-1">
              {milestone.whyItMatters}
            </p>
          </div>
        )}

        {/* Real-World Impact */}
        {milestone.impact && milestone.impact.length > 0 && (
          <div>
            <span className="text-[10px] text-amber-400/70 font-medium uppercase tracking-wide">
              Real-World Impact
            </span>
            <ul className="mt-1.5 space-y-1">
              {milestone.impact.map((item, i) => (
                <li key={i} className="flex items-start gap-2 text-sm text-gray-400 leading-relaxed">
                  <span className="text-amber-500 mt-1.5 shrink-0 text-[6px]">●</span>
                  {item}
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </div>
  );
}
