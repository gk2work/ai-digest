import { useState, useEffect, useCallback } from 'react';

const API_URL = '/api/digest';

/**
 * Main data fetching hook — fetches digest from backend API.
 * @returns {{ data, loading, error, lastFetched, refetch }}
 */
export function useDigestData() {
  const [data, setData] = useState({ papers: [], repos: [], news: [], stats: {} });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [lastFetched, setLastFetched] = useState(null);

  const fetchData = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(API_URL);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const json = await res.json();
      setData({
        papers: json.papers || [],
        repos: json.repos || [],
        news: json.news || [],
        stats: json.stats || {},
        generated_at: json.generated_at,
      });
      setLastFetched(new Date().toISOString());
    } catch (err) {
      console.warn('[useDigestData] Fetch failed:', err);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  return { data, loading, error, lastFetched, refetch: fetchData };
}
