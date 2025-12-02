import type { GMGSystemID } from '../schema/gmgGenreEngine';

export interface StatBlock {
  [key: string]: any;
}

export interface SystemMechanics {
  systemId: GMGSystemID;
  displayName: string;
  statType: 'traditional' | 'narrative' | 'descriptive' | 'hybrid';
  generateNPCStats: (options: NPCOptions) => StatBlock;
  generateCreatureStats: (options: CreatureOptions) => StatBlock;
  generateItemStats: (options: ItemOptions) => StatBlock;
  generateEncounterStats?: (options: EncounterOptions) => StatBlock;
}

export interface NPCOptions {
  role?: string;
  level?: number;
  cr?: number | string;
  alignment?: string;
  class?: string;
  background?: string;
}

export interface CreatureOptions {
  type?: string;
  size?: string;
  cr?: number | string;
  level?: number;
  role?: string;
  isBoss?: boolean;
}

export interface ItemOptions {
  type?: string;
  rarity?: string;
  magical?: boolean;
  level?: number;
}

export interface EncounterOptions {
  difficulty?: string;
  partySize?: number;
  partyLevel?: number;
  environment?: string;
}

import { dnd5eSystem } from './dnd5e';
import { pf1System } from './pf1';
import { pf2System } from './pf2';
import { osrBasicSystem } from './osrBasic';
import { osrAdvancedSystem } from './osrAdvanced';
import { genericFantasySRDSystem } from './genericFantasySRD';
import { generic2d6System } from './generic2d6';
import { narrativeTagSystem } from './narrativeTag';
import { cinematicDescriptorSystem } from './cinematicDescriptor';
import { movesBasedSystem } from './movesBased';
import { dualDiceSystem } from './dualDice';
import { gloomLodgeSystem } from './gloomLodge';
import { grimPerilSystem } from './grimPeril';
import { starfarerSystem } from './starfarer';
import { cyberpunkTechOpsSystem } from './cyberpunkTechOps';
import { scifiSpacefaringSystem } from './scifiSpacefaring';
import { mechaRoboticsSystem } from './mechaRobotics';
import { darkFantasyHorrorSystem } from './darkFantasyHorror';
import { doomEngineSystem } from './doomEngine';

const systemRegistry: Map<GMGSystemID, SystemMechanics> = new Map();

export function registerSystem(system: SystemMechanics): void {
  systemRegistry.set(system.systemId, system);
}

export function getSystem(systemId: GMGSystemID): SystemMechanics | undefined {
  return systemRegistry.get(systemId);
}

export function getAllSystems(): SystemMechanics[] {
  return Array.from(systemRegistry.values());
}

registerSystem(dnd5eSystem);
registerSystem(pf1System);
registerSystem(pf2System);
registerSystem(osrBasicSystem);
registerSystem(osrAdvancedSystem);
registerSystem(genericFantasySRDSystem);
registerSystem(generic2d6System);
registerSystem(narrativeTagSystem);
registerSystem(cinematicDescriptorSystem);
registerSystem(movesBasedSystem);
registerSystem(dualDiceSystem);
registerSystem(gloomLodgeSystem);
registerSystem(grimPerilSystem);
registerSystem(starfarerSystem);
registerSystem(cyberpunkTechOpsSystem);
registerSystem(scifiSpacefaringSystem);
registerSystem(mechaRoboticsSystem);
registerSystem(darkFantasyHorrorSystem);
registerSystem(doomEngineSystem);

export {
  dnd5eSystem,
  pf1System,
  pf2System,
  osrBasicSystem,
  osrAdvancedSystem,
  genericFantasySRDSystem,
  generic2d6System,
  narrativeTagSystem,
  cinematicDescriptorSystem,
  movesBasedSystem,
  dualDiceSystem,
  gloomLodgeSystem,
  grimPerilSystem,
  starfarerSystem,
  cyberpunkTechOpsSystem,
  scifiSpacefaringSystem,
  mechaRoboticsSystem,
  darkFantasyHorrorSystem,
  doomEngineSystem,
};
