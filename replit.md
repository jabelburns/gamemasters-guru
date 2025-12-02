# GameMasters.guru - AI Toolbox for Game Masters

## Overview
GameMasters.guru is a FastAPI application offering AI-powered tools for Game Masters across 19 TTRPG systems. Its core feature is the NPC Designer, which transforms user photos into fantasy creatures. The platform also provides AI-assisted generators for various game elements and a "Chaos Button" for dynamic storytelling. The project aims to become the leading AI assistant in the global TTRPG community by providing comprehensive, AI-driven solutions to streamline game preparation.

## User Preferences
The user wants clear communication and a focus on iterative development. The AI should prioritize maintaining the recognizable features of the original photo in the generated creatures.

## System Architecture
The application uses FastAPI with a microservices-like architecture. It utilizes PostgreSQL for production and SQLite for local development, managed with Alembic.

**UI/UX Decisions:**
- Mobile-first, responsive design with a vertical layout.
- Premium Fantasy branding using Arcane Teal, Steel, and Mystic Violet colors, Cinzel/Inter/JetBrains Mono typography, and a d20 SVG logo.
- Multipage architecture with hash-based routing.
- D&D character sheet-style PDF layouts.
- Comprehensive CSS variable-based theme system (Light/Dark Mode) with design tokens, a responsive grid, a unified component library, and animation utilities.
- **Simple/Advanced Mode Toggle:** Reduces option overwhelm on generator panels with preset-driven Simple mode. Features curated scenario presets (Classic Dungeon Crawl, Cyberpunk Heist, Space Station Breach, etc.), theme-aware tag pack recommendations, and automatic theme/setting configuration. Persists state per generator in localStorage. Includes centralized GMGGeneratorConfig that defines which controls appear per generator in Simple mode, with GMGGeneratorUI handling dynamic control wrapping and visibility. Role selectors are creatures-only.
- **Responsive Design Enhancements:** Includes hamburger menu adjustments, fluid sizing for modals, increased container widths for large screens, fluid typography, and dedicated responsive-fixes.css. Theme-aware form controls use CSS variables for consistent light/dark mode appearance.
- **Universal Side Panel System:** All modals and panels have consistent close buttons with 44x44px touch targets, keyboard accessibility (Escape key closes), overlay click-to-close, and focus management. Uses SidePanelManager.js for centralized panel behavior with responsive breakpoints for desktop/tablet/mobile. Close buttons feature hover states matching arcane purple theme colors.

**Technical Implementations:**
- **AI Integration:** Leverages OpenAI API (GPT-4 Vision for analysis, GPT-4 for content generation, Image Edit API `gpt-image-1`) with a unified API call approach.
- **Generator Quality System:** Standardized pipeline with schema validation, tag normalization, template-based text generation, result validation, and region context for thematic consistency.
- **Image Processing:** Uses Pillow for operations like HEIC support, conversion to PNG, EXIF orientation correction, squaring, resizing (1024x1024), and conversion to RGBA, with object storage for persistence.
- **PDF Generation:** ReportLab generates system-specific PDF stat blocks.
- **VTT Token Creator:** Generates customizable circular tokens.
- **Stat Block Generation:** GPT-4 generates comprehensive stat blocks influenced by creature mode, alignment, role, and CR/Level, with system-specific prompt builders for 19 TTRPG systems.
- **Data Management:** Clean separation of TTRPG system-specific data, alignment systems, and tracking of mutation chains.
- **Content Management:** "Edit & Save as Copy" feature, shareable URLs with public/private status.
- **Freemium Model:** Daily generation limits for free users and unlimited for premium, with tiered image quality.

**Feature Specifications:**
- Photo Upload/Capture and AI Analysis for NPC Designer with Creature Modes (Monster, Companion, Familiar) and Beast/Boss Modes.
- Generators for Items, Dungeons, Loot, Quests, Puzzles, and a Chaos Button.
- **20 Advanced GM Tools:** Theme-aware, system-integrated with full PDF export, including NPC Relationship Web, Encounter Pack, Town/Hub Generator, Full Quest/Adventure Seed, and more.
- **Genre Engine (Genre-First Architecture):** A unified theming system with 15 Genre Themes, 26 Tag Packs, and 12 Genre Presets, ensuring original content. Includes a World Seed Lab for AI-powered dynamic content.
- Galleries for all generated content with tab navigation and system filtering.
- Multi-System Support for 19 TTRPG systems.
- AI-Generated Stat Blocks, Lore, Habitat.
- PDF Export and Virtual Tabletop (VTT) Token Creation.
- Advanced GM/Player Tools such as Mutation Lab, Creature Evolution, Summoning Circle, and a Public Gallery.
- **Character Generator:** Player character creation with full theme enforcement, GM/Player views, system-specific stats, and player sync to campaigns.
- **Campaign Hub:** Organizes generated content by campaign/world.
- **Session Tracker (Campaign Manager):** Comprehensive session management with campaign CRUD, history logging, and pinned items.
- **Encounter Runner:** Live combat tracking with initiative, HP management, conditions, and turn management for all 19 TTRPG systems.
- **VTT Export:** Exports encounters and content to Foundry VTT, Roll20, and Generic JSON.
- **Campaign Assistant Chat:** AI Co-DM with four assistant modes (Dungeon Master, Worldbuilder, Rules Expert, Narrator).
- **GM Screen / Session Dashboard:** Unified interface for running games with campaign header, session timer, pinned items, and quick actions.
- **Session Prep ("Prep Tonight's Session"):** One-click session kit generation that orchestrates NPCs, encounters, locations, and quests with campaign context. Features Simple/Advanced mode toggle: Simple mode offers 4 curated presets (One-Shot Easy, Standard Session, Boss Night, Deadly Gauntlet) with difficulty scaling and party size/level overrides. Advanced mode provides full control over party size, average level, encounter difficulty (easy/standard/hard/deadly/mixed), encounter count, boss inclusion, social/exploration scene toggles, and special notes. Auto-pins all generated content with session_prep tags and displays a Session Kit panel for quick access. Settings persist in localStorage.
- **Cloud Sync:** Cross-device state synchronization for campaigns and world seeds using anonymous userId-based storage and PostgreSQL.
- **Authentication System:** Lightweight user authentication with magic links and secret GM links, using HttpOnly cookies for sessions.
- **Sharing System:** Public sharing for campaigns and entities via slug-based URLs, with GM secret filtering.
- **Onboarding System:** Welcome wizard, guided tour, and help/docs for new users.
- **AI Content Enrichment:** Campaign-aware AI enhancement for generated content, with structured AI detail types and robust validation.
- **Campaign Export & VTT Integration:** Comprehensive export for Markdown, print-friendly HTML, and VTT JSON, with schema versioning and enhanced print CSS.
- **Toast Notifications:** User feedback system with success/error/info/warning toasts.
- **Generator Template System:** Template-based generation for NPCs, Quests, Encounters, Locations, Items, and Creatures to ensure variety without randomness.
- **Enhanced Dungeon Generator:** Expanded dungeon creation with flexible sizing, custom room counts, and content reuse by including previously created rooms and puzzles.
- **Region Map Generator:** Procedural region map system integrated with campaigns, featuring 12 biome types, theme integration, campaign content linking, and a visual SVG-based graph display.

## External Dependencies
- **Backend Framework:** FastAPI
- **Database:** SQLite, PostgreSQL
- **Image Processing:** Pillow, `pillow-heif`
- **PDF Generation:** ReportLab
- **AI Services:** OpenAI API (GPT-4 Vision, GPT-4, Image Edit API `gpt-image-1`)
- **Server:** Uvicorn