/**
 * Generator Templates
 * Template-based generation for variety without random noise.
 * Each template is a structured pattern that produces consistent, varied output.
 */

import { pickRandom, pickMultiple, deriveToneFromTheme, getToneAdjectives } from './contextFlavor';
import type { ToneType } from '../schema/generatorResultTypes';

export interface TemplateContext {
  tone: ToneType;
  adjectives: string[];
  roles: string[];
  locations: string[];
  motivations: string[];
  complications: string[];
  hooks: string[];
  biomeDescriptors: string[];
  keywords: string[];
}

const NPC_SUMMARY_TEMPLATES = [
  "A {adjective} {role} from {location}, who {motivation}.",
  "Once a {past_role}, now a {role} driven by {motivation}.",
  "Known for {reputation}, this {role} hides {secret}.",
  "A {adjective} {role} seeking {goal} in these troubled times.",
  "This {adjective} {role} has seen {hardship} and now {motivation}.",
  "{adjective} and {trait}, this {role} makes their living {activity}.",
  "A {role} with a {adjective} past, now {motivation}.",
  "Few know this {role}'s true purpose: {motivation}.",
];

const NPC_PERSONALITY_TEMPLATES = [
  "{trait1}, but {trait2} when {situation}.",
  "Outwardly {trait1}; secretly {trait2}.",
  "{trait1} to strangers, {trait2} to those who earn trust.",
  "Known for being {trait1}, with a {trait2} streak.",
  "A {trait1} demeanor masks a {trait2} nature.",
];

const NPC_APPEARANCE_TEMPLATES = [
  "Wears {clothing}; bears {mark} from past {event}.",
  "{build} frame, with {feature} that catches the eye.",
  "Dressed in {clothing}, {accessory} always visible.",
  "{feature}, often seen with {accessory}.",
  "{build}, with {mark} suggesting {past}.",
];

const QUEST_SUMMARY_TEMPLATES = [
  "The party must {objective} before {deadline}, or {stakes}.",
  "A {npc_type} asks the party to {objective}, but {complication}.",
  "Rumors speak of {rumor}. The truth involves {objective}.",
  "When {event} occurs, the party must {objective}.",
  "To prevent {threat}, the party must {objective}.",
  "{faction} needs heroes to {objective} before {rival_faction} does.",
  "An old {relationship} calls in a favor: {objective}.",
  "The only way to {goal} is to {objective}. {complication}.",
];

const QUEST_HOOK_TEMPLATES = [
  "A desperate {npc_type} offers gold to anyone who will {task}.",
  "Strange {phenomenon} has been reported near {location}.",
  "A dying {npc_type} whispers a cryptic message about {secret}.",
  "The local {authority} posts a bounty for {target}.",
  "An old map surfaces, pointing to {treasure} in {location}.",
  "Someone has been {crime}; the victims want justice.",
  "{faction} approaches the party with a covert mission.",
  "A {creature} attack leaves survivors telling tales of {clue}.",
];

const ENCOUNTER_SUMMARY_TEMPLATES = [
  "The party stumbles into {situation}, where {foes} are {activity}.",
  "In the {environment}, {foes} {activity}, raising stakes for {stakes}.",
  "What appears to be {decoy} is actually {reality}.",
  "{foes} have set {trap} in this {environment}.",
  "A {disturbance} draws attention to {foes} {activity}.",
  "The party witnesses {event}; {foes} are responsible.",
  "Trapped in {environment}, the party faces {foes} and {hazard}.",
  "{foes} offer a {deal}, but their true goal is {secret_goal}.",
];

const LOCATION_SUMMARY_TEMPLATES = [
  "A {adjective} {place_type} where {history}.",
  "Once {past_purpose}, now {current_state}.",
  "This {adjective} {place_type} is known for {feature}.",
  "{atmosphere} fills this {place_type}, where {event} once occurred.",
  "A {adjective} {place_type} hiding {secret}.",
  "Travelers speak of this {place_type}'s {reputation}.",
  "Built by {builders}, this {place_type} now {current_state}.",
  "The {adjective} {place_type} stands as a reminder of {history}.",
];

const LOCATION_ATMOSPHERE_TEMPLATES = [
  "The air {sense} with {quality}.",
  "{light} filters through, casting {shadows}.",
  "Sounds of {ambient_noise} echo {direction}.",
  "The scent of {smell} lingers here.",
  "An {feeling} sensation pervades the area.",
  "{visual} catches the eye at every turn.",
];

