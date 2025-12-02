from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, Frame
from pathlib import Path
import uuid

def get_safe_id(data: dict, prefix: str = "") -> str:
    """Get ID from dict, or generate a temporary UUID if not present."""
    item_id = data.get('id')
    if item_id:
        return str(item_id)
    return f"{prefix}{str(uuid.uuid4()).replace('-', '')[:16]}"

def get_system_label(system: str) -> str:
    """Get the display label for a TTRPG system."""
    labels = {
        'DND_5E': "D&D 5e (SRD 5.1)",
        'DND_3_5E': "D&D 3.5e (SRD 3.5)",
        'PF1E': "Pathfinder 1e",
        'PF2E': "Pathfinder 2e",
        'OSR': "OSR (Old School)",
        'GMG_2D6': "GMG 2d6 Narrative",
        'GMG_TAGS': "GMG Tags",
        'GMG_DESCRIPTOR': "GMG Descriptor"
    }
    return labels.get(system, "D&D 5e (SRD 5.1)")

def get_system_disclaimer(system: str) -> str:
    """Get the disclaimer text for a TTRPG system."""
    disclaimers = {
        'DND_5E': "This content uses the D&D 5e SRD 5.1 under the Open Gaming License. Not affiliated with Wizards of the Coast.",
        'DND_3_5E': "This content uses the D&D 3.5e SRD under the Open Gaming License. Not affiliated with Wizards of the Coast.",
        'PF1E': "This content uses the Pathfinder Reference Document. Not affiliated with Paizo Inc.",
        'PF2E': "This content uses the Pathfinder 2e open-licensed material. Not affiliated with Paizo Inc.",
        'OSR': "This content is compatible with old-school renaissance games. Original material for personal use.",
        'GMG_2D6': "GameMasters.guru 2d6 Narrative System. Original content for personal tabletop use.",
        'GMG_TAGS': "GameMasters.guru Tags System. Original content for personal tabletop use.",
        'GMG_DESCRIPTOR': "GameMasters.guru Descriptor System. Original content for personal tabletop use."
    }
    return disclaimers.get(system, disclaimers['DND_5E'])

def wrap_text(text: str, max_width: int = 80) -> str:
    """Wrap text to max_width characters per line, breaking long words if needed."""
    words = text.split()
    lines = []
    current_line = []
    current_length = 0
    
    for word in words:
        if len(word) > max_width:
            if current_line:
                lines.append(' '.join(current_line))
                current_line = []
                current_length = 0
            for i in range(0, len(word), max_width):
                lines.append(word[i:i+max_width])
            continue
            
        word_length = len(word) + (1 if current_line else 0)
        if current_length + word_length > max_width:
            if current_line:
                lines.append(' '.join(current_line))
                current_line = [word]
                current_length = len(word)
        else:
            current_line.append(word)
            current_length += word_length
    
    if current_line:
        lines.append(' '.join(current_line))
    
    return '\n'.join(lines)

def draw_stat_box(c, x, y, label, value, box_size=50):
    """Draw a D&D style stat box with label and value."""
    c.setStrokeColorRGB(0.2, 0.2, 0.2)
    c.setFillColorRGB(0.95, 0.95, 0.95)
    c.roundRect(x, y, box_size, box_size, 5, stroke=1, fill=1)
    
    c.setFillColorRGB(0, 0, 0)
    c.setFont("Helvetica-Bold", 8)
    c.drawCentredString(x + box_size/2, y + box_size - 12, label)
    
    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(x + box_size/2, y + 15, str(value))

def calculate_modifier(score: int) -> str:
    """Calculate D&D 5e ability modifier."""
    mod = (score - 10) // 2
    return f"+{mod}" if mod >= 0 else str(mod)

def estimate_section_height(content, max_width, line_height=11):
    """Estimate the height needed for a section's content."""
    if not content or content.strip() == "":
        return 25
    
    wrapped = wrap_text(content, max_width=int(max_width / 4.5))
    lines = wrapped.split('\n')
    return 25 + (len(lines) * line_height)

def draw_section(c, x, y, title, content, max_width, max_lines=None):
    """Draw a labeled section with content."""
    line_height = 11
    
    # Title
    c.setFont("Helvetica-Bold", 10)
    c.setFillColorRGB(0.5, 0.1, 0.1)
    c.drawString(x, y, title.upper())
    
    # Underline
    c.setStrokeColorRGB(0.5, 0.1, 0.1)
    c.setLineWidth(0.5)
    c.line(x, y - 2, x + max_width, y - 2)
    
    # Content
    c.setFont("Helvetica", 8)
    c.setFillColorRGB(0, 0, 0)
    
    if not content or content.strip() == "":
        return y - 15
    
    text = c.beginText(x, y - 14)
    text.setFont("Helvetica", 8)
    text.setLeading(line_height)
    
    wrapped = wrap_text(content, max_width=int(max_width / 4.5))
    lines = wrapped.split('\n')
    if max_lines:
        lines = lines[:max_lines]
    
    for line in lines:
        text.textLine(line)
    c.drawText(text)
    
    return y - 14 - (len(lines) * line_height)

def creature_pdf(creature: dict, portrait_path: str | None, out_path: str) -> str:
    """Generate complete D&D 5e (SRD) or Pathfinder 2e stat block PDF matching creature sheet layout."""
    p = Path(out_path)
    p.parent.mkdir(parents=True, exist_ok=True)

    c = canvas.Canvas(str(p), pagesize=letter)
    width, height = letter
    margin = 36
    
    # TOP ROW - Portrait and Basic Info
    portrait_size = 140
    portrait_x = margin
    portrait_y = height - margin - portrait_size
    
    # Draw portrait - handle both Object Storage and local paths
    temp_portrait_path = None
    actual_portrait_path = None
    
    if portrait_path:
        try:
            # Check if this is an Object Storage URL
            if portrait_path.startswith("/storage/"):
                from app.utils.object_storage import ObjectStorageService, OBJECT_STORAGE_AVAILABLE
                if OBJECT_STORAGE_AVAILABLE:
                    print(f"[PDF] Downloading portrait from Object Storage: {portrait_path}")
                    storage_service = ObjectStorageService()
                    storage_key = portrait_path.replace("/storage/", "")
                    image_bytes = storage_service.download_image(storage_key)
                    
                    # Save to temp file for PDF generation
                    temp_portrait_path = Path(f"exports/temp_pdf_portrait_{creature['name'][:20]}.png")
                    temp_portrait_path.write_bytes(image_bytes)
                    actual_portrait_path = temp_portrait_path
                    print(f"[PDF] Downloaded to temp file: {temp_portrait_path}")
            else:
                # Local file path
                local_path = Path(portrait_path)
                if local_path.exists():
                    actual_portrait_path = local_path
                    
            # Draw the portrait if we have a valid path
            if actual_portrait_path and actual_portrait_path.exists():
                c.setStrokeColorRGB(0.3, 0.3, 0.3)
                c.setLineWidth(1)
                c.rect(portrait_x, portrait_y, portrait_size, portrait_size, stroke=1, fill=0)
                
                img = ImageReader(str(actual_portrait_path))
                c.drawImage(img, portrait_x + 1, portrait_y + 1, 
                           width=portrait_size - 2, height=portrait_size - 2, 
                           preserveAspectRatio=True, mask='auto')
                print(f"[PDF] Successfully embedded portrait in PDF")
        except Exception as e:
            print(f"[PDF ERROR] Failed to load portrait: {e}")
            # Continue without portrait
    
    # Right side info
    info_x = portrait_x + portrait_size + 15
    info_y = height - margin - 10
    
    # Name
    c.setFont("Helvetica-Bold", 20)
    c.setFillColorRGB(0.5, 0.1, 0.1)
    c.drawString(info_x, info_y, creature['name'])
    
    # Type
    c.setFont("Helvetica", 11)
    c.setFillColorRGB(0, 0, 0)
    info_y -= 20
    c.drawString(info_x, info_y, creature.get('kind', 'Creature'))
    
    # System Label
    info_y -= 16
    c.setFont("Helvetica", 8)
    c.setFillColorRGB(0.4, 0.4, 0.4)
    system_val = creature.get('system', 'DND_5E')
    system_label = get_system_label(system_val)
    c.drawString(info_x, info_y, f"System: {system_label}")
    
    # HP / Hit Dice
    info_y -= 18
    c.setFont("Helvetica-Bold", 9)
    c.setFillColorRGB(0.5, 0.1, 0.1)
    c.drawString(info_x, info_y, "Hit Points: ")
    c.setFont("Helvetica", 9)
    c.setFillColorRGB(0, 0, 0)
    hp_text = f"{creature['hp']} ({creature.get('hp_dice', '')})"
    c.drawString(info_x + 52, info_y, hp_text)
    
    # AC
    info_y -= 14
    c.setFont("Helvetica-Bold", 9)
    c.setFillColorRGB(0.5, 0.1, 0.1)
    c.drawString(info_x, info_y, "AC: ")
    c.setFont("Helvetica", 9)
    c.setFillColorRGB(0, 0, 0)
    c.drawString(info_x + 18, info_y, str(creature['ac']))
    
    # Speed
    info_y -= 14
    c.setFont("Helvetica-Bold", 9)
    c.setFillColorRGB(0.5, 0.1, 0.1)
    c.drawString(info_x, info_y, "Speed: ")
    c.setFont("Helvetica", 9)
    c.setFillColorRGB(0, 0, 0)
    c.drawString(info_x + 32, info_y, creature.get('speed', '30 ft.'))
    
    # ABILITY SCORES ROW
    y_stats = portrait_y - 20
    stat_box_size = 42
    stat_spacing = 48
    
    stats = [
        ("STR", creature['str']),
        ("DEX", creature['dex']),
        ("CON", creature['con']),
        ("INT", creature['int']),
        ("WIS", creature['wis']),
        ("CHA", creature['cha'])
    ]
    
    for i, (label, value) in enumerate(stats):
        x = margin + (i * stat_spacing)
        draw_stat_box(c, x, y_stats, label, value, stat_box_size)
        
        # Draw modifier below
        mod = calculate_modifier(value)
        c.setFont("Helvetica", 8)
        c.setFillColorRGB(0.3, 0.3, 0.3)
        c.drawCentredString(x + stat_box_size/2, y_stats - 12, mod)
    
    # MAIN BODY SECTIONS
    section_width = width - 2 * margin
    y_pos = y_stats - 30
    bottom_margin = 50
    
    def check_page_break(y_current, content, section_width):
        """Check if we need a new page and return the correct y position."""
        if not content:
            return y_current
        needed_height = estimate_section_height(content, section_width)
        if y_current - needed_height < bottom_margin:
            c.showPage()
            return height - margin
        return y_current
    
    # Features/Traits
    if creature.get('features'):
        y_pos = check_page_break(y_pos, creature['features'], section_width)
        y_pos = draw_section(c, margin, y_pos, "Features / Traits", 
                            creature['features'], section_width) - 8
    
    # Skills
    if creature.get('skills'):
        y_pos = check_page_break(y_pos, creature['skills'], section_width)
        y_pos = draw_section(c, margin, y_pos, "Skills", 
                            creature['skills'], section_width) - 8
    
    # Senses
    if creature.get('senses'):
        y_pos = check_page_break(y_pos, creature['senses'], section_width)
        y_pos = draw_section(c, margin, y_pos, "Senses", 
                            creature['senses'], section_width) - 8
    
    # Resistances
    if creature.get('resistances'):
        y_pos = check_page_break(y_pos, creature['resistances'], section_width)
        y_pos = draw_section(c, margin, y_pos, "Resistances / Vulnerabilities", 
                            creature['resistances'], section_width) - 8
    
    # CR
    if y_pos < bottom_margin + 30:
        c.showPage()
        y_pos = height - margin
    y_pos -= 12
    c.setFont("Helvetica-Bold", 10)
    c.setFillColorRGB(0.5, 0.1, 0.1)
    c.drawString(margin, y_pos, f"Challenge Rating: {creature['cr']}")
    y_pos -= 12
    
    # Actions
    if creature.get('actions'):
        y_pos = check_page_break(y_pos, creature['actions'], section_width)
        y_pos = draw_section(c, margin, y_pos, "Actions", 
                            creature['actions'], section_width) - 8
    
    # Attacks
    if creature.get('attacks'):
        y_pos = check_page_break(y_pos, creature['attacks'], section_width)
        y_pos = draw_section(c, margin, y_pos, "Attacks", 
                            creature['attacks'], section_width) - 8
    
    # Spells
    if creature.get('spells') and creature['spells'].strip():
        y_pos = check_page_break(y_pos, creature['spells'], section_width)
        y_pos = draw_section(c, margin, y_pos, "Spells", 
                            creature['spells'], section_width) - 8
    
    # Bonus Actions
    if creature.get('bonus_actions') and creature['bonus_actions'].strip():
        y_pos = check_page_break(y_pos, creature['bonus_actions'], section_width)
        y_pos = draw_section(c, margin, y_pos, "Bonus Actions", 
                            creature['bonus_actions'], section_width) - 8
    
    # Legendary Actions
    if creature.get('legendary_actions') and creature['legendary_actions'].strip():
        y_pos = check_page_break(y_pos, creature['legendary_actions'], section_width)
        y_pos = draw_section(c, margin, y_pos, "Legendary Actions", 
                            creature['legendary_actions'], section_width) - 8
    
    # Legendary Resistance
    if creature.get('legendary_resistance') and creature['legendary_resistance'].strip():
        y_pos = check_page_break(y_pos, creature['legendary_resistance'], section_width)
        y_pos = draw_section(c, margin, y_pos, "Legendary Resistance", 
                            creature['legendary_resistance'], section_width) - 8
    
    # Lore (always at the end)
    if creature.get('lore'):
        y_pos = check_page_break(y_pos, creature['lore'], section_width)
        y_pos = draw_section(c, margin, y_pos, "Lore", 
                            creature['lore'], section_width) - 8

    # Footer with disclaimer
    c.setFont("Helvetica", 7)
    c.setFillColorRGB(0.5, 0.5, 0.5)
    disclaimer = get_system_disclaimer(system_val)
    c.drawCentredString(width/2, 30, disclaimer)
    c.drawCentredString(width/2, 20, "Generated by NPC Designer")
    
    c.save()
    
    # Cleanup temp portrait file if it was created
    if temp_portrait_path and temp_portrait_path.exists():
        try:
            temp_portrait_path.unlink()
            print(f"[PDF] Cleaned up temp portrait file")
        except Exception as e:
            print(f"[PDF WARNING] Failed to delete temp file: {e}")
    
    return str(p)


