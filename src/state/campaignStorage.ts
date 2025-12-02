/**
 * Campaign Storage
 * 
 * localStorage persistence layer for campaigns and session history.
 * Automatically saves/loads CampaignState to preserve data across sessions.
 */

import { CampaignState } from "../schema/gmgGenreEngine";
import { getCampaignState, setCampaignState } from "./campaignState";

const STORAGE_KEY = "GMG_CAMPAIGN_STATE_V1";

export function loadCampaignStateFromStorage(): void {
  if (typeof window === "undefined") return;
  const raw = window.localStorage.getItem(STORAGE_KEY);
  if (!raw) return;
  try {
    const parsed = JSON.parse(raw) as CampaignState;
    if (parsed && Array.isArray(parsed.campaigns) && Array.isArray(parsed.sessionEntries)) {
      setCampaignState(parsed);
      console.log("[CampaignStorage] Loaded:", {
        campaigns: parsed.campaigns.length,
        entries: parsed.sessionEntries.length,
        activeCampaign: parsed.activeCampaignId || "none"
      });
    }
  } catch (e) {
    console.warn("[CampaignStorage] Failed to parse stored state:", e);
  }
}

export function saveCampaignStateToStorage(): void {
  if (typeof window === "undefined") return;
  const state = getCampaignState();
  try {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  } catch (e) {
    console.warn("[CampaignStorage] Failed to save state:", e);
  }
}

export function clearCampaignStorage(): void {
  if (typeof window === "undefined") return;
  window.localStorage.removeItem(STORAGE_KEY);
  setCampaignState({
    campaigns: [],
    activeCampaignId: undefined,
    sessionEntries: [],
  });
}

export function initCampaignStorage(): void {
  loadCampaignStateFromStorage();
}
