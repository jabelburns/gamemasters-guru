import type { DynamicContentState } from "../schema/gmgGenreEngine";
import { getDynamicContentState, setDynamicContentState } from "./dynamicContentState";

const STORAGE_KEY = "GMG_DYNAMIC_CONTENT_V1";

export function loadDynamicContentFromStorage(): DynamicContentState | null {
  if (typeof window === "undefined" || !window.localStorage) {
    return null;
  }

  try {
    const stored = window.localStorage.getItem(STORAGE_KEY);
    if (!stored) {
      return null;
    }
    const parsed = JSON.parse(stored) as DynamicContentState;
    if (!parsed.worldSeeds) parsed.worldSeeds = [];
    if (!parsed.customTagPacks) parsed.customTagPacks = [];
    return parsed;
  } catch (error) {
    console.error("[DynamicContentStorage] Failed to load from localStorage:", error);
    return null;
  }
}

export function saveDynamicContentToStorage(state?: DynamicContentState): void {
  if (typeof window === "undefined" || !window.localStorage) {
    return;
  }

  try {
    const toSave = state ?? getDynamicContentState();
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(toSave));
  } catch (error) {
    console.error("[DynamicContentStorage] Failed to save to localStorage:", error);
  }
}

export function initializeDynamicContent(): void {
  const loaded = loadDynamicContentFromStorage();
  if (loaded) {
    setDynamicContentState(loaded);
    console.log("[DynamicContentStorage] Loaded dynamic content:", loaded.worldSeeds.length, "seeds,", loaded.customTagPacks.length, "packs");
  }
}

export function clearDynamicContentStorage(): void {
  if (typeof window === "undefined" || !window.localStorage) {
    return;
  }
  window.localStorage.removeItem(STORAGE_KEY);
  setDynamicContentState({ worldSeeds: [], customTagPacks: [] });
}
