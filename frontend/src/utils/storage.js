/**
 * localStorage wrapper — all localStorage access goes through this module.
 * Provides type-safe get/set with JSON serialization and error handling.
 */

const PREFIX = 'ai_digest_';

/**
 * Get a value from localStorage, parsed from JSON.
 * @param {string} key - Storage key (auto-prefixed)
 * @param {*} defaultValue - Fallback if key doesn't exist or parsing fails
 * @returns {*} The stored value or defaultValue
 */
export function getItem(key, defaultValue = null) {
  try {
    const raw = localStorage.getItem(PREFIX + key);
    if (raw === null) return defaultValue;
    return JSON.parse(raw);
  } catch (err) {
    console.warn(`[storage] Failed to read "${key}":`, err);
    return defaultValue;
  }
}

/**
 * Set a value in localStorage, serialized to JSON.
 * @param {string} key - Storage key (auto-prefixed)
 * @param {*} value - Value to store
 */
export function setItem(key, value) {
  try {
    localStorage.setItem(PREFIX + key, JSON.stringify(value));
  } catch (err) {
    console.warn(`[storage] Failed to write "${key}":`, err);
  }
}

/**
 * Remove a key from localStorage.
 * @param {string} key - Storage key (auto-prefixed)
 */
export function removeItem(key) {
  try {
    localStorage.removeItem(PREFIX + key);
  } catch (err) {
    console.warn(`[storage] Failed to remove "${key}":`, err);
  }
}

/**
 * Get total size of all ai_digest_ keys in localStorage (bytes).
 * @returns {number}
 */
export function getStorageSize() {
  let total = 0;
  try {
    for (let i = 0; i < localStorage.length; i++) {
      const key = localStorage.key(i);
      if (key?.startsWith(PREFIX)) {
        total += (localStorage.getItem(key) || '').length * 2;
      }
    }
  } catch {
    // ignore
  }
  return total;
}
