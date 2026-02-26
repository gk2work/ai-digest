import { truncateText, formatCompactNumber } from '../utils/formatters';

export default function RepoCard({ repo, onReadLater, isSaved, index = 0 }) {
  const handleOpen = () => window.open(repo.url, '_blank', 'noopener');

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      handleOpen();
    }
  };

  return (
    <div
      className="bg-[#111827] rounded-xl p-5 border-t-[3px] border-t-cyan-400 transition-all hover:-translate-y-0.5 hover:bg-[#1a2332] hover:shadow-lg animate-fade-in-up"
      style={{
        animationDelay: `${index * 0.04}s`,
        animationFillMode: 'backwards',
      }}
      role="article"
      aria-label={repo.full_name || repo.name}
      tabIndex={0}
      onKeyDown={handleKeyDown}
    >
      {/* Badges */}
      <div className="flex items-center gap-2 mb-3">
        <span className="text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded bg-cyan-400/10 text-cyan-400">
          GitHub
        </span>
        {repo.language && (
          <span className="text-[10px] font-medium px-2 py-0.5 rounded-full border border-green-400/30 text-green-400">
            {repo.language}
          </span>
        )}
      </div>

      {/* Repo name */}
      <a
        href={repo.url}
        target="_blank"
        rel="noopener noreferrer"
        className="block font-mono text-white font-semibold leading-snug mb-2 hover:text-cyan-400 transition-colors"
        tabIndex={-1}
      >
        {repo.full_name || repo.name}
      </a>

      {/* Description */}
      {repo.description && (
        <p className="text-sm text-gray-400 leading-relaxed mb-4">
          {truncateText(repo.description, 150)}
        </p>
      )}

      {/* Stats + bookmark */}
      <div className="flex items-center justify-between text-xs text-gray-500">
        <div className="flex items-center gap-3">
          <span className="flex items-center gap-1" title="Total stars">
            ⭐ {formatCompactNumber(repo.stars)}
          </span>
          {repo.today_stars != null && repo.today_stars > 0 && (
            <span className="flex items-center gap-1 text-green-400" title="Stars gained today">
              📈 +{repo.today_stars} today
            </span>
          )}
        </div>

        <button
          onClick={(e) => {
            e.stopPropagation();
            onReadLater(repo);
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
