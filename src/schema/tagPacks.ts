// TAG PACKS registry for GMG Genre Engine.
// Tag Packs provide flavor elements for NPCs, creatures, items, locations, quests, and events.

import { TagPack } from "./gmgGenreEngine";
import { getCustomTagPacksAsTagPacks, type TagPackLike } from "../engine/dynamicTagPackAdapter";

export const STATIC_TAG_PACKS: TagPack[] = [
  {
    id: "ELDRITCH_CORRUPTION",
    displayName: "Eldritch Corruption",
    description: "Otherworldly taint seeps into reality. Things that should not be whisper at the edge of perception, and exposure leaves marks on body and soul.",
    tags: {
      npcTraits: ["speaks in half-finished prophecies", "avoids mirrors obsessively", "eyes that see too far", "mutters to invisible companions", "skin marked with impossible patterns", "flinches at certain sounds only they hear", "refuses to discuss their dreams", "counts everything compulsively", "cannot cross running water", "speaks dead languages in their sleep"],
      creatureTraits: ["eyes that never blink", "flesh that writhes beneath the surface", "casts no shadow despite standing in light", "multiple mouths speaking in unison", "limbs that bend in wrong directions", "form that shifts when not directly observed", "leaves oily residue where it walks", "produces sounds from no visible source", "translucent skin revealing strange organs", "exists partially in another dimension"],
      itemFlavors: ["tome bound in unknown leather", "lantern burning with violet flame", "compass pointing toward nothing mappable", "mirror showing a room that doesn't exist", "ink that writes by itself", "stone that feels like frozen screaming", "blade that whispers when drawn", "amulet warm even in freezing cold", "pages that rewrite overnight", "vessel containing impossible geometry"],
      locationFlavors: ["shoreline where the tide whispers names", "library where books rearrange themselves", "tower with more windows inside than outside", "garden where flowers turn to watch", "well that echoes before anything is dropped", "room that's larger than the building containing it", "crossroads where three paths become four", "temple to a god no scripture names", "forest where the trees lean in to listen", "basement that extends deeper than the building's age"],
      questHooks: ["villagers dream of the same impossible city", "a child draws things that haven't happened yet", "the scholar who opened the wrong book hasn't slept in weeks", "stars have appeared that don't match any chart", "fishermen are pulling up things that aren't fish", "the cult isn't summoning something—they're keeping it asleep", "someone is collecting shadows from the dying", "the new well water grants visions no one wants", "paintings across the region are changing simultaneously", "the language in the ruins is spreading to speakers"],
      events: ["a distant bell rings though no tower stands", "all mirrors in town crack at midnight", "birds fly in patterns that spell words", "the moon rose in the wrong quadrant", "everyone woke at the same moment from the same nightmare", "candles throughout the district burn green tonight", "the river flowed backward for an hour", "something vast passed overhead, blotting the stars", "all the cats in town stare at the same empty corner", "writing appeared on walls in languages no one speaks"],
      adjectives: ["unwholesome", "warped", "impossible", "non-euclidean", "gibbering", "squamous", "blasphemous", "antediluvian", "cyclopean", "nameless"]
    }
  },
  {
    id: "RUINED_LANDS",
    displayName: "Ruined Lands",
    description: "Civilization has crumbled, leaving behind decaying monuments and dangerous wastelands. Nature reclaims what was built, and scavengers pick through the bones of empire.",
    tags: {
      npcTraits: ["bears scars from the old war", "hoards pre-collapse artifacts obsessively", "remembers the world before", "distrusts anything mechanical", "speaks of cities that no longer exist", "wears clothing patched from a dozen sources", "trades in information about safe routes", "lost family to the collapse", "knows the old traditions", "carries a worthless currency as a memento"],
      creatureTraits: ["adapted to toxic environments", "nests in abandoned machinery", "covered in dust and ash", "hunts among the ruins", "territorial about collapsed structures", "scarred by old weapons", "evolved camouflage for urban decay", "feeds on refuse and carrion", "luminescent from exposure to strange energies", "travels in packs through dead cities"],
      itemFlavors: ["dented canteen that once belonged to a soldier", "map marked with crossed-out settlements", "tool repurposed from broken machinery", "faded photograph of a place now gone", "salvaged gear held together with wire", "pre-collapse currency used as jewelry", "manual for technology no one can replicate", "ration tin from a defunct army", "keycard to a door that no longer exists", "worn boots with many miles left"],
      locationFlavors: ["overgrown highway leading nowhere", "shopping plaza now serving as a fortress", "rusted monuments to forgotten leaders", "craters where neighborhoods once stood", "bunker sealed since the event", "dam holding back poisoned waters", "factory reclaimed by vegetation", "hospital picked clean of supplies", "amusement park frozen in decay", "cemetery where the old dead outnumber the new"],
      questHooks: ["a working vehicle was spotted heading east", "the sealed vault might contain seeds that still grow", "someone is reactivating the old broadcast towers", "a trader claims to know where clean water still flows", "the warlord demands tribute from the last settlement", "children have vanished into the subway tunnels", "a pre-collapse database might reveal what happened", "medicine exists, but it's in the quarantine zone", "the new religion worships the machines that failed us", "something is living in the power plant"],
      events: ["aftershocks collapsed another building overnight", "a supply caravan failed to arrive", "raiders were spotted on the horizon", "the water supply tested positive for contamination", "an ancient siren began wailing with no explanation", "a structure fell, revealing hidden chambers below", "storms kicked up the toxic dust again", "lights flickered in the dead city last night", "a broadcast crackled through on old frequencies", "the last working generator finally died"],
      adjectives: ["blasted", "decayed", "abandoned", "desolate", "crumbling", "irradiated", "overgrown", "skeletal", "salvaged", "forgotten"]
    }
  },
  {
    id: "DOOM_PROPHECIES",
    displayName: "Doom Prophecies",
    description: "The end approaches, foretold in ancient texts and fevered visions. Every omen points toward catastrophe, and those who know can only watch the signs accumulate.",
    tags: {
      npcTraits: ["constantly references the countdown", "marked by the prophecy from birth", "chosen to witness the end", "obsessively interprets signs", "gave up hope years ago", "secretly trying to hasten the doom", "desperately seeking a way to avert fate", "speaks as if already dead", "scarred by a vision of the end", "calm acceptance of what's coming"],
      creatureTraits: ["heralds the coming catastrophe", "behavior changed since the signs began", "attracted to sites of future destruction", "cries sound like warnings", "flees areas before disaster strikes", "born deformed as an omen", "migrations follow prophetic patterns", "dies when its purpose is fulfilled", "immune to what will destroy others", "carries the taint of future death"],
      itemFlavors: ["scroll describing the final days", "calendar counting down to nothing", "blade destined to kill or save", "seal that must never be broken", "artifact from a previous ending", "crystal showing visions of destruction", "coin that lands on edge at significant moments", "book where the last pages are blank", "clock that runs at the wrong speed", "key to something that shouldn't be opened"],
      locationFlavors: ["temple where prophets receive visions", "convergence point of ley lines", "site where the first sign appeared", "vault built to survive what's coming", "mountain where the final battle will occur", "lake that reflects a different sky", "graveyard with empty tombs waiting", "tower built to witness the end", "cave where time flows differently", "crossroads where all doomed paths meet"],
      questHooks: ["the third sign of seven has manifested", "the child of prophecy has been born or has vanished", "one of the seals has been broken early", "a cult believes they can control the outcome", "the interpreter of the prophecy has been murdered", "someone claims to have survived a previous cycle", "the artifact that could stop this was destroyed centuries ago", "two prophecies contradict each other", "the hero destined to save us refuses their fate", "the prophecy's language has been mistranslated for generations"],
      events: ["the stars aligned as the texts predicted", "the beast described in chapter seven was sighted", "birth rates have dropped exactly as foretold", "crops failed in the pattern mentioned by seers", "the sacred flame flickered for the first time", "a prophet woke from death to deliver one final word", "the moon showed the wrong face", "children throughout the region spoke in unison", "the ancient tree at the world's heart began to rot", "time itself seemed to stutter for a moment"],
      adjectives: ["inevitable", "foreordained", "apocalyptic", "terminal", "prophetic", "eschatological", "predetermined", "cataclysmic", "fateful", "inescapable"]
    }
  },
  {
    id: "MUTATION_SIGNS",
    displayName: "Mutation Signs",
    description: "Bodies twist and change in unnatural ways. Whether from magic, radiation, or stranger sources, flesh becomes unreliable and evolution accelerates horribly.",
    tags: {
      npcTraits: ["hides changes beneath heavy clothing", "mutation grants unwanted abilities", "seeks a cure obsessively", "embraces the transformation", "shunned by those who knew them before", "changes worsen under stress", "remembers what they used to be", "mutation affects their mind as well", "fears what they're becoming", "mutation is contagious through touch"],
      creatureTraits: ["asymmetrical body structure", "extra appendages that serve no purpose", "fused with another organism", "bioluminescent patches", "exudes strange chemicals", "organs visible through translucent skin", "rapid regeneration of misshapen tissue", "adapts to threats within minutes", "unstable form that shifts randomly", "carries parasites as part of its biology"],
      itemFlavors: ["syringe containing unstable mutagen", "preserved specimen of something impossible", "treatment that slows the change", "catalyst that accelerates transformation", "scanner detecting mutation levels", "clothing designed to accommodate changes", "suppressant with terrible side effects", "documentation of mutation progression", "sample of pure, unmutated tissue", "tool for amputating unwanted growths"],
      locationFlavors: ["laboratory where the changes began", "quarantine zone for the transformed", "settlement where mutation is normal", "wilderness where everything has changed", "clinic offering dangerous treatments", "shrine where the mutated worship", "breeding ground for new forms", "clean zone aggressively maintained", "dump where failed experiments were discarded", "garden of living impossibilities"],
      questHooks: ["the mutation is spreading faster than predicted", "someone claims to have reversed the change completely", "the source of mutation has been located", "a mutant messiah is gathering followers", "the pure are planning to eliminate the changed", "a stable mutation offers valuable abilities", "children are being born already transformed", "the mutation grants immunity to a worse threat", "someone is deliberately spreading the condition", "an ancient text describes this exact phenomenon"],
      events: ["another villager showed the first signs today", "the quarantine wall was breached", "a previously stable mutation became aggressive", "the cure trials failed again", "a new form of mutation was documented", "the mutant enclave made contact", "clean water tested positive for mutagens", "someone achieved a controlled transformation", "the mutation spread to livestock", "a mutant demonstrated impossible abilities publicly"],
      adjectives: ["twisted", "transformed", "aberrant", "mutated", "unstable", "evolved", "corrupted", "hybrid", "chimeric", "deviant"]
    }
  },
  {
    id: "MAGIC_GLORY",
    displayName: "Magic Glory",
    description: "Wonder and power suffuse the world. Magic is visible, magnificent, and celebrated. Spellcasters are respected, enchantments are common, and the impossible happens daily.",
    tags: {
      npcTraits: ["crackling with visible magical energy", "speaks with magically resonant voice", "floating a few inches above ground", "eyes glow when emotional", "hair moves in an unseen wind", "leaves magical residue when touching things", "accompanied by summoned familiar", "aging reversed by magical means", "marked by a famous magical institution", "speaks casually of reality-bending feats"],
      creatureTraits: ["made of pure magical energy", "breathes elemental forces", "feathers shimmer with enchantment", "exists partially in the ethereal", "generates magical fields passively", "feeds on ambient magic", "leaves flowers where it walks", "visible only to the magically attuned", "bonded telepathically to a mage", "transforms nearby reality subtly"],
      itemFlavors: ["staff crowned with perpetual starlight", "robes woven from solidified moonbeams", "ring containing a bound elemental", "tome whose pages turn themselves", "blade that sings in combat", "cloak that billows dramatically on command", "amulet linking to another plane", "orb showing glimpses of elsewhere", "boots leaving trails of sparkles", "crown conferring magical authority"],
      locationFlavors: ["academy where spires defy gravity", "marketplace selling bottled spells", "fountain granting minor wishes", "forest where the trees speak poetry", "city protected by visible magical barriers", "tower reaching into other dimensions", "garden where seasons change by section", "arena for spectacular magical duels", "temple where prayers manifest visibly", "bridge made entirely of light"],
      questHooks: ["the archmage's familiar has gone missing", "a new spell threatens to destabilize magic itself", "the tournament of sorcerers needs champions", "someone is stealing magical abilities", "an enchantment protecting the kingdom is fading", "a child manifested unprecedented power", "the magical academy is accepting applications", "a legendary artifact has surfaced", "the ley lines are shifting", "someone claims to have discovered a new school of magic"],
      events: ["the aurora manifestation lit up the sky", "a spontaneous enchantment blessed the harvest", "two archmages dueled above the city", "a magical creature was born in the town square", "the protective wards pulsed with renewed strength", "a portal opened briefly to somewhere beautiful", "all flowers in the district bloomed at once", "the wizard's festival parade began", "a new constellation appeared in magical fire", "music could be heard from the enchanted stones"],
      adjectives: ["luminous", "enchanted", "magnificent", "arcane", "resplendent", "mystical", "radiant", "spellbound", "wondrous", "ethereal"]
    }
  },
  {
    id: "CLASSIC_QUESTS",
    displayName: "Classic Quests",
    description: "Time-honored adventures await: rescue the prisoner, slay the dragon, find the treasure. Heroes are needed, and glory can be won by those bold enough to seek it.",
    tags: {
      npcTraits: ["offers rewards for brave deeds", "needs rescuing from captivity", "guards the treasure jealously", "knows the location of danger", "seeks companions for an expedition", "provides the crucial clue", "tests the hero's worthiness", "holds a piece of the puzzle", "waits at the journey's end", "witnessed what happened long ago"],
      creatureTraits: ["guards its lair fiercely", "can only be harmed by special means", "leaves obvious tracks to follow", "collects shiny treasures", "terrorizes nearby settlements", "ancient and legendary", "has a weakness to exploit", "intelligent enough to bargain", "part of local folklore", "the last of its kind"],
      itemFlavors: ["sword destined for a hero's hand", "map marked with X", "key to the sealed chamber", "artifact of the old kings", "cure for the spreading curse", "gem said to grant one wish", "shield bearing a noble crest", "horn that summons allies", "crown of the rightful ruler", "chalice offering eternal youth"],
      locationFlavors: ["tower where the heir is imprisoned", "cave beneath the haunted mountain", "castle overrun by evil forces", "temple containing the sacred artifact", "forest hiding the outlaw camp", "bridge guarded by an ancient riddler", "ruins where treasure lies buried", "throne room awaiting its rightful king", "arena where champions are tested", "crossroads where quests begin"],
      questHooks: ["the princess has been taken to the dark fortress", "the dragon demands tribute or destruction", "the sword must be reforged from three pieces", "only the chosen one can enter the sanctuary", "the villain seeks the same artifact", "the deadline approaches and hope fades", "a curse can only be broken by a specific deed", "the rightful heir must be found and restored", "the ancient evil stirs once more", "the trials must be completed to prove worthiness"],
      events: ["the call for heroes went out across the land", "the dragon was spotted circling the mountains", "the villain's forces marched on the kingdom", "the artifact's location was revealed in a vision", "a champion fell, and a replacement is needed", "the tournament to select the quest party begins", "the wise sage finally agreed to help", "the sealed door opened for the first time in centuries", "the prophecy's conditions were finally met", "the heir's birthmark was discovered"],
      adjectives: ["legendary", "fabled", "heroic", "epic", "storied", "destined", "noble", "honored", "valiant", "triumphant"]
    }
  },
  {
    id: "HIDDEN_MAGIC_CITY",
    displayName: "Hidden Magic City",
    description: "Magic exists just beneath the surface of urban life. Hidden shops, secret societies, and supernatural creatures navigate the modern world while staying out of sight.",
    tags: {
      npcTraits: ["maintains a mundane cover identity", "can see through glamours", "runs a shop that moves locations", "enforces the secrecy laws", "slipped through to this world", "born into a magical family", "discovered magic by accident", "hunted by magical authorities", "trades in forbidden knowledge", "protects the boundary between worlds"],
      creatureTraits: ["disguises itself as urban wildlife", "feeds on ambient city emotions", "nests in forgotten architecture", "visible only at twilight", "born from urban legends", "allergic to modern technology", "lives in spaces between spaces", "mimics everyday objects", "trades favors for food", "grows stronger near belief"],
      itemFlavors: ["smartphone enchanted to detect magic", "business card that leads to hidden locations", "subway token for lines that don't exist", "coffee granting temporary abilities", "key that opens any door once", "glasses revealing true forms", "umbrella blocking more than rain", "book that updates itself", "wallet that's never empty", "watch showing magical time zones"],
      locationFlavors: ["bar that only appears on certain nights", "bookshop bigger inside than outside", "apartment building with extra floors", "park that connects to fairy realms", "subway station not on any map", "cafe where supernaturals gather", "office building serving as magical government", "hospital wing for non-human patients", "school teaching forbidden subjects", "warehouse containing impossible things"],
      questHooks: ["something broke the treaty between factions", "a mundane accidentally saw too much", "the hidden community is being exposed", "an artifact was stolen from a secured location", "supernatural creatures are going missing", "someone is selling secrets to the wrong people", "the wards protecting the city are failing", "a new player doesn't follow the old rules", "a prophecy concerns the city's survival", "the gateway to elsewhere has been forced open"],
      events: ["the veil between worlds thinned tonight", "a supernatural battle spilled onto the street", "the secret police conducted a raid", "a new supernatural species arrived in the city", "the old treaty was publicly broken", "mass memory modification was required", "the hidden market changed locations early", "a powerful being walked openly through downtown", "the magical economy fluctuated wildly", "an old family lost their seat on the council"],
      adjectives: ["hidden", "veiled", "secret", "glamoured", "clandestine", "obscured", "warded", "concealed", "masked", "shadowed"]
    }
  },
  {
    id: "SUPERNATURAL_POLITICS",
    displayName: "Supernatural Politics",
    description: "Immortal factions play games of influence spanning centuries. Vampires, fae, and other beings scheme for power, and mortals are pieces on an eternal board.",
    tags: {
      npcTraits: ["represents a powerful faction", "plays all sides against each other", "bound by ancient oaths", "seeking to climb the hierarchy", "holds secrets worth dying for", "owes favors to dangerous parties", "neutral ground personified", "memory stretches back centuries", "exiled from their faction", "secretly working against their apparent allies"],
      creatureTraits: ["serves as messenger between powers", "bound to enforce agreements", "created as a living weapon", "represents a faction's power", "cannot break given word", "ancient beyond mortal understanding", "holds a position in supernatural society", "dangerous when social rules are violated", "acts as enforcer of conventions", "symbolizes a treaty made flesh"],
      itemFlavors: ["sigil ring denoting faction membership", "contract written in blood", "neutral ground marker", "invitation that cannot be refused", "debt marker from a powerful being", "token guaranteeing safe passage", "seal of an ancient agreement", "crown conferring supernatural authority", "chalice of binding oaths", "weapon permitted only for duels"],
      locationFlavors: ["neutral territory for negotiations", "court where immortals hold audience", "embassy of a supernatural nation", "arena for sanctioned conflicts", "vault holding ancient treaties", "throne room of an eternal monarch", "meeting hall for faction leaders", "sanctuary protected by all factions", "border between supernatural territories", "prison for those who broke the rules"],
      questHooks: ["a faction leader was assassinated", "the neutral ground has been violated", "an ancient treaty is about to expire", "a new faction is making power plays", "someone has evidence of a broken oath", "the balance of power is about to shift", "a mortal has become valuable to all factions", "succession is disputed in a major court", "a betrayal centuries in the making is revealed", "the oldest rules are being questioned"],
      events: ["the council convened unexpectedly", "a formal challenge was issued", "the truce ended at midnight", "a new ambassador arrived in the city", "the old guard was replaced", "a debt from centuries ago was called in", "the ranking of houses was revised", "a scandal rocked the court", "alliances shifted overnight", "the exile was permitted to return"],
      adjectives: ["political", "courtly", "diplomatic", "scheming", "ancient", "formal", "treacherous", "sovereign", "influential", "eternal"]
    }
  },
  {
    id: "CURSED_MANORS",
    displayName: "Cursed Manors",
    description: "Dark secrets lurk in ancient estates. Family curses, hidden chambers, and generations of tragedy haunt halls where every portrait hides a story.",
    tags: {
      npcTraits: ["last heir of a cursed bloodline", "servant who knows all the secrets", "family member presumed dead", "obsessed with family history", "marked by the ancestral curse", "trapped in the estate by unseen forces", "investigating the family's dark past", "carrying on sinister traditions", "determined to break the cycle", "unaware of their true heritage"],
      creatureTraits: ["bound to protect the bloodline", "manifestation of family guilt", "trapped in a portrait or mirror", "awakens when heirs return", "guards the family crypt", "born of a broken oath", "hunts those who learn the secret", "was once a family member", "feeds on the curse's power", "only appears on certain dates"],
      itemFlavors: ["key to the sealed wing", "family portrait that ages instead of its subject", "diary revealing terrible truths", "heirloom carrying the original curse", "will with hidden conditions", "music box playing a sinister tune", "ring worn by every firstborn", "letter never meant to be read", "medicine that delays but doesn't cure", "portrait whose eyes follow movement"],
      locationFlavors: ["wing that's been sealed for generations", "nursery that children avoid instinctively", "gallery of ancestors with too-similar faces", "cellar much older than the house", "room where the incident occurred", "balcony where someone fell", "library with one empty shelf", "chapel where the marriage was cursed", "attic containing the family shame", "crypt that won't stay sealed"],
      questHooks: ["the last heir has come of age", "a distant relative arrives with questions", "the sealed room has been opened", "someone is researching the family history", "the curse is spreading beyond the bloodline", "a way to break the curse was discovered", "the thing in the east wing has awakened", "the family lawyer has urgent news", "someone is killing the remaining heirs", "the past refuses to stay buried"],
      events: ["the ancestral clock struck thirteen", "a portrait fell from the wall", "footsteps echo in the sealed wing", "the family crypt was found open", "the groundskeeper disappeared", "bloodstains appeared on the landing", "the mirror showed someone else", "the will's secret codicil was discovered", "the garden statues moved overnight", "lights burned in the abandoned tower"],
      adjectives: ["ancestral", "haunted", "decrepit", "forbidden", "inherited", "mournful", "aristocratic", "tragic", "doomed", "familial"]
    }
  },
  {
    id: "VAMPIRE_LEGENDS",
    displayName: "Vampire Legends",
    description: "The undead walk among the living, seductive and terrible. Blood is currency, immortality is a curse, and the night belongs to those who hunt it.",
    tags: {
      npcTraits: ["ancient vampire hiding in plain sight", "mortal servant seeking immortality", "hunter who lost someone to vampires", "vampire regretting their transformation", "mortal aware of the hidden world", "vampire maintaining a human facade", "blood supplier to the vampire community", "thrall bound by blood", "vampire seeking their sire", "mortal loved by a vampire"],
      creatureTraits: ["burns in direct sunlight", "reflects no image", "strength far beyond their frame", "ancient and aristocratic bearing", "eyes that mesmerize", "fangs extending when hungry", "pale and cold to the touch", "heals wounds in moments", "moves faster than eyes can track", "commands lesser undead"],
      itemFlavors: ["stake carved from sacred wood", "blood preserved in crystal vials", "mirror that reveals true nature", "invitation that permits entry", "garlic braided for protection", "holy symbol that burns the unholy", "collar marking a claimed thrall", "coffin soil from a homeland", "day ring permitting sunlight", "blood contract binding parties"],
      locationFlavors: ["nightclub owned by the eldest", "crypt containing the ancient ones", "blood bank serving a double purpose", "penthouse with blacked-out windows", "underground network for day travel", "neutral ground between vampire factions", "sanctuary for those seeking the cure", "hunting grounds claimed by a master", "theater performing for eternity", "chapel abandoned to the undead"],
      questHooks: ["a new vampire is killing carelessly", "the ancient ones are awakening", "someone is creating vampires without permission", "a cure is rumored to exist", "vampire politics threaten the city", "a hunter has the location of the elders", "a mortal has been promised immortality", "the blood supply has been compromised", "a vampire's past has caught up with them", "the treaty between masters has broken"],
      events: ["a body drained of blood was discovered", "the eldest vampire called a gathering", "a fledgling vampire was destroyed publicly", "the hunters launched a coordinated attack", "a master vampire claimed new territory", "the blood moon rose over the city", "a vampire was seen in daylight", "the mortal authorities got too close", "a prominent vampire disappeared", "the ancient ritual was performed"],
      adjectives: ["nocturnal", "immortal", "seductive", "predatory", "aristocratic", "eternal", "bloodthirsty", "mesmerizing", "damned", "undying"]
    }
  },
  {
    id: "STARRY_VOID",
    displayName: "Starry Void",
    description: "The cosmos holds terrors beyond imagination. Between the stars lurk intelligences that dwarf human understanding, and space itself conceals hostile geometries.",
    tags: {
      npcTraits: ["has seen what waits between stars", "communicates with void entities", "astronomer who discovered something wrong", "survivor of an encounter in deep space", "cultist worshipping cosmic beings", "scientist whose research went too far", "changed by exposure to the void", "carries a piece of elsewhere inside", "obsessed with star charts that don't match reality", "hears signals from impossible distances"],
      creatureTraits: ["exists in dimensions beyond three", "body configured for non-terrestrial gravity", "communicates through light patterns", "feeds on consciousness", "older than this solar system", "geometry hurts to observe", "presence causes madness", "phase-shifts through matter", "spawns through thought alone", "native to the space between spaces"],
      itemFlavors: ["telescope showing stars that aren't there", "recording of signals from nowhere", "material not from any known planet", "map of constellations that don't exist", "device translating alien thought", "sample of void-touched matter", "navigation tool for impossible journeys", "photograph of something in the background", "mineral that exists in four dimensions", "journal describing an impossible expedition"],
      locationFlavors: ["observatory tracking anomalous objects", "crash site of something not human-made", "spot where the sky looks wrong", "facility studying void samples", "temple built to attract attention from above", "laboratory where reality was breached", "bunker hiding from cosmic awareness", "site of mass disappearance", "coordinates that equipment avoids", "threshold to somewhere else"],
      questHooks: ["signals are being received from a dead sector", "the anomaly is growing larger", "something responded to our transmission", "the missing astronauts left a final recording", "cultists have pinpointed a convergence", "the entity wants something in exchange", "the veil is thinner in this location", "our probes captured something impossible", "the alignment happens once in an age", "someone claims to have made contact"],
      events: ["the stars shifted from their expected positions", "mass dreaming of the same cosmic vision", "equipment detected something approaching", "the entity acknowledged our existence", "communications went dark across the region", "the fabric of space rippled visibly", "astronomers witnessed an impossible phenomenon", "something occluded a known star", "the signals formed coherent patterns", "the boundary between here and there weakened"],
      adjectives: ["cosmic", "infinite", "incomprehensible", "stellar", "alien", "vast", "cold", "eternal", "unknowable", "interstellar"]
    }
  },
  {
    id: "CORPORATE_ESPIONAGE",
    displayName: "Corporate Espionage",
    description: "Megacorporations wage shadow wars for market dominance. Spies, saboteurs, and operatives navigate a world where information is the ultimate weapon.",
    tags: {
      npcTraits: ["double agent serving multiple masters", "corporate fixer who gets things done", "burned operative seeking revenge", "executive with dirty secrets", "hacker for hire with no loyalty", "security chief who trusts no one", "whistleblower in protective custody", "industrial spy with a conscience", "handler running multiple assets", "corporate assassin retired but not forgotten"],
      creatureTraits: ["genetically modified for espionage", "AI-driven infiltration drone", "bioengineered tracker", "corporate guard animal with implants", "escaped experiment with valuable data", "semi-autonomous security system", "synthetic operative indistinguishable from human", "nanite swarm for surveillance", "cloned asset with planted memories", "weaponized organism disguised as pet"],
      itemFlavors: ["keycard cloned from executive access", "encrypted drive containing trade secrets", "disguise kit with biometric spoofing", "bug smaller than a fingernail", "jammer blocking all frequencies", "untraceable weapon assembled from components", "forged credentials that pass inspection", "neural interface hiding backdoor access", "poison undetectable by standard tests", "self-destructing message device"],
      locationFlavors: ["executive floor with paranoid security", "server farm holding priceless data", "black site where projects are buried", "safe house known to no organization", "dead drop in a public place", "research lab behind multiple checkpoints", "boardroom where decisions are made", "offshore facility beyond jurisdiction", "front company hiding real operations", "secure communication hub monitoring everything"],
      questHooks: ["a defector has information worth killing for", "the merger will give them too much power", "the prototype must be obtained or destroyed", "someone inside the company wants out", "the CEO's personal files contain evidence", "the rival corp made the first move", "the project they're hiding could change everything", "the whistleblower needs extraction", "someone is selling access to the highest bidder", "the operation was compromised—find the leak"],
      events: ["a corporate tower went dark", "the stock price crashed on leaked information", "a high-profile executive disappeared", "evidence of wrongdoing was released anonymously", "the security team swept for bugs", "a cover company was exposed", "the board made an emergency decision", "black ops were deployed in the city", "encrypted channels detected unusual traffic", "the competition announced what we were developing"],
      adjectives: ["classified", "encrypted", "covert", "clandestine", "proprietary", "confidential", "secure", "operative", "shadow", "black-budget"]
    }
  },
  {
    id: "NEON_STREETS",
    displayName: "Neon Streets",
    description: "Rain-slicked streets reflect holographic advertisements while those on the margins survive through grit and chrome. High tech, low life—welcome to the sprawl.",
    tags: {
      npcTraits: ["chromed up and dangerous", "street dealer with connections", "ganger with a code", "fixer who knows everyone", "burned corpo slumming it", "joygirl with street smarts", "ripper doc in a back alley", "netrunner barely jacked in", "ex-cop working the shadows", "braindance editor selling dreams"],
      creatureTraits: ["cyber-enhanced attack animal", "escaped gene-splice experiment", "feral drone swarm", "weaponized street pet", "synthetic creature with corporate branding", "mutant from the toxic zones", "abandoned security bot gone rogue", "bioengineered vermin infesting the undercity", "predator adapted to urban canyons", "leftover military bioweapon"],
      itemFlavors: ["credstick loaded with dirty eddies", "modded pistol with filed serial", "synth-leather jacket with hidden pockets", "bootleg braindance with questionable content", "smartlinked weapon upgrade", "black-market cybereye", "jamming device blocking surveillance", "dose of combat stims", "fake SIN good enough to fool checkpoints", "mono-wire hidden in fingertip"],
      locationFlavors: ["nightclub thumping with illegal bass", "ramen stall serving the night shift", "coffin hotel stacked twelve high", "combat zone where corps don't go", "black clinic behind a noodle shop", "arcade covering for data haven", "rooftop where runners meet", "abandoned mall claimed by gangs", "underpass market for hot goods", "megabuilding where thousands live and die"],
      questHooks: ["someone stole from the wrong gang", "the package needs to reach the other side of town", "a corpo got grabbed and someone's paying for extraction", "the dealer has info on who ordered the hit", "the AI in the abandoned arcology is offering jobs", "there's a bounty on a burned runner", "the clinic needs supplies from corp territory", "someone wants the local fixer dead", "the new drug is making users violent", "the cops are cracking down and everyone needs to lay low"],
      events: ["neon flickered across the whole district", "a gang war spilled into neutral ground", "the power grid glitched for thirty seconds", "corporate security swept through", "a new synthetic drug hit the streets", "the local boss made a public example", "a runner crew got flatlined mid-job", "the underground market changed location", "acid rain fell heavy tonight", "the net went dark in the sector"],
      adjectives: ["chrome", "neon", "synthetic", "wired", "gritty", "modded", "street-level", "augmented", "underground", "razor-edged"]
    }
  },
  {
    id: "ALIEN_WORLDS",
    displayName: "Alien Worlds",
    description: "Strange planets with unfamiliar ecosystems challenge explorers. What seems beautiful may be deadly, and first contact is always unpredictable.",
    tags: {
      npcTraits: ["xenobiologist cataloging new species", "first contact specialist", "stranded colonist gone native", "alien with unfamiliar motivations", "translator struggling with concepts", "indigenous being observing newcomers", "smuggler dealing in alien goods", "researcher too curious for safety", "diplomat between species", "survivor of alien encounter"],
      creatureTraits: ["breathes different atmosphere", "communicates through color changes", "silicon-based life form", "hive-minded collective intelligence", "moves through phases of matter", "evolved for extreme conditions", "perceives different spectrum", "reproduces through unusual means", "symbiotic with local flora", "native to gas giant clouds"],
      itemFlavors: ["sample container for xenobiological specimens", "universal translator with gaps", "envirosuit for hostile atmospheres", "recording of alien communication", "artifact of unknown purpose", "food synthesizer programmed for alien biology", "scanner detecting non-carbon life", "gift from indigenous species", "seed from alien plant", "tool with no human equivalent"],
      locationFlavors: ["crystalline forest singing with wind", "ocean of liquid methane", "city built by unknown hands", "ecosystem with no photosynthesis", "ruins older than humanity", "impact crater supporting unique life", "floating islands in dense atmosphere", "caves with bioluminescent ecosystems", "desert of magnetic sand", "jungle where every plant is connected"],
      questHooks: ["first contact went badly and needs repair", "a new species may be intelligent", "the colony is disappearing into the wilderness", "something in the ecosystem is killing settlers", "the alien artifact activated", "translation errors caused diplomatic incident", "the indigenous life is adapting to target humans", "quarantine protocols are being challenged", "the planet is changing faster than expected", "something ancient is waking up"],
      events: ["unprecedented aurora filled the alien sky", "the indigenous species began responding to signals", "a new life form was classified", "the ecosystem behaved unexpectedly", "contact was lost with the research station", "alien ruins were discovered beneath the surface", "the translation matrix achieved breakthrough", "local fauna exhibited unfamiliar behavior", "the survey team found something artificial", "atmospheric conditions shifted dramatically"],
      adjectives: ["xenobiological", "extraterrestrial", "unfamiliar", "unprecedented", "otherworldly", "indigenous", "uncharted", "exotic", "primordial", "bizarre"]
    }
  },
  {
    id: "OUTPOST_COLONIES",
    displayName: "Outpost Colonies",
    description: "Humanity clings to distant worlds in fragile settlements. Resources are scarce, help is far away, and survival depends on cooperation and determination.",
    tags: {
      npcTraits: ["colony administrator making hard choices", "terraforming engineer pushing limits", "medical officer with limited supplies", "engineer keeping everything running", "security chief worried about what's out there", "scientist studying local conditions", "colonist dreaming of green worlds", "pilot who makes the supply runs", "farmer growing food in hostile soil", "child who's never seen Earth"],
      creatureTraits: ["adapted to artificial habitat", "drawn to colony lights", "threatens livestock or crops", "burrows through colony foundations", "preys on isolated colonists", "contaminates water supplies", "attracted by electromagnetic fields", "migrates through colony paths", "testing colony defenses", "native life adapting to human presence"],
      itemFlavors: ["atmospheric processor component", "rationed water supply", "communication relay to home", "seed stock for next season", "recycled building materials", "jury-rigged tool for local conditions", "medicine from the last supply ship", "soil amendment for hostile ground", "spare parts for critical systems", "personal memento from Earth"],
      locationFlavors: ["biodome where crops struggle", "water processing facility", "landing pad for rare supply ships", "community hall doubling as shelter", "perimeter fence against local hazards", "power station critical to survival", "med bay understocked and overworked", "memorial for those who didn't make it", "observation post watching for threats", "underground bunker for emergencies"],
      questHooks: ["the supply ship is overdue", "something is contaminating the water", "the terraforming is having unexpected effects", "colonists are going missing outside the perimeter", "a new threat emerged from the environment", "the power plant is failing", "disease is spreading with no cure", "factions are forming over resource allocation", "contact was lost with the nearest outpost", "the original survey data was wrong"],
      events: ["the emergency beacon was activated", "rationing was implemented", "the perimeter was breached", "a violent storm tested the structures", "the supply ship finally arrived", "critical equipment failed", "a child was born in the colony", "communication with Earth succeeded", "a new resource deposit was found", "the terraforming showed progress"],
      adjectives: ["isolated", "pioneering", "struggling", "resourceful", "hardy", "determined", "frontier", "sustainable", "precarious", "homesteading"]
    }
  },
  {
    id: "GALACTIC_EMPIRES",
    displayName: "Galactic Empires",
    description: "Vast stellar nations span thousands of worlds, ruled by dynasties ancient and absolute. Political intrigue, grand wars, and legendary heroes shape the fates of billions.",
    tags: {
      npcTraits: ["heir to contested throne", "admiral of the imperial fleet", "noble plotting in the court", "rebel leader inspiring the masses", "diplomat negotiating between empires", "assassin serving hidden masters", "governor of a strategic world", "priest of the state religion", "merchant prince with economic power", "legendary warrior sworn to the crown"],
      creatureTraits: ["sacred beast of noble houses", "engineered weapon of imperial armies", "exotic trophy from conquered worlds", "mount of elite cavalry units", "guardian of imperial tombs", "symbol of legitimate rule", "product of ancient genetic programs", "hunter adapted to any world", "hive organism controlled by the throne", "ancient entity predating the empire"],
      itemFlavors: ["sigil of imperial authority", "blade of a founding ancestor", "crown worn since the first dynasty", "treaty establishing current borders", "star map of the imperial domain", "communication device reaching anywhere", "tribute from a vassal world", "artifact from before the founding", "weapon that ended an ancient war", "seal that commands fleets"],
      locationFlavors: ["throne world at the center of power", "frontier where empires clash", "noble estate spanning a continent", "space station orbiting the capital", "prison world for political enemies", "academy training future officers", "shipyard constructing the fleet", "temple honoring dynastic ancestors", "neutral space for imperial summits", "world scarred by imperial conquest"],
      questHooks: ["succession is disputed between heirs", "rebels threaten a strategic system", "assassination is planned at the coronation", "a border incident may spark war", "lost heir surfaces with claim to throne", "the emperor's secret could end the dynasty", "old enemy prepares for revenge", "alliance is needed against greater threat", "ancient weapon of empire is sought", "the prophecy concerns the throne"],
      events: ["the emperor died without clear successor", "fleet engaged at the border", "a noble house fell from favor", "treaty was signed ending hostilities", "coronation proceeded despite threats", "rebellion was crushed publicly", "new territory was claimed for the empire", "the heir came of age", "imperial edict changed everything", "long-lost colony rejoined the empire"],
      adjectives: ["imperial", "dynastic", "sovereign", "grand", "majestic", "regal", "expansive", "absolute", "ancestral", "interstellar"]
    }
  },
  {
    id: "ANCIENT_STAR_RELICS",
    displayName: "Ancient Star Relics",
    description: "Before humanity reached the stars, others walked among them. Their ruins, their technology, and their mysteries await those bold enough to seek them.",
    tags: {
      npcTraits: ["archaeologist of vanished civilizations", "treasure hunter seeking precursor tech", "scientist studying ancient artifacts", "fanatic worshipping the ancients", "dealer in recovered technology", "survivor of a dig gone wrong", "being claiming descent from the ancients", "collector obsessed with specific relics", "translator of dead alien languages", "guardian sworn to keep secrets buried"],
      creatureTraits: ["engineered by the ancients for a purpose", "awakened from stasis after eons", "degenerated from once-intelligent form", "guards ruins against intrusion", "contains genetic memory of the past", "partially mechanical, partially organic", "behaves according to ancient programming", "feeds on relic energy", "visible only within relic sites", "created to outlast its makers"],
      itemFlavors: ["power source that shouldn't still work", "weapon beyond current understanding", "data storage in unknown format", "key to a sealed chamber", "device with one remaining function", "fragment of larger mechanism", "translation matrix for dead language", "map to other relic sites", "tool that reshapes matter", "artifact responding to thought"],
      locationFlavors: ["ruin preserved by alien materials", "city buried beneath the surface", "station orbiting a dying star", "gateway to somewhere else", "repository of accumulated knowledge", "weapons platform still partially active", "garden where time moves differently", "archive in a language none can read", "throne room of vanished emperors", "prison that still contains something"],
      questHooks: ["a new relic site was discovered", "the artifact activated unexpectedly", "someone translated a crucial passage", "the precursors may not be extinct", "a relic could change the balance of power", "the dig team stopped responding", "an auction offers something unprecedented", "the military wants to weaponize the find", "the site is more dangerous than expected", "the purpose of the relics was misunderstood"],
      events: ["excavation uncovered something unexpected", "the relic emitted a signal", "translation revealed disturbing implications", "artifacts began responding to each other", "the site's defenses activated", "a collector outbid all rivals", "the university expedition returned changed", "energy readings spiked at the ruins", "the relic opened for the first time", "something answered from inside"],
      adjectives: ["precursor", "primordial", "archaeological", "enigmatic", "pristine", "millennia-old", "remnant", "salvaged", "preserved", "inscribed"]
    }
  },
  {
    id: "MECHA_MODS",
    displayName: "Mecha Mods",
    description: "Giant combat machines are only as good as their customization. Pilots tweak, upgrade, and personalize their mechs for battle and glory.",
    tags: {
      npcTraits: ["ace pilot with signature mech", "tech who can work miracles", "rival pilot with grudge", "commander demanding results", "black market parts dealer", "test pilot pushing limits", "retired legend telling stories", "designer of next-gen systems", "pit crew chief under pressure", "pilot traumatized by cockpit failure"],
      creatureTraits: ["kaiju requiring mech-scale weapons", "biomechanical hybrid creature", "swarm that overwhelms single units", "creature attracted to mech energy signatures", "evolved specifically to fight machines", "crystalline organism disrupting electronics", "creature piloting organic mech equivalent", "pack hunter coordinating like a squad", "creature incorporating salvaged mech parts", "atmospheric predator targeting aerial units"],
      itemFlavors: ["experimental weapon system prototype", "black box from legendary pilot", "custom reactor with improved output", "salvaged parts from enemy unit", "neural interface with reduced lag", "sensor array seeing through countermeasures", "ablative armor for specific threats", "jump jets for enhanced mobility", "targeting computer with learning algorithms", "melee weapon sized for giants"],
      locationFlavors: ["hangar echoing with maintenance", "proving ground for new systems", "scrapyard of destroyed units", "factory assembling next generation", "command center coordinating operations", "drop pod bay for orbital deployment", "underground bunker housing prototypes", "memorial to fallen pilots", "black market dealing in stolen tech", "arena for sanctioned duels"],
      questHooks: ["the prototype was stolen", "the enemy has a new weapon system", "the ace pilot hasn't returned from patrol", "black market parts caused failures", "the neural interface is having side effects", "our mech design was leaked", "only experimental tech can match this threat", "the pilot and mech aren't syncing properly", "the parts we need are behind enemy lines", "the legendary unit must be recovered"],
      events: ["the new model performed beyond expectations", "systems failed at critical moment", "the supply of rare components was secured", "rival corporation announced competitor", "field modification saved a pilot", "production quota was met under pressure", "the prototype exceeded all specifications", "a mech achieved something unprecedented", "the neural link went deeper than expected", "salvage from the battlefield yielded treasure"],
      adjectives: ["customized", "modular", "prototype", "retrofitted", "calibrated", "synchronized", "enhanced", "modified", "optimized", "overclocked"]
    }
  },
  {
    id: "WARFRONT_THEATERS",
    displayName: "Warfront Theaters",
    description: "The grinding reality of large-scale conflict. Supply lines, chain of command, and the impossible choices of combat define life on the front.",
    tags: {
      npcTraits: ["veteran sergeant keeping rookies alive", "officer balancing duty and lives", "medic treating impossible wounds", "correspondent documenting reality", "supply clerk with essential connections", "pilot running critical missions", "resistance fighter behind lines", "prisoner with valuable information", "civilian trapped in conflict zone", "chaplain providing what comfort exists"],
      creatureTraits: ["war beast trained for combat", "scavenger following the armies", "mutation caused by battlefield conditions", "creature displaced by the fighting", "predator emboldened by chaos", "organism spreading in damaged areas", "pack using conflict for hunting", "creature commandeered for military use", "species thriving in no-man's land", "beast feared by both sides"],
      itemFlavors: ["field rations sustaining troops", "standard issue weapon with modifications", "communications equipment crackling with static", "medical kit nearly depleted", "maps marked with changing lines", "identification tags of the fallen", "letter that never got sent", "photograph from before deployment", "camouflage appropriate to theater", "tool that serves multiple purposes"],
      locationFlavors: ["trenches scarring the landscape", "field hospital overwhelmed with wounded", "command post receiving conflicting reports", "supply depot targeted repeatedly", "memorial to a battle that turned the war", "civilian town caught between forces", "airfield under constant threat", "bunker complex layered for defense", "staging area for coming offensive", "wreckage of the recent engagement"],
      questHooks: ["reinforcements must be reached behind lines", "intelligence suggests enemy vulnerability", "evacuation route is cut off", "missing unit may have vital information", "supply convoy must get through", "enemy commander could be captured", "communication with command was lost", "civilian evacuation needs protection", "weapon cache must be denied to enemy", "wounded pilot knows critical details"],
      events: ["offensive began at dawn", "position was overrun and retaken", "supply line was cut for days", "ceasefire was called temporarily", "reinforcements finally arrived", "command was hit by precision strike", "enemy forces withdrew unexpectedly", "weather halted operations", "new weapon was deployed for first time", "resistance made contact with allies"],
      adjectives: ["tactical", "strategic", "military", "deployed", "entrenched", "besieged", "reinforced", "combat", "operational", "theater-wide"]
    }
  },
  {
    id: "PIRATE_SEAS",
    displayName: "Pirate Seas",
    description: "The salt spray of adventure calls. Rogues and fortune-seekers sail treacherous waters, defying empires and seeking the freedom only the sea can offer.",
    tags: {
      npcTraits: ["captain commanding through respect", "navigator reading stars and currents", "quartermaster keeping accounts fair", "gunner proud of their aim", "cook making hardtack palatable", "cabin boy dreaming of command", "former navy officer turned rogue", "sea witch knowing ocean secrets", "merchant wary of pirates", "governor hunting sea rovers"],
      creatureTraits: ["sea serpent stalking ship lanes", "kraken rising from depths", "mermaid with ambiguous intent", "flying creature nesting in rigging", "predator following ships for scraps", "creature drawn by naval activity", "beast protecting certain waters", "swarm infesting hull and hold", "legendary beast of sailors' tales", "creature tamed by sea folk"],
      itemFlavors: ["compass always pointing true", "spyglass extending sight to horizon", "letter of marque from fallen nation", "cutlass with storied history", "rum barrel with false bottom", "cannon named by the crew", "flag intimidating all who see it", "charts of hidden coves", "jewelry from a famous haul", "pistol that never jams at sea"],
      locationFlavors: ["port where no questions are asked", "cove hidden from navy patrols", "sea fortress controlling straits", "merchant route rich with targets", "island where pirates gather", "reef graveyard of unlucky ships", "lighthouse with keeper's secrets", "native village trading with sailors", "governor's mansion on the harbor", "shipyard building fast vessels"],
      questHooks: ["a treasure fleet is sailing lightly guarded", "the captain owes a debt that's come due", "a crew member's past has caught up", "the navy is offering pardons with conditions", "a rival captain challenges for territory", "a legendary treasure map has surfaced", "the ship needs repairs but the port is watched", "a former crewmate betrayed the ship", "the local governor has a prize on your head", "something strange was pulled from the deep"],
      events: ["black sails were spotted on the horizon", "the crew voted on next course", "a ship was taken after boarding action", "the harbor was blockaded by navy", "shares were divided from recent prize", "a storm tested seamanship", "a ship struck reef and foundered", "mutiny was attempted aboard", "port welcomed weary sailors", "a legendary captain made an appearance"],
      adjectives: ["seafaring", "nautical", "swashbuckling", "buccaneer", "maritime", "salt-crusted", "wind-worn", "cutlass-scarred", "deck-treading", "wave-riding"]
    }
  },
  {
    id: "TREASURE_MAPS",
    displayName: "Treasure Maps",
    description: "X marks the spot where fortune awaits. Following cryptic clues through dangerous territory, treasure hunters seek riches left by those who came before.",
    tags: {
      npcTraits: ["rival treasure hunter always one step behind", "scholar who can read ancient maps", "guide who knows the territory", "descendant of whoever buried it", "collector who will pay any price", "thief who wants to steal the map", "guardian sworn to protect the treasure", "local who's heard the legends", "skeptic who needs convincing", "partner whose loyalty is questionable"],
      creatureTraits: ["guards treasure by ancient compact", "drawn to precious materials", "nests near valuable deposits", "territorial around treasure sites", "attracted by digging activity", "contains valuable parts when defeated", "protects specific location instinctively", "migrates to sites of buried wealth", "created to guard vaults", "can sense precious metals"],
      itemFlavors: ["map with worn edges and mysterious marks", "key to a chest that hasn't been found", "puzzle box containing clues", "journal describing the burial", "compass that points to something else", "shovel that never dulls", "charm said to detect gold", "codex for reading treasure markings", "fragment that completes a larger map", "tool specific to opening certain locks"],
      locationFlavors: ["island matching ancient description", "cave behind the waterfall", "ruins where treasure was hidden", "graveyard with suspicious tombstone", "mountain matching three peaks on map", "wreck of ship that carried wealth", "vault beneath the floor", "tree marked with old carving", "lighthouse with hidden room", "temple where offerings accumulated"],
      questHooks: ["the map pieces must be assembled", "the treasure exists but the traps remain", "someone reached it first but didn't get out", "the treasure is protected by something", "the clues require diverse expertise", "the treasure isn't gold—it's something else", "the burial site has been built over", "competing hunters must be stopped", "the map is a forgery hiding the real location", "the treasure is cursed but too valuable to ignore"],
      events: ["another piece of the puzzle was found", "excavation revealed promising signs", "a competitor set a trap", "local legends proved accurate", "the next clue was decoded", "the treasure was smaller than expected", "the cache contained unexpected items", "guardians awoke as digging began", "weather forced suspension of the hunt", "the final location was confirmed"],
      adjectives: ["buried", "hidden", "cryptic", "ancient", "legendary", "booby-trapped", "charted", "coded", "lost", "sought"]
    }
  },
  {
    id: "FRONTIER_GHOSTS",
    displayName: "Frontier Ghosts",
    description: "The untamed territory holds more than bandits and wildlife. Restless spirits, angry at their fates, make the frontier even more dangerous after dark.",
    tags: {
      npcTraits: ["prospector who dug too deep", "lawman killed in the line of duty", "native spirit walker between worlds", "preacher who lost their faith", "outlaw who can't move on", "widow waiting for someone never coming", "soldier from a forgotten war", "hanging judge still passing sentence", "medicine woman knowing old ways", "gambler whose luck ran out"],
      creatureTraits: ["manifests only at certain times", "trapped between life and death", "leaves cold spots where it passes", "repeats actions from its life", "can interact with physical world briefly", "tied to specific location or object", "transparent form of its living self", "malevolent or mournful depending on history", "can possess the living temporarily", "visible only to certain people"],
      itemFlavors: ["silver bullet for supernatural threats", "gun that killed its owner", "bible with protective prayers marked", "rope that hung an innocent", "mirror showing the dead", "photograph of the deceased", "object anchoring spirit to world", "weapon blessed by dying words", "deed to haunted property", "letter never delivered in life"],
      locationFlavors: ["ghost town abandoned for a reason", "mine where workers never emerged", "hanging tree still casting shade", "battlefield where screams echo", "homestead where family perished", "saloon where the shooting happened", "church whose congregation vanished", "cemetery with open graves", "jail where prisoners died forgotten", "crossroads where deals were made"],
      questHooks: ["the spirit wants justice for its death", "something disturbed the burial ground", "the hauntings are getting worse", "a living person is being targeted", "the ghost knows where something is hidden", "the spirit must be put to rest", "the town needs to be cleansed", "the ghost can identify its killer", "communication with the dead is needed", "the haunting is only a symptom of something worse"],
      events: ["temperature dropped inside buildings", "sounds of old events echoed at night", "a manifestation was witnessed by many", "the séance produced unexpected results", "graves were found disturbed", "lights moved through abandoned areas", "messages appeared in dust and frost", "livestock refused to enter certain areas", "a vision of past events was shared", "the ghost made direct contact"],
      adjectives: ["spectral", "haunted", "restless", "ethereal", "incorporeal", "phantom", "departed", "manifest", "spirit-touched", "otherworldly"]
    }
  },
  {
    id: "CURSED_GUNS",
    displayName: "Cursed Guns",
    description: "Some weapons carry more than bullets. Forged in sin or baptized in blood, these firearms bring doom to all who wield them.",
    tags: {
      npcTraits: ["current bearer of the cursed weapon", "seeking the gun that killed family", "collector of dangerous artifacts", "smith who created the original curse", "dealer who profits from dark trades", "survivor of the weapon's rampage", "heir to the cursed legacy", "hunter of supernatural weapons", "victim's descendant seeking vengeance", "gunslinger whose skills come from darkness"],
      creatureTraits: ["bound to serve the weapon's holder", "created when the curse was spoken", "drawn to the presence of the gun", "manifestation of accumulated guilt", "feeds on death the weapon causes", "guards the weapon between bearers", "hunts anyone who handles the gun", "born from the weapon's first victim", "grows stronger with each kill", "visible only to the bearer"],
      itemFlavors: ["revolver that whispers to its holder", "rifle that never misses but chooses targets", "pistol that fires one cursed bullet", "shotgun that reloads with blood", "derringer that kills whatever the holder loves", "weapon that can't be thrown away", "gun that appears in the hand of the desperate", "firearm whose bullets can't kill its bearer", "weapon that shows visions of future deaths", "gun whose bearer can't die until it's passed on"],
      locationFlavors: ["forge where the curse was first spoken", "grave of the weapon's maker", "scene of the first killing", "collection displaying dangerous weapons", "museum with a locked case", "battlefield where the gun turned a war", "crossroads where the gun changed hands", "church where blessing was attempted", "vault supposedly containing the weapon", "town destroyed by a single bearer"],
      questHooks: ["the cursed gun has found a new bearer", "the only way to destroy it was lost", "someone is gathering cursed weapons", "the curse has begun spreading", "the weapon's history reveals how to end it", "an innocent has been possessed by the gun", "the gun is needed to kill something worse", "the curse can be transferred to another", "the original victim's spirit offers help", "the gun wants to be used one last time"],
      events: ["another body was found shot by an antique", "the weapon disappeared from secure storage", "the bearer's personality changed rapidly", "the gun was used in an impossible shot", "the curse claimed another bearer", "the weapon was sighted in distant locations simultaneously", "someone survived being shot by the cursed gun", "the weapon's maker's journal was discovered", "a ritual to destroy the gun failed", "the latest bearer made contact with the spirits"],
      adjectives: ["cursed", "damned", "malevolent", "haunted", "soul-stained", "accursed", "doom-laden", "blood-bonded", "hell-forged", "sin-touched"]
    }
  },
  {
    id: "SCAVENGER_CLANS",
    displayName: "Scavenger Clans",
    description: "In the ruins of the old world, survival depends on finding what was left behind. Clans and tribes fight over salvage, territory, and the precious scraps of civilization.",
    tags: {
      npcTraits: ["clan elder remembering better times", "young warrior proving themselves", "scavenger with sense for valuable finds", "healer using salvaged medicine", "mechanic keeping machines running", "trader moving between territories", "scout knowing dangerous areas", "outcast seeking new clan", "warlord ruling through strength", "keeper of clan history and lore"],
      creatureTraits: ["scavenges alongside human clans", "domesticated for pack carrying", "hunts in post-collapse environment", "mutated by environmental factors", "territorial about salvage areas", "valuable parts if captured", "dangerous in salvage zones", "used as guard animal", "competes for same resources", "adapted to urban ruins"],
      itemFlavors: ["tool repurposed from old tech", "armor made from salvaged materials", "weapon assembled from parts", "water purifier cobbled together", "map of territory marked with dangers", "trade goods valuable between clans", "medicine extracted from old supplies", "fuel processed from various sources", "communication device occasionally working", "food preserved by old methods"],
      locationFlavors: ["fortified camp in defensible ruins", "trading post between territories", "cache of undiscovered supplies", "warehouse picked nearly clean", "factory converted to settlement", "highway checkpoint controlling access", "water source fought over constantly", "burial ground of the old ones", "salvage zone too dangerous to enter alone", "neutral ground for clan meetings"],
      questHooks: ["a new salvage site was discovered", "another clan is expanding into our territory", "the water source is being poisoned", "a trade caravan was attacked", "valuable tech was spotted in the dead zone", "the clan elder is dying without successor", "an alliance against a common enemy is needed", "outsiders with strange ways have arrived", "the old bunker may have sealed supplies", "the clan's founding artifact was stolen"],
      events: ["a clan conflict erupted over territory", "trade negotiations succeeded", "scouts reported new dangers", "supplies ran lower than expected", "a raid was repelled at cost", "new members were accepted into the clan", "the gathering of clans was called", "salvage exceeded expectations", "disease spread through the camp", "a caravan arrived with unexpected goods"],
      adjectives: ["tribal", "resourceful", "territorial", "nomadic", "desperate", "hardened", "survivor", "salvaged", "scrappy", "tough"]
    }
  },
  {
    id: "SILLY_MISFORTUNES",
    displayName: "Silly Misfortunes",
    description: "When things go wrong in the most absurd ways possible. Pratfalls, coincidences, and cosmic comic timing turn adventures into comedies of errors.",
    tags: {
      npcTraits: ["perpetually unlucky but optimistic", "oblivious to chaos they cause", "takes everything too literally", "convinced of wrong explanation", "speaks only in malapropisms", "clumsy at the worst moments", "allergic to something everywhere", "terrified of something absurd", "tells lies too obvious to work", "expert in useless knowledge"],
      creatureTraits: ["looks terrifying but acts adorable", "fearsome roar is actually a sneeze", "trips over its own tentacles", "attacks by accident", "gets stuck in improbable places", "falls asleep at dramatic moments", "afraid of its own reflection", "makes sounds that ruin stealth", "confuses friends and enemies", "molts at inconvenient times"],
      itemFlavors: ["wand that casts random spells", "sword that's perpetually stuck in scabbard", "potion with unexpected side effects", "map that's always slightly wrong", "rope that knots itself", "treasure that's always one coin short", "armor that squeaks loudly", "hat that attracts birds", "boots that stick to floors", "bag that loses things inside it"],
      locationFlavors: ["castle where every door squeaks", "town where nobody agrees on anything", "dungeon designed by a committee", "forest where every path leads back", "tavern where the food fights back", "tower that leans more each day", "bridge that only supports one person", "market where prices change mid-sentence", "library where books reshelf themselves wrong", "temple to the god of minor inconveniences"],
      questHooks: ["the MacGuffin was sold at a yard sale", "the villain's plan failed so badly we need to fix it", "rescue the princess who rescued herself", "find the dragon who's scared of adventurers", "the treasure is in the last place you'd look literally", "stop the wedding between two willing parties", "the doomsday device needs assembly instructions", "solve the mystery everyone else already solved", "escort the merchant who keeps wandering off", "retrieve the artifact from lost and found"],
      events: ["the big reveal was anticlimactic", "the trap was sprung on the wrong target", "the secret message was written in food stains", "the dramatic entrance was through the wrong door", "the villain slipped during their monologue", "the getaway vehicle ran out of fuel", "the disguise fooled the wrong people", "the battle was interrupted by lunch", "the important document was used as a napkin", "the rescue mission rescued the wrong person"],
      adjectives: ["ridiculous", "absurd", "bumbling", "farcical", "slapstick", "preposterous", "ludicrous", "madcap", "zany", "harebrained"]
    }
  },
  {
    id: "QUIRKY_TOWNS",
    displayName: "Quirky Towns",
    description: "Every settlement has its own peculiar customs, eccentric residents, and odd local traditions that make perfect sense to them and bewilder everyone else.",
    tags: {
      npcTraits: ["thinks their town is perfectly normal", "has a job that only exists here", "speaks in local expressions nobody else knows", "maintains tradition nobody remembers starting", "feuds with neighbor over absurd reason", "considers outsiders endlessly fascinating", "tells elaborate stories about local history", "knows everyone and everything", "hobby that's bizarre anywhere else", "family has lived here for generations doing same thing"],
      creatureTraits: ["town mascot beyond all reason", "domesticated but shouldn't be", "inexplicably common only here", "treated as authority on weather", "celebrated in annual festival", "blamed for everything that goes wrong", "considered good luck despite evidence", "has official position in local government", "migrates through town on schedule", "locals claim it's completely ordinary"],
      itemFlavors: ["local delicacy nobody else would eat", "craft only made in this town", "currency that only works here", "tool for a local job that exists nowhere else", "souvenir that makes no sense elsewhere", "guidebook written by optimistic local", "local newspaper with peculiar priorities", "traditional garment for obscure occasion", "trophy from annual competition", "ingredient central to local cuisine"],
      locationFlavors: ["inn with inexplicable rules", "monument to obscure historical event", "shop selling one very specific thing", "town square used for strange rituals", "building that changes purpose seasonally", "street named after someone nobody remembers", "attraction that disappoints all visitors", "meeting place for locals only", "festival grounds for suspicious celebrations", "official building for nonsensical purpose"],
      questHooks: ["solve a mystery everyone in town already knows", "participate in local tradition to earn trust", "find something that everyone insists doesn't exist", "settle a feud that's been running for generations", "win the local competition despite rigged rules", "navigate local politics that make no sense", "survive the festival everyone warns about", "find the one normal person in town", "deliver something simple but everyone complicates it", "leave town but everyone keeps giving directions that lead back"],
      events: ["the annual festival began with unusual traditions", "a town meeting debated something trivial intensely", "the local celebrity made an appearance", "the usual thing happened at the usual time", "the longstanding rivalry flared up again", "a stranger arrived causing tremendous curiosity", "the local competition results were disputed", "the town legend was spotted again", "the regular delivery was late causing chaos", "the tradition was upheld despite inconvenience"],
      adjectives: ["peculiar", "eccentric", "local", "traditional", "charming", "quaint", "idiosyncratic", "insular", "welcoming", "baffling"]
    }
  }
];

export const TAG_PACKS = STATIC_TAG_PACKS;

export function getAllTagPacks(): (TagPack | TagPackLike)[] {
  return [
    ...STATIC_TAG_PACKS,
    ...getCustomTagPacksAsTagPacks(),
  ];
}

export function getStaticTagPacks(): TagPack[] {
  return STATIC_TAG_PACKS;
}

export function isCustomTagPackId(id: string): boolean {
  return id.startsWith("custom-");
}