def item_pdf(item: dict) -> str:
    """Generate a PDF stat block for a magic item (D&D 5e or PF2e)."""
    # Create output directory if needed
    out_dir = Path("outputs/pdfs")
    out_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate unique filename
    item_id = get_safe_id(item)
    item_name = item.get('name', 'Unknown_Item').replace(' ', '_')
    out_path = out_dir / f"{item_name}_{item_id[:8]}_stats.pdf"
    
    c = canvas.Canvas(str(out_path), pagesize=letter)
    width, height = letter
    margin = 50
    section_width = width - (margin * 2)
    
    system = item.get('system', 'DND_5E')
    system_label = get_system_label(system)
    
    # Handle item image - download from Object Storage if needed
    image_path = item.get('image_path')
    temp_image_path = None
    actual_image_path = None
    
    if image_path:
        try:
            if image_path.startswith("/storage/"):
                from app.utils.object_storage import ObjectStorageService, OBJECT_STORAGE_AVAILABLE
                if OBJECT_STORAGE_AVAILABLE:
                    print(f"[PDF] Downloading item image from Object Storage: {image_path}")
                    storage_service = ObjectStorageService()
                    storage_key = image_path.replace("/storage/", "")
                    image_bytes = storage_service.download_image(storage_key)
                    
                    if image_bytes:
                        temp_image_path = Path(f"exports/temp_pdf_item_{item_id[:8]}.png")
                        temp_image_path.parent.mkdir(parents=True, exist_ok=True)
                        temp_image_path.write_bytes(image_bytes)
                        actual_image_path = temp_image_path
                        print(f"[PDF] Downloaded item image to temp file: {temp_image_path}")
                    else:
                        print(f"[PDF WARNING] Failed to download item image from storage: {storage_key}")
            elif image_path.startswith("/generated/"):
                local_path = Path(image_path.replace("/generated/", "exports/"))
                if local_path.exists():
                    actual_image_path = local_path
                else:
                    alt_path = Path(image_path.lstrip("/"))
                    if alt_path.exists():
                        actual_image_path = alt_path
            else:
                local_path = Path(image_path.lstrip("/"))
                if local_path.exists():
                    actual_image_path = local_path
        except Exception as e:
            print(f"[PDF ERROR] Failed to load item image: {e}")
    
    # Header background - taller if we have an image
    header_height = 180 if actual_image_path else 120
    c.setFillColorRGB(0.12, 0.12, 0.16)
    c.rect(0, height - header_height, width, header_height, fill=1)
    
    # Draw item image if available (centered at top)
    if actual_image_path and actual_image_path.exists():
        try:
            image_size = 100
            image_x = (width - image_size) / 2
            image_y = height - image_size - 15
            
            c.setStrokeColorRGB(0.5, 0.4, 0.3)
            c.setLineWidth(2)
            c.roundRect(image_x - 3, image_y - 3, image_size + 6, image_size + 6, 5, stroke=1, fill=0)
            
            img = ImageReader(str(actual_image_path))
            c.drawImage(img, image_x, image_y, width=image_size, height=image_size, 
                       preserveAspectRatio=True, mask='auto')
            print(f"[PDF] Successfully embedded item image in PDF")
        except Exception as e:
            print(f"[PDF ERROR] Failed to embed item image: {e}")
    
    # Title - adjust position based on whether we have an image
    title_y = height - 140 if actual_image_path else height - 50
    c.setFillColorRGB(0.9, 0.85, 0.7)
    c.setFont("Helvetica-Bold", 24)
    c.drawCentredString(width/2, title_y, item.get('name', 'Unknown Item'))
    
    # Subtitle with type and rarity
    c.setFont("Helvetica", 12)
    c.setFillColorRGB(0.7, 0.7, 0.7)
    item_type = item.get('item_type', 'Item')
    rarity = item.get('rarity', 'Common')
    c.drawCentredString(width/2, title_y - 25, f"{item_type} | {rarity} | {system_label}")
    
    # Theme tags if any
    theme_tags = item.get('theme_tags', [])
    if theme_tags:
        c.setFont("Helvetica-Oblique", 10)
        c.setFillColorRGB(0.6, 0.6, 0.8)
        c.drawCentredString(width/2, title_y - 45, f"Themes: {', '.join(theme_tags)}")
    
    y_pos = height - header_height - 30
    
    # System-specific info box
    c.setFillColorRGB(0.95, 0.95, 0.95)
    c.roundRect(margin, y_pos - 60, section_width, 55, 5, fill=1, stroke=1)
    
    c.setFillColorRGB(0, 0, 0)
    c.setFont("Helvetica-Bold", 10)
    
    if system == "PF2E":
        # PF2e specific display
        c.drawString(margin + 10, y_pos - 20, f"Level: {item.get('item_level', 1)}")
        c.drawString(margin + 100, y_pos - 20, f"Bulk: {item.get('bulk', '1')}")
        
        pf2e_traits = item.get('pf2e_traits', [])
        if pf2e_traits:
            c.setFont("Helvetica", 9)
            c.drawString(margin + 10, y_pos - 35, f"Traits: {', '.join(pf2e_traits)}")
        
        activation = item.get('activation', '')
        if activation:
            c.setFont("Helvetica", 9)
            c.drawString(margin + 10, y_pos - 50, f"Activation: {activation}")
    else:
        # D&D 5e specific display
        attunement = item.get('attunement', False)
        attunement_str = "Requires Attunement" if attunement else "No Attunement Required"
        c.drawString(margin + 10, y_pos - 20, attunement_str)
        
        stats = item.get('stats', {})
        if isinstance(stats, dict):
            if stats.get('damage'):
                c.setFont("Helvetica", 9)
                c.drawString(margin + 10, y_pos - 35, f"Damage: {stats['damage']}")
            if stats.get('ac_bonus'):
                c.setFont("Helvetica", 9)
                c.drawString(margin + 200, y_pos - 35, f"AC Bonus: {stats['ac_bonus']}")
            if stats.get('charges'):
                c.setFont("Helvetica", 9)
                c.drawString(margin + 10, y_pos - 50, f"Charges: {stats['charges']}")
    
    y_pos -= 80
    
    # Flavor text
    flavor = item.get('flavor', '')
    if flavor:
        c.setFont("Helvetica-Oblique", 10)
        c.setFillColorRGB(0.3, 0.3, 0.3)
        wrapped_flavor = wrap_text(flavor, max_width=80)
        for line in wrapped_flavor.split('\n'):
            c.drawString(margin, y_pos, line)
            y_pos -= 12
        y_pos -= 10
    
    # Effects section
    effects = item.get('effects', '')
    if effects:
        y_pos = draw_section(c, margin, y_pos, "Effects", effects, section_width) - 15
    
    # Drawbacks section
    drawbacks = item.get('drawbacks', '')
    if drawbacks and drawbacks.strip():
        y_pos = draw_section(c, margin, y_pos, "Drawbacks", drawbacks, section_width) - 15
    
    # Lore section
    lore = item.get('lore', '')
    if lore:
        y_pos = draw_section(c, margin, y_pos, "Lore & History", lore, section_width) - 15
    
    # Footer with disclaimer
    c.setFont("Helvetica", 7)
    c.setFillColorRGB(0.5, 0.5, 0.5)
    disclaimer = get_system_disclaimer(system)
    c.drawCentredString(width/2, 30, disclaimer)
    c.drawCentredString(width/2, 20, "Generated by NPC Designer")
    
    c.save()
    
    # Cleanup temp image file if it was created
    if temp_image_path and temp_image_path.exists():
        try:
            temp_image_path.unlink()
            print(f"[PDF] Cleaned up temp item image file")
        except Exception as e:
            print(f"[PDF WARNING] Failed to delete temp file: {e}")
    
    return str(out_path)


def loot_pdf(loot: dict, out_dir: str = "exports") -> str:
    """Generate a PDF for a loot bundle."""
    loot_id = get_safe_id(loot)
    out_path = Path(out_dir) / f"loot_{loot_id}.pdf"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    
    width, height = letter
    c = canvas.Canvas(str(out_path), pagesize=letter)
    margin = 50
    section_width = width - 2 * margin
    
    system = loot.get('system', 'DND_5E')
    system_name = get_system_label(system)
    
    # Handle loot image - download from Object Storage if needed
    image_path = loot.get('image_path')
    temp_image_path = None
    actual_image_path = None
    
    if image_path:
        try:
            if image_path.startswith("/storage/"):
                from app.utils.object_storage import ObjectStorageService, OBJECT_STORAGE_AVAILABLE
                if OBJECT_STORAGE_AVAILABLE:
                    print(f"[PDF] Downloading loot image from Object Storage: {image_path}")
                    storage_service = ObjectStorageService()
                    storage_key = image_path.replace("/storage/", "")
                    image_bytes = storage_service.download_image(storage_key)
                    
                    if image_bytes:
                        temp_image_path = Path(f"exports/temp_pdf_loot_{loot_id[:8]}.png")
                        temp_image_path.parent.mkdir(parents=True, exist_ok=True)
                        temp_image_path.write_bytes(image_bytes)
                        actual_image_path = temp_image_path
                        print(f"[PDF] Downloaded loot image to temp file: {temp_image_path}")
            elif image_path.startswith("/generated/"):
                local_path = Path(image_path.replace("/generated/", "exports/"))
                if local_path.exists():
                    actual_image_path = local_path
            else:
                local_path = Path(image_path.lstrip("/"))
                if local_path.exists():
                    actual_image_path = local_path
        except Exception as e:
            print(f"[PDF ERROR] Failed to load loot image: {e}")
    
    # Header background - taller if we have an image
    header_height = 180 if actual_image_path else 100
    c.setFillColorRGB(0.1, 0.15, 0.1)
    c.rect(0, height - header_height, width, header_height, fill=1)
    
    # Draw loot image if available (centered at top)
    if actual_image_path and actual_image_path.exists():
        try:
            image_size = 100
            image_x = (width - image_size) / 2
            image_y = height - image_size - 15
            
            c.setStrokeColorRGB(0.6, 0.5, 0.2)
            c.setLineWidth(2)
            c.roundRect(image_x - 3, image_y - 3, image_size + 6, image_size + 6, 5, stroke=1, fill=0)
            
            img = ImageReader(str(actual_image_path))
            c.drawImage(img, image_x, image_y, width=image_size, height=image_size, 
                       preserveAspectRatio=True, mask='auto')
            print(f"[PDF] Successfully embedded loot image in PDF")
        except Exception as e:
            print(f"[PDF ERROR] Failed to embed loot image: {e}")
    
    # Title - position based on whether we have an image
    title_y = height - 125 if actual_image_path else height - 45
    c.setFillColorRGB(0.9, 0.85, 0.6)
    c.setFont("Helvetica-Bold", 24)
    c.drawCentredString(width / 2, title_y, loot.get('name', 'Treasure'))
    
    # Subtitle
    c.setFont("Helvetica", 12)
    tier = loot.get('tier', 'Standard')
    loot_type = loot.get('loot_type', 'Treasure')
    theme = loot.get('theme', 'General')
    c.drawCentredString(width / 2, title_y - 20, f"{system_name} | {tier} {loot_type}")
    c.drawCentredString(width / 2, title_y - 35, f"Theme: {theme} | Party Level: {loot.get('party_level', 1)}")
    
    y_pos = height - header_height - 30
    
    # Contents section
    contents = loot.get('contents', {})
    
    # Coins/Currency
    c.setFillColorRGB(0, 0, 0)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(margin, y_pos, "Currency")
    y_pos -= 20
    
    c.setFont("Helvetica", 10)
    if system == "PF2E":
        currency = contents.get('currency', {})
        coin_str = f"{currency.get('gold', 0)} gp, {currency.get('silver', 0)} sp, {currency.get('copper', 0)} cp"
    else:
        coins = contents.get('coins', {})
        coin_parts = []
        if coins.get('platinum', 0): coin_parts.append(f"{coins['platinum']} pp")
        if coins.get('gold', 0): coin_parts.append(f"{coins['gold']} gp")
        if coins.get('electrum', 0): coin_parts.append(f"{coins['electrum']} ep")
        if coins.get('silver', 0): coin_parts.append(f"{coins['silver']} sp")
        if coins.get('copper', 0): coin_parts.append(f"{coins['copper']} cp")
        coin_str = ", ".join(coin_parts) if coin_parts else "None"
    c.drawString(margin + 10, y_pos, coin_str)
    y_pos -= 25
    
    # Mundane Items
    mundane_items = contents.get('mundane_items', [])
    if mundane_items:
        c.setFont("Helvetica-Bold", 14)
        c.drawString(margin, y_pos, "Mundane Items")
        y_pos -= 18
        
        c.setFont("Helvetica", 10)
        for item in mundane_items:
            if isinstance(item, dict):
                item_text = f"• {item.get('name', 'Item')}"
                if item.get('description'):
                    item_text += f" - {item['description']}"
                if item.get('value'):
                    item_text += f" ({item['value']})"
            else:
                item_text = f"• {item}"
            
            wrapped = wrap_text(item_text, max_width=85)
            for line in wrapped.split('\n'):
                c.drawString(margin + 10, y_pos, line)
                y_pos -= 12
            y_pos -= 3
        y_pos -= 10
    
    # Magic Items
    magic_items = contents.get('magic_items', [])
    if magic_items:
        c.setFont("Helvetica-Bold", 14)
        c.setFillColorRGB(0.5, 0.1, 0.5)
        c.drawString(margin, y_pos, "Magic Items")
        y_pos -= 18
        
        c.setFillColorRGB(0, 0, 0)
        c.setFont("Helvetica", 10)
        for item in magic_items:
            if isinstance(item, dict):
                name = item.get('name', 'Magic Item')
                if system == "PF2E":
                    item_level = item.get('item_level', 1)
                    traits = ", ".join(item.get('traits', []))
                    c.setFont("Helvetica-Bold", 10)
                    c.drawString(margin + 10, y_pos, f"• {name} (Level {item_level})")
                    y_pos -= 12
                    if traits:
                        c.setFont("Helvetica-Oblique", 9)
                        c.setFillColorRGB(0.4, 0.4, 0.4)
                        c.drawString(margin + 20, y_pos, f"Traits: {traits}")
                        y_pos -= 12
                else:
                    rarity = item.get('rarity', 'Uncommon')
                    c.setFont("Helvetica-Bold", 10)
                    c.drawString(margin + 10, y_pos, f"• {name} ({rarity})")
                    y_pos -= 12
                
                effect = item.get('effect', '')
                if effect:
                    c.setFont("Helvetica", 9)
                    c.setFillColorRGB(0, 0, 0)
                    wrapped_effect = wrap_text(effect, max_width=80)
                    for line in wrapped_effect.split('\n'):
                        c.drawString(margin + 20, y_pos, line)
                        y_pos -= 11
                y_pos -= 5
            else:
                c.drawString(margin + 10, y_pos, f"• {item}")
                y_pos -= 12
        y_pos -= 10
    
    # Lore
    lore = loot.get('lore', '')
    if lore:
        c.setFont("Helvetica-Bold", 12)
        c.setFillColorRGB(0.3, 0.2, 0.1)
        c.drawString(margin, y_pos, "Origin & History")
        y_pos -= 15
        
        c.setFont("Helvetica-Oblique", 10)
        c.setFillColorRGB(0.3, 0.3, 0.3)
        wrapped_lore = wrap_text(lore, max_width=85)
        for line in wrapped_lore.split('\n'):
            c.drawString(margin + 10, y_pos, line)
            y_pos -= 12
    
    # Footer
    c.setFont("Helvetica", 7)
    c.setFillColorRGB(0.5, 0.5, 0.5)
    disclaimer = get_system_disclaimer(system)
    c.drawCentredString(width/2, 30, disclaimer)
    c.drawCentredString(width/2, 20, "Generated by NPC Designer")
    
    c.save()
    
    # Cleanup temp image file if it was created
    if temp_image_path and temp_image_path.exists():
        try:
            temp_image_path.unlink()
            print(f"[PDF] Cleaned up temp loot image file")
        except Exception as e:
            print(f"[PDF WARNING] Failed to delete temp file: {e}")
    
    return str(out_path)


