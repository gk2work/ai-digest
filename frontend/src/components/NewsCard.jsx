import { truncateText, formatRelativeTime } from '../utils/formatters';
import { getTopicColor } from '../utils/classifier';

export default function NewsCard({ item, onReadLater, isSaved, index = 0 }) {
  const color = item.topic ? getTopicColor(item.topic) : '#00d4ff';

  const handleOpen = () => window.open(item.url, '_blank', 'noopener');

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      handleOpen();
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
      aria-label={item.title}
      tabIndex={0}
      onKeyDown={handleKeyDown}
    >
      {/* Source badge */}
      {item.source && (
        <div className="mb-3">
          <span
            className="text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded"
            style={{ backgroundColor: `${color}22`, color }}
          >
            {item.source}
          </span>
        </div>
      )}

      {/* Title */}
      <a
        href={item.url}
        target="_blank"
        rel="noopener noreferrer"
        className="block text-white font-semibold leading-snug mb-2 hover:text-cyan-400 transition-colors"
        tabIndex={-1}
      >
        {item.title}
      </a>

      {/* Summary */}
      {item.summary && (
        <p className="text-sm text-gray-400 leading-relaxed mb-4">
          {truncateText(item.summary, 200)}
        </p>
      )}

      {/* Bottom row */}
      <div className="flex items-center justify-between text-xs text-gray-500">
        {item.published_date && (
          <span>{formatRelativeTime(item.published_date)}</span>
        )}

        <button
          onClick={(e) => {
            e.stopPropagation();
            onReadLater(item);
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
