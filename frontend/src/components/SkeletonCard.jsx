function Skeleton({ className = '' }) {
  return <div className={`skeleton-pulse ${className}`} />;
}

function Card() {
  return (
    <div
      className="rounded-xl border-t-[3px] border-white/5 bg-[#111827] p-5"
      role="status"
      aria-label="Loading content"
    >
      {/* Topic badge */}
      <Skeleton className="mb-3 h-4 w-16" />
      {/* Title */}
      <Skeleton className="mb-2 h-5 w-4/5" />
      {/* Author / meta line */}
      <Skeleton className="mb-4 h-3 w-3/5" />
      {/* Abstract lines */}
      <div className="space-y-2">
        <Skeleton className="h-3 w-full" />
        <Skeleton className="h-3 w-full" />
        <Skeleton className="h-3 w-2/3" />
      </div>
      {/* Bottom badges */}
      <div className="mt-4 flex gap-2">
        <Skeleton className="h-5 w-14 rounded-full" />
        <Skeleton className="h-5 w-20 rounded-full" />
      </div>
    </div>
  );
}

export default function SkeletonCard({ count = 6 }) {
  return (
    <div
      className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3"
      aria-busy="true"
      aria-label="Loading cards"
    >
      {Array.from({ length: count }, (_, i) => (
        <Card key={i} />
      ))}
    </div>
  );
}