def quest_pdf(quest: dict, out_dir: str = "exports") -> str:
    """Generate a PDF for a quest."""
    quest_id = get_safe_id(quest)
    out_path = Path(out_dir) / f"quest_{quest_id}.pdf"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    
    width, height = letter
    c = canvas.Canvas(str(out_path), pagesize=letter)
    margin = 50
    section_width = width - 2 * margin
    
    system = quest.get('system', 'DND_5E')
    system_name = get_system_label(system)
    
    # Handle quest image - download from Object Storage if needed
    image_path = quest.get('image_path')
    temp_image_path = None
    actual_image_path = None
    
    if image_path:
        try:
            if image_path.startswith("/storage/"):
                from app.utils.object_storage import ObjectStorageService, OBJECT_STORAGE_AVAILABLE
                if OBJECT_STORAGE_AVAILABLE:
                    print(f"[PDF] Downloading quest image from Object Storage: {image_path}")
                    storage_service = ObjectStorageService()
                    storage_key = image_path.replace("/storage/", "")
                    image_bytes = storage_service.download_image(storage_key)
                    
                    if image_bytes:
                        temp_image_path = Path(f"exports/temp_pdf_quest_{quest_id[:8]}.png")
                        temp_image_path.parent.mkdir(parents=True, exist_ok=True)
                        temp_image_path.write_bytes(image_bytes)
                        actual_image_path = temp_image_path
                        print(f"[PDF] Downloaded quest image to temp file: {temp_image_path}")
            elif image_path.startswith("/generated/"):
                local_path = Path(image_path.replace("/generated/", "exports/"))
                if local_path.exists():
                    actual_image_path = local_path
            else:
                local_path = Path(image_path.lstrip("/"))
                if local_path.exists():
                    actual_image_path = local_path
        except Exception as e:
            print(f"[PDF ERROR] Failed to load quest image: {e}")
    
    # Header background - taller if we have an image
    header_height = 180 if actual_image_path else 100
    c.setFillColorRGB(0.15, 0.1, 0.2)
    c.rect(0, height - header_height, width, header_height, fill=1)
    
    # Draw quest image if available (centered at top)
    if actual_image_path and actual_image_path.exists():
        try:
            image_size = 100
            image_x = (width - image_size) / 2
            image_y = height - image_size - 15
            
            c.setStrokeColorRGB(0.6, 0.4, 0.7)
            c.setLineWidth(2)
            c.roundRect(image_x - 3, image_y - 3, image_size + 6, image_size + 6, 5, stroke=1, fill=0)
            
            img = ImageReader(str(actual_image_path))
            c.drawImage(img, image_x, image_y, width=image_size, height=image_size, 
                       preserveAspectRatio=True, mask='auto')
            print(f"[PDF] Successfully embedded quest image in PDF")
        except Exception as e:
            print(f"[PDF ERROR] Failed to embed quest image: {e}")
    
    # Title - position based on whether we have an image
    title_y = height - 125 if actual_image_path else height - 45
    c.setFillColorRGB(0.9, 0.8, 0.9)
    c.setFont("Helvetica-Bold", 22)
    title = quest.get('title', 'Untitled Quest')
    if len(title) > 40:
        c.setFont("Helvetica-Bold", 18)
    c.drawCentredString(width / 2, title_y, title)
    
    # Subtitle
    c.setFont("Helvetica", 12)
    scope = quest.get('scope', 'Standard')
    tone = quest.get('tone', 'Heroic')
    c.drawCentredString(width / 2, title_y - 20, f"{system_name} | {scope} Quest")
    c.drawCentredString(width / 2, title_y - 35, f"Tone: {tone}")
    
    y_pos = height - header_height - 30
    
    # Hook section
    hook = quest.get('hook', '')
    if hook:
        c.setFillColorRGB(0.4, 0.2, 0.4)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(margin, y_pos, "QUEST HOOK")
        y_pos -= 15
        
        c.setFont("Helvetica-Oblique", 11)
        c.setFillColorRGB(0.3, 0.3, 0.3)
        wrapped_hook = wrap_text(hook, max_width=85)
        for line in wrapped_hook.split('\n'):
            c.drawString(margin + 10, y_pos, line)
            y_pos -= 13
        y_pos -= 10
    
    # Objective section
    objective = quest.get('objective', '')
    if objective:
        c.setFillColorRGB(0, 0, 0)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(margin, y_pos, "OBJECTIVE")
        y_pos -= 15
        
        c.setFont("Helvetica", 10)
        wrapped_obj = wrap_text(objective, max_width=85)
        for line in wrapped_obj.split('\n'):
            c.drawString(margin + 10, y_pos, line)
            y_pos -= 12
        y_pos -= 10
    
    # Steps/Scenes section
    steps = quest.get('steps', [])
    if steps:
        c.setFillColorRGB(0.2, 0.2, 0.4)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(margin, y_pos, "SCENES & ENCOUNTERS")
        y_pos -= 18
        
        for i, step in enumerate(steps, 1):
            if y_pos < 120:
                c.showPage()
                y_pos = height - 50
            
            if isinstance(step, dict):
                step_name = step.get('name', f'Scene {i}')
                c.setFont("Helvetica-Bold", 10)
                c.setFillColorRGB(0.2, 0.1, 0.3)
                c.drawString(margin + 10, y_pos, f"{i}. {step_name}")
                y_pos -= 14
                
                description = step.get('description', '')
                if description:
                    c.setFont("Helvetica", 9)
                    c.setFillColorRGB(0, 0, 0)
                    wrapped_desc = wrap_text(description, max_width=80)
                    for line in wrapped_desc.split('\n'):
                        c.drawString(margin + 20, y_pos, line)
                        y_pos -= 11
                
                challenges = step.get('challenges', '')
                if challenges:
                    c.setFont("Helvetica-Oblique", 9)
                    c.setFillColorRGB(0.4, 0.3, 0.3)
                    c.drawString(margin + 20, y_pos, f"Challenges: {challenges}")
                    y_pos -= 11
                
                y_pos -= 8
            else:
                c.setFont("Helvetica", 10)
                c.setFillColorRGB(0, 0, 0)
                c.drawString(margin + 10, y_pos, f"{i}. {step}")
                y_pos -= 14
    
    # Rewards section
    rewards = quest.get('rewards', '')
    if rewards:
        if y_pos < 100:
            c.showPage()
            y_pos = height - 50
        
        c.setFillColorRGB(0.4, 0.35, 0.1)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(margin, y_pos, "REWARDS")
        y_pos -= 15
        
        c.setFont("Helvetica", 10)
        c.setFillColorRGB(0, 0, 0)
        wrapped_rewards = wrap_text(rewards, max_width=85)
        for line in wrapped_rewards.split('\n'):
            c.drawString(margin + 10, y_pos, line)
            y_pos -= 12
    
    # Footer
    c.setFont("Helvetica", 7)
    c.setFillColorRGB(0.5, 0.5, 0.5)
    disclaimer = get_system_disclaimer(system)
    c.drawCentredString(width/2, 30, disclaimer)
    c.drawCentredString(width/2, 20, "Generated by NPC Designer")
    
    c.save()
    
    # Cleanup temp image file if it was created
    if temp_image_path and temp_image_path.exists():
        try:
            temp_image_path.unlink()
            print(f"[PDF] Cleaned up temp quest image file")
        except Exception as e:
            print(f"[PDF WARNING] Failed to delete temp file: {e}")
    
    return str(out_path)


def puzzle_pdf(puzzle: dict, out_dir: str = "exports") -> str:
    """Generate a PDF for a puzzle."""
    puzzle_id = get_safe_id(puzzle)
    out_path = Path(out_dir) / f"puzzle_{puzzle_id}.pdf"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    
    width, height = letter
    c = canvas.Canvas(str(out_path), pagesize=letter)
    margin = 50
    section_width = width - 2 * margin
    
    puzzle_type = puzzle.get('puzzle_type', 'Puzzle')
    difficulty = puzzle.get('difficulty', 'Moderate')
    theme = puzzle.get('theme', 'Arcane')
    
    # Difficulty colors
    diff_colors = {
        "Easy": (0.2, 0.5, 0.2),
        "Moderate": (0.5, 0.4, 0.1),
        "Hard": (0.6, 0.3, 0.1),
        "Deadly": (0.5, 0.1, 0.1)
    }
    diff_color = diff_colors.get(difficulty, (0.3, 0.3, 0.3))
    
    # Handle puzzle image - download from Object Storage if needed
    image_path = puzzle.get('image_path')
    temp_image_path = None
    actual_image_path = None
    
    if image_path:
        try:
            if image_path.startswith("/storage/"):
                from app.utils.object_storage import ObjectStorageService, OBJECT_STORAGE_AVAILABLE
                if OBJECT_STORAGE_AVAILABLE:
                    print(f"[PDF] Downloading puzzle image from Object Storage: {image_path}")
                    storage_service = ObjectStorageService()
                    storage_key = image_path.replace("/storage/", "")
                    image_bytes = storage_service.download_image(storage_key)
                    
                    if image_bytes:
                        temp_image_path = Path(f"exports/temp_pdf_puzzle_{puzzle_id[:8]}.png")
                        temp_image_path.parent.mkdir(parents=True, exist_ok=True)
                        temp_image_path.write_bytes(image_bytes)
                        actual_image_path = temp_image_path
                        print(f"[PDF] Downloaded puzzle image to temp file: {temp_image_path}")
            elif image_path.startswith("/generated/"):
                local_path = Path(image_path.replace("/generated/", "exports/"))
                if local_path.exists():
                    actual_image_path = local_path
            else:
                local_path = Path(image_path.lstrip("/"))
                if local_path.exists():
                    actual_image_path = local_path
        except Exception as e:
            print(f"[PDF ERROR] Failed to load puzzle image: {e}")
    
    # Header background - taller if we have an image
    header_height = 180 if actual_image_path else 100
    c.setFillColorRGB(*diff_color)
    c.rect(0, height - header_height, width, header_height, fill=1)
    
    # Draw puzzle image if available (centered at top)
    if actual_image_path and actual_image_path.exists():
        try:
            image_size = 100
            image_x = (width - image_size) / 2
            image_y = height - image_size - 15
            
            c.setStrokeColorRGB(1, 1, 1)
            c.setLineWidth(2)
            c.roundRect(image_x - 3, image_y - 3, image_size + 6, image_size + 6, 5, stroke=1, fill=0)
            
            img = ImageReader(str(actual_image_path))
            c.drawImage(img, image_x, image_y, width=image_size, height=image_size, 
                       preserveAspectRatio=True, mask='auto')
            print(f"[PDF] Successfully embedded puzzle image in PDF")
        except Exception as e:
            print(f"[PDF ERROR] Failed to embed puzzle image: {e}")
    
    # Title - position based on whether we have an image
    title_y = height - 125 if actual_image_path else height - 45
    c.setFillColorRGB(1, 1, 1)
    c.setFont("Helvetica-Bold", 22)
    title = puzzle.get('title', 'Untitled Puzzle')
    if len(title) > 40:
        c.setFont("Helvetica-Bold", 18)
    c.drawCentredString(width / 2, title_y, title)
    
    # Subtitle
    c.setFont("Helvetica", 12)
    c.drawCentredString(width / 2, title_y - 20, f"{puzzle_type} | {difficulty} Difficulty")
    c.drawCentredString(width / 2, title_y - 35, f"Theme: {theme}")
    
    y_pos = height - header_height - 30
    
    # Description section
    description = puzzle.get('description', '')
    if description:
        c.setFillColorRGB(0, 0, 0)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(margin, y_pos, "SETUP")
        y_pos -= 15
        
        c.setFont("Helvetica", 10)
        wrapped_desc = wrap_text(description, max_width=85)
        for line in wrapped_desc.split('\n'):
            c.drawString(margin + 10, y_pos, line)
            y_pos -= 12
        y_pos -= 10
    
    # Challenge text section
    challenge_text = puzzle.get('challenge_text', '')
    if challenge_text:
        c.setFillColorRGB(0.3, 0.2, 0.4)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(margin, y_pos, "THE CHALLENGE")
        y_pos -= 15
        
        # Draw in a box for emphasis
        c.setStrokeColorRGB(0.6, 0.5, 0.7)
        c.setFillColorRGB(0.98, 0.97, 1)
        
        wrapped_challenge = wrap_text(challenge_text, max_width=80)
        challenge_lines = wrapped_challenge.split('\n')
        box_height = len(challenge_lines) * 13 + 20
        
        c.rect(margin, y_pos - box_height + 5, section_width, box_height, stroke=1, fill=1)
        
        c.setFillColorRGB(0.2, 0.1, 0.3)
        c.setFont("Helvetica", 10)
        text_y = y_pos - 10
        for line in challenge_lines:
            c.drawString(margin + 10, text_y, line)
            text_y -= 13
        
        y_pos -= box_height + 15
    
    # Solution section (GM ONLY header)
    solution = puzzle.get('solution', '')
    if solution:
        c.setFillColorRGB(0.6, 0.1, 0.1)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(margin, y_pos, "SOLUTION (GM ONLY)")
        y_pos -= 15
        
        c.setFont("Helvetica", 10)
        c.setFillColorRGB(0, 0, 0)
        wrapped_solution = wrap_text(solution, max_width=85)
        for line in wrapped_solution.split('\n'):
            c.drawString(margin + 10, y_pos, line)
            y_pos -= 12
        y_pos -= 10
    
    # Hints section
    hints = puzzle.get('hints', [])
    if hints:
        if y_pos < 150:
            c.showPage()
            y_pos = height - 50
        
        c.setFillColorRGB(0.2, 0.4, 0.2)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(margin, y_pos, "HINTS (Progressive)")
        y_pos -= 15
        
        c.setFont("Helvetica", 10)
        c.setFillColorRGB(0, 0, 0)
        for i, hint in enumerate(hints, 1):
            c.drawString(margin + 10, y_pos, f"{i}. {hint}")
            y_pos -= 14
        y_pos -= 10
    
    # Failure consequences
    failure = puzzle.get('failure_consequences', '')
    if failure:
        c.setFillColorRGB(0.5, 0.2, 0.1)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "On Failure:")
        y_pos -= 13
        
        c.setFont("Helvetica", 10)
        c.setFillColorRGB(0, 0, 0)
        wrapped_failure = wrap_text(failure, max_width=85)
        for line in wrapped_failure.split('\n'):
            c.drawString(margin + 10, y_pos, line)
            y_pos -= 12
        y_pos -= 8
    
    # Success outcome
    success = puzzle.get('success_outcome', '')
    if success:
        c.setFillColorRGB(0.1, 0.4, 0.2)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "On Success:")
        y_pos -= 13
        
        c.setFont("Helvetica", 10)
        c.setFillColorRGB(0, 0, 0)
        wrapped_success = wrap_text(success, max_width=85)
        for line in wrapped_success.split('\n'):
            c.drawString(margin + 10, y_pos, line)
            y_pos -= 12
    
    # Footer
    c.setFont("Helvetica", 7)
    c.setFillColorRGB(0.5, 0.5, 0.5)
    c.drawCentredString(width/2, 30, "System-agnostic puzzle. GMs may call for skill checks as appropriate.")
    c.drawCentredString(width/2, 20, "Generated by NPC Designer")
    
    c.save()
    
    # Cleanup temp image file if it was created
    if temp_image_path and temp_image_path.exists():
        try:
            temp_image_path.unlink()
            print(f"[PDF] Cleaned up temp puzzle image file")
        except Exception as e:
            print(f"[PDF WARNING] Failed to delete temp file: {e}")
    
    return str(out_path)


