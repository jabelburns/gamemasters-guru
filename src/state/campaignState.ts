/**
 * Campaign State Management
 * 
 * In-memory state for campaigns and session history.
 * Provides CRUD operations for campaigns and session entries.
 * Works in conjunction with campaignStorage.ts for localStorage persistence.
 */

import {
  Campaign,
  CampaignID,
  CampaignState,
  SessionEntry,
} from "../schema/gmgGenreEngine";

let campaignState: CampaignState = {
  campaigns: [],
  activeCampaignId: undefined,
  sessionEntries: [],
  currentSessionLabel: undefined,
  currentSessionStartedAt: undefined,
};

export function getCampaignState(): CampaignState {
  return campaignState;
}

export function setCampaignState(next: CampaignState): void {
  campaignState = next;
}

export function addCampaign(campaign: Campaign): void {
  campaignState = {
    ...campaignState,
    campaigns: [...campaignState.campaigns, campaign],
  };
}

export function updateCampaign(campaignId: CampaignID, patch: Partial<Campaign>): void {
  campaignState = {
    ...campaignState,
    campaigns: campaignState.campaigns.map((c) =>
      c.id === campaignId ? { ...c, ...patch, updatedAt: new Date().toISOString() } : c
    ),
  };
}

export function deleteCampaign(campaignId: CampaignID): void {
  campaignState = {
    ...campaignState,
    campaigns: campaignState.campaigns.filter((c) => c.id !== campaignId),
    activeCampaignId: campaignState.activeCampaignId === campaignId 
      ? undefined 
      : campaignState.activeCampaignId,
    sessionEntries: campaignState.sessionEntries.filter((e) => e.campaignId !== campaignId),
  };
}

export function setActiveCampaign(campaignId: CampaignID | undefined): void {
  campaignState = {
    ...campaignState,
    activeCampaignId: campaignId,
  };
}

export function getActiveCampaign(): Campaign | undefined {
  if (!campaignState.activeCampaignId) return undefined;
  return campaignState.campaigns.find((c) => c.id === campaignState.activeCampaignId);
}

export function getCampaignById(campaignId: CampaignID): Campaign | undefined {
  return campaignState.campaigns.find((c) => c.id === campaignId);
}

export function getAllCampaigns(): Campaign[] {
  return campaignState.campaigns;
}

export function addSessionEntry(entry: SessionEntry): void {
  campaignState = {
    ...campaignState,
    sessionEntries: [...campaignState.sessionEntries, entry],
  };
}

export function updateSessionEntry(entryId: string, patch: Partial<SessionEntry>): void {
  campaignState = {
    ...campaignState,
    sessionEntries: campaignState.sessionEntries.map((e) =>
      e.id === entryId ? { ...e, ...patch } : e
    ),
  };
}

export function deleteSessionEntry(entryId: string): void {
  campaignState = {
    ...campaignState,
    sessionEntries: campaignState.sessionEntries.filter((e) => e.id !== entryId),
  };
}

export function getSessionEntriesForCampaign(campaignId: CampaignID): SessionEntry[] {
  return campaignState.sessionEntries.filter((e) => e.campaignId === campaignId);
}

export function getPinnedEntriesForCampaign(campaignId: CampaignID): SessionEntry[] {
  return campaignState.sessionEntries.filter(
    (e) => e.campaignId === campaignId && e.pinned
  );
}

export function clearSessionEntriesForCampaign(campaignId: CampaignID): void {
  campaignState = {
    ...campaignState,
    sessionEntries: campaignState.sessionEntries.filter((e) => e.campaignId !== campaignId),
  };
}

export function generateCampaignId(): CampaignID {
  return "camp-" + Date.now() + "-" + Math.random().toString(16).slice(2);
}

export function generateSessionEntryId(): string {
  return "entry-" + Date.now() + "-" + Math.random().toString(16).slice(2);
}

export function setCurrentSessionLabel(label: string | undefined): void {
  campaignState = {
    ...campaignState,
    currentSessionLabel: label,
    currentSessionStartedAt: label ? new Date().toISOString() : undefined,
  };
}

export function getCurrentSessionLabel(): string | undefined {
  return campaignState.currentSessionLabel;
}

export function getCurrentSessionStartedAt(): string | undefined {
  return campaignState.currentSessionStartedAt;
}

export function getEntriesForCurrentSession(campaignId: CampaignID): SessionEntry[] {
  const currentLabel = campaignState.currentSessionLabel;
  if (!currentLabel) return [];
  return campaignState.sessionEntries.filter(
    (e) => e.campaignId === campaignId && e.sessionLabel === currentLabel
  );
}
