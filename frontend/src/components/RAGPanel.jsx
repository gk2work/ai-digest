import { useState, useRef, useEffect } from 'react';

const ACCENT = '#ec4899';

const SUGGESTIONS = [
  'What papers about transformers were published today?',
  'What are the latest advances in LLM reasoning?',
  'Are there any new open-source AI tools trending on GitHub?',
  'Summarize today\'s top AI news stories.',
];

export default function RAGPanel() {
  const [question, setQuestion] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [history, setHistory] = useState([]);
  const scrollRef = useRef(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = 0;
    }
  }, [history]);

  async function handleAsk(q) {
    const text = (q || question).trim();
    if (!text || loading) return;

    setLoading(true);
    setError(null);

    try {
      const res = await fetch('/api/ask', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: text }),
      });
      const data = await res.json();

      if (data.error) {
        setError(data.error);
        if (data.answer) {
          setHistory((prev) => [{ question: text, answer: data.answer, sources: data.sources || [] }, ...prev]);
        }
      } else {
        setHistory((prev) => [{ question: text, answer: data.answer, sources: data.sources || [] }, ...prev]);
      }
    } catch (e) {
      setError(e.message || 'Request failed');
    } finally {
      setLoading(false);
      setQuestion('');
    }
  }

  function handleKeyDown(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleAsk();
    }
  }

  return (
    <section className="space-y-5">
      {/* Header */}
      <div className="flex items-center gap-3">
        <span className="text-2xl" role="img" aria-label="sparkle">✨</span>
        <div>
          <h2 className="text-lg font-bold font-mono" style={{ color: ACCENT }}>
            Ask AI
          </h2>
          <p className="text-xs text-gray-500 font-mono">
            Ask questions about today's AI research digest
          </p>
        </div>
      </div>

      {/* Input */}
      <div className="flex gap-2">
        <input
          type="text"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="e.g., What are the latest advances in LLM reasoning?"
          disabled={loading}
          className="flex-1 rounded-lg border border-gray-700 bg-[#111827] px-4 py-3 font-mono text-sm text-gray-200 placeholder-gray-600 outline-none transition focus:border-pink-500 focus:ring-1 focus:ring-pink-500 disabled:opacity-50"
        />
        <button
          onClick={() => handleAsk()}
          disabled={loading || !question.trim()}
          className="shrink-0 rounded-lg px-5 py-3 font-mono text-sm font-semibold transition-all duration-150 disabled:opacity-40"
          style={{
            background: ACCENT,
            color: '#0a0e1a',
            boxShadow: `0 0 14px ${ACCENT}44`,
          }}
        >
          {loading ? '...' : 'Ask'}
        </button>
      </div>

      {/* Loading */}
      {loading && (
        <div className="flex items-center gap-2 py-3">
          <span className="inline-block h-2 w-2 animate-pulse rounded-full" style={{ background: ACCENT }} />
          <span className="font-mono text-xs text-gray-400 animate-pulse">Thinking...</span>
        </div>
      )}

      {/* Error */}
      {error && (
        <div className="rounded-lg border border-red-800/50 bg-red-900/20 px-4 py-3 font-mono text-xs text-red-400">
          {error}
        </div>
      )}

      {/* Empty state */}
      {history.length === 0 && !loading && (
        <div className="rounded-xl border border-gray-800 bg-[#111827] p-6 text-center">
          <p className="font-mono text-sm text-gray-500 mb-4">
            Try asking:
          </p>
          <div className="flex flex-wrap justify-center gap-2">
            {SUGGESTIONS.map((s) => (
              <button
                key={s}
                onClick={() => {
                  setQuestion(s);
                  handleAsk(s);
                }}
                className="rounded-full border border-gray-700 px-3 py-1.5 font-mono text-xs text-gray-400 transition hover:border-pink-500/50 hover:text-pink-400"
              >
                {s}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* History */}
      {history.length > 0 && (
        <div ref={scrollRef} className="space-y-4 max-h-[60vh] overflow-y-auto pr-1 scrollbar-thin scrollbar-thumb-gray-800">
          {history.map((entry, idx) => (
            <div key={idx} className="rounded-xl border border-gray-800 bg-[#111827] p-5 space-y-4">
              {/* Question */}
              <div className="flex items-start gap-2">
                <span className="text-pink-400 font-mono text-xs font-bold mt-0.5">Q</span>
                <p className="font-mono text-sm text-gray-300">{entry.question}</p>
              </div>

              {/* Answer */}
              <div className="flex items-start gap-2">
                <span className="font-mono text-xs font-bold mt-0.5" style={{ color: ACCENT }}>A</span>
                <p className="text-sm text-gray-200 leading-relaxed whitespace-pre-wrap">{entry.answer}</p>
              </div>

              {/* Sources */}
              {entry.sources && entry.sources.length > 0 && (
                <div className="pt-2 border-t border-gray-800">
                  <p className="font-mono text-xs text-gray-500 mb-2">Sources</p>
                  <div className="flex flex-wrap gap-2">
                    {entry.sources.map((src, si) => (
                      <a
                        key={si}
                        href={src.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="group flex flex-col gap-1 rounded-lg border border-gray-700 bg-[#0d1117] px-3 py-2 transition hover:border-pink-500/40 max-w-xs"
                      >
                        <span className="font-mono text-xs text-gray-300 group-hover:text-pink-400 line-clamp-2">
                          [{si + 1}] {src.title}
                        </span>
                        {src.source && (
                          <span
                            className="inline-block self-start rounded-full px-2 py-0.5 font-mono text-[10px] font-medium"
                            style={{ background: `${ACCENT}22`, color: ACCENT }}
                          >
                            {src.source}
                          </span>
                        )}
                      </a>
                    ))}
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