def download_storage_image(image_path: str | None, temp_prefix: str) -> tuple:
    """Helper to download image from Object Storage and return (temp_path, actual_path)."""
    temp_image_path = None
    actual_image_path = None
    
    if not image_path:
        return temp_image_path, actual_image_path
    
    try:
        if image_path.startswith("/storage/"):
            from app.utils.object_storage import ObjectStorageService, OBJECT_STORAGE_AVAILABLE
            if OBJECT_STORAGE_AVAILABLE:
                storage_service = ObjectStorageService()
                storage_key = image_path.replace("/storage/", "")
                image_bytes = storage_service.download_image(storage_key)
                
                if image_bytes:
                    temp_image_path = Path(f"exports/temp_pdf_{temp_prefix}.png")
                    temp_image_path.parent.mkdir(parents=True, exist_ok=True)
                    temp_image_path.write_bytes(image_bytes)
                    actual_image_path = temp_image_path
        elif image_path.startswith("/generated/"):
            local_path = Path(image_path.replace("/generated/", "exports/"))
            if local_path.exists():
                actual_image_path = local_path
        else:
            local_path = Path(image_path.lstrip("/"))
            if local_path.exists():
                actual_image_path = local_path
    except Exception as e:
        print(f"[PDF ERROR] Failed to load image: {e}")
    
    return temp_image_path, actual_image_path


def cleanup_temp_file(temp_path):
    """Helper to cleanup temp files."""
    if temp_path and temp_path.exists():
        try:
            temp_path.unlink()
        except Exception as e:
            print(f"[PDF WARNING] Failed to delete temp file: {e}")


def npc_web_pdf(npc_web: dict, out_dir: str = "exports") -> str:
    """Generate a PDF for an NPC Relationship Web."""
    npc_web_id = get_safe_id(npc_web)
    out_path = Path(out_dir) / f"npc_web_{npc_web_id}.pdf"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    
    width, height = letter
    c = canvas.Canvas(str(out_path), pagesize=letter)
    margin = 50
    section_width = width - 2 * margin
    
    system = npc_web.get('system', 'DND_5E')
    theme = npc_web.get('theme', 'fantasy')
    
    temp_image_path, actual_image_path = download_storage_image(
        npc_web.get('image_path'), f"npc_web_{npc_web_id[:8]}"
    )
    
    header_height = 160 if actual_image_path else 90
    c.setFillColorRGB(0.15, 0.2, 0.25)
    c.rect(0, height - header_height, width, header_height, fill=1)
    
    if actual_image_path and actual_image_path.exists():
        try:
            image_size = 90
            image_x = (width - image_size) / 2
            image_y = height - image_size - 12
            img = ImageReader(str(actual_image_path))
            c.drawImage(img, image_x, image_y, width=image_size, height=image_size,
                       preserveAspectRatio=True, mask='auto')
        except Exception as e:
            print(f"[PDF ERROR] Failed to embed image: {e}")
    
    title_y = height - 115 if actual_image_path else height - 40
    c.setFillColorRGB(0.9, 0.85, 0.75)
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(width/2, title_y, npc_web.get('title', 'NPC Relationship Web'))
    
    c.setFont("Helvetica", 11)
    c.setFillColorRGB(0.7, 0.7, 0.7)
    c.drawCentredString(width/2, title_y - 18, f"{get_system_label(system)} | Theme: {theme.replace('-', ' ').title()}")
    
    y_pos = height - header_height - 25
    
    npcs = npc_web.get('npcs', [])
    if npcs:
        c.setFillColorRGB(0.2, 0.3, 0.4)
        c.setFont("Helvetica-Bold", 14)
        c.drawString(margin, y_pos, "NPCs")
        y_pos -= 18
        
        for npc in npcs:
            if y_pos < 100:
                c.showPage()
                y_pos = height - 50
            
            c.setFont("Helvetica-Bold", 11)
            c.setFillColorRGB(0.3, 0.2, 0.1)
            c.drawString(margin + 5, y_pos, npc.get('name', 'Unknown'))
            
            c.setFont("Helvetica", 9)
            c.setFillColorRGB(0.4, 0.4, 0.4)
            c.drawString(margin + 150, y_pos, npc.get('role', ''))
            y_pos -= 13
            
            description = npc.get('description', '')
            if description:
                c.setFont("Helvetica", 9)
                c.setFillColorRGB(0, 0, 0)
                wrapped = wrap_text(description, max_width=80)
                for line in wrapped.split('\n')[:3]:
                    c.drawString(margin + 10, y_pos, line)
                    y_pos -= 11
            
            secret = npc.get('secret', '')
            if secret:
                c.setFont("Helvetica-Oblique", 9)
                c.setFillColorRGB(0.5, 0.2, 0.2)
                c.drawString(margin + 10, y_pos, f"Secret: {secret[:80]}...")
                y_pos -= 11
            
            y_pos -= 8
    
    relationships = npc_web.get('relationships', [])
    if relationships:
        if y_pos < 120:
            c.showPage()
            y_pos = height - 50
        
        c.setFillColorRGB(0.3, 0.2, 0.4)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(margin, y_pos, "RELATIONSHIPS")
        y_pos -= 16
        
        for rel in relationships:
            if y_pos < 60:
                c.showPage()
                y_pos = height - 50
            c.setFont("Helvetica", 9)
            c.setFillColorRGB(0, 0, 0)
            rel_text = f"{rel.get('from', '?')} \u2192 {rel.get('to', '?')}: {rel.get('relationship', '')}"
            c.drawString(margin + 10, y_pos, rel_text[:90])
            y_pos -= 12
    
    plot_hooks = npc_web.get('plot_hooks', [])
    if plot_hooks:
        if y_pos < 100:
            c.showPage()
            y_pos = height - 50
        
        c.setFillColorRGB(0.4, 0.3, 0.1)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(margin, y_pos, "PLOT HOOKS")
        y_pos -= 16
        
        for hook in plot_hooks:
            if y_pos < 60:
                c.showPage()
                y_pos = height - 50
            c.setFont("Helvetica", 9)
            c.setFillColorRGB(0, 0, 0)
            wrapped = wrap_text(f"- {hook}", max_width=85)
            for line in wrapped.split('\n'):
                c.drawString(margin + 10, y_pos, line)
                y_pos -= 11
    
    c.setFont("Helvetica", 7)
    c.setFillColorRGB(0.5, 0.5, 0.5)
    c.drawCentredString(width/2, 30, get_system_disclaimer(system))
    c.drawCentredString(width/2, 20, "Generated by GameMasters.guru")
    
    c.save()
    cleanup_temp_file(temp_image_path)
    return str(out_path)


def encounter_pack_pdf(pack: dict, out_dir: str = "exports") -> str:
    """Generate a PDF for an Encounter Pack (3-scene prep)."""
    pack_id = get_safe_id(pack)
    out_path = Path(out_dir) / f"encounter_pack_{pack_id}.pdf"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    
    width, height = letter
    c = canvas.Canvas(str(out_path), pagesize=letter)
    margin = 50
    section_width = width - 2 * margin
    
    system = pack.get('system', 'DND_5E')
    theme = pack.get('theme', 'fantasy')
    
    temp_image_path, actual_image_path = download_storage_image(
        pack.get('image_path'), f"encounter_{pack_id[:8]}"
    )
    
    header_height = 150 if actual_image_path else 85
    c.setFillColorRGB(0.4, 0.15, 0.15)
    c.rect(0, height - header_height, width, header_height, fill=1)
    
    if actual_image_path and actual_image_path.exists():
        try:
            image_size = 85
            image_x = (width - image_size) / 2
            image_y = height - image_size - 10
            img = ImageReader(str(actual_image_path))
            c.drawImage(img, image_x, image_y, width=image_size, height=image_size,
                       preserveAspectRatio=True, mask='auto')
        except Exception as e:
            print(f"[PDF ERROR] Failed to embed image: {e}")
    
    title_y = height - 108 if actual_image_path else height - 38
    c.setFillColorRGB(1, 0.95, 0.9)
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(width/2, title_y, pack.get('title', 'Encounter Pack'))
    
    c.setFont("Helvetica", 11)
    c.setFillColorRGB(0.8, 0.75, 0.7)
    party_level = pack.get('party_level', 5)
    party_size = pack.get('party_size', 4)
    c.drawCentredString(width/2, title_y - 18, f"Level {party_level} | {party_size} Players | {get_system_label(system)}")
    
    y_pos = height - header_height - 25
    
    scenes = pack.get('scenes', [])
    scene_types = ['Combat', 'Social', 'Exploration']
    scene_colors = [(0.5, 0.15, 0.15), (0.15, 0.35, 0.5), (0.2, 0.4, 0.2)]
    
    for i, scene in enumerate(scenes):
        if y_pos < 120:
            c.showPage()
            y_pos = height - 50
        
        scene_type = scene_types[i] if i < len(scene_types) else 'Scene'
        color = scene_colors[i] if i < len(scene_colors) else (0.3, 0.3, 0.3)
        
        c.setFillColorRGB(*color)
        c.setFont("Helvetica-Bold", 13)
        c.drawString(margin, y_pos, f"{scene_type}: {scene.get('name', f'Scene {i+1}')}")
        y_pos -= 16
        
        description = scene.get('description', '')
        if description:
            c.setFont("Helvetica", 9)
            c.setFillColorRGB(0, 0, 0)
            wrapped = wrap_text(description, max_width=85)
            for line in wrapped.split('\n')[:4]:
                c.drawString(margin + 10, y_pos, line)
                y_pos -= 11
        
        details = scene.get('details', '')
        if details:
            c.setFont("Helvetica-Oblique", 9)
            c.setFillColorRGB(0.3, 0.3, 0.3)
            wrapped = wrap_text(details, max_width=80)
            for line in wrapped.split('\n')[:3]:
                c.drawString(margin + 10, y_pos, line)
                y_pos -= 11
        
        y_pos -= 12
    
    transitions = pack.get('transitions', [])
    if transitions:
        if y_pos < 80:
            c.showPage()
            y_pos = height - 50
        
        c.setFillColorRGB(0.3, 0.3, 0.4)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "Scene Transitions")
        y_pos -= 14
        
        for trans in transitions:
            c.setFont("Helvetica", 9)
            c.setFillColorRGB(0, 0, 0)
            c.drawString(margin + 10, y_pos, f"- {trans[:85]}")
            y_pos -= 11
    
    c.setFont("Helvetica", 7)
    c.setFillColorRGB(0.5, 0.5, 0.5)
    c.drawCentredString(width/2, 30, get_system_disclaimer(system))
    c.drawCentredString(width/2, 20, "Generated by GameMasters.guru")
    
    c.save()
    cleanup_temp_file(temp_image_path)
    return str(out_path)