const ITEM_SUMMARY_TEMPLATES = [
  "A {adjective} {item_type} bearing marks of {history}.",
  "Once wielded by {wielder}, this {item_type} {property}.",
  "This {adjective} {item_type} was forged in {origin} for {purpose}.",
  "{legend} speaks of this {item_type}'s {power}.",
  "A {item_type} of {quality} craftsmanship, with {feature}.",
  "Hidden for {time}, this {item_type} emerges bearing {trait}.",
  "Crafted by {creator}, this {item_type} {effect}.",
  "A {adjective} {item_type} that {quirk}.",
];

const ITEM_ORIGIN_TEMPLATES = [
  "Forged in {location} by {craftsman}, during {event}.",
  "Discovered in {ruin}, bearing the mark of {faction}.",
  "Created through {method}, this item carries {curse_blessing}.",
  "Passed down through {lineage}, gaining {property} over generations.",
  "Recovered from {battlefield}, still bearing {mark}.",
];

const CREATURE_SUMMARY_TEMPLATES = [
  "A {adjective} {creature_type} that haunts {habitat}.",
  "Known to {behavior}, this {creature_type} is feared for {reason}.",
  "Once {origin}, now a {adjective} {creature_type} seeking {goal}.",
  "This {size} {creature_type} preys upon {prey} in {habitat}.",
  "Legends warn of this {creature_type}'s {ability}.",
  "A {adjective} {creature_type} drawn to {attraction}.",
  "Native to {habitat}, this {creature_type} {behavior}.",
  "The {adjective} {creature_type} guards {treasure} with {dedication}.",
];

const CREATURE_BEHAVIOR_TEMPLATES = [
  "Hunts primarily at {time}, using {tactic} to catch prey.",
  "Fiercely territorial, attacking any who {transgression}.",
  "Surprisingly {trait}, often {unexpected_behavior} rather than attacking.",
  "Communicates through {method}, coordinating with its {group}.",
  "Drawn to {attraction}, becoming {reaction} in its presence.",
];

const MOTIVATIONS = [
  "seeks revenge for a past wrong",
  "hunts for a lost treasure",
  "protects a dangerous secret",
  "pursues forbidden knowledge",
  "escapes a haunted past",
  "searches for a missing loved one",
  "rebuilds after great loss",
  "atones for past sins",
  "rises from humble origins",
  "serves a hidden master",
];

const COMPLICATIONS = [
  "time is running out",
  "a rival faction interferes",
  "the truth is not what it seems",
  "an ally may betray them",
  "the reward has a dark price",
  "success creates new enemies",
  "the target is sympathetic",
  "moral lines must be crossed",
  "the mission changes mid-way",
  "unexpected allies complicate matters",
];

const POSITIVE_TRAITS = [
  "loyal", "brave", "honest", "generous", "patient", "wise",
  "determined", "compassionate", "reliable", "resourceful",
];

const NEGATIVE_TRAITS = [
  "suspicious", "greedy", "secretive", "paranoid", "bitter",
  "cynical", "manipulative", "vengeful", "reckless", "prideful",
];

const NEUTRAL_TRAITS = [
  "quiet", "observant", "pragmatic", "cautious", "curious",
  "distant", "formal", "blunt", "calculating", "reserved",
];

const templateHistory: Map<string, number[]> = new Map();
const HISTORY_LENGTH = 3;

function selectTemplate(templates: string[], category: string): string {
  const history = templateHistory.get(category) || [];
  
  const availableIndices = templates
    .map((_, i) => i)
    .filter(i => !history.includes(i));
  
  const indexPool = availableIndices.length > 0 ? availableIndices : templates.map((_, i) => i);
  const selectedIndex = indexPool[Math.floor(Math.random() * indexPool.length)];
  
  history.push(selectedIndex);
  if (history.length > HISTORY_LENGTH) {
    history.shift();
  }
  templateHistory.set(category, history);
  
  return templates[selectedIndex];
}

function fillPlaceholders(template: string, context: Record<string, string | string[]>): string {
  let result = template;
  
  for (const [key, value] of Object.entries(context)) {
    const placeholder = `{${key}}`;
    if (result.includes(placeholder)) {
      const replacement = Array.isArray(value) ? pickRandom(value) || '' : value;
      result = result.replace(placeholder, replacement);
    }
  }
  
  result = result.replace(/\{[^}]+\}/g, '');
  
  return result.trim();
}

