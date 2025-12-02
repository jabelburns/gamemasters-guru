def _scale(base: int, factor: float, clamp=(1, 30)):
    v = int(round(base * factor))
    return max(clamp[0], min(clamp[1], v))

# Deterministic template based on tags/mode/alignment
def base_stat_block(tags: list[str], mode: str, alignment: float) -> dict:
    # Baseline varies by mode
    if mode == "monster":
        cr, hp_base, ac = 3.0, 45, 13
    elif mode == "companion":
        cr, hp_base, ac = 1.0, 22, 12
    else:  # familiar
        cr, hp_base, ac = 0.25, 7, 11

    # Alignment affects aggression vs. utility
    offense_factor = 0.6 + (1 - alignment) * 0.7  # evil → more offense
    defense_factor = 0.6 + alignment * 0.7       # wholesome → more defense

    # Tags map to archetypes
    kind = "Construct"
    if "canine" in tags: kind = "Beast (Canine)"
    if "feline" in tags: kind = "Beast (Feline)"
    if "construct" in tags: kind = "Construct"

    stats = {
        "cr": cr,
        "ac": _scale(ac, defense_factor, (8, 20)),
        "hp": _scale(hp_base, defense_factor, (5, 200)),
        "str": _scale(10, offense_factor),
        "dex": _scale(10, 0.9 + alignment * 0.4),
        "con": _scale(10, defense_factor),
        "int": _scale(10, 0.9 + (1 - alignment) * 0.2),
        "wis": _scale(10, 0.9 + alignment * 0.2),
        "cha": _scale(10, 0.9 + alignment * 0.3),
    }

    # Calculate modifiers
    def modifier(score):
        return (score - 10) // 2
    
    str_mod = modifier(stats["str"])
    dex_mod = modifier(stats["dex"])
    wis_mod = modifier(stats["wis"])
    
    # HP dice based on CR
    if mode == "monster":
        hp_dice = "6d8 + 12"
    elif mode == "companion":
        hp_dice = "4d8 + 4"
    else:
        hp_dice = "2d4"
    
    # Speed
    speed = "30 ft."
    if kind.startswith("Beast (Feline)"):
        speed = "40 ft., climb 30 ft."
    elif kind.startswith("Beast (Canine)"):
        speed = "40 ft."
    
    # Flavor based on kind
    if kind.startswith("Beast (Canine)"):
        features = "Pack Tactics\nKeen Hearing and Smell"
        actions = f"Multiattack: Makes two attacks: one bite and one claw\nBite: +{str_mod+2} to hit, 1d8+{str_mod} piercing damage\nClaw: +{str_mod+2} to hit, 1d6+{str_mod} slashing damage"
        attacks = f"Bite +{str_mod+2} to hit, 1d8+{str_mod} piercing; Claw +{str_mod+2} to hit, 1d6+{str_mod} slashing"
        skills = f"Perception +{wis_mod+2}, Stealth +{dex_mod+2}"
        senses = f"darkvision 60 ft., passive Perception {12+wis_mod}"
        resistances = ""
        lore = f"This loyal {kind.lower()} was transformed by ancient magic, retaining its pack instincts while gaining supernatural awareness and ferocity."
    elif kind.startswith("Beast (Feline)"):
        features = "Pounce\nNine Lives (1/day)\nShadowstep"
        actions = f"Multiattack: Makes two claw attacks\nClaw: +{dex_mod+2} to hit, 1d6+{dex_mod} slashing damage\nBite: +{dex_mod+2} to hit, 1d8+{dex_mod} piercing damage"
        attacks = f"Claw +{dex_mod+2} to hit, 1d6+{dex_mod} slashing; Bite +{dex_mod+2} to hit, 1d8+{dex_mod} piercing"
        skills = f"Perception +{wis_mod+2}, Stealth +{dex_mod+4}, Acrobatics +{dex_mod+2}"
        senses = f"darkvision 60 ft., passive Perception {12+wis_mod}"
        resistances = ""
        lore = f"This agile {kind.lower()} possesses mystical grace and otherworldly cunning, moving between shadows with supernatural ease."
    elif kind == "Construct":
        features = "Immovable Stance\nBrick Bash\nReconfigure"
        actions = f"Slam: +{str_mod+2} to hit, 2d6+{str_mod} bludgeoning damage\nReconstruct: Regains 2d8 hit points (Recharge 5-6)"
        attacks = f"Slam +{str_mod+2} to hit, 2d6+{str_mod} bludgeoning"
        skills = f"Athletics +{str_mod+2}"
        senses = f"darkvision 120 ft., passive Perception {10+wis_mod}"
        resistances = "resistant to poison; immune to psychic"
        lore = f"Forged from arcane materials and bound with powerful enchantments, this {kind.lower()} serves with unwavering determination."
    else:
        features = "Uncanny Trick\nImprovisedAttack\nQuirk Aura"
        actions = f"Strike: +{str_mod+2} to hit, 1d8+{str_mod} damage\nQuirk Blast: Ranged spell attack +{wis_mod+2} to hit, 1d10 force damage"
        attacks = f"Strike +{str_mod+2} to hit, 1d8+{str_mod} damage"
        skills = f"Perception +{wis_mod+2}"
        senses = f"passive Perception {10+wis_mod}"
        resistances = ""
        lore = f"This mysterious creature defies classification, its origins shrouded in enigma and its nature unpredictable."
    
    # Spells and legendary features based on CR
    spells = ""
    bonus_actions = ""
    legendary_actions = ""
    legendary_resistance = ""
    
    if cr >= 5:
        legendary_actions = "The creature can take 3 legendary actions, choosing from the options below. Only one legendary action can be used at a time."
    if cr >= 10:
        legendary_resistance = "Legendary Resistance (3/Day): If the creature fails a saving throw, it can choose to succeed instead."

    return {
        "kind": kind,
        **stats,
        "hp_dice": hp_dice,
        "speed": speed,
        "skills": skills,
        "senses": senses,
        "resistances": resistances,
        "features": features,
        "actions": actions,
        "attacks": attacks,
        "spells": spells,
        "bonus_actions": bonus_actions,
        "legendary_actions": legendary_actions,
        "legendary_resistance": legendary_resistance,
        "abilities": features,  # Keep for backward compatibility
        "traits": skills,  # Keep for backward compatibility
        "lore": lore,
    }