def town_hub_pdf(town: dict, out_dir: str = "exports") -> str:
    """Generate a PDF for a Town/Hub settlement."""
    town_id = get_safe_id(town)
    out_path = Path(out_dir) / f"town_{town_id}.pdf"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    
    width, height = letter
    c = canvas.Canvas(str(out_path), pagesize=letter)
    margin = 50
    section_width = width - 2 * margin
    
    system = town.get('system', 'DND_5E')
    theme = town.get('theme', 'fantasy')
    
    temp_image_path, actual_image_path = download_storage_image(
        town.get('image_path'), f"town_{town_id[:8]}"
    )
    
    header_height = 160 if actual_image_path else 90
    c.setFillColorRGB(0.25, 0.2, 0.15)
    c.rect(0, height - header_height, width, header_height, fill=1)
    
    if actual_image_path and actual_image_path.exists():
        try:
            image_size = 90
            image_x = (width - image_size) / 2
            image_y = height - image_size - 12
            img = ImageReader(str(actual_image_path))
            c.drawImage(img, image_x, image_y, width=image_size, height=image_size,
                       preserveAspectRatio=True, mask='auto')
        except Exception as e:
            print(f"[PDF ERROR] Failed to embed image: {e}")
    
    title_y = height - 118 if actual_image_path else height - 42
    c.setFillColorRGB(0.95, 0.9, 0.8)
    c.setFont("Helvetica-Bold", 22)
    c.drawCentredString(width/2, title_y, town.get('name', 'Settlement'))
    
    c.setFont("Helvetica", 11)
    c.setFillColorRGB(0.75, 0.7, 0.65)
    size = town.get('size', 'Town')
    c.drawCentredString(width/2, title_y - 18, f"{size} | {get_system_label(system)}")
    
    y_pos = height - header_height - 20
    
    description = town.get('description', '')
    if description:
        c.setFont("Helvetica-Oblique", 10)
        c.setFillColorRGB(0.3, 0.3, 0.3)
        wrapped = wrap_text(description, max_width=85)
        for line in wrapped.split('\n')[:3]:
            c.drawString(margin, y_pos, line)
            y_pos -= 12
        y_pos -= 8
    
    districts = town.get('districts', [])
    if districts:
        c.setFillColorRGB(0.3, 0.25, 0.15)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(margin, y_pos, "DISTRICTS")
        y_pos -= 16
        
        for district in districts:
            if y_pos < 100:
                c.showPage()
                y_pos = height - 50
            
            c.setFont("Helvetica-Bold", 10)
            c.setFillColorRGB(0.2, 0.15, 0.1)
            c.drawString(margin + 5, y_pos, district.get('name', 'District'))
            y_pos -= 12
            
            desc = district.get('description', '')
            if desc:
                c.setFont("Helvetica", 9)
                c.setFillColorRGB(0, 0, 0)
                wrapped = wrap_text(desc, max_width=80)
                for line in wrapped.split('\n')[:2]:
                    c.drawString(margin + 10, y_pos, line)
                    y_pos -= 11
            y_pos -= 6
    
    locations = town.get('locations', [])
    if locations:
        if y_pos < 100:
            c.showPage()
            y_pos = height - 50
        
        c.setFillColorRGB(0.15, 0.3, 0.25)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(margin, y_pos, "KEY LOCATIONS")
        y_pos -= 16
        
        for loc in locations[:8]:
            if y_pos < 60:
                c.showPage()
                y_pos = height - 50
            c.setFont("Helvetica", 9)
            c.setFillColorRGB(0, 0, 0)
            loc_text = f"- {loc.get('name', 'Location')}: {loc.get('description', '')[:60]}"
            c.drawString(margin + 10, y_pos, loc_text)
            y_pos -= 12
    
    npcs = town.get('npcs', [])
    if npcs:
        if y_pos < 100:
            c.showPage()
            y_pos = height - 50
        
        c.setFillColorRGB(0.25, 0.2, 0.35)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(margin, y_pos, "NOTABLE NPCs")
        y_pos -= 16
        
        for npc in npcs[:6]:
            if y_pos < 60:
                c.showPage()
                y_pos = height - 50
            c.setFont("Helvetica", 9)
            c.setFillColorRGB(0, 0, 0)
            npc_text = f"- {npc.get('name', 'NPC')} ({npc.get('role', 'resident')})"
            c.drawString(margin + 10, y_pos, npc_text)
            y_pos -= 12
    
    rumors = town.get('rumors', [])
    if rumors:
        if y_pos < 80:
            c.showPage()
            y_pos = height - 50
        
        c.setFillColorRGB(0.4, 0.3, 0.2)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "RUMORS & HOOKS")
        y_pos -= 14
        
        for rumor in rumors[:5]:
            if y_pos < 50:
                break
            c.setFont("Helvetica-Oblique", 9)
            c.setFillColorRGB(0.2, 0.2, 0.2)
            c.drawString(margin + 10, y_pos, f'"{rumor[:80]}..."')
            y_pos -= 12
    
    c.setFont("Helvetica", 7)
    c.setFillColorRGB(0.5, 0.5, 0.5)
    c.drawCentredString(width/2, 30, get_system_disclaimer(system))
    c.drawCentredString(width/2, 20, "Generated by GameMasters.guru")
    
    c.save()
    cleanup_temp_file(temp_image_path)
    return str(out_path)


def full_quest_pdf(quest: dict, out_dir: str = "exports") -> str:
    """Generate a PDF for a Full Quest / Adventure Outline."""
    full_quest_id = get_safe_id(quest)
    out_path = Path(out_dir) / f"full_quest_{full_quest_id}.pdf"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    
    width, height = letter
    c = canvas.Canvas(str(out_path), pagesize=letter)
    margin = 50
    section_width = width - 2 * margin
    
    system = quest.get('system', 'DND_5E')
    theme = quest.get('theme', 'fantasy')
    
    temp_image_path, actual_image_path = download_storage_image(
        quest.get('image_path'), f"quest_{full_quest_id[:8]}"
    )
    
    header_height = 160 if actual_image_path else 95
    c.setFillColorRGB(0.2, 0.15, 0.3)
    c.rect(0, height - header_height, width, header_height, fill=1)
    
    if actual_image_path and actual_image_path.exists():
        try:
            image_size = 90
            image_x = (width - image_size) / 2
            image_y = height - image_size - 12
            img = ImageReader(str(actual_image_path))
            c.drawImage(img, image_x, image_y, width=image_size, height=image_size,
                       preserveAspectRatio=True, mask='auto')
        except Exception as e:
            print(f"[PDF ERROR] Failed to embed image: {e}")
    
    title_y = height - 118 if actual_image_path else height - 42
    c.setFillColorRGB(0.95, 0.9, 0.85)
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(width/2, title_y, quest.get('title', 'Adventure'))
    
    c.setFont("Helvetica", 11)
    c.setFillColorRGB(0.75, 0.7, 0.8)
    session_length = quest.get('session_length', 'Standard')
    c.drawCentredString(width/2, title_y - 18, f"{session_length} Session | {get_system_label(system)}")
    
    y_pos = height - header_height - 20
    
    hook = quest.get('hook', '')
    if hook:
        c.setFillColorRGB(0.3, 0.25, 0.35)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "THE HOOK")
        y_pos -= 14
        
        c.setFont("Helvetica-Oblique", 10)
        c.setFillColorRGB(0.2, 0.2, 0.2)
        wrapped = wrap_text(hook, max_width=85)
        for line in wrapped.split('\n')[:3]:
            c.drawString(margin + 10, y_pos, line)
            y_pos -= 12
        y_pos -= 8
    
    acts = quest.get('acts', [])
    act_names = ['Act 1: Setup', 'Act 2: Confrontation', 'Act 3: Resolution']
    
    for i, act in enumerate(acts):
        if y_pos < 120:
            c.showPage()
            y_pos = height - 50
        
        act_name = act_names[i] if i < len(act_names) else f'Act {i+1}'
        
        c.setFillColorRGB(0.25, 0.2, 0.35)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(margin, y_pos, act_name.upper())
        y_pos -= 15
        
        act_desc = act.get('description', '') if isinstance(act, dict) else str(act)
        if act_desc:
            c.setFont("Helvetica", 9)
            c.setFillColorRGB(0, 0, 0)
            wrapped = wrap_text(act_desc, max_width=85)
            for line in wrapped.split('\n')[:5]:
                c.drawString(margin + 10, y_pos, line)
                y_pos -= 11
        
        if isinstance(act, dict):
            key_events = act.get('key_events', [])
            for event in key_events[:3]:
                c.setFont("Helvetica", 9)
                c.setFillColorRGB(0.3, 0.3, 0.3)
                c.drawString(margin + 15, y_pos, f"- {event[:70]}")
                y_pos -= 11
        
        y_pos -= 10
    
    cliffhanger = quest.get('cliffhanger', '')
    if cliffhanger:
        if y_pos < 80:
            c.showPage()
            y_pos = height - 50
        
        c.setFillColorRGB(0.5, 0.3, 0.2)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "CLIFFHANGER")
        y_pos -= 14
        
        c.setFont("Helvetica-Oblique", 9)
        c.setFillColorRGB(0.3, 0.2, 0.15)
        wrapped = wrap_text(cliffhanger, max_width=85)
        for line in wrapped.split('\n')[:3]:
            c.drawString(margin + 10, y_pos, line)
            y_pos -= 11
    
    rewards = quest.get('rewards', '')
    if rewards:
        if y_pos < 60:
            c.showPage()
            y_pos = height - 50
        
        c.setFillColorRGB(0.35, 0.3, 0.1)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "REWARDS")
        y_pos -= 14
        
        c.setFont("Helvetica", 9)
        c.setFillColorRGB(0, 0, 0)
        wrapped = wrap_text(rewards, max_width=85)
        for line in wrapped.split('\n')[:2]:
            c.drawString(margin + 10, y_pos, line)
            y_pos -= 11
    
    c.setFont("Helvetica", 7)
    c.setFillColorRGB(0.5, 0.5, 0.5)
    c.drawCentredString(width/2, 30, get_system_disclaimer(system))
    c.drawCentredString(width/2, 20, "Generated by GameMasters.guru")
    
    c.save()
    cleanup_temp_file(temp_image_path)
    return str(out_path)


def creature_template_pdf(template: dict, out_dir: str = "exports") -> str:
    """Generate a PDF for a Creature Template."""
    template_id = get_safe_id(template)
    out_path = Path(out_dir) / f"template_{template_id}.pdf"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    
    width, height = letter
    c = canvas.Canvas(str(out_path), pagesize=letter)
    margin = 50
    section_width = width - 2 * margin
    
    system = template.get('system', 'DND_5E')
    template_type = template.get('template_type', 'Theme-Warped')
    
    temp_image_path, actual_image_path = download_storage_image(
        template.get('image_path'), f"template_{template_id[:8]}"
    )
    
    type_colors = {
        'Undead': (0.3, 0.25, 0.35),
        'Elemental': (0.4, 0.25, 0.15),
        'Aberration': (0.25, 0.2, 0.4),
        'Construct': (0.3, 0.3, 0.35),
        'Celestial': (0.4, 0.35, 0.2),
        'Fiend': (0.4, 0.15, 0.15),
        'Mutated': (0.25, 0.35, 0.2)
    }
    header_color = type_colors.get(template_type, (0.2, 0.25, 0.3))
    
    header_height = 160 if actual_image_path else 95
    c.setFillColorRGB(*header_color)
    c.rect(0, height - header_height, width, header_height, fill=1)
    
    if actual_image_path and actual_image_path.exists():
        try:
            image_size = 90
            image_x = (width - image_size) / 2
            image_y = height - image_size - 12
            img = ImageReader(str(actual_image_path))
            c.drawImage(img, image_x, image_y, width=image_size, height=image_size,
                       preserveAspectRatio=True, mask='auto')
        except Exception as e:
            print(f"[PDF ERROR] Failed to embed image: {e}")
    
    title_y = height - 118 if actual_image_path else height - 42
    c.setFillColorRGB(0.95, 0.92, 0.88)
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(width/2, title_y, template.get('name', 'Creature Template'))
    
    c.setFont("Helvetica", 11)
    c.setFillColorRGB(0.8, 0.75, 0.7)
    c.drawCentredString(width/2, title_y - 18, f"{template_type} Template | {get_system_label(system)}")
    
    y_pos = height - header_height - 20
    
    description = template.get('description', '')
    if description:
        c.setFont("Helvetica-Oblique", 10)
        c.setFillColorRGB(0.3, 0.3, 0.3)
        wrapped = wrap_text(description, max_width=85)
        for line in wrapped.split('\n')[:3]:
            c.drawString(margin, y_pos, line)
            y_pos -= 12
        y_pos -= 8
    
    stat_modifiers = template.get('stat_modifiers', {})
    if stat_modifiers:
        c.setFillColorRGB(0.3, 0.2, 0.2)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "STAT MODIFIERS")
        y_pos -= 14
        
        c.setFont("Helvetica", 9)
        c.setFillColorRGB(0, 0, 0)
        for stat, mod in stat_modifiers.items():
            mod_str = f"+{mod}" if mod > 0 else str(mod)
            c.drawString(margin + 10, y_pos, f"{stat}: {mod_str}")
            y_pos -= 11
        y_pos -= 8
    
    abilities = template.get('new_abilities', [])
    if abilities:
        c.setFillColorRGB(0.2, 0.3, 0.25)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "NEW ABILITIES")
        y_pos -= 14
        
        for ability in abilities:
            if y_pos < 80:
                c.showPage()
                y_pos = height - 50
            
            if isinstance(ability, dict):
                c.setFont("Helvetica-Bold", 9)
                c.setFillColorRGB(0.2, 0.2, 0.2)
                c.drawString(margin + 10, y_pos, ability.get('name', 'Ability'))
                y_pos -= 11
                
                desc = ability.get('description', '')
                if desc:
                    c.setFont("Helvetica", 9)
                    c.setFillColorRGB(0, 0, 0)
                    wrapped = wrap_text(desc, max_width=78)
                    for line in wrapped.split('\n')[:3]:
                        c.drawString(margin + 15, y_pos, line)
                        y_pos -= 11
            else:
                c.setFont("Helvetica", 9)
                c.setFillColorRGB(0, 0, 0)
                c.drawString(margin + 10, y_pos, f"- {ability[:75]}")
                y_pos -= 11
            y_pos -= 4
    
    resistances = template.get('resistances', [])
    if resistances:
        if y_pos < 60:
            c.showPage()
            y_pos = height - 50
        
        c.setFillColorRGB(0.25, 0.25, 0.35)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "RESISTANCES / IMMUNITIES")
        y_pos -= 14
        
        c.setFont("Helvetica", 9)
        c.setFillColorRGB(0, 0, 0)
        res_text = ', '.join(resistances) if isinstance(resistances, list) else str(resistances)
        wrapped = wrap_text(res_text, max_width=85)
        for line in wrapped.split('\n')[:2]:
            c.drawString(margin + 10, y_pos, line)
            y_pos -= 11
    
    visual_changes = template.get('visual_changes', '')
    if visual_changes:
        if y_pos < 60:
            c.showPage()
            y_pos = height - 50
        
        c.setFillColorRGB(0.35, 0.25, 0.3)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "VISUAL CHANGES")
        y_pos -= 14
        
        c.setFont("Helvetica-Oblique", 9)
        c.setFillColorRGB(0.2, 0.2, 0.2)
        wrapped = wrap_text(visual_changes, max_width=85)
        for line in wrapped.split('\n')[:3]:
            c.drawString(margin + 10, y_pos, line)
            y_pos -= 11
    
    c.setFont("Helvetica", 7)
    c.setFillColorRGB(0.5, 0.5, 0.5)
    c.drawCentredString(width/2, 30, get_system_disclaimer(system))
    c.drawCentredString(width/2, 20, "Generated by GameMasters.guru")
    
    c.save()
    cleanup_temp_file(temp_image_path)
    return str(out_path)