export function generateNPCSummary(ctx: TemplateContext): string {
  const template = selectTemplate(NPC_SUMMARY_TEMPLATES, 'npc_summary');
  const toneAdj = getToneAdjectives(ctx.tone, 2);
  
  return fillPlaceholders(template, {
    adjective: pickRandom([...ctx.adjectives, ...toneAdj]) || 'notable',
    role: pickRandom(ctx.roles) || 'stranger',
    past_role: pickRandom(ctx.roles) || 'traveler',
    location: pickRandom(ctx.locations) || 'distant lands',
    motivation: pickRandom(MOTIVATIONS) || 'seeks their fortune',
    reputation: pickRandom([...toneAdj, 'their skill', 'their past']) || 'their deeds',
    secret: pickRandom(['a dark past', 'a hidden agenda', 'a painful secret']) || 'something',
    goal: pickRandom(['fortune', 'power', 'knowledge', 'redemption']) || 'something',
    hardship: pickRandom(['war', 'loss', 'betrayal', 'hardship']) || 'much',
    trait: pickRandom([...POSITIVE_TRAITS, ...NEUTRAL_TRAITS]) || 'capable',
    activity: pickRandom(['trading', 'fighting', 'scheming', 'surviving']) || 'living',
  });
}

export function generateNPCPersonality(ctx: TemplateContext): string {
  const template = selectTemplate(NPC_PERSONALITY_TEMPLATES, 'npc_personality');
  
  return fillPlaceholders(template, {
    trait1: pickRandom(NEUTRAL_TRAITS) || 'reserved',
    trait2: pickRandom([...POSITIVE_TRAITS, ...NEGATIVE_TRAITS]) || 'complex',
    situation: pickRandom(['stressed', 'provoked', 'trusted', 'alone']) || 'pushed',
  });
}

export function generateNPCAppearance(ctx: TemplateContext): string {
  const template = selectTemplate(NPC_APPEARANCE_TEMPLATES, 'npc_appearance');
  const biomeAdj = pickRandom(ctx.biomeDescriptors) || 'worn';
  
  return fillPlaceholders(template, {
    clothing: pickRandom([`${biomeAdj} traveling clothes`, 'simple garb', 'weathered attire']) || 'plain clothes',
    mark: pickRandom(['a scar', 'a tattoo', 'a distinctive mark']) || 'a notable feature',
    event: pickRandom(['battle', 'accident', 'ritual']) || 'their past',
    build: pickRandom(['Lean', 'Sturdy', 'Wiry', 'Broad']) || 'Average',
    feature: pickRandom(['sharp eyes', 'calloused hands', 'a weathered face']) || 'keen eyes',
    accessory: pickRandom(['a worn pendant', 'a distinctive weapon', 'a well-used tool']) || 'an item',
    past: pickRandom(['hard labor', 'combat', 'difficult times']) || 'experience',
  });
}

export function generateQuestSummary(ctx: TemplateContext): string {
  const template = selectTemplate(QUEST_SUMMARY_TEMPLATES, 'quest_summary');
  
  return fillPlaceholders(template, {
    objective: pickRandom(['retrieve the artifact', 'rescue the captive', 'stop the ritual', 'find the truth']) || 'complete the mission',
    deadline: pickRandom(['the next full moon', 'dawn', 'the ritual is complete', 'it\'s too late']) || 'time runs out',
    stakes: pickRandom(['all will be lost', 'innocent lives hang in the balance', 'the enemy wins']) || 'consequences follow',
    npc_type: pickRandom(ctx.roles) || 'stranger',
    complication: pickRandom(COMPLICATIONS) || 'things get complicated',
    rumor: pickRandom(ctx.hooks) || 'strange happenings',
    event: pickRandom(['disaster strikes', 'word arrives', 'the enemy moves']) || 'something changes',
    threat: pickRandom(['disaster', 'invasion', 'collapse']) || 'the threat',
    faction: pickRandom(['The Guild', 'The Order', 'Local authorities']) || 'A faction',
    rival_faction: pickRandom(['their rivals', 'the enemy', 'dark forces']) || 'others',
    relationship: pickRandom(['friend', 'ally', 'mentor']) || 'contact',
    goal: pickRandom(['save them', 'find it', 'stop this']) || 'succeed',
  });
}

