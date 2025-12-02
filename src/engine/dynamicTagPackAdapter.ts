import type { CustomTagPack, TagPack } from "../schema/gmgGenreEngine";
import { getAllCustomTagPacks } from "../state/dynamicContentState";

export interface TagPackLike {
  id: string;
  displayName: string;
  description: string;
  tags: {
    npcTraits: string[];
    creatureTraits: string[];
    itemFlavors: string[];
    locationFlavors: string[];
    questHooks: string[];
    events: string[];
    adjectives: string[];
  };
}

export const dynamicTagPackAdapter = {
  getCustomTagPacks(): CustomTagPack[] {
    return getAllCustomTagPacks();
  },

  getCustomTagPacksAsTagPacks(): TagPackLike[] {
    return this.getCustomTagPacks().map((p) => ({
      id: p.id,
      displayName: p.displayName,
      description: p.description,
      tags: p.tags,
    }));
  },

  getCustomTagPackById(id: string): CustomTagPack | undefined {
    return getAllCustomTagPacks().find(p => p.id === id);
  },

  isCustomTagPack(id: string): boolean {
    return id.startsWith("custom-");
  },
};

export function getCustomTagPacksAsTagPacks(): TagPackLike[] {
  return dynamicTagPackAdapter.getCustomTagPacksAsTagPacks();
}