def d100_table_pdf(table: dict, out_dir: str = "exports") -> str:
    """Generate a PDF for a d100 Random Table."""
    table_id = get_safe_id(table)
    out_path = Path(out_dir) / f"d100_table_{table_id}.pdf"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    
    width, height = letter
    c = canvas.Canvas(str(out_path), pagesize=letter)
    margin = 50
    section_width = width - 2 * margin
    
    system = table.get('system', 'DND_5E')
    category = table.get('category', 'Random Events')
    
    header_height = 85
    c.setFillColorRGB(0.15, 0.2, 0.3)
    c.rect(0, height - header_height, width, header_height, fill=1)
    
    c.setFillColorRGB(0.9, 0.88, 0.82)
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(width/2, height - 40, table.get('title', 'd100 Table'))
    
    c.setFont("Helvetica", 11)
    c.setFillColorRGB(0.7, 0.7, 0.75)
    c.drawCentredString(width/2, height - 58, f"{category} | {get_system_label(system)}")
    
    y_pos = height - header_height - 20
    
    entries = table.get('entries', [])
    if entries:
        c.setFillColorRGB(0.9, 0.9, 0.92)
        c.rect(margin - 5, y_pos - (len(entries) * 14 + 25), section_width + 10, len(entries) * 14 + 30, fill=1)
        
        c.setFillColorRGB(0.2, 0.2, 0.25)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(margin, y_pos, "Roll")
        c.drawString(margin + 50, y_pos, "Result")
        y_pos -= 5
        
        c.setStrokeColorRGB(0.3, 0.3, 0.35)
        c.line(margin, y_pos, margin + section_width, y_pos)
        y_pos -= 14
        
        for entry in entries:
            if y_pos < 60:
                c.showPage()
                y_pos = height - 50
            
            roll_range = entry.get('roll', '')
            result = entry.get('result', '')
            
            c.setFont("Helvetica-Bold", 9)
            c.setFillColorRGB(0.3, 0.25, 0.4)
            c.drawString(margin, y_pos, str(roll_range))
            
            c.setFont("Helvetica", 9)
            c.setFillColorRGB(0, 0, 0)
            result_text = result[:80] + "..." if len(result) > 80 else result
            c.drawString(margin + 50, y_pos, result_text)
            y_pos -= 14
    
    c.setFont("Helvetica", 7)
    c.setFillColorRGB(0.5, 0.5, 0.5)
    c.drawCentredString(width/2, 30, get_system_disclaimer(system))
    c.drawCentredString(width/2, 20, "Generated by GameMasters.guru")
    
    c.save()
    return str(out_path)


def faction_pdf(faction: dict, out_dir: str = "exports") -> str:
    """Generate a PDF for a Faction."""
    faction_id = get_safe_id(faction)
    out_path = Path(out_dir) / f"faction_{faction_id}.pdf"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    
    width, height = letter
    c = canvas.Canvas(str(out_path), pagesize=letter)
    margin = 50
    section_width = width - 2 * margin
    
    system = faction.get('system', 'DND_5E')
    scale = faction.get('scale', 'Local')
    
    temp_image_path, actual_image_path = download_storage_image(
        faction.get('image_path'), f"faction_{faction_id[:8]}"
    )
    
    header_height = 170 if actual_image_path else 100
    c.setFillColorRGB(0.2, 0.15, 0.25)
    c.rect(0, height - header_height, width, header_height, fill=1)
    
    if actual_image_path and actual_image_path.exists():
        try:
            image_size = 95
            image_x = (width - image_size) / 2
            image_y = height - image_size - 15
            img = ImageReader(str(actual_image_path))
            c.drawImage(img, image_x, image_y, width=image_size, height=image_size,
                       preserveAspectRatio=True, mask='auto')
        except Exception as e:
            print(f"[PDF ERROR] Failed to embed image: {e}")
    
    title_y = height - 125 if actual_image_path else height - 45
    c.setFillColorRGB(0.95, 0.9, 0.85)
    c.setFont("Helvetica-Bold", 22)
    c.drawCentredString(width/2, title_y, faction.get('name', 'Faction'))
    
    c.setFont("Helvetica", 11)
    c.setFillColorRGB(0.75, 0.7, 0.8)
    role = faction.get('role', 'Organization')
    c.drawCentredString(width/2, title_y - 20, f"{role} | {scale} Scale | {get_system_label(system)}")
    
    y_pos = height - header_height - 20
    
    description = faction.get('description', '')
    if description:
        c.setFont("Helvetica-Oblique", 10)
        c.setFillColorRGB(0.3, 0.3, 0.3)
        wrapped = wrap_text(description, max_width=85)
        for line in wrapped.split('\n')[:3]:
            c.drawString(margin, y_pos, line)
            y_pos -= 12
        y_pos -= 8
    
    goals = faction.get('goals', [])
    if goals:
        c.setFillColorRGB(0.25, 0.2, 0.35)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "GOALS & AGENDA")
        y_pos -= 14
        
        for goal in goals[:4]:
            c.setFont("Helvetica", 9)
            c.setFillColorRGB(0, 0, 0)
            c.drawString(margin + 10, y_pos, f"- {goal[:75]}")
            y_pos -= 12
        y_pos -= 6
    
    leadership = faction.get('leadership', [])
    if leadership:
        if y_pos < 100:
            c.showPage()
            y_pos = height - 50
        
        c.setFillColorRGB(0.3, 0.25, 0.2)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "LEADERSHIP")
        y_pos -= 14
        
        for leader in leadership[:4]:
            if isinstance(leader, dict):
                c.setFont("Helvetica-Bold", 9)
                c.setFillColorRGB(0.2, 0.15, 0.1)
                c.drawString(margin + 10, y_pos, leader.get('name', 'Leader'))
                
                c.setFont("Helvetica", 9)
                c.setFillColorRGB(0.4, 0.4, 0.4)
                c.drawString(margin + 120, y_pos, leader.get('role', ''))
                y_pos -= 12
            else:
                c.setFont("Helvetica", 9)
                c.setFillColorRGB(0, 0, 0)
                c.drawString(margin + 10, y_pos, f"- {leader[:70]}")
                y_pos -= 12
        y_pos -= 6
    
    secrets = faction.get('secrets', [])
    if secrets:
        if y_pos < 80:
            c.showPage()
            y_pos = height - 50
        
        c.setFillColorRGB(0.4, 0.2, 0.2)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "SECRETS (GM ONLY)")
        y_pos -= 14
        
        for secret in secrets[:3]:
            c.setFont("Helvetica-Oblique", 9)
            c.setFillColorRGB(0.3, 0.2, 0.2)
            wrapped = wrap_text(f"- {secret}", max_width=82)
            for line in wrapped.split('\n')[:2]:
                c.drawString(margin + 10, y_pos, line)
                y_pos -= 11
            y_pos -= 3
    
    resources = faction.get('resources', [])
    if resources:
        if y_pos < 60:
            c.showPage()
            y_pos = height - 50
        
        c.setFillColorRGB(0.25, 0.3, 0.25)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "RESOURCES")
        y_pos -= 14
        
        c.setFont("Helvetica", 9)
        c.setFillColorRGB(0, 0, 0)
        res_text = ', '.join(resources) if isinstance(resources, list) else str(resources)
        wrapped = wrap_text(res_text, max_width=85)
        for line in wrapped.split('\n')[:2]:
            c.drawString(margin + 10, y_pos, line)
            y_pos -= 11
    
    c.setFont("Helvetica", 7)
    c.setFillColorRGB(0.5, 0.5, 0.5)
    c.drawCentredString(width/2, 30, get_system_disclaimer(system))
    c.drawCentredString(width/2, 20, "Generated by GameMasters.guru")
    
    c.save()
    cleanup_temp_file(temp_image_path)
    return str(out_path)


def magic_shop_pdf(shop: dict, out_dir: str = "exports") -> str:
    """Generate a PDF for a Magic/Gear Shop."""
    shop_id = get_safe_id(shop)
    out_path = Path(out_dir) / f"magic_shop_{shop_id}.pdf"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    
    width, height = letter
    c = canvas.Canvas(str(out_path), pagesize=letter)
    margin = 50
    section_width = width - 2 * margin
    
    system = shop.get('system', 'DND_5E')
    legality = shop.get('legality', 'Legal')
    
    temp_image_path, actual_image_path = download_storage_image(
        shop.get('image_path'), f"shop_{shop_id[:8]}"
    )
    
    legality_colors = {
        'Legal': (0.2, 0.3, 0.25),
        'Grey Market': (0.35, 0.3, 0.2),
        'Black Market': (0.25, 0.15, 0.2)
    }
    header_color = legality_colors.get(legality, (0.25, 0.25, 0.25))
    
    header_height = 165 if actual_image_path else 95
    c.setFillColorRGB(*header_color)
    c.rect(0, height - header_height, width, header_height, fill=1)
    
    if actual_image_path and actual_image_path.exists():
        try:
            image_size = 90
            image_x = (width - image_size) / 2
            image_y = height - image_size - 12
            img = ImageReader(str(actual_image_path))
            c.drawImage(img, image_x, image_y, width=image_size, height=image_size,
                       preserveAspectRatio=True, mask='auto')
        except Exception as e:
            print(f"[PDF ERROR] Failed to embed image: {e}")
    
    title_y = height - 118 if actual_image_path else height - 42
    c.setFillColorRGB(0.95, 0.92, 0.85)
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(width/2, title_y, shop.get('name', 'Shop'))
    
    c.setFont("Helvetica", 11)
    c.setFillColorRGB(0.8, 0.75, 0.7)
    c.drawCentredString(width/2, title_y - 18, f"{legality} | {get_system_label(system)}")
    
    y_pos = height - header_height - 20
    
    owner = shop.get('owner', {})
    if owner:
        c.setFillColorRGB(0.25, 0.2, 0.3)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "PROPRIETOR")
        y_pos -= 14
        
        if isinstance(owner, dict):
            c.setFont("Helvetica-Bold", 10)
            c.setFillColorRGB(0.2, 0.15, 0.1)
            c.drawString(margin + 10, y_pos, owner.get('name', 'Shopkeeper'))
            y_pos -= 12
            
            desc = owner.get('description', '')
            if desc:
                c.setFont("Helvetica", 9)
                c.setFillColorRGB(0, 0, 0)
                wrapped = wrap_text(desc, max_width=80)
                for line in wrapped.split('\n')[:2]:
                    c.drawString(margin + 10, y_pos, line)
                    y_pos -= 11
            
            quirk = owner.get('quirk', '')
            if quirk:
                c.setFont("Helvetica-Oblique", 9)
                c.setFillColorRGB(0.3, 0.3, 0.3)
                c.drawString(margin + 10, y_pos, f"Quirk: {quirk[:65]}")
                y_pos -= 11
        y_pos -= 8
    
    inventory = shop.get('inventory', [])
    if inventory:
        if y_pos < 150:
            c.showPage()
            y_pos = height - 50
        
        c.setFillColorRGB(0.2, 0.25, 0.3)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "INVENTORY")
        y_pos -= 5
        
        c.setStrokeColorRGB(0.3, 0.3, 0.35)
        c.line(margin, y_pos, margin + section_width, y_pos)
        y_pos -= 14
        
        c.setFont("Helvetica-Bold", 9)
        c.setFillColorRGB(0.2, 0.2, 0.25)
        c.drawString(margin, y_pos, "Item")
        c.drawString(margin + 200, y_pos, "Type")
        c.drawString(margin + 300, y_pos, "Rarity")
        c.drawString(margin + 400, y_pos, "Price")
        y_pos -= 12
        
        rarity_colors = {
            'Common': (0.4, 0.4, 0.4),
            'Uncommon': (0.2, 0.5, 0.2),
            'Rare': (0.2, 0.3, 0.6),
            'Very Rare': (0.5, 0.2, 0.6),
            'Legendary': (0.6, 0.4, 0.1)
        }
        
        for item in inventory[:15]:
            if y_pos < 60:
                c.showPage()
                y_pos = height - 50
            
            name = item.get('name', 'Item')[:25]
            item_type = item.get('type', '')[:12]
            rarity = item.get('rarity', 'Common')
            price = item.get('price', '')
            
            c.setFont("Helvetica", 9)
            c.setFillColorRGB(0, 0, 0)
            c.drawString(margin, y_pos, name)
            c.drawString(margin + 200, y_pos, item_type)
            
            r_color = rarity_colors.get(rarity, (0.3, 0.3, 0.3))
            c.setFillColorRGB(*r_color)
            c.drawString(margin + 300, y_pos, rarity)
            
            c.setFillColorRGB(0.3, 0.25, 0.1)
            c.drawString(margin + 400, y_pos, str(price))
            y_pos -= 12
    
    hooks = shop.get('hooks', [])
    if hooks:
        if y_pos < 80:
            c.showPage()
            y_pos = height - 50
        
        y_pos -= 5
        c.setFillColorRGB(0.35, 0.25, 0.2)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "ADVENTURE HOOKS")
        y_pos -= 14
        
        for hook in hooks[:3]:
            c.setFont("Helvetica", 9)
            c.setFillColorRGB(0, 0, 0)
            wrapped = wrap_text(f"- {hook}", max_width=85)
            for line in wrapped.split('\n')[:2]:
                c.drawString(margin + 10, y_pos, line)
                y_pos -= 11
            y_pos -= 3
    
    c.setFont("Helvetica", 7)
    c.setFillColorRGB(0.5, 0.5, 0.5)
    c.drawCentredString(width/2, 30, get_system_disclaimer(system))
    c.drawCentredString(width/2, 20, "Generated by GameMasters.guru")
    
    c.save()
    cleanup_temp_file(temp_image_path)
    return str(out_path)


