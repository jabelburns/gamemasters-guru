import type { WorldSeed, CustomTagPack, DynamicContentState } from "../schema/gmgGenreEngine";

let dynamicContentState: DynamicContentState = {
  worldSeeds: [],
  customTagPacks: [],
};

export function getDynamicContentState(): DynamicContentState {
  return dynamicContentState;
}

export function setDynamicContentState(state: DynamicContentState): void {
  dynamicContentState = state;
}

export function addWorldSeed(seed: WorldSeed): void {
  dynamicContentState.worldSeeds.push(seed);
}

export function removeWorldSeed(id: string): void {
  dynamicContentState.worldSeeds = dynamicContentState.worldSeeds.filter(s => s.id !== id);
  dynamicContentState.customTagPacks = dynamicContentState.customTagPacks.filter(p => p.worldSeedId !== id);
}

export function updateWorldSeed(id: string, updates: Partial<WorldSeed>): void {
  const index = dynamicContentState.worldSeeds.findIndex(s => s.id === id);
  if (index !== -1) {
    dynamicContentState.worldSeeds[index] = { ...dynamicContentState.worldSeeds[index], ...updates };
  }
}

export function addCustomTagPack(pack: CustomTagPack): void {
  dynamicContentState.customTagPacks.push(pack);
}

export function removeCustomTagPack(id: string): void {
  dynamicContentState.customTagPacks = dynamicContentState.customTagPacks.filter(p => p.id !== id);
}

export function findWorldSeedById(id: string): WorldSeed | undefined {
  return dynamicContentState.worldSeeds.find(s => s.id === id);
}

export function getCustomTagPacksForWorldSeed(worldSeedId: string): CustomTagPack[] {
  return dynamicContentState.customTagPacks.filter(p => p.worldSeedId === worldSeedId);
}

export function getAllWorldSeeds(): WorldSeed[] {
  return dynamicContentState.worldSeeds;
}

export function getAllCustomTagPacks(): CustomTagPack[] {
  return dynamicContentState.customTagPacks;
}