export function generateQuestHook(ctx: TemplateContext): string {
  const template = selectTemplate(QUEST_HOOK_TEMPLATES, 'quest_hook');
  
  return fillPlaceholders(template, {
    npc_type: pickRandom(ctx.roles) || 'stranger',
    task: pickRandom(['investigate', 'retrieve', 'escort', 'hunt']) || 'help',
    phenomenon: pickRandom(['lights', 'sounds', 'disappearances', 'sightings']) || 'events',
    location: pickRandom(ctx.locations) || 'the area',
    secret: pickRandom(ctx.hooks) || 'hidden knowledge',
    authority: pickRandom(['mayor', 'sheriff', 'lord', 'guild master']) || 'authority',
    target: pickRandom(['a dangerous criminal', 'a monster', 'missing persons']) || 'the target',
    treasure: pickRandom(['great wealth', 'a powerful artifact', 'lost knowledge']) || 'treasure',
    crime: pickRandom(['stealing', 'kidnapping', 'sabotaging', 'threatening']) || 'causing trouble',
    faction: pickRandom(['A secretive organization', 'Noble agents', 'Merchant guilds']) || 'Someone',
    creature: pickRandom(['monster', 'beast', 'creature']) || 'creature',
    clue: pickRandom(['something bigger', 'a pattern', 'a mastermind']) || 'more',
  });
}

export function generateEncounterSummary(ctx: TemplateContext): string {
  const template = selectTemplate(ENCOUNTER_SUMMARY_TEMPLATES, 'encounter_summary');
  const biomeAdj = pickRandom(ctx.biomeDescriptors) || 'dangerous';
  
  return fillPlaceholders(template, {
    situation: pickRandom(['an ambush', 'a standoff', 'a pursuit', 'a confrontation']) || 'danger',
    foes: pickRandom(['hostile forces', 'dangerous creatures', 'enemy agents']) || 'enemies',
    activity: pickRandom(['preparing an ambush', 'guarding something', 'hunting', 'performing a ritual']) || 'waiting',
    environment: pickRandom([`the ${biomeAdj} terrain`, 'treacherous ground', 'hostile territory']) || 'the area',
    stakes: pickRandom(['survival', 'the mission', 'innocent lives']) || 'the party',
    decoy: pickRandom(['a safe haven', 'an abandoned camp', 'easy pickings']) || 'safety',
    reality: pickRandom(['a deadly trap', 'enemy territory', 'something worse']) || 'danger',
    trap: pickRandom(['an ambush', 'traps', 'a cunning plan']) || 'a surprise',
    disturbance: pickRandom(['commotion', 'sound', 'movement', 'light']) || 'disturbance',
    event: pickRandom(['a crime', 'destruction', 'a ritual', 'an atrocity']) || 'something terrible',
    hazard: pickRandom(['environmental dangers', 'time pressure', 'dwindling resources']) || 'other dangers',
    deal: pickRandom(['truce', 'bargain', 'alliance']) || 'offer',
    secret_goal: pickRandom(['betrayal', 'manipulation', 'exploitation']) || 'something else',
  });
}

export function generateLocationSummary(ctx: TemplateContext): string {
  const template = selectTemplate(LOCATION_SUMMARY_TEMPLATES, 'location_summary');
  const biomeAdj = pickRandom(ctx.biomeDescriptors) || 'notable';
  const toneAdj = getToneAdjectives(ctx.tone, 1)[0] || 'distinctive';
  
  return fillPlaceholders(template, {
    adjective: pickRandom([biomeAdj, toneAdj, ...ctx.adjectives]) || 'remarkable',
    place_type: pickRandom(['structure', 'clearing', 'ruin', 'settlement', 'landmark']) || 'place',
    history: pickRandom(['great events unfolded', 'tragedy struck', 'legends were born']) || 'history was made',
    past_purpose: pickRandom(['a fortress', 'a sanctuary', 'a center of trade']) || 'something else',
    current_state: pickRandom(['lies abandoned', 'serves darker purposes', 'shelters refugees']) || 'stands quiet',
    feature: pickRandom(['its strange architecture', 'the treasures within', 'the dangers present']) || 'its mysteries',
    atmosphere: pickRandom(['An eerie silence', 'A sense of watchfulness', 'Strange energy']) || 'Something',
    event: pickRandom(['a great battle', 'a dark ritual', 'an ancient pact']) || 'something significant',
    secret: pickRandom(['forgotten treasure', 'dark secrets', 'hidden dangers']) || 'secrets',
    reputation: pickRandom(['strange occurrences', 'valuable resources', 'deadly dangers']) || 'mysteries',
    builders: pickRandom(['ancients', 'forgotten hands', 'lost civilizations']) || 'unknown builders',
  });
}