def dungeon_room_pdf(room: dict, out_dir: str = "exports") -> str:
    """Generate a PDF for a Dungeon Room / Location."""
    room_id = get_safe_id(room)
    out_path = Path(out_dir) / f"dungeon_room_{room_id}.pdf"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    
    width, height = letter
    c = canvas.Canvas(str(out_path), pagesize=letter)
    margin = 50
    section_width = width - 2 * margin
    
    system = room.get('system', 'DND_5E')
    location_type = room.get('location_type', 'Dungeon Room')
    
    temp_image_path, actual_image_path = download_storage_image(
        room.get('image_path'), f"room_{room_id[:8]}"
    )
    
    header_height = 160 if actual_image_path else 90
    c.setFillColorRGB(0.15, 0.15, 0.2)
    c.rect(0, height - header_height, width, header_height, fill=1)
    
    if actual_image_path and actual_image_path.exists():
        try:
            image_size = 90
            image_x = (width - image_size) / 2
            image_y = height - image_size - 12
            img = ImageReader(str(actual_image_path))
            c.drawImage(img, image_x, image_y, width=image_size, height=image_size,
                       preserveAspectRatio=True, mask='auto')
        except Exception as e:
            print(f"[PDF ERROR] Failed to embed image: {e}")
    
    title_y = height - 118 if actual_image_path else height - 40
    c.setFillColorRGB(0.92, 0.88, 0.82)
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(width/2, title_y, room.get('title', 'Location'))
    
    c.setFont("Helvetica", 11)
    c.setFillColorRGB(0.7, 0.68, 0.65)
    c.drawCentredString(width/2, title_y - 18, f"{location_type} | {get_system_label(system)}")
    
    y_pos = height - header_height - 20
    
    description = room.get('description', '')
    if description:
        c.setFillColorRGB(0.2, 0.2, 0.25)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "DESCRIPTION")
        y_pos -= 14
        
        c.setFont("Helvetica", 9)
        c.setFillColorRGB(0, 0, 0)
        wrapped = wrap_text(description, max_width=85)
        for line in wrapped.split('\n')[:5]:
            c.drawString(margin + 10, y_pos, line)
            y_pos -= 11
        y_pos -= 8
    
    features = room.get('features', [])
    if features:
        c.setFillColorRGB(0.25, 0.2, 0.3)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "FEATURES")
        y_pos -= 14
        
        for feature in features[:6]:
            c.setFont("Helvetica", 9)
            c.setFillColorRGB(0, 0, 0)
            c.drawString(margin + 10, y_pos, f"- {feature[:75]}")
            y_pos -= 12
        y_pos -= 6
    
    hazards = room.get('hazards', [])
    if hazards:
        if y_pos < 100:
            c.showPage()
            y_pos = height - 50
        
        c.setFillColorRGB(0.5, 0.2, 0.15)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "HAZARDS & DANGERS")
        y_pos -= 14
        
        for hazard in hazards[:4]:
            if isinstance(hazard, dict):
                c.setFont("Helvetica-Bold", 9)
                c.setFillColorRGB(0.4, 0.2, 0.15)
                c.drawString(margin + 10, y_pos, hazard.get('name', 'Hazard'))
                y_pos -= 11
                
                desc = hazard.get('description', '')
                if desc:
                    c.setFont("Helvetica", 9)
                    c.setFillColorRGB(0, 0, 0)
                    wrapped = wrap_text(desc, max_width=78)
                    for line in wrapped.split('\n')[:2]:
                        c.drawString(margin + 15, y_pos, line)
                        y_pos -= 11
            else:
                c.setFont("Helvetica", 9)
                c.setFillColorRGB(0, 0, 0)
                c.drawString(margin + 10, y_pos, f"- {hazard[:70]}")
                y_pos -= 12
            y_pos -= 4
    
    secrets = room.get('secrets', [])
    if secrets:
        if y_pos < 80:
            c.showPage()
            y_pos = height - 50
        
        c.setFillColorRGB(0.3, 0.25, 0.35)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "SECRETS (GM ONLY)")
        y_pos -= 14
        
        for secret in secrets[:3]:
            c.setFont("Helvetica-Oblique", 9)
            c.setFillColorRGB(0.25, 0.2, 0.3)
            wrapped = wrap_text(f"- {secret}", max_width=82)
            for line in wrapped.split('\n')[:2]:
                c.drawString(margin + 10, y_pos, line)
                y_pos -= 11
            y_pos -= 3
    
    hooks = room.get('hooks', [])
    if hooks:
        if y_pos < 60:
            c.showPage()
            y_pos = height - 50
        
        c.setFillColorRGB(0.3, 0.3, 0.2)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "ADVENTURE HOOKS")
        y_pos -= 14
        
        for hook in hooks[:3]:
            c.setFont("Helvetica", 9)
            c.setFillColorRGB(0, 0, 0)
            c.drawString(margin + 10, y_pos, f"- {hook[:75]}")
            y_pos -= 12
    
    c.setFont("Helvetica", 7)
    c.setFillColorRGB(0.5, 0.5, 0.5)
    c.drawCentredString(width/2, 30, get_system_disclaimer(system))
    c.drawCentredString(width/2, 20, "Generated by GameMasters.guru")
    
    c.save()
    cleanup_temp_file(temp_image_path)
    return str(out_path)


def boss_pdf(boss: dict, out_dir: str = "exports") -> str:
    """Generate a PDF for a Boss encounter."""
    import json
    boss_id = get_safe_id(boss)
    out_path = Path(out_dir) / f"boss_{boss_id}.pdf"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    
    width, height = letter
    c = canvas.Canvas(str(out_path), pagesize=letter)
    margin = 50
    
    system = boss.get('system', 'DND_5E')
    
    temp_image_path, actual_image_path = download_storage_image(
        boss.get('image_path'), f"boss_{boss_id[:8]}"
    )
    
    header_height = 160 if actual_image_path else 90
    c.setFillColorRGB(0.2, 0.1, 0.15)
    c.rect(0, height - header_height, width, header_height, fill=1)
    
    if actual_image_path and actual_image_path.exists():
        try:
            image_size = 90
            image_x = (width - image_size) / 2
            image_y = height - image_size - 12
            img = ImageReader(str(actual_image_path))
            c.drawImage(img, image_x, image_y, width=image_size, height=image_size,
                       preserveAspectRatio=True, mask='auto')
        except Exception as e:
            print(f"[PDF ERROR] Failed to embed image: {e}")
    
    title_y = height - 118 if actual_image_path else height - 40
    c.setFillColorRGB(0.95, 0.85, 0.75)
    c.setFont("Helvetica-Bold", 22)
    c.drawCentredString(width/2, title_y, boss.get('name', 'Boss'))
    
    title_text = boss.get('title', '')
    if title_text:
        c.setFont("Helvetica-Oblique", 12)
        c.setFillColorRGB(0.8, 0.7, 0.65)
        c.drawCentredString(width/2, title_y - 18, title_text)
    
    c.setFont("Helvetica", 10)
    c.setFillColorRGB(0.7, 0.65, 0.6)
    role = boss.get('boss_role', 'warlord').title()
    level = boss.get('party_level', 5)
    c.drawCentredString(width/2, title_y - 35, f"{role} | Party Level {level} | {get_system_label(system)}")
    
    y_pos = height - header_height - 25
    
    lair_data = boss.get('lair', '{}')
    if isinstance(lair_data, str):
        try:
            lair = json.loads(lair_data)
        except:
            lair = {}
    else:
        lair = lair_data
    
    if lair.get('description'):
        c.setFillColorRGB(0.3, 0.2, 0.25)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "LAIR")
        y_pos -= 14
        c.setFont("Helvetica", 9)
        c.setFillColorRGB(0, 0, 0)
        wrapped = wrap_text(lair['description'], max_width=85)
        for line in wrapped.split('\n')[:4]:
            c.drawString(margin + 10, y_pos, line)
            y_pos -= 11
        y_pos -= 8
    
    phases_data = boss.get('phases', '[]')
    if isinstance(phases_data, str):
        try:
            phases = json.loads(phases_data)
        except:
            phases = []
    else:
        phases = phases_data
    
    if phases:
        c.setFillColorRGB(0.5, 0.2, 0.2)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "PHASES")
        y_pos -= 14
        
        for i, phase in enumerate(phases[:3], 1):
            if y_pos < 120:
                c.showPage()
                y_pos = height - 50
            c.setFont("Helvetica-Bold", 10)
            c.setFillColorRGB(0.4, 0.15, 0.15)
            c.drawString(margin + 10, y_pos, f"Phase {i}: {phase.get('name', 'Phase')}")
            y_pos -= 12
            
            if phase.get('description'):
                c.setFont("Helvetica", 9)
                c.setFillColorRGB(0, 0, 0)
                wrapped = wrap_text(phase['description'], max_width=80)
                for line in wrapped.split('\n')[:3]:
                    c.drawString(margin + 15, y_pos, line)
                    y_pos -= 11
            y_pos -= 6
    
    minions_data = boss.get('minions', '[]')
    if isinstance(minions_data, str):
        try:
            minions = json.loads(minions_data)
        except:
            minions = []
    else:
        minions = minions_data
    
    if minions and y_pos > 100:
        c.setFillColorRGB(0.25, 0.25, 0.3)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "MINIONS")
        y_pos -= 14
        for minion in minions[:4]:
            c.setFont("Helvetica", 9)
            c.setFillColorRGB(0, 0, 0)
            c.drawString(margin + 10, y_pos, f"- {minion.get('concept', 'Minion')} ({minion.get('role', 'grunt')})")
            y_pos -= 12
        y_pos -= 6
    
    weaknesses_data = boss.get('weaknesses', '[]')
    if isinstance(weaknesses_data, str):
        try:
            weaknesses = json.loads(weaknesses_data)
        except:
            weaknesses = []
    else:
        weaknesses = weaknesses_data
    
    if weaknesses and y_pos > 80:
        c.setFillColorRGB(0.2, 0.3, 0.25)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "WEAKNESSES")
        y_pos -= 14
        for w in weaknesses[:3]:
            c.setFont("Helvetica", 9)
            c.setFillColorRGB(0, 0, 0)
            c.drawString(margin + 10, y_pos, f"- {w[:70]}")
            y_pos -= 12
    
    c.setFont("Helvetica", 7)
    c.setFillColorRGB(0.5, 0.5, 0.5)
    c.drawCentredString(width/2, 30, get_system_disclaimer(system))
    c.drawCentredString(width/2, 20, "Generated by GameMasters.guru")
    
    c.save()
    cleanup_temp_file(temp_image_path)
    return str(out_path)


def map_sketch_pdf(map_data: dict, out_dir: str = "exports") -> str:
    """Generate a PDF for a Map Sketch with embedded map image."""
    import json
    map_id = get_safe_id(map_data)
    out_path = Path(out_dir) / f"map_sketch_{map_id}.pdf"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    
    width, height = letter
    c = canvas.Canvas(str(out_path), pagesize=letter)
    margin = 50
    
    system = map_data.get('system', 'DND_5E')
    
    temp_image_path, actual_image_path = download_storage_image(
        map_data.get('image_path'), f"map_sketch_{map_id[:8]}"
    )
    
    header_height = 150 if actual_image_path else 80
    c.setFillColorRGB(0.1, 0.15, 0.2)
    c.rect(0, height - header_height, width, header_height, fill=1)
    
    if actual_image_path and actual_image_path.exists():
        try:
            image_size = 85
            image_x = (width - image_size) / 2
            image_y = height - image_size - 10
            img = ImageReader(str(actual_image_path))
            c.drawImage(img, image_x, image_y, width=image_size, height=image_size,
                       preserveAspectRatio=True, mask='auto')
        except Exception as e:
            print(f"[PDF ERROR] Failed to embed image: {e}")
    
    title_y = height - 108 if actual_image_path else height - 45
    c.setFillColorRGB(0.9, 0.92, 0.95)
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(width/2, title_y, map_data.get('title', 'Map Sketch'))
    
    map_type = map_data.get('map_type', 'dungeon').title()
    complexity = map_data.get('complexity', 'medium').title()
    c.setFont("Helvetica", 11)
    c.setFillColorRGB(0.7, 0.75, 0.8)
    c.drawCentredString(width/2, title_y - 18, f"{map_type} | {complexity} | {get_system_label(system)}")
    
    y_pos = height - header_height - 20
    
    overview = map_data.get('overview', '')
    if overview:
        c.setFillColorRGB(0.15, 0.2, 0.25)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "OVERVIEW")
        y_pos -= 14
        c.setFont("Helvetica", 9)
        c.setFillColorRGB(0, 0, 0)
        wrapped = wrap_text(overview, max_width=85)
        for line in wrapped.split('\n')[:4]:
            c.drawString(margin + 10, y_pos, line)
            y_pos -= 11
        y_pos -= 10
    
    ascii_diagram = map_data.get('ascii_diagram', '')
    if ascii_diagram:
        c.setFillColorRGB(0.15, 0.2, 0.25)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "ASCII MAP")
        y_pos -= 14
        
        c.setFillColorRGB(0.95, 0.95, 0.95)
        c.rect(margin, y_pos - 120, width - 2*margin, 120, fill=1)
        
        c.setFont("Courier", 7)
        c.setFillColorRGB(0.1, 0.1, 0.1)
        lines = ascii_diagram.split('\n')[:12]
        text_y = y_pos - 12
        for line in lines:
            c.drawString(margin + 10, text_y, line[:80])
            text_y -= 10
        y_pos -= 135
    
    nodes_data = map_data.get('nodes', '[]')
    if isinstance(nodes_data, str):
        try:
            nodes = json.loads(nodes_data)
        except:
            nodes = []
    else:
        nodes = nodes_data
    
    if nodes:
        if y_pos < 200:
            c.showPage()
            y_pos = height - 50
        
        c.setFillColorRGB(0.2, 0.25, 0.3)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "LOCATIONS")
        y_pos -= 14
        
        for node in nodes[:8]:
            if y_pos < 80:
                c.showPage()
                y_pos = height - 50
            
            c.setFont("Helvetica-Bold", 9)
            c.setFillColorRGB(0.2, 0.25, 0.3)
            label = node.get('label', '?')
            name = node.get('name', 'Location')
            c.drawString(margin + 10, y_pos, f"[{label}] {name}")
            y_pos -= 11
            
            desc = node.get('description', '')
            if desc:
                c.setFont("Helvetica", 8)
                c.setFillColorRGB(0, 0, 0)
                wrapped = wrap_text(desc, max_width=75)
                for line in wrapped.split('\n')[:2]:
                    c.drawString(margin + 20, y_pos, line)
                    y_pos -= 10
            y_pos -= 6
    
    c.setFont("Helvetica", 7)
    c.setFillColorRGB(0.5, 0.5, 0.5)
    c.drawCentredString(width/2, 30, get_system_disclaimer(system))
    c.drawCentredString(width/2, 20, "Generated by GameMasters.guru")
    
    c.save()
    cleanup_temp_file(temp_image_path)
    return str(out_path)


