import { useState, useCallback, useEffect } from 'react';
import { getItem, setItem } from '../utils/storage';

const STORAGE_KEY = 'read_later';

/**
 * Hook for Read Later CRUD operations with localStorage persistence.
 * @returns {{ items, addItem, removeItem, updateNotes, toggleRead, exportItems, count, unreadCount }}
 */
export function useReadLater() {
  const [items, setItems] = useState(() => getItem(STORAGE_KEY, []));

  useEffect(() => {
    setItem(STORAGE_KEY, items);
  }, [items]);

  const addItem = useCallback((item) => {
    setItems((prev) => {
      if (prev.some((i) => i.id === item.id)) return prev;
      return [
        ...prev,
        {
          id: item.id || `${item.type}_${Date.now()}`,
          type: item.type || 'paper',
          title: item.title,
          url: item.url,
          source: item.source,
          topic: item.topic || 'ML Research',
          savedAt: new Date().toISOString(),
          notes: '',
          isRead: false,
          data: item,
        },
      ];
    });
  }, []);

  const removeItem = useCallback((id) => {
    setItems((prev) => prev.filter((i) => i.id !== id));
  }, []);

  const updateNotes = useCallback((id, notes) => {
    setItems((prev) =>
      prev.map((i) => (i.id === id ? { ...i, notes } : i))
    );
  }, []);

  const toggleRead = useCallback((id) => {
    setItems((prev) =>
      prev.map((i) => (i.id === id ? { ...i, isRead: !i.isRead } : i))
    );
  }, []);

  const isItemSaved = useCallback(
    (id) => items.some((i) => i.id === id),
    [items]
  );

  const exportItems = useCallback(
    (format = 'json') => {
      let content, filename, type;
      if (format === 'markdown') {
        const lines = items.map(
          (i) =>
            `## ${i.title}\n- **Source**: ${i.source}\n- **URL**: ${i.url}\n- **Saved**: ${i.savedAt}\n- **Notes**: ${i.notes || 'None'}\n- **Read**: ${i.isRead ? 'Yes' : 'No'}\n`
        );
        content = `# AI Digest — Read Later\n\n${lines.join('\n')}`;
        filename = 'ai-digest-read-later.md';
        type = 'text/markdown';
      } else {
        content = JSON.stringify(items, null, 2);
        filename = 'ai-digest-read-later.json';
        type = 'application/json';
      }
      const blob = new Blob([content], { type });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = filename;
      a.click();
      URL.revokeObjectURL(url);
    },
    [items]
  );

  return {
    items,
    addItem,
    removeItem,
    updateNotes,
    toggleRead,
    isItemSaved,
    exportItems,
    count: items.length,
    unreadCount: items.filter((i) => !i.isRead).length,
  };
}
