/**
 * Generator Configuration Module
 * Defines which controls appear in SIMPLE mode for each generator
 * ADVANCED mode always shows all controls
 */

window.GMGGeneratorConfig = {
  creatures:     { showSystem: true,  showTheme: true,  showDanger: true,  showEnvironment: true,  showRole: true,  showTagPacks: false },
  boss:          { showSystem: true,  showTheme: true,  showDanger: true,  showEnvironment: true,  showRole: false, showTagPacks: false },
  loot:          { showSystem: true,  showTheme: true,  showDanger: false, showEnvironment: false, showRole: false, showTagPacks: false },
  items:         { showSystem: true,  showTheme: true,  showDanger: false, showEnvironment: false, showRole: false, showTagPacks: false },
  spells:        { showSystem: true,  showTheme: true,  showDanger: false, showEnvironment: false, showRole: false, showTagPacks: false },
  encounters:    { showSystem: false, showTheme: true,  showDanger: true,  showEnvironment: true,  showRole: false, showTagPacks: false },
  quests:        { showSystem: false, showTheme: true,  showDanger: true,  showEnvironment: false, showRole: false, showTagPacks: false },
  dungeons:      { showSystem: false, showTheme: true,  showDanger: true,  showEnvironment: true,  showRole: false, showTagPacks: false },
  townHub:       { showSystem: false, showTheme: true,  showDanger: false, showEnvironment: true,  showRole: false, showTagPacks: false },
  worldBuilder:  { showSystem: false, showTheme: true,  showDanger: false, showEnvironment: false, showRole: false, showTagPacks: false },
  factions:      { showSystem: false, showTheme: true,  showDanger: false, showEnvironment: false, showRole: false, showTagPacks: false },
  names:         { showSystem: false, showTheme: true,  showDanger: false, showEnvironment: false, showRole: false, showTagPacks: false },
  puzzles:       { showSystem: false, showTheme: true,  showDanger: false, showEnvironment: false, showRole: false, showTagPacks: false },
  mapSketch:     { showSystem: false, showTheme: true,  showDanger: false, showEnvironment: true,  showRole: false, showTagPacks: false },
  npcWeb:        { showSystem: false, showTheme: true,  showDanger: false, showEnvironment: false, showRole: false, showTagPacks: false },
  encounterPack: { showSystem: false, showTheme: true,  showDanger: true,  showEnvironment: true,  showRole: false, showTagPacks: false },
  characters:    { showSystem: true,  showTheme: true,  showDanger: false, showEnvironment: false, showRole: false, showTagPacks: false }
};

console.log('[GMGGeneratorConfig] Loaded configuration for', Object.keys(window.GMGGeneratorConfig).length, 'generators');