def spell_pdf(spell: dict, out_dir: str = "exports") -> str:
    """Generate a PDF for a custom Spell."""
    spell_id = get_safe_id(spell)
    out_path = Path(out_dir) / f"spell_{spell_id}.pdf"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    
    width, height = letter
    c = canvas.Canvas(str(out_path), pagesize=letter)
    margin = 50
    
    system = spell.get('system', 'DND_5E')
    
    temp_image_path, actual_image_path = download_storage_image(
        spell.get('image_path'), f"spell_{spell_id[:8]}"
    )
    
    header_height = 140 if actual_image_path else 80
    c.setFillColorRGB(0.15, 0.1, 0.25)
    c.rect(0, height - header_height, width, header_height, fill=1)
    
    if actual_image_path and actual_image_path.exists():
        try:
            image_size = 80
            image_x = (width - image_size) / 2
            image_y = height - image_size - 10
            img = ImageReader(str(actual_image_path))
            c.drawImage(img, image_x, image_y, width=image_size, height=image_size,
                       preserveAspectRatio=True, mask='auto')
        except Exception as e:
            print(f"[PDF ERROR] Failed to embed image: {e}")
    
    title_y = height - 100 if actual_image_path else height - 35
    c.setFillColorRGB(0.9, 0.85, 0.95)
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(width/2, title_y, spell.get('name', 'Spell'))
    
    school = spell.get('school', 'evocation').title()
    tier = spell.get('tier', 'mid').title()
    level_hint = spell.get('level_hint', '')
    c.setFont("Helvetica", 10)
    c.setFillColorRGB(0.75, 0.7, 0.8)
    subtitle = f"{school} | {tier} Tier"
    if level_hint:
        subtitle += f" | {level_hint}"
    c.drawCentredString(width/2, title_y - 18, subtitle)
    
    y_pos = height - header_height - 25
    
    c.setFillColorRGB(0.95, 0.95, 0.98)
    c.rect(margin, y_pos - 70, width - 2*margin, 75, fill=1)
    
    c.setFillColorRGB(0.2, 0.15, 0.3)
    c.setFont("Helvetica-Bold", 9)
    stats_y = y_pos - 12
    
    c.drawString(margin + 10, stats_y, f"Casting Time: {spell.get('casting_time', 'N/A')}")
    c.drawString(margin + 200, stats_y, f"Range: {spell.get('spell_range', 'N/A')}")
    stats_y -= 14
    c.drawString(margin + 10, stats_y, f"Components: {spell.get('components', 'N/A')}")
    c.drawString(margin + 200, stats_y, f"Duration: {spell.get('duration', 'N/A')}")
    
    y_pos -= 90
    
    effect = spell.get('effect', '')
    if effect:
        c.setFillColorRGB(0.2, 0.15, 0.3)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "EFFECT")
        y_pos -= 14
        c.setFont("Helvetica", 9)
        c.setFillColorRGB(0, 0, 0)
        wrapped = wrap_text(effect, max_width=85)
        for line in wrapped.split('\n')[:8]:
            c.drawString(margin + 10, y_pos, line)
            y_pos -= 11
        y_pos -= 10
    
    flavor = spell.get('flavor', '')
    if flavor and y_pos > 120:
        c.setFillColorRGB(0.3, 0.25, 0.35)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "FLAVOR")
        y_pos -= 14
        c.setFont("Helvetica-Oblique", 9)
        c.setFillColorRGB(0.3, 0.25, 0.35)
        wrapped = wrap_text(flavor, max_width=85)
        for line in wrapped.split('\n')[:4]:
            c.drawString(margin + 10, y_pos, line)
            y_pos -= 11
        y_pos -= 10
    
    upgrade = spell.get('upgrade_notes', '')
    if upgrade and y_pos > 80:
        c.setFillColorRGB(0.25, 0.3, 0.25)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "AT HIGHER LEVELS")
        y_pos -= 14
        c.setFont("Helvetica", 9)
        c.setFillColorRGB(0, 0, 0)
        wrapped = wrap_text(upgrade, max_width=85)
        for line in wrapped.split('\n')[:3]:
            c.drawString(margin + 10, y_pos, line)
            y_pos -= 11
    
    c.setFont("Helvetica", 7)
    c.setFillColorRGB(0.5, 0.5, 0.5)
    c.drawCentredString(width/2, 30, get_system_disclaimer(system))
    c.drawCentredString(width/2, 20, "Generated by GameMasters.guru")
    
    c.save()
    cleanup_temp_file(temp_image_path)
    return str(out_path)


def calendar_pdf(cal: dict, out_dir: str = "exports") -> str:
    """Generate a PDF for a Calendar/Timeline."""
    import json
    cal_id = get_safe_id(cal)
    out_path = Path(out_dir) / f"calendar_{cal_id}.pdf"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    
    width, height = letter
    c = canvas.Canvas(str(out_path), pagesize=letter)
    margin = 50
    
    system = cal.get('system', 'DND_5E')
    
    temp_image_path, actual_image_path = download_storage_image(
        cal.get('image_path'), f"calendar_{cal_id[:8]}"
    )
    
    header_height = 140 if actual_image_path else 80
    c.setFillColorRGB(0.1, 0.15, 0.2)
    c.rect(0, height - header_height, width, header_height, fill=1)
    
    if actual_image_path and actual_image_path.exists():
        try:
            image_size = 80
            image_x = (width - image_size) / 2
            image_y = height - image_size - 10
            img = ImageReader(str(actual_image_path))
            c.drawImage(img, image_x, image_y, width=image_size, height=image_size,
                       preserveAspectRatio=True, mask='auto')
        except Exception as e:
            print(f"[PDF ERROR] Failed to embed image: {e}")
    
    title_y = height - 100 if actual_image_path else height - 35
    c.setFillColorRGB(0.9, 0.92, 0.88)
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(width/2, title_y, cal.get('calendar_name', 'Timeline'))
    
    scope = cal.get('scope', 'local').title()
    span = cal.get('span', 'month').title()
    timeframe = cal.get('timeframe_label', '')
    c.setFont("Helvetica", 10)
    c.setFillColorRGB(0.7, 0.75, 0.7)
    subtitle = f"{scope} | {span}"
    if timeframe:
        subtitle += f" | {timeframe}"
    c.drawCentredString(width/2, title_y - 18, subtitle)
    
    y_pos = height - header_height - 25
    
    structure = cal.get('structure_notes', '')
    if structure:
        c.setFillColorRGB(0.15, 0.2, 0.25)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "CALENDAR STRUCTURE")
        y_pos -= 14
        c.setFont("Helvetica", 9)
        c.setFillColorRGB(0, 0, 0)
        wrapped = wrap_text(structure, max_width=85)
        for line in wrapped.split('\n')[:4]:
            c.drawString(margin + 10, y_pos, line)
            y_pos -= 11
        y_pos -= 10
    
    events_data = cal.get('events', '[]')
    if isinstance(events_data, str):
        try:
            events = json.loads(events_data)
        except:
            events = []
    else:
        events = events_data
    
    if events:
        c.setFillColorRGB(0.2, 0.25, 0.2)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "KEY EVENTS")
        y_pos -= 14
        
        for event in events[:8]:
            if y_pos < 100:
                c.showPage()
                y_pos = height - 50
            
            c.setFont("Helvetica-Bold", 9)
            c.setFillColorRGB(0.25, 0.3, 0.25)
            period = event.get('day_or_period', '')
            name = event.get('name', 'Event')
            c.drawString(margin + 10, y_pos, f"{period}: {name}")
            y_pos -= 11
            
            desc = event.get('description', '')
            if desc:
                c.setFont("Helvetica", 8)
                c.setFillColorRGB(0, 0, 0)
                wrapped = wrap_text(desc, max_width=75)
                for line in wrapped.split('\n')[:2]:
                    c.drawString(margin + 15, y_pos, line)
                    y_pos -= 10
            y_pos -= 6
    
    threads_data = cal.get('long_term_threads', '[]')
    if isinstance(threads_data, str):
        try:
            threads = json.loads(threads_data)
        except:
            threads = []
    else:
        threads = threads_data
    
    if threads and y_pos > 80:
        c.setFillColorRGB(0.3, 0.2, 0.25)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y_pos, "LONG-TERM THREATS")
        y_pos -= 14
        for thread in threads[:4]:
            c.setFont("Helvetica", 9)
            c.setFillColorRGB(0, 0, 0)
            c.drawString(margin + 10, y_pos, f"- {thread[:70]}")
            y_pos -= 12
    
    c.setFont("Helvetica", 7)
    c.setFillColorRGB(0.5, 0.5, 0.5)
    c.drawCentredString(width/2, 30, get_system_disclaimer(system))
    c.drawCentredString(width/2, 20, "Generated by GameMasters.guru")
    
    c.save()
    cleanup_temp_file(temp_image_path)
    return str(out_path)


def tavern_pdf(tavern: dict, out_dir: str = "exports") -> str:
    """Generate a PDF for a Tavern/Inn."""
    import json
    tavern_id = get_safe_id(tavern)
    out_path = Path(out_dir) / f"tavern_{tavern_id}.pdf"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    
    width, height = letter
    c = canvas.Canvas(str(out_path), pagesize=letter)
    margin = 50
    
    system = tavern.get('system', 'DND_5E')
    
    temp_image_path, actual_image_path = download_storage_image(
        tavern.get('image_path'), f"tavern_{tavern_id[:8]}"
    )
    
    header_height = 150 if actual_image_path else 85
    c.setFillColorRGB(0.2, 0.15, 0.1)
    c.rect(0, height - header_height, width, header_height, fill=1)
    
    if actual_image_path and actual_image_path.exists():
        try:
            image_size = 85
            image_x = (width - image_size) / 2
            image_y = height - image_size - 10
            img = ImageReader(str(actual_image_path))
            c.drawImage(img, image_x, image_y, width=image_size, height=image_size,
                       preserveAspectRatio=True, mask='auto')
        except Exception as e:
            print(f"[PDF ERROR] Failed to embed image: {e}")
    
    title_y = height - 108 if actual_image_path else height - 40
    c.setFillColorRGB(0.95, 0.9, 0.8)
    c.setFont("Helvetica-Bold", 22)
    c.drawCentredString(width/2, title_y, tavern.get('name', 'Tavern'))
    
    est_type = tavern.get('establishment_type', 'tavern').title()
    reputation = tavern.get('reputation', 'friendly').title()
    c.setFont("Helvetica", 11)
    c.setFillColorRGB(0.8, 0.75, 0.65)
    c.drawCentredString(width/2, title_y - 18, f"{est_type} | {reputation} | {get_system_label(system)}")
    
    y_pos = height - header_height - 20
    
    exterior = tavern.get('exterior', '')
    if exterior:
        c.setFillColorRGB(0.3, 0.25, 0.2)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(margin, y_pos, "EXTERIOR")
        y_pos -= 12
        c.setFont("Helvetica", 9)
        c.setFillColorRGB(0, 0, 0)
        wrapped = wrap_text(exterior, max_width=85)
        for line in wrapped.split('\n')[:3]:
            c.drawString(margin + 10, y_pos, line)
            y_pos -= 11
        y_pos -= 6
    
    interior = tavern.get('interior', '')
    if interior:
        c.setFillColorRGB(0.3, 0.25, 0.2)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(margin, y_pos, "INTERIOR")
        y_pos -= 12
        c.setFont("Helvetica", 9)
        c.setFillColorRGB(0, 0, 0)
        wrapped = wrap_text(interior, max_width=85)
        for line in wrapped.split('\n')[:3]:
            c.drawString(margin + 10, y_pos, line)
            y_pos -= 11
        y_pos -= 8
    
    staff_data = tavern.get('staff', '[]')
    if isinstance(staff_data, str):
        try:
            staff = json.loads(staff_data)
        except:
            staff = []
    else:
        staff = staff_data
    
    if staff:
        c.setFillColorRGB(0.35, 0.3, 0.25)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(margin, y_pos, "STAFF")
        y_pos -= 12
        for s in staff[:4]:
            c.setFont("Helvetica-Bold", 9)
            c.setFillColorRGB(0.3, 0.25, 0.2)
            c.drawString(margin + 10, y_pos, f"{s.get('name', 'Staff')} - {s.get('role', '')}")
            y_pos -= 10
            if s.get('personality'):
                c.setFont("Helvetica", 8)
                c.setFillColorRGB(0, 0, 0)
                c.drawString(margin + 15, y_pos, s['personality'][:65])
                y_pos -= 10
            y_pos -= 4
        y_pos -= 4
    
    menu_data = tavern.get('menu', '{}')
    if isinstance(menu_data, str):
        try:
            menu = json.loads(menu_data)
        except:
            menu = {}
    else:
        menu = menu_data
    
    if menu and y_pos > 150:
        c.setFillColorRGB(0.25, 0.2, 0.15)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(margin, y_pos, "MENU HIGHLIGHTS")
        y_pos -= 12
        
        drinks = menu.get('drinks', [])[:3]
        food = menu.get('food', [])[:3]
        specials = menu.get('specials', [])[:2]
        
        c.setFont("Helvetica", 8)
        c.setFillColorRGB(0, 0, 0)
        items = drinks + food + specials
        for item in items[:6]:
            if isinstance(item, dict):
                c.drawString(margin + 10, y_pos, f"- {item.get('name', 'Item')}: {item.get('price', '')}")
            else:
                c.drawString(margin + 10, y_pos, f"- {item[:60]}")
            y_pos -= 10
        y_pos -= 6
    
    hooks_data = tavern.get('adventure_hooks', '[]')
    if isinstance(hooks_data, str):
        try:
            hooks = json.loads(hooks_data)
        except:
            hooks = []
    else:
        hooks = hooks_data
    
    if hooks and y_pos > 80:
        c.setFillColorRGB(0.35, 0.25, 0.2)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(margin, y_pos, "ADVENTURE HOOKS")
        y_pos -= 12
        for hook in hooks[:3]:
            c.setFont("Helvetica", 9)
            c.setFillColorRGB(0, 0, 0)
            wrapped = wrap_text(f"- {hook}", max_width=82)
            for line in wrapped.split('\n')[:2]:
                c.drawString(margin + 10, y_pos, line)
                y_pos -= 10
            y_pos -= 4
    
    c.setFont("Helvetica", 7)
    c.setFillColorRGB(0.5, 0.5, 0.5)
    c.drawCentredString(width/2, 30, get_system_disclaimer(system))
    c.drawCentredString(width/2, 20, "Generated by GameMasters.guru")
    
    c.save()
    cleanup_temp_file(temp_image_path)
    return str(out_path)