export function generateLocationAtmosphere(ctx: TemplateContext): string {
  const template = selectTemplate(LOCATION_ATMOSPHERE_TEMPLATES, 'location_atmosphere');
  const biomeAdj = pickRandom(ctx.biomeDescriptors) || 'strange';
  
  return fillPlaceholders(template, {
    sense: pickRandom(['hangs heavy', 'crackles', 'feels thick', 'seems charged']) || 'feels different',
    quality: pickRandom([`${biomeAdj} energy`, 'tension', 'anticipation', 'dread']) || 'something',
    light: pickRandom(['Dim light', 'Pale rays', 'Flickering illumination', 'Harsh glare']) || 'Light',
    shadows: pickRandom(['long shadows', 'dancing patterns', 'deep darkness']) || 'shadows',
    ambient_noise: pickRandom(['dripping water', 'distant echoes', 'wind', 'creatures']) || 'sounds',
    direction: pickRandom(['from all around', 'from the depths', 'through the space']) || 'everywhere',
    smell: pickRandom(['dampness', 'decay', 'smoke', 'something unknown']) || 'something',
    feeling: pickRandom(['unsettling', 'oppressive', 'electric', 'heavy']) || 'strange',
    visual: pickRandom([`${biomeAdj} formations`, 'Strange markings', 'Unusual architecture']) || 'Details',
  });
}

export function generateItemSummary(ctx: TemplateContext): string {
  const template = selectTemplate(ITEM_SUMMARY_TEMPLATES, 'item_summary');
  const toneAdj = getToneAdjectives(ctx.tone, 2);
  
  return fillPlaceholders(template, {
    adjective: pickRandom([...ctx.adjectives, ...toneAdj]) || 'remarkable',
    item_type: pickRandom(['weapon', 'artifact', 'tool', 'trinket', 'relic']) || 'item',
    history: pickRandom(['ancient battles', 'forgotten rituals', 'a legendary wielder']) || 'the past',
    wielder: pickRandom(['a legendary hero', 'a fallen king', 'an ancient order']) || 'someone great',
    property: pickRandom(['still hums with power', 'bears mysterious inscriptions', 'glows faintly']) || 'has power',
    origin: pickRandom(['the heart of a volcano', 'a forgotten temple', 'the depths of the sea']) || 'distant lands',
    purpose: pickRandom(['war', 'protection', 'ritual', 'a sacred duty']) || 'a purpose',
    legend: pickRandom(['Ancient lore', 'Tavern tales', 'Scholarly texts']) || 'Legend',
    power: pickRandom(['hidden potential', 'terrible curse', 'untapped magic']) || 'mysteries',
    quality: pickRandom(['masterwork', 'exquisite', 'ancient', 'unusual']) || 'fine',
    feature: pickRandom(['strange markings', 'an unusual material', 'a faint glow']) || 'details',
    time: pickRandom(['centuries', 'ages', 'generations']) || 'years',
    trait: pickRandom(['strange properties', 'accumulated power', 'a dark history']) || 'secrets',
    creator: pickRandom(['master artificers', 'ancient mages', 'divine hands']) || 'skilled hands',
    effect: pickRandom(['pulses with energy', 'whispers to its bearer', 'changes over time']) || 'has properties',
    quirk: pickRandom(['seems to have a mind of its own', 'grows warm near danger', 'hums quietly']) || 'is unusual',
  });
}

export function generateItemOrigin(ctx: TemplateContext): string {
  const template = selectTemplate(ITEM_ORIGIN_TEMPLATES, 'item_origin');
  
  return fillPlaceholders(template, {
    location: pickRandom(ctx.locations) || 'a distant forge',
    craftsman: pickRandom(['master smiths', 'ancient mages', 'divine servants']) || 'skilled hands',
    event: pickRandom(['a great war', 'an age of magic', 'a time of darkness']) || 'times past',
    ruin: pickRandom(['forgotten tombs', 'sunken temples', 'ancient battlefields']) || 'ruins',
    faction: pickRandom(['a lost civilization', 'a secret order', 'fallen gods']) || 'the ancients',
    method: pickRandom(['forbidden magic', 'divine blessing', 'blood sacrifice']) || 'unknown means',
    curse_blessing: pickRandom(['a curse', 'a blessing', 'both gift and burden']) || 'power',
    lineage: pickRandom(['noble bloodlines', 'sacred orders', 'legendary families']) || 'generations',
    property: pickRandom(['wisdom', 'power', 'a hunger']) || 'something',
    battlefield: pickRandom(['legendary conflicts', 'forgotten wars', 'cosmic struggles']) || 'battles',
    mark: pickRandom(['scars of battle', 'traces of magic', 'bloodstains']) || 'marks',
  });
}

