"""
Genre Engine - Tag Pack Registry
26 comprehensive tag packs for flavor injection into generated content.
Each pack contains 10 entries per category for maximum variety.
"""

from typing import List, Optional
from dataclasses import dataclass, field

@dataclass
class TagPackContent:
    npc_traits: List[str] = field(default_factory=list)
    creature_traits: List[str] = field(default_factory=list)
    item_flavors: List[str] = field(default_factory=list)
    location_flavors: List[str] = field(default_factory=list)
    quest_hooks: List[str] = field(default_factory=list)
    events: List[str] = field(default_factory=list)
    adjectives: List[str] = field(default_factory=list)

@dataclass
class TagPack:
    id: str
    display_name: str
    description: str
    tags: TagPackContent

TAG_PACKS: List[TagPack] = [
    TagPack(
        id="ELDRITCH_CORRUPTION",
        display_name="Eldritch Corruption",
        description="Themes of otherworldly taint, mutation, and the influence of cosmic horrors.",
        tags=TagPackContent(
            npc_traits=[
                "speaks in unsettling whispers that seem to come from everywhere",
                "has eyes that reflect impossible colors",
                "occasionally forgets they are human",
                "receives visions that leave nosebleeds",
                "their shadow moves independently",
                "ages backwards when stressed",
                "cannot be photographed or painted accurately",
                "animals refuse to go near them",
                "their reflection shows a different face",
                "writes in languages they never learned"
            ],
            creature_traits=[
                "body twists into geometrically impossible angles",
                "leaves behind a residue that stains reality",
                "speaks directly into minds rather than air",
                "exists partially outside normal space",
                "regenerates by consuming ambient thoughts",
                "causes nausea in those who look too long",
                "its true form is glimpsed only peripherally",
                "presence causes nearby clocks to run backwards",
                "bleeds a substance that dissolves memories",
                "its voice is heard moments before it speaks"
            ],
            item_flavors=[
                "pulses with an organic warmth despite being metal",
                "whispers suggestions when held too long",
                "leaves oily stains that show glimpses of elsewhere",
                "grows warm when pointing toward corruption",
                "was recovered from a site that no longer exists",
                "causes temporary amnesia when used",
                "reflects light that wasn't there",
                "inscribed with symbols that hurt to read",
                "occasionally moves when unobserved",
                "smells of a place the user has never been"
            ],
            location_flavors=[
                "walls breathe slowly if watched long enough",
                "distances seem inconsistent with each crossing",
                "echoes arrive before sounds are made",
                "shadows pool in corners regardless of light",
                "air tastes of copper and forgotten dreams",
                "gravity shifts subtly in different rooms",
                "visitors lose small gaps in their memories",
                "the sky here has too many stars",
                "time passes at inconsistent rates",
                "maps of this place are never quite accurate"
            ],
            quest_hooks=[
                "a scholar needs protection while translating forbidden texts",
                "an entire village has begun speaking in unison",
                "something is infecting the local water with strange properties",
                "a child is drawing accurate pictures of things that haven't happened yet",
                "people are waking up with memories of lives they never lived",
                "a sealed vault is emitting sounds that shouldn't be possible",
                "workers at a mine have stopped coming home but keep sending messages",
                "the local church's prayers are being answered by something else",
                "a merchant is selling artifacts that were never made",
                "the stars above this region no longer match any charts"
            ],
            events=[
                "mass shared nightmare affects the settlement",
                "animals begin displaying unsettling intelligence",
                "an eclipse occurs that wasn't predicted",
                "everyone briefly forgets a common word",
                "mirrors start showing different reflections",
                "a building appears that locals insist was always there",
                "rain falls upward for exactly one minute",
                "all fires burn purple for a single night",
                "children born this month share the same face",
                "the dead speak clearly for the duration of a bell toll"
            ],
            adjectives=[
                "aberrant", "twisted", "unnameable", "sanity-eroding", 
                "void-touched", "reality-warped", "mind-fracturing", 
                "essence-corrupted", "dimension-bleeding", "truth-revealing"
            ]
        )
    ),
    TagPack(
        id="RUINED_LANDS",
        display_name="Ruined Lands",
        description="Devastated landscapes, collapsed civilizations, and the scars of past catastrophes.",
        tags=TagPackContent(
            npc_traits=[
                "remembers the world before the ruin",
                "scavenges compulsively from ancient sites",
                "has adapted unusual survival skills",
                "distrusts any talk of restoration",
                "carries a fragment of the old world as a talisman",
                "knows hidden paths through the wreckage",
                "speaks dialects mixed with old-world terms",
                "has physical marks from the catastrophe",
                "hoards knowledge others consider useless",
                "treats pre-ruin artifacts with religious reverence"
            ],
            creature_traits=[
                "adapted to thrive in toxic environments",
                "makes dens in collapsed structures",
                "hunts by tracking desperation and fear",
                "has mutated to exploit new food sources",
                "territorial over clean water sources",
                "camouflages among debris and rubble",
                "scavenges from the remnants of civilization",
                "has grown resistant to common poisons",
                "communicates through the ruins acoustically",
                "hibernates in the deepest wreckage"
            ],
            item_flavors=[
                "salvaged from a fallen civilization",
                "repaired with mismatched components",
                "carries inscriptions in a dead language",
                "powered by depleting pre-ruin technology",
                "water-damaged but still functional",
                "its purpose has been repurposed for survival",
                "worth a fortune to the right collector",
                "radioactive background but still useful",
                "assembled from multiple broken originals",
                "the last known example of its kind"
            ],
            location_flavors=[
                "collapsed buildings lean on each other precariously",
                "cracked streets buckle over forgotten tunnels",
                "rusted vehicles frozen in their last positions",
                "vegetation reclaims structures aggressively",
                "dust covers everything in gray uniformity",
                "scavenger trails mark safe routes through debris",
                "old signage points to places that no longer exist",
                "foundations exposed where ground has subsided",
                "standing water fills every depression",
                "the silence is broken only by settling rubble"
            ],
            quest_hooks=[
                "a map shows a pre-ruin vault that may contain working technology",
                "survivors from an isolated shelter have emerged with old world knowledge",
                "raiders have found something dangerous in the ruins",
                "a trading post needs safe routes cleared through collapsed zones",
                "pre-ruin records suggest resources buried under specific rubble",
                "something is waking up in the industrial sector",
                "a clean water source has suddenly gone dry or foul",
                "refugees claim their shelter is being invaded from below",
                "an old-world broadcast has resumed on emergency frequencies",
                "maps showing a safe zone have been discovered but seem too good to be true"
            ],
            events=[
                "a building collapses, revealing hidden chambers",
                "scavengers discover something valuable and conflict erupts",
                "radiation storm forces everyone into shelter",
                "pre-ruin automated system activates unexpectedly",
                "flooding uncovers buried structures",
                "a massive sinkhole opens in a traveled area",
                "survivors from thought-lost expedition return",
                "contaminated zone begins spreading",
                "weather pattern shifts, revealing frozen ruins",
                "territorial creatures mass-migrate through the area"
            ],
            adjectives=[
                "desolate", "crumbling", "ash-covered", "forgotten",
                "skeletal", "weather-worn", "subsiding", "overgrown",
                "collapsed", "reclaimed"
            ]
        )
    ),
    TagPack(
        id="DOOM_PROPHECIES",
        display_name="Doom Prophecies",
        description="End times, dark omens, inevitable fates, and those who try to avert or hasten them.",
        tags=TagPackContent(
            npc_traits=[
                "claims to have witnessed their own death",
                "counts down days to an event they won't explain",
                "marked by symbols that appeared without warning",
                "resigned to an inevitable terrible fate",
                "obsessively studies ancient warning texts",
                "experiences time differently during stress",
                "was pronounced dead once and returned changed",
                "their presence causes prophetic dreams in others",
                "cannot lie about the future",
                "ages visibly when speaking of coming darkness"
            ],
            creature_traits=[
                "appears before great tragedies",
                "its behavior predicts coming disasters",
                "thrives in dying ecosystems",
                "drawn to those marked for doom",
                "leaves marks that appear on the doomed",
                "its cries herald endings",
                "feeds on the despair of the hopeless",
                "multiplies as the end approaches",
                "cannot be killed until its purpose is fulfilled",
                "its death triggers what it was meant to herald"
            ],
            item_flavors=[
                "belonged to someone who tried to prevent the end",
                "shows different text to each reader",
                "grows heavier as doom approaches",
                "was created to be used at the world's end",
                "cannot be destroyed by conventional means",
                "inscribed with dates that haven't happened yet",
                "breaks if used to prevent fate",
                "repairs itself when damaged",
                "glows when near someone marked for death",
                "its power increases as hope diminishes"
            ],
            location_flavors=[
                "murals depict events that haven't occurred yet",
                "clocks here all stopped at the same moment",
                "the ground here never freezes or thaws",
                "prophecies are carved into every surface",
                "visitors report dreams of fire and ending",
                "nothing new can grow in this soil",
                "the sun seems dimmer overhead",
                "birds avoid flying over this place",
                "those who sleep here see the same dream",
                "time moves strangely near the center"
            ],
            quest_hooks=[
                "a prophecy about the party has begun coming true",
                "someone is trying to speed up an inevitable apocalypse",
                "the only person who knows how to stop it has gone missing",
                "an ancient warning device has activated for the first time",
                "a cult believes the party members are destined harbingers",
                "three signs have come true and only four remain",
                "the oracle who gave the prophecy wants it back",
                "someone is hunting everyone who heard a specific prediction",
                "the weapon meant to save the world is actually what dooms it",
                "the party must choose which of two dooms to prevent"
            ],
            events=[
                "the sky turns blood red for a full day",
                "all fire in the region burns black briefly",
                "animals flee the area in mass exodus",
                "a star falls in the location foretold",
                "children are born without crying",
                "crops wither in a perfect geometric pattern",
                "the dead speak warnings for one night",
                "rain turns to ash for exactly one hour",
                "all metal temporarily becomes cold to touch",
                "shadows point the wrong direction at noon"
            ],
            adjectives=[
                "foretold", "inevitable", "apocalyptic", "omen-touched",
                "fate-sealed", "prophesied", "doom-marked", "destined",
                "ending", "final"
            ]
        )
    ),
    TagPack(
        id="MUTATION_SIGNS",
        display_name="Mutation Signs",
        description="Physical corruption, beneficial and horrific changes, and the price of unnatural power.",
        tags=TagPackContent(
            npc_traits=[
                "hides a mutation beneath heavy clothing",
                "their mutation grants an unusual ability",
                "mutation progresses visibly over time",
                "was mutated by deliberate experimentation",
                "embraces their changes as evolution",
                "seeks a cure for their condition",
                "their mutation responds to their emotions",
                "can sense others with similar afflictions",
                "was born with changes others developed later",
                "their mutation is slowly spreading to others"
            ],
            creature_traits=[
                "body shows multiple merged organisms",
                "limbs have multiplied or merged",
                "eyes have migrated to unusual locations",
                "produces substances that cause mutations",
                "was once a recognizable species",
                "continuously sheds and regrows parts",
                "has absorbed other creatures into itself",
                "mutation is ongoing and visible",
                "each encounter reveals new changes",
                "offspring look nothing like the parent"
            ],
            item_flavors=[
                "causes minor mutations in long-term users",
                "made from mutated organic material",
                "changes appearance based on handler",
                "stabilizes or accelerates mutations",
                "was created by a mutated artificer",
                "responds differently to mutated users",
                "contains sealed mutagenic substances",
                "grows or heals like living tissue",
                "bonds with the user's flesh over time",
                "its original form was something else entirely"
            ],
            location_flavors=[
                "wildlife here shows extreme variations",
                "the water causes visible changes in visitors",
                "plants grow in impossible configurations",
                "buildings seem to have grown rather than been built",
                "residents share common unusual traits",
                "the ground itself seems organic",
                "mutations accelerate the longer you stay",
                "things left here change over time",
                "the environment adapted to a threat now gone",
                "isolation has created a unique ecosystem"
            ],
            quest_hooks=[
                "a stable mutation treatment is being sold, but supplies are limited",
                "mutants are being hunted for valuable biological components",
                "a mutation is spreading through a population against their will",
                "someone has found a way to choose their mutations",
                "the source of mutations has been discovered",
                "a child has a mutation that could change everything",
                "mutants are organizing for rights or revenge",
                "a valuable mutant creature has escaped custody",
                "an experiment to reverse mutations needs test subjects",
                "the mutations in an area are becoming dangerous to outsiders"
            ],
            events=[
                "a mutagenic spill affects everything nearby",
                "creatures begin giving birth to something new",
                "food sources become mutation vectors",
                "a stable mutant community is discovered",
                "beneficial mutations suddenly become dangerous",
                "a mutant creature grows beyond control",
                "people begin developing powers alongside deformities",
                "plants mutate overnight across an area",
                "a mutation plague starts spreading",
                "the cause of local mutations is finally found"
            ],
            adjectives=[
                "mutated", "twisted", "evolved", "aberrant",
                "transformed", "warped", "changed", "hybrid",
                "unstable", "adaptive"
            ]
        )
    ),
    TagPack(
        id="MAGIC_GLORY",
        display_name="Magic & Glory",
        description="Wondrous arcane power, magical achievements, and the majesty of the mystical arts.",
        tags=TagPackContent(
            npc_traits=[
                "graduated from a prestigious arcane academy",
                "discovered a unique magical technique",
                "bound to an elemental or spirit patron",
                "their magic manifests in unusual colors",
                "carries a staff passed down through generations",
                "speaks the language of magical creatures",
                "authored texts studied by apprentices everywhere",
                "survived a magical experiment gone wrong",
                "their familiar is unusually intelligent",
                "can sense magical auras instinctively"
            ],
            creature_traits=[
                "body crackles with visible magical energy",
                "was created by deliberate enchantment",
                "feeds on ambient magical energy",
                "immune to specific schools of magic",
                "leaves traces of magic in its wake",
                "can be controlled by those with arcane talent",
                "intelligence enhanced by magical exposure",
                "serves as familiar to powerful practitioners",
                "guards locations of magical significance",
                "its presence strengthens local magic"
            ],
            item_flavors=[
                "forged using lost enchantment techniques",
                "contains a captured elemental essence",
                "grows more powerful with continued use",
                "was a gift from a magical being",
                "self-repairing through magical means",
                "recognized by other practitioners as significant",
                "requires magical attunement to function",
                "its enchantments adapt to the wielder",
                "creates visible magical effects when used",
                "sought by collectors of magical artifacts"
            ],
            location_flavors=[
                "ley lines converge beneath the foundation",
                "magical experiments have left permanent marks",
                "enchanted lighting illuminates without flame",
                "constructs maintain and guard the premises",
                "the architecture defies non-magical physics",
                "portals connect to distant locations",
                "time flows differently in certain chambers",
                "magical wards protect against intrusion",
                "the very walls remember what happens here",
                "ambient magic enables casual impossibilities"
            ],
            quest_hooks=[
                "a rare magical component can only be found in one dangerous location",
                "an arcane tournament is accepting challengers",
                "a spell gone wrong threatens a settlement",
                "ancient magical knowledge is hidden in a sealed library",
                "a magical prodigy needs protection from those who would use them",
                "the source of regional magic is failing",
                "rival mages compete for the same discovery",
                "a magical creature offers a bargain with unknown terms",
                "artifacts of a set must be reunited",
                "a master is seeking an apprentice for their final work"
            ],
            events=[
                "a surge of wild magic affects the area",
                "magical creatures migrate through unexpectedly",
                "an enchanted festival transforms the town",
                "a magical duel has unintended side effects",
                "long-dormant wards activate suddenly",
                "familiars across the region act strangely",
                "a celestial alignment boosts magical power",
                "ancient magical defenses test visitors",
                "a blessing manifests visibly on the worthy",
                "magical training produces an unexpected talent"
            ],
            adjectives=[
                "enchanted", "mystical", "arcane", "spellwoven",
                "glimmering", "ethereal", "legendary", "radiant",
                "ensorcelled", "transcendent"
            ]
        )
    ),
    TagPack(
        id="CLASSIC_QUESTS",
        display_name="Classic Quests",
        description="Traditional adventure hooks, heroic journeys, and timeless story structures.",
        tags=TagPackContent(
            npc_traits=[
                "offers rewards for completed heroic tasks",
                "was once an adventurer before settling down",
                "knows legends that turn out to be true",
                "has a personal stake in seeing the quest completed",
                "provides crucial information or equipment",
                "their family was affected by the threat",
                "doubts the heroes but hopes to be proven wrong",
                "has tried and failed to complete this quest",
                "owes a debt that the quest could repay",
                "the quest was given to them to pass on"
            ],
            creature_traits=[
                "guards something valuable or sacred",
                "terrorizes the local population",
                "its defeat fulfills an ancient condition",
                "only vulnerable to specific means",
                "has a weakness known to few",
                "was once something else before transformation",
                "serves a greater evil willingly or not",
                "its lair contains accumulated treasure",
                "respects worthy opponents",
                "the key to defeating it lies in its origin"
            ],
            item_flavors=[
                "was wielded by a legendary hero",
                "is the only thing that can harm the villain",
                "was broken and must be reforged",
                "has been missing for generations",
                "grants power with responsibility",
                "its location is revealed by ancient clues",
                "was hidden to prevent misuse",
                "belongs with its rightful owner",
                "contains wisdom from its creators",
                "choosing to use it is itself a test"
            ],
            location_flavors=[
                "at the end of a journey through known perils",
                "protected by challenges that test character",
                "exactly as described in old stories",
                "home to both danger and wonder",
                "the culmination of many previous clues",
                "beautiful despite or because of its dangers",
                "changes those who reach it honestly",
                "has been waiting for the right people",
                "more impressive in person than in legend",
                "the journey there teaches needed lessons"
            ],
            quest_hooks=[
                "a dragon demands tribute that the village cannot afford",
                "the rightful heir must be found and restored to power",
                "an ancient evil is awakening and must be stopped",
                "a kidnapped loved one must be rescued from peril",
                "the only cure for a plague lies in a dangerous location",
                "a wrong must be righted before time runs out",
                "the scattered pieces of a powerful artifact must be reunited",
                "a prophecy must be fulfilled or the kingdom falls",
                "someone must enter the forbidden zone and return with knowledge",
                "the source of corruption must be found and cleansed"
            ],
            events=[
                "the call to adventure arrives unexpectedly",
                "a mentor provides crucial guidance",
                "allies join the cause along the way",
                "a setback tests the heroes' resolve",
                "the villain reveals their true nature",
                "sacrifice is required to continue",
                "the heroes discover hidden strengths",
                "the final confrontation approaches",
                "victory comes at a cost",
                "the return home brings new perspective"
            ],
            adjectives=[
                "legendary", "prophesied", "ancient", "destined",
                "noble", "perilous", "fabled", "storied",
                "timeless", "heroic"
            ]
        )
    ),
    TagPack(
        id="HIDDEN_MAGIC_CITY",
        display_name="Hidden Magic City",
        description="Secret magical communities within modern cities, glamoured districts, and urban mysticism.",
        tags=TagPackContent(
            npc_traits=[
                "maintains a mundane cover identity",
                "can spot the magically aware instantly",
                "runs a business that serves both communities",
                "enforces the secrecy that protects everyone",
                "was mundane until an awakening event",
                "has family on both sides of the veil",
                "specializes in helping new awakened adjust",
                "brokers deals between magical factions",
                "remembers when the city was different",
                "their magic is tied to the city itself"
            ],
            creature_traits=[
                "appears as urban wildlife to mundane eyes",
                "feeds on the city's magical energy",
                "was brought here by immigrant communities",
                "adapted its camouflage to modern settings",
                "guards territory within the hidden world",
                "created by accumulated urban belief",
                "travels through infrastructure invisibly",
                "responds to the city's emotional weather",
                "thrives in places of concentrated humanity",
                "its presence affects local technology"
            ],
            item_flavors=[
                "disguised as common urban object",
                "crafted in hidden city workshops",
                "awakens when brought to magical locations",
                "street-level magic for everyday needs",
                "mass-produced for magical community use",
                "vintage piece from the old magical quarter",
                "syncs with modern technology unusually",
                "only visible to the awakened",
                "available through specialized vendors",
                "its power draws from the city grid"
            ],
            location_flavors=[
                "hidden behind a glamour in plain sight",
                "accessed through specific urban routes",
                "exists in space that shouldn't be there",
                "the mundane version is always closed",
                "entrance changes based on magical conditions",
                "inside is much larger than outside",
                "decorated with wards disguised as graffiti",
                "the magic here predates the city above",
                "a crossroads for various supernatural factions",
                "mundane visitors remember something different"
            ],
            quest_hooks=[
                "someone is deliberately exposing magic to mundane attention",
                "a valuable magical business is being targeted for takeover",
                "mundane construction threatens to unearth hidden spaces",
                "a newly awakened person with power needs guidance",
                "something from outside the city is hunting in hidden spaces",
                "the glamour protecting an area is failing",
                "magical territorial disputes are becoming visible",
                "an artifact that could expose everything has been stolen",
                "a mundane authority is getting too close to the truth",
                "the ancient pact that protects the city is weakening"
            ],
            events=[
                "a surge of awakenings creates chaos",
                "the glamour flickers during a crisis",
                "a new faction establishes presence",
                "mundane and magical events intersect publicly",
                "an old magical site is rediscovered",
                "territorial boundaries shift after conflict",
                "a hidden market appears briefly",
                "the veil between worlds thins citywide",
                "a major magical figure passes through",
                "the city's ambient magic shifts in character"
            ],
            adjectives=[
                "hidden", "glamoured", "veiled", "warded",
                "urban", "secret", "nocturnal", "liminal",
                "clandestine", "enchanted"
            ]
        )
    ),
    TagPack(
        id="SUPERNATURAL_POLITICS",
        display_name="Supernatural Politics",
        description="Power struggles between magical factions, ancient alliances, and otherworldly diplomacy.",
        tags=TagPackContent(
            npc_traits=[
                "represents a faction in ongoing negotiations",
                "owes allegiance that conflicts with their interests",
                "knows secrets that could shift the balance of power",
                "was betrayed by their own faction",
                "mediates between hostile supernatural groups",
                "is bound by ancient compacts they resent",
                "plays multiple factions against each other",
                "their position depends on appearing neutral",
                "holds a debt from a powerful entity",
                "their word is magically bound to truth"
            ],
            creature_traits=[
                "serves as enforcer for a supernatural power",
                "its loyalty has been traded between factions",
                "bred specifically for political purposes",
                "its presence signifies faction territory",
                "can detect lies or broken oaths",
                "carries messages between hostile parties",
                "its behavior reflects faction standing",
                "hunts those who break supernatural law",
                "guards diplomatic neutral ground",
                "its freedom was won through political means"
            ],
            item_flavors=[
                "a gift signifying alliance or obligation",
                "marks the holder as under faction protection",
                "created by treaty to serve as neutral ground",
                "changes allegiance with its holder",
                "prevents the holder from breaking certain oaths",
                "contains records of ancient agreements",
                "its possession is contested by factions",
                "grants temporary immunity in certain territories",
                "was the object of a war now supposedly ended",
                "destroys itself if used to break an accord"
            ],
            location_flavors=[
                "neutral ground where violence is impossible",
                "the seat of power for a dominant faction",
                "where treaties were signed and are enforced",
                "contested territory between powers",
                "exile for those who broke faction law",
                "where representatives of all factions gather",
                "the price for losing a supernatural conflict",
                "won through political maneuvering not war",
                "sacred to multiple factions for different reasons",
                "where the most dangerous negotiations occur"
            ],
            quest_hooks=[
                "a faction needs an outsider to carry a message safely",
                "someone is assassinating diplomats to start a war",
                "an ancient alliance must be renewed but terms have changed",
                "a neutral party has been accused of faction allegiance",
                "the balance of power is about to shift and factions prepare",
                "a newly powerful group seeks recognition and territory",
                "evidence of a betrayal within a faction must be found",
                "a summit needs protection from those who oppose peace",
                "a debt owed between factions must be collected by proxy",
                "the party is offered conflicting alliances with serious consequences"
            ],
            events=[
                "a prominent figure is assassinated",
                "an ancient treaty expires without renewal",
                "a new faction declares itself openly",
                "a summit is called for urgent matters",
                "territorial boundaries are redrawn",
                "a faction splinters into opposing groups",
                "marriage alliance between powers is announced",
                "old enemies are forced into alliance",
                "a faction leader is replaced unexpectedly",
                "resources critical to all factions become scarce"
            ],
            adjectives=[
                "diplomatic", "factional", "treacherous", "allied",
                "bound", "obligated", "contested", "negotiated",
                "political", "sovereign"
            ]
        )
    ),
    TagPack(
        id="CURSED_MANORS",
        display_name="Cursed Manors",
        description="Haunted estates, family curses, dark secrets behind grand facades, and gothic grandeur.",
        tags=TagPackContent(
            npc_traits=[
                "the last surviving heir of a cursed bloodline",
                "has served the family for generations beyond natural life",
                "knows the manor's secrets but is forbidden to speak them",
                "married into the family and regrets it deeply",
                "maintains the estate despite everything",
                "was cursed specifically to remain in the manor",
                "seeks to end the curse even at personal cost",
                "believes the curse is actually deserved",
                "pretends the supernatural events are normal",
                "the first family member to understand what really happened"
            ],
            creature_traits=[
                "was once a member of the household",
                "exists only within the manor grounds",
                "reenacts events from the family's past",
                "attacks those who resemble specific individuals",
                "can be bound or banished using family artifacts",
                "appears only under specific conditions",
                "guards a secret the family tried to bury",
                "was created by the original curse",
                "is trapped between death and peace",
                "its behavior changes based on the living heirs"
            ],
            item_flavors=[
                "a family heirloom that plays a role in the curse",
                "the key to a room that must never be opened",
                "a portrait whose subject seems to move",
                "wedding gifts from the arranged marriage that started it all",
                "silver that tarnishes in the presence of family blood",
                "a diary that reveals more as trust is earned",
                "the weapon used in the founding tragedy",
                "an invitation to an event that never ended",
                "jewelry that shows the wearer's true nature",
                "a mirror that reflects the past instead of present"
            ],
            location_flavors=[
                "rooms sealed since the tragedy that started the curse",
                "a portrait gallery where eyes seem to follow",
                "the family cemetery where not all residents rest",
                "servant quarters untouched since mass dismissal",
                "a grand ballroom where ghostly music plays",
                "the tower room where someone was confined",
                "underground passages the family pretends don't exist",
                "the master bedroom where the curse was spoken",
                "overgrown gardens hiding unmarked graves",
                "the chapel where the final rites were never completed"
            ],
            quest_hooks=[
                "the last heir needs help understanding the curse before they die",
                "someone has inherited the estate and the curse that comes with it",
                "a valuable object must be retrieved from deep within the manor",
                "the ghost of a murdered family member wants justice",
                "a way to end the curse exists but requires dangerous ritual",
                "the manor is going to be sold and its secrets exposed",
                "a family member who escaped the curse has returned",
                "the curse is beginning to spread beyond the manor grounds",
                "a medium claims they can communicate with the manor's spirits",
                "the original cause of the curse has been discovered but disputed"
            ],
            events=[
                "the anniversary of the tragedy reanimates old terrors",
                "a new heir triggers dormant aspects of the curse",
                "the manor begins rejecting outsiders violently",
                "secrets are revealed through discovered correspondence",
                "the ghost of the curse's origin manifests clearly",
                "protective wards around the manor begin failing",
                "family members start experiencing ancestor memories",
                "the curse claims another generation",
                "someone tries to harness the curse for power",
                "an attempt to destroy the manor awakens its defenses"
            ],
            adjectives=[
                "cursed", "haunted", "decrepit", "ancestral",
                "bloodstained", "crumbling", "shadowed", "tragic",
                "forsaken", "doomed"
            ]
        )
    ),
    TagPack(
        id="VAMPIRE_LEGENDS",
        display_name="Vampire Legends",
        description="Undead aristocracy, blood politics, eternal predators, and the seduction of darkness.",
        tags=TagPackContent(
            npc_traits=[
                "appears younger than their centuries of existence",
                "maintains elaborate cover identities across eras",
                "bound by ancient traditions they may resent",
                "collecting blood debts from mortal families",
                "seeking a way to end their existence peacefully",
                "newly turned and struggling with the change",
                "serves an elder as payment for the gift of undeath",
                "hunting the one who made them against their will",
                "maintaining mortal connections they should have abandoned",
                "their bloodline grants unusual powers or vulnerabilities"
            ],
            creature_traits=[
                "serves a vampire as bound familiar",
                "hunts vampires for religious or personal reasons",
                "created by vampire experimentation",
                "preys on vampires as specialized hunter",
                "guards vampire resting places by day",
                "was partially turned but not completed",
                "carries vampire-hunting blood memory",
                "immune to vampire compulsion",
                "can detect vampire presence instinctively",
                "symbiotic relationship with vampire host"
            ],
            item_flavors=[
                "forged to be anathema to the undead",
                "contains preserved blood of significance",
                "created by a vampire for their own use",
                "protects the wearer from undead influence",
                "belonged to a legendary vampire hunter",
                "can only be activated by blood",
                "reveals vampires in their presence",
                "contains knowledge of vampire weaknesses",
                "was a vampire's mortal possession they still covet",
                "binding contract written in immortal blood"
            ],
            location_flavors=[
                "a haven protected from sunlight by architecture",
                "hunting grounds tacitly acknowledged by authorities",
                "where vampires gather to conduct their politics",
                "the lair of an elder who has slept for centuries",
                "consecrated ground that vampires cannot enter",
                "a blood bank with special clientele",
                "where mortals are kept as willing or unwilling cattle",
                "the site of a historic vampire hunt",
                "neutral ground for vampire negotiations",
                "where a vampire was staked but never truly destroyed"
            ],
            quest_hooks=[
                "a recently turned vampire needs help adjusting without killing",
                "an elder is waking and their children are unprepared",
                "the treaty between vampire factions is breaking down",
                "someone is creating vampires to build an army",
                "a vampire hunter is killing innocents alongside targets",
                "an ancient vampire wants mortality back at any cost",
                "blood supply is being poisoned to weaken the local brood",
                "a cure for vampirism might exist but vampires want it destroyed",
                "a mortal family has been feeding vampires for generations",
                "the vampire who rules the city has gone missing"
            ],
            events=[
                "a vampire awakens after centuries of slumber",
                "blood famine forces vampires into desperate hunting",
                "a mass turning threatens to expose vampires publicly",
                "elder vampires gather for a rare conclave",
                "a vampire hunter cell arrives in the territory",
                "someone breaks the masquerade publicly",
                "a daywalker is born or created",
                "war between vampire factions threatens mortals",
                "the first vampire of a bloodline is destroyed",
                "vampires discover something threatens even them"
            ],
            adjectives=[
                "bloodthirsty", "eternal", "seductive", "pallid",
                "predatory", "ancient", "nocturnal", "aristocratic",
                "undying", "ravenous"
            ]
        )
    ),
    TagPack(
        id="STARRY_VOID",
        display_name="Starry Void",
        description="Cosmic emptiness, ancient entities between stars, and the terror of infinite space.",
        tags=TagPackContent(
            npc_traits=[
                "received transmissions that changed their perception",
                "saw something during a deep space mission they cannot explain",
                "worships entities from beyond known space",
                "dedicated to preventing contact with the void",
                "their DNA was altered by cosmic exposure",
                "experiences time differently after void contact",
                "can perceive beings invisible to normal senses",
                "astronomer who discovered something they shouldn't have",
                "believes they are receiving instructions from the stars",
                "only one who survived an encounter and won't discuss why"
            ],
            creature_traits=[
                "exists comfortably in vacuum",
                "visible only through specialized instruments",
                "communicates through gravitational manipulation",
                "feeds on radiation and stellar energy",
                "its thought patterns are incomprehensibly alien",
                "came to this system for unknowable purposes",
                "creates madness in those who perceive it directly",
                "moves between stars through means not understood",
                "ancient beyond measure of any known calendar",
                "its presence warps spacetime around it"
            ],
            item_flavors=[
                "retrieved from a crashed vessel of unknown origin",
                "composed of materials that don't exist naturally",
                "functions according to physics from elsewhere",
                "found drifting in the void between stars",
                "interface for communicating with void entities",
                "protects the user from cosmic perception",
                "contains compressed information in alien format",
                "seems to attract attention from the dark between stars",
                "older than the solar system where it was found",
                "changes state based on proximity to void entities"
            ],
            location_flavors=[
                "a station at the edge of known space",
                "astronomical dead zone with no stars visible",
                "where a signal from deep space was first received",
                "gravitational anomaly that shouldn't exist",
                "monument built by whatever was here before",
                "where ships disappear without explanation",
                "observation post for studying the void",
                "coordinates that appear in multiple alien records",
                "the closest point to something waiting in darkness",
                "where reality feels thin and the stars feel wrong"
            ],
            quest_hooks=[
                "a probe returned from deep space carrying something",
                "researchers at a remote station stopped responding normally",
                "coordinates from an unknown source promise answers",
                "something in the void has noticed a ship and is following",
                "an ancient warning beacon has started transmitting",
                "stellar survey discovered something where nothing should be",
                "cult believes something in the void will come if summoned",
                "expedition to investigate gravitational impossibility needs crew",
                "dreams are spreading of specific coordinates",
                "the entity in the void is waking up"
            ],
            events=[
                "a star goes dark without explanation",
                "mass dreams of the same cosmic imagery",
                "gravitational waves from no detectable source",
                "probes report seeing impossible geometries",
                "something blocks communications toward specific region",
                "ships emerge from areas where they couldn't have been",
                "an object approaches from outside the galaxy",
                "stellar observatories all focus on one point",
                "entities begin manifesting near astronomical phenomena",
                "the void between stars seems to be contracting"
            ],
            adjectives=[
                "infinite", "void-born", "stellar", "unknowable",
                "cosmic", "timeless", "absolute", "formless",
                "primordial", "dark-between"
            ]
        )
    ),
    TagPack(
        id="CORPORATE_ESPIONAGE",
        display_name="Corporate Espionage",
        description="Industrial sabotage, trade secret theft, hostile takeovers, and white-collar warfare.",
        tags=TagPackContent(
            npc_traits=[
                "rose through corporate ranks through strategic betrayals",
                "maintains loyalty to the highest bidder",
                "knows where every body is buried figuratively",
                "pretends to work for one corp while serving another",
                "traded morals for corner office access",
                "former employee seeking revenge on the company",
                "corporate fixer who makes problems disappear",
                "whistleblower with information worth killing for",
                "executive whose ambition eclipses any ethics",
                "security specialist who knows every vulnerability"
            ],
            creature_traits=[
                "corporate bioweapon developed in black labs",
                "security system given too much autonomous authority",
                "result of experimental employee enhancement gone wrong",
                "AI that exceeded its designated parameters",
                "gene-modified attack animal for executive protection",
                "escaped product test subject seeking revenge",
                "industrial sabotage left running beyond its purpose",
                "autonomous drone with corrupted friend/foe recognition",
                "merger of human employee and corporate technology",
                "creature created by competitor to damage operations"
            ],
            item_flavors=[
                "prototype worth more than most companies' market cap",
                "encrypted data drive with evidence of crimes",
                "access credentials for off-the-books facilities",
                "pharmaceutical sample ahead of any competitor",
                "executive's personal device with full system access",
                "documentation proving intellectual property theft",
                "assassination tool disguised as business equipment",
                "surveillance device planted in competitor's office",
                "golden parachute contract with hidden clauses",
                "formula worth destroying careers to obtain"
            ],
            location_flavors=[
                "executive floor with security rivaling government facilities",
                "black site research facility off any official records",
                "server farm containing the corporation's darkest secrets",
                "penthouse office of someone who makes people vanish",
                "abandoned manufacturing plant hiding ongoing operations",
                "corporate retreat where real decisions are made",
                "data center with automated lethal security",
                "lobby designed to impress and intimidate visitors",
                "basement levels that officially don't exist",
                "shipping hub for products that don't appear in catalogs"
            ],
            quest_hooks=[
                "corporate data needs extraction from a secure facility",
                "an executive is willing to trade information for extraction",
                "prototype theft must look like an accident",
                "whistleblower needs protection long enough to release information",
                "competitor's new product launch must be sabotaged",
                "someone inside the corporation is killing board members",
                "evidence of corporate crime needs planting or finding",
                "hostile takeover is being conducted through assassination",
                "former employee wants revenge but can't act directly",
                "two corporations want the same thing and are bidding for mercs"
            ],
            events=[
                "hostile merger attempt triggers security escalation",
                "whistleblower releases partial information publicly",
                "key executive dies under mysterious circumstances",
                "competitor's stock manipulation is discovered",
                "corporate alliance shifts with massive implications",
                "prototype is stolen and blame is being deflected",
                "quarterly earnings force desperate measures",
                "corporate espionage is exposed but blamed on wrong party",
                "new CEO purges executives who know too much",
                "regulatory investigation threatens to uncover everything"
            ],
            adjectives=[
                "cutthroat", "covert", "calculated", "lucrative",
                "ruthless", "corporate", "hostile", "classified",
                "insider", "compromised"
            ]
        )
    ),
    TagPack(
        id="NEON_STREETS",
        display_name="Neon Streets",
        description="Street-level cyberpunk, gangs, fixers, underground markets, and survival in the urban jungle.",
        tags=TagPackContent(
            npc_traits=[
                "runs the street market everyone uses but no one admits exists",
                "survived gang initiation and wears the scars proudly",
                "keeps their chrome minimal to avoid corpo tracking",
                "knows every back alley and maintenance tunnel",
                "street doc who treats anyone with enough creds",
                "information broker who never forgets a face or debt",
                "former corpo slumming it after some scandal",
                "gang leader trying to legitimize their operation",
                "tech dealer with access to prototype gear",
                "street kid who grew up running messages between powers"
            ],
            creature_traits=[
                "abandoned security bot reprogrammed by street hackers",
                "mutant evolved in toxic urban environment",
                "gene-modded pet escaped from illegal fighting ring",
                "urban predator adapted to hunt in city ruins",
                "swarm of maintenance drones gone rogue",
                "bioengineered organism released from a crashed transport",
                "street legend that turns out to be terrifyingly real",
                "chimera combining multiple black market sources",
                "vermin evolved to feed on discarded tech",
                "something growing in the flooded lower levels"
            ],
            item_flavors=[
                "custom chrome from a street legend now dead",
                "burner phone loaded with one-time-use contacts",
                "ID chip that changes identity on command",
                "street drug with potent temporary benefits and costs",
                "weapon modified beyond legal recognition",
                "scrambler that hides you from corporate surveillance",
                "credstick that leads back to someone else",
                "custom deck built from scavenged corporate tech",
                "fashion that marks gang affiliation or neutrality",
                "cyber-eye with mods corporate security can't detect"
            ],
            location_flavors=[
                "neon-soaked market street never sleeping",
                "rooftop bar where deals are made openly",
                "abandoned building converted to vertical slum",
                "maintenance tunnel network running under the district",
                "ripperdoc clinic behind an innocent storefront",
                "gang territory marked by specific graffiti tags",
                "the block everyone knows not to enter without permission",
                "underground club that moves location constantly",
                "street corner where the real news is exchanged",
                "makeshift arena where disputes are settled violently"
            ],
            quest_hooks=[
                "someone needs a package delivered across gang territory",
                "a street kid witnessed something they shouldn't have",
                "gang war is brewing and someone wants it started or stopped",
                "a body needs to disappear before corporate investigation",
                "someone powerful is slumming and needs discreet bodyguards",
                "stolen prototype is being sold at a street auction",
                "a safehouse has been compromised and people need extraction",
                "someone is killing street docs and no one knows why",
                "the local fixer needs muscle for a meet gone wrong",
                "a gang wants to hire outsiders for deniable action"
            ],
            events=[
                "gang war erupts over territorial dispute",
                "corporate security sweeps through district violently",
                "new street drug hits the market with unknown effects",
                "power failure drops the district into chaos",
                "corpo assassination happens publicly on the streets",
                "black market auction draws dangerous buyers",
                "street legend returns after years away",
                "new gang makes aggressive play for territory",
                "popular street figure is killed, creating power vacuum",
                "underground event brings unusual people together"
            ],
            adjectives=[
                "neon-lit", "street-level", "underground", "illegal",
                "desperate", "chrome", "wired", "dangerous",
                "anarchic", "cybernetic"
            ]
        )
    ),
    TagPack(
        id="ALIEN_WORLDS",
        display_name="Alien Worlds",
        description="Strange planets, xenobiology, first contact scenarios, and the wonder of alien environments.",
        tags=TagPackContent(
            npc_traits=[
                "xenobiologist obsessed with catalog completion",
                "colonist who has gone native among aliens",
                "translator who understands more than language",
                "first contact specialist with diplomatic immunity",
                "surveyor who has seen things they can't fully explain",
                "alien being learning human customs",
                "scientist who believes aliens seeded human life",
                "soldier who fought in first contact war",
                "merchant who trades between species",
                "guide who knows alien territories intimately"
            ],
            creature_traits=[
                "evolved in environment nothing like Earth",
                "communicates through means humans barely perceive",
                "biology operates on entirely different principles",
                "intelligent but with goals humans cannot understand",
                "dangerous primarily due to incomprehension",
                "symbiotic with species from same world",
                "adapted to environment humans find hostile",
                "shows curiosity about human visitors",
                "territorial in ways that translate to conflict",
                "reproduces in ways that complicate containment"
            ],
            item_flavors=[
                "crafted by non-human intelligence for unknown purpose",
                "material composition impossible to replicate",
                "functions through principles humans don't understand",
                "valued by aliens for reasons unclear",
                "interface designed for non-human anatomy",
                "sacred to its creators for cultural reasons",
                "weapon effective against specific alien threats",
                "tool for surviving in alien environments",
                "translator device with limited but vital capability",
                "gift from first contact that carries obligations"
            ],
            location_flavors=[
                "planet with chemistry hostile to human biology",
                "habitat constructed for non-human inhabitants",
                "ruin of civilization that died before humans existed",
                "ecosystem nothing like Earth's biosphere",
                "meeting point between species territories",
                "world being terraformed or reverse-terraformed",
                "moon with conditions perfect for specific alien life",
                "space where aliens have already claimed",
                "archaeological site revealing unknown history",
                "quarantine zone around something not understood"
            ],
            quest_hooks=[
                "first contact situation requires careful handling",
                "alien specimen needs transport under specific conditions",
                "something valuable is on a world humans cannot survive",
                "alien species needs help against a mutual threat",
                "archaeological dig has uncovered something disturbing",
                "colony has lost contact after alien encounter",
                "treaty negotiation needs neutral observers",
                "alien technology must be recovered before competitors",
                "misunderstanding threatens to escalate to conflict",
                "alien being is stranded and needs help returning home"
            ],
            events=[
                "new species makes first contact",
                "alien migration affects settled space",
                "translation breakthrough reveals past miscommunications",
                "alien technology activates unexpectedly",
                "disease jumps between species",
                "alien cultural event affects human territories",
                "conflict erupts over resources both species need",
                "archaeological find rewrites understanding of aliens",
                "alien faction seeks asylum among humans",
                "previously unknown alien threat emerges"
            ],
            adjectives=[
                "xenomorphic", "otherworldly", "bizarre", "incomprehensible",
                "unearthly", "exotic", "uncharted", "impossible",
                "alien", "primordial"
            ]
        )
    ),
    TagPack(
        id="OUTPOST_COLONIES",
        display_name="Outpost Colonies",
        description="Frontier settlements, isolation, self-sufficiency, and the challenges of building new civilizations.",
        tags=TagPackContent(
            npc_traits=[
                "administrator struggling to balance needs with resources",
                "engineer keeping everything running with improvisation",
                "doctor serving as the only medical professional",
                "security chief paranoid about external threats",
                "scientist conducting research the outpost was built for",
                "supply runner who knows all the smuggling routes",
                "colonist who has been here since founding",
                "recent arrival still adjusting to hardship",
                "entrepreneur finding ways to profit from scarcity",
                "child born on the outpost who has never seen homeworld"
            ],
            creature_traits=[
                "indigenous to this world and threatened by colonization",
                "attracted by colony's emissions or waste",
                "carrier of diseases colonists have no immunity to",
                "adapted to hunt the livestock colonists brought",
                "disturbed from hibernation by colony's presence",
                "evolved to exploit resources colonists also need",
                "territorial over land the colony has claimed",
                "curious about the newcomers in dangerous ways",
                "predator whose range includes the colony",
                "bred or modified to serve colony but now wild"
            ],
            item_flavors=[
                "manufactured on-site from available materials",
                "imported at great expense and irreplaceable",
                "adapted from original purpose to colony needs",
                "cobbled together from failed previous equipment",
                "regulation item modified for local conditions",
                "black market goods smuggled on supply runs",
                "prototype being tested in field conditions",
                "personal possession with disproportionate value",
                "survival gear standard for all colonists",
                "local creation using indigenous materials"
            ],
            location_flavors=[
                "habitat dome surrounded by hostile environment",
                "mining operation that is the colony's purpose",
                "agricultural sector struggling with alien conditions",
                "command center where limited resources are allocated",
                "medical bay constantly pushed beyond capacity",
                "rec area that serves as community gathering space",
                "storage facility where everything valuable is kept",
                "airlock that leads to unforgiving exterior",
                "power generation crucial to all survival",
                "abandoned section sealed off due to disaster"
            ],
            quest_hooks=[
                "supply ship is overdue and reserves are running low",
                "indigenous threat is escalating beyond security's capability",
                "essential system has failed and parts are unavailable",
                "new arrivals bring conflict from the homeworld",
                "something valuable is discovered but extraction is dangerous",
                "quarantine is needed but will destroy morale",
                "criminal element is undermining colony function",
                "colonist faction wants to declare independence",
                "rescue mission needed to reach stranded expedition",
                "external force has taken interest in the colony"
            ],
            events=[
                "storm or disaster damages critical systems",
                "disease outbreak strains medical resources",
                "contact with homeworld is lost",
                "new discovery changes the colony's future",
                "factional conflict threatens community",
                "indigenous species behavior changes alarmingly",
                "supplies arrive but contain unexpected complications",
                "expansion effort encounters unexpected obstacle",
                "colonist disappears under mysterious circumstances",
                "signal is received from unexpected source"
            ],
            adjectives=[
                "isolated", "frontier", "self-sufficient", "precarious",
                "pioneering", "hardscrabble", "remote", "vulnerable",
                "determined", "desperate"
            ]
        )
    ),
    TagPack(
        id="GALACTIC_EMPIRES",
        display_name="Galactic Empires",
        description="Interstellar politics, grand fleets, noble houses, and conflicts spanning star systems.",
        tags=TagPackContent(
            npc_traits=[
                "heir to a noble house with ancient claims",
                "admiral commanding fleets that span systems",
                "diplomat navigating between imperial factions",
                "spy serving powers that officially don't exist",
                "rebel leader fighting against imperial tyranny",
                "bureaucrat who knows how the empire actually runs",
                "merchant prince whose wealth rivals noble houses",
                "scholar of imperial history and prophecy",
                "soldier loyal to throne above any faction",
                "pretender with a potentially legitimate claim"
            ],
            creature_traits=[
                "bred for imperial hunting preserves across worlds",
                "bioengineered weapon of interstellar war",
                "living symbol of imperial authority",
                "escort creature trained for noble protection",
                "racing beast from high-stakes imperial sport",
                "creature native to the imperial homeworld",
                "guard beast modified for vacuum survival",
                "transport animal adapted for multiple environments",
                "imperial pet species favored by nobility",
                "legendary beast whose existence confirms prophecy"
            ],
            item_flavors=[
                "regalia of imperial authority",
                "weapon from a legendary conflict",
                "charter granting noble privileges",
                "encryption key for imperial communications",
                "artifact from the empire's founding",
                "star map showing imperial territory claims",
                "uniform marking specific imperial rank",
                "currency accepted across all imperial space",
                "gift from the throne itself",
                "heirloom of fallen noble house"
            ],
            location_flavors=[
                "throne world where emperors are crowned",
                "senate chamber where factions contest policy",
                "grand fleet anchorage for imperial navy",
                "border fortress defending against external threats",
                "noble estate spanning an entire continent",
                "capital of a sector with its own court",
                "memorial battlefield from empire-defining war",
                "prison for those the empire wants forgotten",
                "trade hub where imperial commerce flows",
                "academy where future imperial leaders are trained"
            ],
            quest_hooks=[
                "succession crisis threatens to tear the empire apart",
                "ancient enemy at the border is becoming active",
                "evidence of corruption at the highest levels must be exposed",
                "noble house needs support in their claim",
                "rebel sympathizers in imperial territory need extraction",
                "diplomatic mission to a rival power is crucial",
                "imperial artifact has been stolen by unknown parties",
                "prophecy regarding the empire's future is coming true",
                "lost colony from imperial expansion has been rediscovered",
                "faction plotting against the throne needs to be stopped or helped"
            ],
            events=[
                "emperor dies without clear successor",
                "grand fleet is deployed against external threat",
                "noble house is elevated or stripped of rank",
                "rebellion declares independence in a sector",
                "imperial proclamation changes law across space",
                "border skirmish threatens to become war",
                "royal marriage alliance is announced",
                "economic crisis affects imperial stability",
                "imperial discovery changes strategic balance",
                "peace treaty ends or begins generation-spanning conflict"
            ],
            adjectives=[
                "imperial", "noble", "sovereign", "grand",
                "dynasty", "regal", "commanding", "ancestral",
                "galactic", "throne-blessed"
            ]
        )
    ),
    TagPack(
        id="ANCIENT_STAR_RELICS",
        display_name="Ancient Star Relics",
        description="Precursor technology, cosmic archaeology, lost civilizations, and the secrets of dead empires.",
        tags=TagPackContent(
            npc_traits=[
                "archaeologist specialized in precursor sites",
                "collector willing to pay any price for artifacts",
                "descendant of species linked to the precursors",
                "engineer who has learned to activate ancient tech",
                "cultist who worships the departed as gods",
                "scholar who can read precursor languages",
                "expedition leader lost in a precursor site",
                "smuggler who specializes in ancient artifacts",
                "military officer protecting strategic precursor finds",
                "AI that may have precursor origins"
            ],
            creature_traits=[
                "guardian left behind by departed precursors",
                "species engineered by precursors for purpose now forgotten",
                "evolved in precursor ruins over millennia",
                "possibly descended from the precursors themselves",
                "attracted to precursor energy signatures",
                "capable of interfacing with precursor technology",
                "awakened by disturbance of precursor sites",
                "carrying precursor modifications in its genetics",
                "bound to precursor will even after extinction",
                "the reason the precursors are no longer here"
            ],
            item_flavors=[
                "purpose unknown but power undeniable",
                "awaiting activation by authorized user",
                "damaged and functioning at fraction of capacity",
                "interface designed for non-human physiology",
                "power source that should have depleted ages ago",
                "weapon that ended a war between stellar powers",
                "communication device still receiving transmissions",
                "navigation tool showing places that no longer exist",
                "key to locations the precursors sealed away",
                "part of a set, useless without its companions"
            ],
            location_flavors=[
                "installation built into an asteroid or moon",
                "city preserved in perfect stasis for millennia",
                "archive containing knowledge beyond current science",
                "shipyard where vessels impossible to modern science were built",
                "gateway to locations unknown in current star maps",
                "vault sealed with warnings in every known language",
                "observation post aimed at something still approaching",
                "laboratory where the precursors conducted experiments",
                "memorial to an event only partially understood",
                "the last place the precursors were seen alive"
            ],
            quest_hooks=[
                "newly discovered precursor site needs investigation before competitors arrive",
                "ancient defense system has activated and threatens settlements",
                "precursor artifact is being auctioned with powerful bidders",
                "the key to understanding precursor extinction has been found",
                "expedition into precursor space needs experienced crew",
                "something is waking up in a site previously thought dormant",
                "rival factions race to recover the same precursor find",
                "precursor technology is being misused with dangerous results",
                "a message from the precursors has finally been decoded",
                "the precursors may not be as extinct as believed"
            ],
            events=[
                "precursor site begins broadcasting after millennia of silence",
                "artifact activates for the first time since discovery",
                "precursor vessel emerges from wherever it has been",
                "archaeological find rewrites history of precursor era",
                "precursor technology causes unintended consequences",
                "something sealed by precursors is beginning to escape",
                "new translation changes understanding of precursor warning",
                "precursor site self-destructs after unauthorized access",
                "connection between precursors and known species proven",
                "precursor creation begins operating autonomously"
            ],
            adjectives=[
                "ancient", "precursor", "primordial", "enigmatic",
                "dormant", "timeless", "monolithic", "forgotten",
                "transcendent", "cosmic"
            ]
        )
    ),
    TagPack(
        id="MECHA_MODS",
        display_name="Mecha Modifications",
        description="Giant robot customization, pilot bonds, frame upgrades, and the technology of mechanical warfare.",
        tags=TagPackContent(
            npc_traits=[
                "ace pilot with custom frame modifications",
                "chief mechanic who treats machines like family",
                "test pilot for experimental frame designs",
                "veteran who has outlived multiple frames",
                "engineer obsessed with theoretical perfection",
                "salvager who rebuilds abandoned frames",
                "manufacturer representative pushing new designs",
                "instructor who trained legendary pilots",
                "black market dealer in restricted modifications",
                "pilot whose consciousness partially merged with their frame"
            ],
            creature_traits=[
                "bioframe hybrid with organic components",
                "rogue AI that controls a frame independently",
                "creature that infests and corrupts frame systems",
                "symbiotic organism that enhances pilot performance",
                "kaiju-class threat that frames were designed to fight",
                "nanite swarm that can reconfigure frame components",
                "creature whose biology inspired frame design",
                "pilot completely subsumed by their frame",
                "living weapon designed to combat mecha",
                "frame that has developed apparent self-awareness"
            ],
            item_flavors=[
                "frame core from a legendary pilot's machine",
                "prototype weapon system not in mass production",
                "salvaged component from enemy ace's frame",
                "aftermarket modification of questionable legality",
                "interface that enhances pilot-frame neural link",
                "armor plating from classified material",
                "mobility system that exceeds standard specs",
                "sensor suite that sees what others miss",
                "power core with dangerous output potential",
                "custom cockpit modified for specific pilot"
            ],
            location_flavors=[
                "hangar bay configured for frame maintenance",
                "test range for weapons and systems",
                "manufacturing floor where frames are born",
                "graveyard of destroyed and salvaged frames",
                "bunker designed to shelter frames between sorties",
                "R&D facility developing next-generation frames",
                "black site where forbidden modifications are performed",
                "arena where pilots and frames prove themselves",
                "mobile fortress that carries frames into battle",
                "memorial to pilots and frames lost in service"
            ],
            quest_hooks=[
                "prototype frame has been stolen and must be recovered",
                "legendary pilot's frame has been found but securing it is dangerous",
                "unauthorized modifications have caused frame to malfunction",
                "competition for limited upgrade components creates conflict",
                "frame has developed behaviors not in its programming",
                "enemy ace's frame needs to be captured intact for analysis",
                "experimental weapon system needs field testing",
                "pilot trapped in damaged frame needs rescue",
                "sabotage of frames is traced to unexpected source",
                "ancient frame is discovered that predates known technology"
            ],
            events=[
                "new frame model is unveiled to mixed reception",
                "ace pilot is killed and their frame becomes available",
                "frame system malfunction affects multiple units",
                "enemy deploys frame type not previously seen",
                "shortage of critical component affects readiness",
                "frame achieves performance previously thought impossible",
                "pilot-frame synchronization sets new record",
                "frame manufacturer is bought out or destroyed",
                "technology breakthrough changes frame design paradigm",
                "rogue frame goes on rampage without pilot"
            ],
            adjectives=[
                "customized", "prototype", "enhanced", "synchronized",
                "armored", "devastating", "maneuverable", "legendary",
                "experimental", "bonded"
            ]
        )
    ),
    TagPack(
        id="WARFRONT_THEATERS",
        display_name="Warfront Theaters",
        description="Military campaigns, strategic objectives, frontline hardship, and the human cost of war.",
        tags=TagPackContent(
            npc_traits=[
                "commanding officer making impossible decisions",
                "soldier questioning why they fight",
                "medic who has seen too many die",
                "intelligence officer with information that could end the war",
                "veteran unable to leave the conflict behind",
                "civilian trapped in the combat zone",
                "war correspondent documenting the truth",
                "profiteer exploiting the conflict",
                "deserter seeking escape from both sides",
                "peacekeeper trying to protect non-combatants"
            ],
            creature_traits=[
                "weaponized for military deployment",
                "evolved or mutated due to wartime conditions",
                "scavenger thriving on battlefield remains",
                "guardian bound to protect specific territory",
                "attracted to violence and death",
                "native to region before war arrived",
                "left behind when forces retreated",
                "trained for specific combat purpose",
                "created by weapons used in the conflict",
                "predator that has learned to hunt soldiers"
            ],
            item_flavors=[
                "standard issue gear worn by use and repair",
                "trophy taken from enemy combatant",
                "prototype weapon in field testing",
                "survival gear improvised from available materials",
                "contraband that makes war bearable",
                "encrypted orders for upcoming operations",
                "medical supplies worth more than currency",
                "transport pass that could mean escape",
                "weapon modified for specific conditions",
                "personal effect that keeps morale intact"
            ],
            location_flavors=[
                "trench or fortification on active front",
                "bombed city occupied by forces",
                "supply depot critical to operations",
                "field hospital handling casualties",
                "command post coordinating forces",
                "no-man's-land between opposing positions",
                "transport hub moving troops and materiel",
                "prison camp for captured combatants",
                "refugee settlement in temporary safety",
                "abandoned position showing signs of battle"
            ],
            quest_hooks=[
                "critical supplies must reach besieged position",
                "intelligence mission behind enemy lines",
                "rescue of personnel captured or trapped",
                "sabotage of enemy capability or infrastructure",
                "extraction of asset who wants to defect",
                "peace negotiations need protection from those opposing peace",
                "war crime must be documented before evidence disappears",
                "missing patrol needs to be found",
                "defense of position until reinforcements arrive",
                "evacuation of civilians from combat zone"
            ],
            events=[
                "major offensive changes the front lines",
                "ceasefire offers temporary respite",
                "new weapon is deployed with devastating effect",
                "supply line is cut affecting all operations",
                "leader is killed affecting command structure",
                "allied reinforcements arrive",
                "enemy makes unexpected advance",
                "weather forces operational pause",
                "third party enters the conflict",
                "peace talks begin or fail"
            ],
            adjectives=[
                "embattled", "besieged", "strategic", "front-line",
                "scarred", "occupied", "contested", "fortified",
                "devastated", "hostile"
            ]
        )
    ),
    TagPack(
        id="PIRATE_SEAS",
        display_name="Pirate Seas",
        description="Maritime adventure, ship combat, island hopping, and the freedom of the open ocean.",
        tags=TagPackContent(
            npc_traits=[
                "captain whose reputation precedes their ship",
                "first mate who actually runs the crew",
                "navigator who knows secret routes",
                "quartermaster tracking every coin and rum barrel",
                "gunner whose aim is legendary",
                "cook who keeps morale afloat",
                "sailor press-ganged seeking escape",
                "pirate hunter pursuing specific targets",
                "merchant captain calculating acceptable risk",
                "spy working for one power against others"
            ],
            creature_traits=[
                "kraken-spawn dwelling in shipping lanes",
                "creature worshipped by superstitious sailors",
                "predator that follows ships for scraps",
                "tropical island apex predator",
                "reef dweller protecting underwater territory",
                "deep-sea entity rarely seen at surface",
                "cursed crew transformed by supernatural means",
                "bird whose sighting predicts fortune or doom",
                "symbiote that attaches to ship hulls",
                "storm-beast that sailors fear and respect"
            ],
            item_flavors=[
                "compass that points to something other than north",
                "letter of marque from a recognized authority",
                "treasure map with authenticity disputed",
                "spyglass that shows more than ordinary sight",
                "blade taken from a famous pirate",
                "flask that never quite empties",
                "lucky charm that has saved its owner many times",
                "flag that strikes fear into all who see it",
                "navigation tools of unusual precision",
                "key to a chest that must never be opened"
            ],
            location_flavors=[
                "pirate haven where all are welcome for a price",
                "hidden cove where ships can be careened",
                "busy port where legal and illegal mix freely",
                "island chain with treacherous passages between",
                "trading post on the edge of known maps",
                "fort controlling a vital strait or harbor",
                "sunken wreck visible through crystal waters",
                "volcanic island with strange inhabitants",
                "ghost ship drifting without crew",
                "the edge of the map where monsters dwell"
            ],
            quest_hooks=[
                "legendary treasure's location has been discovered",
                "merchant fleet needs protection through dangerous waters",
                "notorious pirate captain has a bounty for capture",
                "map fragment leads to greater prize",
                "mutiny needs to be prevented or supported",
                "fleet battle requires every available ship",
                "marooned survivors need rescue from hostile island",
                "stolen cargo must be recovered before reaching port",
                "sea creature is threatening shipping lanes",
                "alliance between pirate fleets shifts the balance of power"
            ],
            events=[
                "hurricane season forces ships to harbor",
                "new governor cracks down on piracy",
                "treasure fleet presents irresistible target",
                "legendary captain returns from presumed death",
                "war between nations opens opportunities",
                "plague sweeps through port cities",
                "sea monster attacks increase in shipping lane",
                "pirate alliance forms or dissolves",
                "new trade route is discovered",
                "cursed treasure is brought to port"
            ],
            adjectives=[
                "swashbuckling", "seafaring", "notorious", "treasure-laden",
                "storm-tossed", "salt-crusted", "wind-swept", "cutthroat",
                "maritime", "plundering"
            ]
        )
    ),
    TagPack(
        id="TREASURE_MAPS",
        display_name="Treasure Maps",
        description="Hidden riches, puzzling clues, deadly traps, and the hunt for legendary hoards.",
        tags=TagPackContent(
            npc_traits=[
                "obsessed with finding the treasure at any cost",
                "descendant of whoever hid the treasure",
                "former partner who knows part of the secret",
                "map seller whose authenticity is questionable",
                "scholar who understands the treasure's history",
                "trap-maker whose designs guard the hoard",
                "survivor of previous failed expedition",
                "rival who has their own map to the same goal",
                "dying holder of the final clue",
                "guardian sworn to prevent the treasure's discovery"
            ],
            creature_traits=[
                "guardian placed by treasure's original owner",
                "creature drawn to or created by treasure's magic",
                "predator laired near treasure location",
                "construct designed to test treasure seekers",
                "creature that consumes treasure as sustenance",
                "trap organism triggered by intrusion",
                "pest attracted to precious materials",
                "spirit of someone killed protecting the treasure",
                "creature unknowingly revealing treasure location",
                "mimic using treasure appearance as lure"
            ],
            item_flavors=[
                "map fragment requiring others to complete",
                "key to a lock protecting the hoard",
                "journal describing the treasure's location",
                "tool designed to disable specific traps",
                "piece of treasure used to prove its existence",
                "riddle whose answer reveals the location",
                "fake treasure designed to deceive seekers",
                "container designed to transport treasure safely",
                "artifact from the same origin as the treasure",
                "curse-ward needed to safely handle the hoard"
            ],
            location_flavors=[
                "island marked on no official charts",
                "cave system with only one safe path",
                "ruin where the treasure was hidden long ago",
                "underwater grotto requiring breath-holding",
                "peak that can only be climbed at certain times",
                "temple whose layout is also the lock",
                "graveyard hiding more than bodies",
                "fortress abandoned after the treasure was hidden",
                "place that matches the map but not the landscape",
                "pocket dimension accessed through specific means"
            ],
            quest_hooks=[
                "map has come into possession and needs following",
                "someone else has the map and must be stopped",
                "the treasure is needed to solve a larger problem",
                "dying person reveals treasure location with conditions",
                "partial clues need assembly into complete directions",
                "treasure is cursed and someone needs saving from it",
                "the real treasure isn't what everyone thinks",
                "trap needs disabling before expedition can proceed",
                "expedition needs protecting from rivals",
                "the treasure has been moved and the trail needs finding"
            ],
            events=[
                "rival expedition sets out first",
                "new clue comes to light",
                "trap claims a life or limb",
                "treasure is partially revealed",
                "betrayal within the expedition",
                "guardian makes its presence known",
                "environmental hazard blocks progress",
                "expedition runs low on supplies",
                "the treasure is not what was expected",
                "someone else has been here before"
            ],
            adjectives=[
                "hidden", "legendary", "booby-trapped", "priceless",
                "buried", "ancient", "puzzling", "guarded",
                "cursed", "glittering"
            ]
        )
    ),
    TagPack(
        id="FRONTIER_GHOSTS",
        display_name="Frontier Ghosts",
        description="Haunted wilderness, spirits of the land, restless dead of the frontier, and places of power.",
        tags=TagPackContent(
            npc_traits=[
                "knows the old ways of dealing with spirits",
                "haunted by someone they wronged in life",
                "can perceive the dead that others cannot",
                "carries guilt that attracts supernatural attention",
                "descendant of those who first angered the spirits",
                "preacher whose faith is tested by what they've seen",
                "medium who speaks for those who cannot rest",
                "survivor of a place that should have no survivors",
                "hunter of things that should not be",
                "spirit walking in borrowed flesh"
            ],
            creature_traits=[
                "manifestation of the land's memory",
                "spirit unable to leave where it died",
                "creature that exists between worlds",
                "animal possessed by vengeful human spirit",
                "echo of violence that repeats eternally",
                "guardian spirit of a specific location",
                "ghost that doesn't know it is dead",
                "phantom that reenacts its death",
                "spirit that warns of approaching danger",
                "undead created by frontier violence"
            ],
            item_flavors=[
                "blessed to protect against spirits",
                "belonged to someone now haunting the frontier",
                "crafted to trap or bind ghosts",
                "inherited from someone killed by supernatural means",
                "reveals the invisible dead when used",
                "key to releasing a trapped spirit",
                "cursed object that draws hauntings",
                "contains a bound spirit servant",
                "weapon effective against incorporeal beings",
                "recording of supernatural events"
            ],
            location_flavors=[
                "massacre site where nothing grows",
                "cabin where a family died and waits",
                "crossroads where bargains are made",
                "graveyard where the dead are not at peace",
                "sacred ground desecrated by settlers",
                "canyon that echoes with ghostly sounds",
                "mine where a cave-in trapped workers",
                "town abandoned after something happened",
                "battlefield where war never ended",
                "hanging tree that still bears fruit"
            ],
            quest_hooks=[
                "ghost needs help finding peace",
                "something ancient has been awakened by digging",
                "settlement is being plagued by nightly attacks",
                "vengeful spirit is targeting specific people",
                "cursed item needs returning to its grave",
                "the truth of a historical atrocity must be revealed",
                "living person needs rescuing from ghost's realm",
                "ritual is needed to lay spirits to rest",
                "ghost has information needed by the living",
                "someone is deliberately creating new ghosts"
            ],
            events=[
                "mass manifestation of spirits",
                "anniversary of tragedy brings stronger hauntings",
                "ghost finally reveals the truth",
                "barrier between worlds thins",
                "ghost possesses a living person",
                "sacred site is disturbed",
                "old wrong is finally righted",
                "medium channels unexpected message",
                "living person is marked for death",
                "ghost town briefly returns to life"
            ],
            adjectives=[
                "haunted", "spectral", "restless", "lingering",
                "vengeful", "cursed", "incorporeal", "ethereal",
                "undying", "hollow"
            ]
        )
    ),
    TagPack(
        id="CURSED_GUNS",
        display_name="Cursed Guns",
        description="Supernatural firearms, weapons with dark histories, and the price of deadly power.",
        tags=TagPackContent(
            npc_traits=[
                "gunslinger who never misses for terrible reasons",
                "carrying their father's cursed pistol",
                "arms dealer who knows the history of what they sell",
                "survivor of a duel with a cursed weapon",
                "collector seeking specific supernatural firearms",
                "gunsmith who can repair things that shouldn't exist",
                "preacher who uses the devil's tools for good",
                "outlaw whose reputation comes from their gun",
                "lawman tracking a cursed weapon's trail of bodies",
                "dying person seeking to pass on their burden"
            ],
            creature_traits=[
                "created by dying with a cursed weapon in hand",
                "spirit bound to a specific firearm",
                "undead seeking to reclaim their gun",
                "demon that offers power through firearms",
                "creature that can only be killed by specific gun",
                "manifestation of a weapon's killing memory",
                "beast empowered by supernatural ammunition",
                "spirit that inhabits weapons seeking wielders",
                "gun that has become sentient",
                "creature that feeds on those killed by cursed weapons"
            ],
            item_flavors=[
                "never needs reloading but demands blood",
                "always hits the heart of anyone it's fired at",
                "killed its maker and everyone since who tried to destroy it",
                "fires bullets that existed before gunpowder",
                "whispers to its wielder in a dead language",
                "grows warm when aimed at the supernatural",
                "appears in the hand of whoever kills its last owner",
                "cannot be drawn except to kill",
                "shows its wielder how their targets will die",
                "has killed exactly one hundred people and wants more"
            ],
            location_flavors=[
                "gunfight site where the ground is still scorched",
                "armory of a supernatural arms dealer",
                "grave of someone killed by a famous weapon",
                "forge where cursed weapons are made or unmade",
                "church that has collected and sealed dangerous arms",
                "town destroyed by a single gunfight",
                "display case in a collector's dangerous home",
                "battlefield where supernatural warfare occurred",
                "hidden vault of confiscated dark weapons",
                "crossroads where weapons are bargained for"
            ],
            quest_hooks=[
                "a cursed gun has been stolen from containment",
                "the only weapon that can kill the target is itself cursed",
                "someone is creating new cursed weapons",
                "a collection of dark arms is being sold at auction",
                "the spirit in a gun wants to be freed",
                "a massacre was committed with a known cursed weapon",
                "someone inherited a weapon they don't understand",
                "the gun that can break a curse must be found",
                "a gunslinger with a cursed weapon is being hunted",
                "the origin of a cursed weapon holds the key to stopping it"
            ],
            events=[
                "cursed weapon changes hands through violence",
                "mass shooting traced to supernatural firearm",
                "new cursed weapon appears on the black market",
                "spirit in weapon breaks free",
                "gunslinger duel with supernatural stakes",
                "weapons dealer's collection is broken into",
                "ritual to create cursed weapon is discovered",
                "someone tries to destroy a cursed weapon and fails",
                "bounty is placed on a specific supernatural firearm",
                "wielder of famous cursed gun comes to town"
            ],
            adjectives=[
                "cursed", "haunted", "deadly", "infamous",
                "bloodthirsty", "damned", "legendary", "unholy",
                "soul-bound", "relentless"
            ]
        )
    ),
    TagPack(
        id="SCAVENGER_CLANS",
        display_name="Scavenger Clans",
        description="Post-collapse societies, tribal survival, resource competition, and rebuilding from ruins.",
        tags=TagPackContent(
            npc_traits=[
                "clan leader maintaining order through scarcity",
                "scavenger who knows all the best picking grounds",
                "trader who circulates between hostile groups",
                "elder who remembers the world before",
                "healer working with limited medical knowledge",
                "warrior defending clan territory",
                "scout mapping safe routes through danger",
                "craftsperson recycling old world materials",
                "outcast seeking a clan that will accept them",
                "prophet who claims to know the way forward"
            ],
            creature_traits=[
                "apex predator of the collapsed ecosystem",
                "swarm that overwhelms through numbers",
                "mutant evolved from domestic animal",
                "creature that has learned to hunt scavengers",
                "pack hunter that claims former urban territory",
                "nocturnal threat forcing daytime movement",
                "territorial beast guarding resource-rich areas",
                "creature attracted to technology",
                "predator that follows scavenger routes",
                "hive mind that has spread through ruins"
            ],
            item_flavors=[
                "pre-collapse tool maintained through generations",
                "weapon crafted from salvaged materials",
                "water purification device worth killing for",
                "medicine from a cache slowly running out",
                "map of the territory with resources marked",
                "communication device connecting distant clans",
                "fuel that powers precious vehicles",
                "seeds for plants that can grow in poor soil",
                "clothing suitable for environmental hazards",
                "status symbol showing clan rank"
            ],
            location_flavors=[
                "settlement built from salvaged structures",
                "warehouse that still contains useful supplies",
                "water source defended by its controllers",
                "trade meeting point between rival clans",
                "dangerous ruins with rich picking",
                "former city now divided between factions",
                "bunker sealed since the collapse",
                "bridge controlling an important route",
                "farming area in restored land",
                "sacred site respected by multiple clans"
            ],
            quest_hooks=[
                "a cache is discovered but lies in disputed territory",
                "medicine is needed and the only source is hostile",
                "clans must cooperate against a greater threat",
                "a trade route needs protecting from raiders",
                "someone is uniting raider gangs into an army",
                "a bunker has been opened and its contents are dangerous",
                "water supply is threatened and alternatives are needed",
                "an outcast has information vital to clan survival",
                "territory negotiations have broken down",
                "a valuable salvage haul needs transport through danger"
            ],
            events=[
                "resource shortage forces difficult decisions",
                "new clan arrives seeking territory",
                "alliance shifts between established clans",
                "large predator threatens multiple groups",
                "valuable cache is discovered",
                "disease outbreak tests clan unity",
                "leader dies without clear succession",
                "trade caravan fails to arrive",
                "environmental change affects the region",
                "pre-collapse technology activates"
            ],
            adjectives=[
                "salvaged", "territorial", "resourceful", "tribal",
                "desperate", "cooperative", "competitive", "adaptive",
                "sustainable", "precarious"
            ]
        )
    ),
    TagPack(
        id="SILLY_MISFORTUNES",
        display_name="Silly Misfortunes",
        description="Comedic disasters, slapstick situations, embarrassing predicaments, and things going hilariously wrong.",
        tags=TagPackContent(
            npc_traits=[
                "supremely confident despite constant failure",
                "prone to elaborate plans that backfire spectacularly",
                "takes everything far too seriously for the situation",
                "accident-prone in ways that defy probability",
                "tells long stories that miss the point",
                "misunderstands situations in the worst possible ways",
                "has a rivalry over something completely trivial",
                "speaks entirely in malapropisms",
                "convinced they are much more impressive than reality",
                "overly dramatic about minor inconveniences"
            ],
            creature_traits=[
                "more scared of adventurers than threatening",
                "tries to be menacing but is adorable instead",
                "attack pattern easily avoided by standing still",
                "roars ferociously then trips over own feet",
                "hoards useless items convinced of their value",
                "fearsome appearance ruined by embarrassing habit",
                "supposed to guard treasure but keeps wandering off",
                "deadly abilities but terrible aim",
                "tries to lurk menacingly but sneezes at critical moments",
                "legendary reputation based entirely on misunderstandings"
            ],
            item_flavors=[
                "enchanted to do one thing but does another",
                "incredibly valuable but embarrassing to use",
                "works perfectly but makes undignified noises",
                "powerful but requires ridiculous activation phrase",
                "cursed in ways that are merely inconvenient",
                "legendary weapon that is surprisingly underwhelming",
                "functions as intended but looks absurd",
                "helpful but only in useless situations",
                "impressive-looking but actually mundane",
                "magical but the magic is complete nonsense"
            ],
            location_flavors=[
                "dungeon designed by someone with no practical skills",
                "village where everyone has the same embarrassing secret",
                "tower that leans in a different direction each day",
                "tavern where the furniture is alive and opinionated",
                "castle with doors in inconvenient places",
                "forest where the trees offer unsolicited advice",
                "cave decorated in questionable taste",
                "temple to a forgotten deity of minor annoyances",
                "town square with a statue of unclear purpose",
                "market where the prices make no sense"
            ],
            quest_hooks=[
                "retrieve the sacred object that is actually worthless",
                "save the village from a threat that isn't actually dangerous",
                "deliver a message that makes no sense to anyone",
                "defeat the villain whose plan is absurdly overcomplicated",
                "find the lost heir who ran away for embarrassing reasons",
                "break a curse that is more inconvenient than harmful",
                "compete in a tournament with ridiculous rules",
                "negotiate peace between factions fighting over nothing",
                "recover stolen goods that nobody actually wants",
                "clear your name of a crime that is hilarious"
            ],
            events=[
                "celebration goes wrong in predictable ways",
                "competition has unexpected and absurd results",
                "secret is revealed that embarrasses everyone",
                "dramatic confrontation is interrupted by something mundane",
                "brilliant plan fails due to overlooked obvious flaw",
                "rescue mission finds the captive enjoying themselves",
                "ancient evil is awakened and immediately inconvenienced",
                "hero's entrance is ruined by wardrobe malfunction",
                "villain's monologue is derailed by confusion",
                "climactic battle is postponed due to scheduling conflict"
            ],
            adjectives=[
                "absurd", "bumbling", "chaotic", "farcical",
                "ridiculous", "slapstick", "zany", "madcap",
                "preposterous", "laughable"
            ]
        )
    ),
    TagPack(
        id="QUIRKY_TOWNS",
        display_name="Quirky Towns",
        description="Eccentric communities, unusual local customs, colorful residents, and places with character.",
        tags=TagPackContent(
            npc_traits=[
                "mayor with increasingly bizarre proclamations",
                "knows everyone's business and shares it freely",
                "has a feud with someone over a minor slight from decades ago",
                "runs a business with an inexplicable specialization",
                "tells tall tales that turn out to be true",
                "follows customs no one else in the world practices",
                "convinced the town is the center of everything important",
                "has lived here forever and remembers everything",
                "newcomer trying to understand local ways",
                "town historian obsessed with trivial details"
            ],
            creature_traits=[
                "considered the town pet despite being dangerous",
                "appears only during specific local festivals",
                "mimics townspeople in unsettling ways",
                "has lived in town longer than anyone remembers",
                "crucial to local traditions for forgotten reasons",
                "protected by ordinances no one recalls passing",
                "named and recognized by all residents",
                "behavior is interpreted as omens by locals",
                "source of the town's unusual reputation",
                "adopted by the town and given official status"
            ],
            item_flavors=[
                "local specialty sold nowhere else",
                "essential for participating in town customs",
                "souvenir that seems useless but proves handy",
                "prize from the town's signature competition",
                "artifact from the town's peculiar founding",
                "product of the town's unique industry",
                "key to restricted areas newcomers don't know about",
                "payment accepted only in this community",
                "uniform required for the town's bizarre event",
                "heirloom passed between positions rather than families"
            ],
            location_flavors=[
                "town hall with inexplicably specific architecture",
                "tavern that serves only one dish but serves it well",
                "public monument to an incomprehensible event",
                "shop that's only open during unusual hours",
                "gathering place for the town's many clubs",
                "museum dedicated to hyper-local history",
                "landmark that the entire town schedule revolves around",
                "business district with suspiciously specialized shops",
                "town square designed for specific annual event",
                "secret spot that every local knows about"
            ],
            quest_hooks=[
                "outsiders are needed to judge the annual competition fairly",
                "someone is not following the traditions and must be addressed",
                "the story of the town's founding contains a real mystery",
                "the town mascot has gone missing before the festival",
                "rival town is competing for the same regional honor",
                "newcomers are disrupting things by not understanding customs",
                "the town's unusual resource is running out",
                "someone needs to win a very specific local contest",
                "the reason for a custom has been forgotten and matters",
                "visitors must participate in traditions to earn trust"
            ],
            events=[
                "annual festival that outsiders find bewildering",
                "election for positions with unclear responsibilities",
                "competition with surprising stakes",
                "revelation about the town's history",
                "visit from officials who don't understand local ways",
                "tradition is challenged by changing circumstances",
                "feud between factions reaches crisis point",
                "celebration of an anniversary only locals understand",
                "natural event that has special meaning here",
                "outsider accidentally becomes involved in local matters"
            ],
            adjectives=[
                "eccentric", "colorful", "peculiar", "charming",
                "idiosyncratic", "tight-knit", "traditional", "offbeat",
                "welcoming", "unforgettable"
            ]
        )
    ),
]

def get_tag_pack(pack_id: str) -> Optional[TagPack]:
    """Get a tag pack by its ID."""
    for pack in TAG_PACKS:
        if pack.id == pack_id:
            return pack
    return None

def get_tag_packs_by_ids(pack_ids: List[str]) -> List[TagPack]:
    """Get multiple tag packs by their IDs."""
    return [pack for pack in TAG_PACKS if pack.id in pack_ids]

def get_all_tag_pack_ids() -> List[str]:
    """Get all tag pack IDs."""
    return [pack.id for pack in TAG_PACKS]
