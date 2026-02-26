import { useState, useEffect } from 'react';

/**
 * Hook that provides a live IST clock, updating every second.
 * @returns {{ time: string, date: string, full: string }}
 */
export function useISTClock() {
  const [now, setNow] = useState(new Date());

  useEffect(() => {
    const interval = setInterval(() => setNow(new Date()), 1000);
    return () => clearInterval(interval);
  }, []);

  const options = { timeZone: 'Asia/Kolkata' };

  const time = now.toLocaleTimeString('en-IN', {
    ...options,
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: true,
  });

  const date = now.toLocaleDateString('en-IN', {
    ...options,
    weekday: 'short',
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  });

  return { time, date, full: `${date} • ${time} IST` };
}