export function generateCreatureSummary(ctx: TemplateContext): string {
  const template = selectTemplate(CREATURE_SUMMARY_TEMPLATES, 'creature_summary');
  const biomeAdj = pickRandom(ctx.biomeDescriptors) || 'strange';
  const toneAdj = getToneAdjectives(ctx.tone, 2);
  
  return fillPlaceholders(template, {
    adjective: pickRandom([biomeAdj, ...toneAdj, ...ctx.adjectives]) || 'fearsome',
    creature_type: pickRandom(['beast', 'predator', 'horror', 'aberration']) || 'creature',
    habitat: pickRandom(ctx.locations) || 'wild places',
    behavior: pickRandom(['stalk the unwary', 'lurk in shadow', 'hunt in packs']) || 'hunt',
    reason: pickRandom(['its deadly strikes', 'its cunning', 'its relentless pursuit']) || 'its power',
    origin: pickRandom(['a natural predator', 'a cursed being', 'an experiment']) || 'something else',
    goal: pickRandom(['prey', 'territory', 'ancient vengeance']) || 'something',
    size: pickRandom(['massive', 'lithe', 'hulking', 'deceptively small']) || 'formidable',
    prey: pickRandom(['travelers', 'livestock', 'anything living']) || 'victims',
    ability: pickRandom(['venomous bite', 'supernatural speed', 'deadly gaze']) || 'power',
    attraction: pickRandom(['blood', 'magic', 'fear', 'gold']) || 'something',
    treasure: pickRandom(['its lair', 'ancient secrets', 'accumulated wealth']) || 'its domain',
    dedication: pickRandom(['fierce loyalty', 'mindless aggression', 'patient cunning']) || 'determination',
  });
}

export function generateCreatureBehavior(ctx: TemplateContext): string {
  const template = selectTemplate(CREATURE_BEHAVIOR_TEMPLATES, 'creature_behavior');
  
  return fillPlaceholders(template, {
    time: pickRandom(['night', 'dawn', 'dusk', 'when prey is near']) || 'opportune moments',
    tactic: pickRandom(['ambush', 'pack tactics', 'overwhelming force', 'stealth']) || 'cunning',
    transgression: pickRandom(['enter its domain', 'threaten its young', 'disturb its rest']) || 'trespass',
    trait: pickRandom(['intelligent', 'cautious', 'curious']) || 'cunning',
    unexpected_behavior: pickRandom(['observing', 'fleeing', 'communicating']) || 'something unexpected',
    method: pickRandom(['eerie calls', 'scent marks', 'subtle signals']) || 'unknown means',
    group: pickRandom(['pack', 'swarm', 'colony', 'mates']) || 'kind',
    attraction: pickRandom(['certain sounds', 'specific scents', 'magical energy']) || 'stimuli',
    reaction: pickRandom(['aggressive', 'frenzied', 'docile', 'curious']) || 'changed',
  });
}

export function buildTemplateContext(
  tone: ToneType,
  adjectives: string[],
  roles: string[],
  locations: string[],
  hooks: string[],
  biomeDescriptors: string[],
  keywords: string[]
): TemplateContext {
  return {
    tone,
    adjectives: adjectives.length > 0 ? adjectives : getToneAdjectives(tone, 4),
    roles: roles.length > 0 ? roles : ['traveler', 'local', 'stranger'],
    locations: locations.length > 0 ? locations : ['distant lands', 'nearby regions'],
    motivations: MOTIVATIONS,
    complications: COMPLICATIONS,
    hooks: hooks.length > 0 ? hooks : ['strange happenings', 'rumors of danger'],
    biomeDescriptors: biomeDescriptors.length > 0 ? biomeDescriptors : ['weathered', 'notable'],
    keywords: keywords,
  };
}
