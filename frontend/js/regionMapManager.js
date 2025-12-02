/**
 * Region Map Manager
 * 
 * Provides procedural region map generation and management for campaigns.
 * Features:
 * - Generate region maps from world seeds, themes, and tag packs
 * - Manage regions and paths (graph structure)
 * - Link regions to session entries (locations, NPCs, encounters)
 * - Simple visual representation (node/edge graph)
 * - Integration with Campaign Manager and GM Screen
 */

const RegionMapManager = {
  STORAGE_KEY: 'GMG_REGION_MAP_STATE_V1',

  MAP_STYLES: {
    continent: {
      id: 'continent',
      label: 'Continent',
      description: 'Large-scale regional map with diverse biomes',
      regionCount: { min: 8, max: 12 }
    },
    frontier: {
      id: 'frontier',
      label: 'Frontier',
      description: 'Wild borderlands with dangerous territories',
      regionCount: { min: 6, max: 10 }
    },
    city: {
      id: 'city',
      label: 'City / Districts',
      description: 'Urban districts and neighborhoods',
      regionCount: { min: 5, max: 8 }
    },
    planar: {
      id: 'planar',
      label: 'Planar / Otherworld',
      description: 'Strange realms and dimensional spaces',
      regionCount: { min: 6, max: 10 }
    }
  },

  BIOME_THEMES: {
    HIGH_FANTASY: ['forest', 'mountains', 'plains', 'river_valley', 'hills', 'lake', 'village', 'castle', 'ruins'],
    DARK_FANTASY: ['swamp', 'dead_forest', 'mountains', 'ruins', 'wasteland', 'crypt', 'dark_tower', 'blighted_plains'],
    GRIMDARK: ['wasteland', 'ruins', 'battlefield', 'plague_lands', 'siege_town', 'bone_fields', 'ashen_mountains'],
    SWORD_SORCERY: ['desert', 'oasis', 'ancient_ruins', 'jungle', 'coastal', 'temple', 'caravan_route', 'bazaar'],
    URBAN_FANTASY: ['downtown', 'suburbs', 'industrial', 'slums', 'waterfront', 'old_quarter', 'underground'],
    GOTHIC_HORROR: ['manor', 'cemetery', 'village', 'forest', 'mountains', 'abbey', 'castle', 'moor'],
    COSMIC_HORROR: ['coastal_town', 'university', 'asylum', 'docks', 'ancient_site', 'deep_woods', 'cave_system'],
    CYBERPUNK: ['megacity', 'slums', 'corporate_zone', 'industrial', 'nightclub_district', 'underground', 'spaceport'],
    SCI_FI_FRONTIER: ['outpost', 'desert_planet', 'ice_world', 'jungle_planet', 'station', 'ruins', 'colony'],
    SPACE_OPERA: ['station', 'planet', 'asteroid_field', 'nebula', 'imperial_world', 'rebel_base', 'trade_hub'],
    MECHA_WAR: ['warzone', 'base', 'city_ruins', 'factory', 'command_center', 'no_mans_land', 'bunker'],
    WEIRD_WEST: ['ghost_town', 'frontier_town', 'desert', 'canyon', 'mine', 'ranch', 'native_lands', 'haunted_woods'],
    PIRATE_SWASHBUCKLE: ['port', 'island', 'open_sea', 'cove', 'shipwreck', 'jungle', 'fort', 'treasure_isle'],
    POST_APOCALYPTIC: ['ruins', 'wasteland', 'settlement', 'bunker', 'radiation_zone', 'oasis', 'raider_camp'],
    LIGHTHEARTED_COMEDY: ['village', 'forest', 'tavern_town', 'market', 'farm', 'festival_grounds', 'castle']
  },

  BIOME_NAMES: {
    forest: { adjectives: ['Whispering', 'Ancient', 'Dark', 'Emerald', 'Twisted'], nouns: ['Woods', 'Forest', 'Grove', 'Thicket'] },
    mountains: { adjectives: ['Iron', 'Storm', 'Frozen', 'Thunder', 'Jagged'], nouns: ['Peaks', 'Mountains', 'Heights', 'Range'] },
    plains: { adjectives: ['Golden', 'Endless', 'Wind-swept', 'Amber'], nouns: ['Plains', 'Grasslands', 'Steppes', 'Fields'] },
    swamp: { adjectives: ['Murky', 'Rotting', 'Fetid', 'Black'], nouns: ['Marsh', 'Swamp', 'Bog', 'Fens'] },
    desert: { adjectives: ['Burning', 'Glass', 'Crimson', 'Endless'], nouns: ['Dunes', 'Wastes', 'Sands', 'Desert'] },
    ruins: { adjectives: ['Forgotten', 'Crumbling', 'Ancient', 'Cursed'], nouns: ['Ruins', 'Citadel', 'Temple', 'City'] },
    village: { adjectives: ['Quiet', 'Rustic', 'Hidden', 'Peaceful'], nouns: ['Village', 'Hamlet', 'Settlement', 'Town'] },
    castle: { adjectives: ['Iron', 'Shadow', 'Storm', 'Fallen'], nouns: ['Keep', 'Castle', 'Fortress', 'Stronghold'] },
    coastal: { adjectives: ['Stormy', 'Misty', 'Rocky', 'Sunlit'], nouns: ['Coast', 'Shore', 'Cliffs', 'Bay'] },
    river_valley: { adjectives: ['Winding', 'Fertile', 'Silver', 'Gentle'], nouns: ['Valley', 'Riverside', 'Banks', 'Dale'] },
    hills: { adjectives: ['Rolling', 'Lonely', 'Windswept', 'Green'], nouns: ['Hills', 'Highlands', 'Downs', 'Moors'] },
    lake: { adjectives: ['Crystal', 'Mirror', 'Deep', 'Tranquil'], nouns: ['Lake', 'Waters', 'Mere', 'Pool'] },
    wasteland: { adjectives: ['Blasted', 'Desolate', 'Ashen', 'Barren'], nouns: ['Wastes', 'Barrens', 'Deadlands', 'Expanse'] },
    dead_forest: { adjectives: ['Withered', 'Skeletal', 'Ashen', 'Blighted'], nouns: ['Woods', 'Forest', 'Deadwood', 'Thicket'] },
    dark_tower: { adjectives: ['Obsidian', 'Shadow', 'Dread', 'Black'], nouns: ['Tower', 'Spire', 'Citadel', 'Bastion'] },
    crypt: { adjectives: ['Ancient', 'Sealed', 'Forgotten', 'Cursed'], nouns: ['Crypts', 'Tombs', 'Catacombs', 'Vault'] },
    megacity: { adjectives: ['Neon', 'Chrome', 'Sprawling', 'Endless'], nouns: ['District', 'Sector', 'Zone', 'Block'] },
    slums: { adjectives: ['Forgotten', 'Rusted', 'Crowded', 'Lawless'], nouns: ['Slums', 'Undercity', 'Sprawl', 'Warrens'] },
    corporate_zone: { adjectives: ['Pristine', 'Glass', 'Elite', 'Sterile'], nouns: ['Plaza', 'Towers', 'Campus', 'District'] },
    station: { adjectives: ['Orbital', 'Deep-space', 'Mining', 'Trade'], nouns: ['Station', 'Hub', 'Port', 'Outpost'] },
    outpost: { adjectives: ['Remote', 'Frontier', 'Colonial', 'Isolated'], nouns: ['Outpost', 'Base', 'Colony', 'Settlement'] },
    ghost_town: { adjectives: ['Haunted', 'Abandoned', 'Dusty', 'Silent'], nouns: ['Town', 'Settlement', 'Gulch', 'Crossing'] },
    jungle: { adjectives: ['Verdant', 'Primal', 'Steaming', 'Dense'], nouns: ['Jungle', 'Rainforest', 'Wilds', 'Canopy'] },
    island: { adjectives: ['Hidden', 'Storm-lashed', 'Tropical', 'Volcanic'], nouns: ['Isle', 'Island', 'Atoll', 'Key'] },
    cave_system: { adjectives: ['Echoing', 'Crystal', 'Deep', 'Winding'], nouns: ['Caves', 'Caverns', 'Depths', 'Tunnels'] },
    battlefield: { adjectives: ['Scarred', 'Blood-soaked', 'Forgotten', 'Haunted'], nouns: ['Fields', 'Grounds', 'Front', 'Line'] },
    oasis: { adjectives: ['Hidden', 'Sacred', 'Verdant', 'Blessed'], nouns: ['Oasis', 'Springs', 'Haven', 'Sanctuary'] },
    port: { adjectives: ['Bustling', 'Smuggler\'s', 'Free', 'Storm'], nouns: ['Port', 'Harbor', 'Docks', 'Bay'] },
    moor: { adjectives: ['Misty', 'Haunted', 'Bleak', 'Windswept'], nouns: ['Moor', 'Heath', 'Fens', 'Bog'] },
    canyon: { adjectives: ['Red', 'Echo', 'Winding', 'Sheer'], nouns: ['Canyon', 'Gorge', 'Ravine', 'Chasm'] },
    mine: { adjectives: ['Abandoned', 'Deep', 'Silver', 'Cursed'], nouns: ['Mine', 'Shaft', 'Dig', 'Claim'] }
  },

  state: {
    regionMaps: [],
    selectedRegionId: null,
    isGenerating: false,
    isLoaded: false
  },

  init() {
    this.loadFromStorage();
    this.state.isLoaded = true;
    console.log('[RegionMapManager] Initialized:', {
      maps: this.state.regionMaps.length
    });
  },

  loadFromStorage() {
    try {
      const stored = localStorage.getItem(this.STORAGE_KEY);
      if (stored) {
        const data = JSON.parse(stored);
        this.state.regionMaps = data.regionMaps || [];
      }
    } catch (e) {
      console.error('[RegionMapManager] Failed to load from storage:', e);
    }
  },

  saveToStorage() {
    try {
      localStorage.setItem(this.STORAGE_KEY, JSON.stringify({
        regionMaps: this.state.regionMaps
      }));
      
      if (typeof CloudSync !== 'undefined' && CloudSync.state?.isInitialized && !CloudSync.state?.mergeInProgress) {
        CloudSync.scheduleCloudSave();
      }
    } catch (e) {
      console.error('[RegionMapManager] Failed to save to storage:', e);
    }
  },

  getState() {
    return { ...this.state };
  },

  setState(newState) {
    this.state = { ...this.state, ...newState };
    this.saveToStorage();
  },

  getRegionMapForCampaign(campaignId) {
    return this.state.regionMaps.find(m => m.campaignId === campaignId);
  },

  setRegionMapForCampaign(campaignId, map) {
    const existingIdx = this.state.regionMaps.findIndex(m => m.campaignId === campaignId);
    if (existingIdx >= 0) {
      this.state.regionMaps[existingIdx] = map;
    } else {
      this.state.regionMaps.push(map);
    }
    this.saveToStorage();
  },

  deleteRegionMapForCampaign(campaignId) {
    this.state.regionMaps = this.state.regionMaps.filter(m => m.campaignId !== campaignId);
    this.saveToStorage();
  },

  updateRegion(campaignId, regionId, patch) {
    const map = this.getRegionMapForCampaign(campaignId);
    if (!map) return false;
    
    const region = map.regions.find(r => r.id === regionId);
    if (!region) return false;
    
    Object.assign(region, patch);
    map.updatedAt = new Date().toISOString();
    this.saveToStorage();
    return true;
  },

  addRegion(campaignId, region) {
    const map = this.getRegionMapForCampaign(campaignId);
    if (!map) return false;
    
    map.regions.push(region);
    map.updatedAt = new Date().toISOString();
    this.saveToStorage();
    return true;
  },

  removeRegion(campaignId, regionId) {
    const map = this.getRegionMapForCampaign(campaignId);
    if (!map) return false;
    
    map.regions = map.regions.filter(r => r.id !== regionId);
    map.paths = map.paths.filter(p => p.fromRegionId !== regionId && p.toRegionId !== regionId);
    map.updatedAt = new Date().toISOString();
    this.saveToStorage();
    return true;
  },

  addPath(campaignId, path) {
    const map = this.getRegionMapForCampaign(campaignId);
    if (!map) return false;
    
    map.paths.push(path);
    map.updatedAt = new Date().toISOString();
    this.saveToStorage();
    return true;
  },

  removePath(campaignId, pathId) {
    const map = this.getRegionMapForCampaign(campaignId);
    if (!map) return false;
    
    map.paths = map.paths.filter(p => p.id !== pathId);
    map.updatedAt = new Date().toISOString();
    this.saveToStorage();
    return true;
  },

  linkLocationToRegion(campaignId, regionId, locationId) {
    const map = this.getRegionMapForCampaign(campaignId);
    if (!map) return false;
    
    const region = map.regions.find(r => r.id === regionId);
    if (!region) return false;
    
    if (!region.linkedLocationIds.includes(locationId)) {
      region.linkedLocationIds.push(locationId);
      map.updatedAt = new Date().toISOString();
      this.saveToStorage();
    }
    return true;
  },

  unlinkLocationFromRegion(campaignId, regionId, locationId) {
    const map = this.getRegionMapForCampaign(campaignId);
    if (!map) return false;
    
    const region = map.regions.find(r => r.id === regionId);
    if (!region) return false;
    
    region.linkedLocationIds = region.linkedLocationIds.filter(id => id !== locationId);
    map.updatedAt = new Date().toISOString();
    this.saveToStorage();
    return true;
  },

  generateId(prefix = 'region') {
    return `${prefix}-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
  },

  randomChoice(arr) {
    return arr[Math.floor(Math.random() * arr.length)];
  },

  randomInt(min, max) {
    return Math.floor(Math.random() * (max - min + 1)) + min;
  },

  generateRegionName(biome) {
    const biomeData = this.BIOME_NAMES[biome] || this.BIOME_NAMES.forest;
    const adjective = this.randomChoice(biomeData.adjectives);
    const noun = this.randomChoice(biomeData.nouns);
    return `${adjective} ${noun}`;
  },

  getBiomesForTheme(themeId) {
    return this.BIOME_THEMES[themeId] || this.BIOME_THEMES.HIGH_FANTASY;
  },

  getDangerLevelForTheme(themeId) {
    const grimThemes = ['DARK_FANTASY', 'GRIMDARK', 'COSMIC_HORROR', 'POST_APOCALYPTIC', 'MECHA_WAR'];
    const cozyThemes = ['LIGHTHEARTED_COMEDY', 'HIGH_FANTASY'];
    
    if (grimThemes.includes(themeId)) {
      return this.randomInt(2, 5);
    } else if (cozyThemes.includes(themeId)) {
      return this.randomInt(1, 3);
    }
    return this.randomInt(1, 4);
  },

  generateMinimumSpanningTree(regionCount) {
    const edges = [];
    const visited = new Set([0]);
    const unvisited = new Set();
    
    for (let i = 1; i < regionCount; i++) {
      unvisited.add(i);
    }
    
    while (unvisited.size > 0) {
      let bestEdge = null;
      let bestUnvisited = null;
      
      for (const v of visited) {
        for (const u of unvisited) {
          if (!bestEdge || Math.random() < 0.5) {
            bestEdge = { from: v, to: u };
            bestUnvisited = u;
          }
        }
      }
      
      if (bestEdge) {
        edges.push(bestEdge);
        visited.add(bestUnvisited);
        unvisited.delete(bestUnvisited);
      }
    }
    
    return edges;
  },

  addRandomExtraEdges(edges, regionCount, extraCount) {
    const existingPairs = new Set(edges.map(e => `${Math.min(e.from, e.to)}-${Math.max(e.from, e.to)}`));
    let added = 0;
    let attempts = 0;
    
    while (added < extraCount && attempts < extraCount * 10) {
      attempts++;
      const from = this.randomInt(0, regionCount - 1);
      const to = this.randomInt(0, regionCount - 1);
      
      if (from === to) continue;
      
      const key = `${Math.min(from, to)}-${Math.max(from, to)}`;
      if (!existingPairs.has(key)) {
        edges.push({ from, to });
        existingPairs.add(key);
        added++;
      }
    }
    
    return edges;
  },

  generateRegionMap(options = {}) {
    const { campaignId, worldSeedId, style = 'continent', regionCount: requestedCount } = options;
    
    if (!campaignId) {
      console.error('[RegionMapManager] campaignId is required');
      return null;
    }
    
    let campaign = null;
    let worldSeed = null;
    let themeId = 'HIGH_FANTASY';
    let tagPackIds = [];
    
    if (typeof CampaignManager !== 'undefined') {
      campaign = CampaignManager.state.campaigns.find(c => c.id === campaignId);
      if (campaign) {
        themeId = campaign.primaryThemeId || 'HIGH_FANTASY';
        tagPackIds = campaign.tagPackIds || [];
      }
    }
    
    if (worldSeedId && typeof WorldSeedLab !== 'undefined') {
      worldSeed = WorldSeedLab.state.worldSeeds.find(s => s.id === worldSeedId);
      if (worldSeed && worldSeed.themes && worldSeed.themes.length > 0) {
        themeId = worldSeed.themes[0];
      }
    }
    
    const styleConfig = this.MAP_STYLES[style] || this.MAP_STYLES.continent;
    const count = requestedCount || this.randomInt(styleConfig.regionCount.min, styleConfig.regionCount.max);
    
    const biomes = this.getBiomesForTheme(themeId);
    const themeTags = [themeId, ...tagPackIds];
    
    const regions = [];
    for (let i = 0; i < count; i++) {
      const biome = this.randomChoice(biomes);
      const dangerLevel = this.getDangerLevelForTheme(themeId);
      
      regions.push({
        id: this.generateId('region'),
        name: this.generateRegionName(biome),
        biome: biome,
        themeTags: themeTags.slice(0, 3),
        dangerLevel: dangerLevel,
        notes: '',
        linkedLocationIds: [],
        linkedDungeonIds: [],
        gridPosition: { x: i % 4, y: Math.floor(i / 4) }
      });
    }
    
    let edges = this.generateMinimumSpanningTree(count);
    const extraEdges = this.randomInt(1, Math.max(1, Math.floor(count / 3)));
    edges = this.addRandomExtraEdges(edges, count, extraEdges);
    
    const paths = edges.map(edge => ({
      id: this.generateId('path'),
      fromRegionId: regions[edge.from].id,
      toRegionId: regions[edge.to].id,
      travelTimeDays: this.randomInt(1, 5),
      isHazardous: Math.random() < 0.3,
      notes: ''
    }));
    
    const now = new Date().toISOString();
    const map = {
      id: this.generateId('map'),
      campaignId: campaignId,
      worldSeedId: worldSeedId || null,
      name: campaign ? `${campaign.name} Map` : 'Region Map',
      style: style,
      createdAt: now,
      updatedAt: now,
      regions: regions,
      paths: paths
    };
    
    this.setRegionMapForCampaign(campaignId, map);
    
    console.log('[RegionMapManager] Generated map:', {
      campaignId,
      regions: regions.length,
      paths: paths.length,
      style
    });
    
    return map;
  },

  regenerateMap(campaignId, options = {}) {
    const existingMap = this.getRegionMapForCampaign(campaignId);
    
    return this.generateRegionMap({
      campaignId,
      worldSeedId: existingMap?.worldSeedId || options.worldSeedId,
      style: options.style || existingMap?.style || 'continent',
      regionCount: options.regionCount
    });
  },

  autoLinkSessionEntries(campaignId) {
    const map = this.getRegionMapForCampaign(campaignId);
    if (!map || !map.regions.length) return 0;
    
    if (typeof CampaignManager === 'undefined') return 0;
    
    const entries = CampaignManager.getSessionEntriesForCampaign(campaignId);
    const linkableTypes = ['LOCATION', 'ENCOUNTER', 'NPC', 'DUNGEON', 'QUEST'];
    const linkableEntries = entries.filter(e => 
      linkableTypes.includes(e.type) && e.pinned
    );
    
    let linkedCount = 0;
    
    for (const entry of linkableEntries) {
      const alreadyLinked = map.regions.some(r => 
        r.linkedLocationIds.includes(entry.id)
      );
      
      if (!alreadyLinked) {
        const randomRegion = this.randomChoice(map.regions);
        if (this.linkLocationToRegion(campaignId, randomRegion.id, entry.id)) {
          linkedCount++;
        }
      }
    }
    
    return linkedCount;
  },

  getRegionContext(campaignId, regionId) {
    const map = this.getRegionMapForCampaign(campaignId);
    if (!map) return null;
    
    const region = map.regions.find(r => r.id === regionId);
    if (!region) return null;
    
    return {
      regionId: region.id,
      regionName: region.name,
      biome: region.biome,
      dangerLevel: region.dangerLevel,
      themeTags: region.themeTags
    };
  },

  getNeighbors(campaignId, regionId) {
    const map = this.getRegionMapForCampaign(campaignId);
    if (!map) return [];
    
    const neighborIds = new Set();
    
    for (const path of map.paths) {
      if (path.fromRegionId === regionId) {
        neighborIds.add(path.toRegionId);
      } else if (path.toRegionId === regionId) {
        neighborIds.add(path.fromRegionId);
      }
    }
    
    return map.regions.filter(r => neighborIds.has(r.id));
  },

  getLinkedEntries(campaignId, regionId) {
    const map = this.getRegionMapForCampaign(campaignId);
    if (!map) return [];
    
    const region = map.regions.find(r => r.id === regionId);
    if (!region) return [];
    
    if (typeof CampaignManager === 'undefined') return [];
    
    const entries = CampaignManager.getSessionEntriesForCampaign(campaignId);
    return entries.filter(e => region.linkedLocationIds.includes(e.id));
  },

  exportForCampaign(campaignId) {
    const map = this.getRegionMapForCampaign(campaignId);
    if (!map) return null;
    
    return {
      name: map.name,
      style: map.style,
      createdAt: map.createdAt,
      regions: map.regions.map(r => ({
        id: r.id,
        name: r.name,
        biome: r.biome,
        dangerLevel: r.dangerLevel,
        notes: r.notes,
        linkedLocationIds: r.linkedLocationIds,
        neighbors: this.getNeighbors(campaignId, r.id).map(n => n.id)
      })),
      paths: map.paths.map(p => ({
        from: map.regions.find(r => r.id === p.fromRegionId)?.name || p.fromRegionId,
        to: map.regions.find(r => r.id === p.toRegionId)?.name || p.toRegionId,
        travelTimeDays: p.travelTimeDays,
        isHazardous: p.isHazardous
      }))
    };
  },

  exportForPlayer(campaignId) {
    const map = this.getRegionMapForCampaign(campaignId);
    if (!map) return null;
    
    return {
      name: map.name,
      regions: map.regions.map(r => ({
        id: r.id,
        name: r.name,
        biome: r.biome
      })),
      paths: map.paths.map(p => ({
        from: map.regions.find(r => r.id === p.fromRegionId)?.name || '???',
        to: map.regions.find(r => r.id === p.toRegionId)?.name || '???'
      }))
    };
  },

  renderRegionMapUI(containerId, campaignId) {
    const container = document.getElementById(containerId);
    if (!container) return;
    
    const map = this.getRegionMapForCampaign(campaignId);
    
    if (!map) {
      container.innerHTML = this.renderNoMapUI(campaignId);
      this.bindUIEvents(containerId, campaignId);
      return;
    }
    
    container.innerHTML = `
      <div class="region-map-container">
        <div class="region-map-header">
          <div class="region-map-title">
            <h2>${this.escapeHtml(map.name)}</h2>
            <span class="region-map-meta">${map.regions.length} regions | ${map.paths.length} paths</span>
          </div>
          <div class="region-map-actions">
            <button class="btn btn-sm btn-secondary" id="btnAutoLink" title="Auto-link pinned entries to regions">
              🔗 Auto-Link
            </button>
            <button class="btn btn-sm btn-secondary" id="btnAddRegion" title="Add a new region">
              + Region
            </button>
            <button class="btn btn-sm btn-secondary" id="btnAddPath" title="Add a new path between regions">
              + Path
            </button>
            <button class="btn btn-sm btn-danger" id="btnRegenerateMap" title="Regenerate the entire map">
              🔄 Regenerate
            </button>
          </div>
        </div>
        
        <div class="region-map-layout">
          <div class="region-map-graph">
            ${this.renderMapGraph(map)}
          </div>
          
          <div class="region-list-panel">
            <h3>Regions</h3>
            <div class="region-list">
              ${map.regions.map(r => this.renderRegionCard(r, campaignId)).join('')}
            </div>
          </div>
        </div>
        
        <div id="regionDetailModal" class="region-modal" style="display:none;">
          <div class="region-modal-content">
            <div class="region-modal-header">
              <h3 id="regionDetailTitle">Region Details</h3>
              <button class="region-modal-close" onclick="RegionMapManager.closeRegionDetail()">&times;</button>
            </div>
            <div id="regionDetailContent"></div>
          </div>
        </div>
      </div>
    `;
    
    this.bindUIEvents(containerId, campaignId);
  },

  renderNoMapUI(campaignId) {
    return `
      <div class="region-map-container">
        <div class="region-map-empty">
          <div class="empty-icon">🗺️</div>
          <h3>No Region Map Yet</h3>
          <p>Generate a procedural region map for your campaign to track locations, encounters, and travel.</p>
          <div class="map-style-select">
            <label>Map Style:</label>
            <select id="mapStyleSelect">
              ${Object.values(this.MAP_STYLES).map(s => `
                <option value="${s.id}">${s.label} - ${s.description}</option>
              `).join('')}
            </select>
          </div>
          <button class="btn btn-primary btn-lg" id="btnGenerateMap">
            🗺️ Generate Region Map
          </button>
        </div>
      </div>
    `;
  },

  renderMapGraph(map) {
    if (!map || !map.regions.length) return '<div class="graph-empty">No regions</div>';
    
    const cols = 4;
    const cellSize = 100;
    const padding = 20;
    const rows = Math.ceil(map.regions.length / cols);
    const width = cols * cellSize + padding * 2;
    const height = rows * cellSize + padding * 2;
    
    const regionPositions = {};
    map.regions.forEach((r, i) => {
      const x = (i % cols) * cellSize + cellSize / 2 + padding;
      const y = Math.floor(i / cols) * cellSize + cellSize / 2 + padding;
      regionPositions[r.id] = { x, y };
    });
    
    let pathsSvg = '';
    for (const path of map.paths) {
      const from = regionPositions[path.fromRegionId];
      const to = regionPositions[path.toRegionId];
      if (from && to) {
        const strokeColor = path.isHazardous ? '#ef4444' : 'var(--border-secondary, #475569)';
        pathsSvg += `<line x1="${from.x}" y1="${from.y}" x2="${to.x}" y2="${to.y}" 
                     stroke="${strokeColor}" stroke-width="2" stroke-dasharray="${path.isHazardous ? '5,3' : 'none'}"/>`;
      }
    }
    
    let nodesSvg = '';
    for (const region of map.regions) {
      const pos = regionPositions[region.id];
      if (pos) {
        const fillColor = this.getBiomeColor(region.biome);
        const isSelected = this.state.selectedRegionId === region.id;
        const stroke = isSelected ? 'var(--accent-primary, #4ade80)' : 'var(--border-primary, #334155)';
        const strokeWidth = isSelected ? 3 : 2;
        
        nodesSvg += `
          <g class="region-node" data-region-id="${region.id}">
            <circle cx="${pos.x}" cy="${pos.y}" r="30" fill="${fillColor}" stroke="${stroke}" stroke-width="${strokeWidth}"/>
            <text x="${pos.x}" y="${pos.y + 45}" text-anchor="middle" fill="var(--text-primary)" font-size="10" font-weight="500">
              ${this.truncateText(region.name, 12)}
            </text>
            <text x="${pos.x}" y="${pos.y + 5}" text-anchor="middle" fill="var(--text-inverse, white)" font-size="12" font-weight="bold">
              ${region.dangerLevel}
            </text>
          </g>
        `;
      }
    }
    
    return `
      <svg class="region-graph-svg" viewBox="0 0 ${width} ${height}" width="100%" height="${height}">
        <g class="paths-layer">${pathsSvg}</g>
        <g class="nodes-layer">${nodesSvg}</g>
      </svg>
    `;
  },

  renderRegionCard(region, campaignId) {
    const linkedCount = region.linkedLocationIds.length;
    const neighbors = this.getNeighbors(campaignId, region.id);
    
    return `
      <div class="region-card" data-region-id="${region.id}">
        <div class="region-card-header">
          <span class="region-biome-badge" style="background:${this.getBiomeColor(region.biome)}">${region.biome}</span>
          <span class="region-danger-level" title="Danger Level ${region.dangerLevel}">⚠️ ${region.dangerLevel}</span>
        </div>
        <h4 class="region-name">${this.escapeHtml(region.name)}</h4>
        <div class="region-card-meta">
          <span title="Connected regions">🔗 ${neighbors.length}</span>
          <span title="Linked content">📍 ${linkedCount}</span>
        </div>
        <div class="region-card-actions">
          <button class="btn btn-xs btn-secondary btn-view-region" data-region-id="${region.id}">View</button>
          <button class="btn btn-xs btn-danger btn-delete-region" data-region-id="${region.id}">🗑️</button>
        </div>
      </div>
    `;
  },

  getBiomeColor(biome) {
    const colors = {
      forest: '#22c55e',
      mountains: '#6b7280',
      plains: '#eab308',
      swamp: '#84cc16',
      desert: '#f59e0b',
      ruins: '#78716c',
      village: '#f97316',
      castle: '#64748b',
      coastal: '#0ea5e9',
      river_valley: '#06b6d4',
      hills: '#a3e635',
      lake: '#3b82f6',
      wasteland: '#a1a1aa',
      dead_forest: '#57534e',
      dark_tower: '#1e1b4b',
      crypt: '#44403c',
      megacity: '#8b5cf6',
      slums: '#78716c',
      corporate_zone: '#14b8a6',
      station: '#6366f1',
      outpost: '#d97706',
      ghost_town: '#a8a29e',
      jungle: '#15803d',
      island: '#22d3ee',
      cave_system: '#44403c',
      battlefield: '#dc2626',
      oasis: '#34d399',
      port: '#0284c7',
      moor: '#4b5563',
      canyon: '#ea580c',
      mine: '#71717a'
    };
    return colors[biome] || '#6b7280';
  },

  truncateText(text, maxLength) {
    if (text.length <= maxLength) return text;
    return text.slice(0, maxLength - 1) + '…';
  },

  escapeHtml(str) {
    if (!str) return '';
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#039;');
  },

  bindUIEvents(containerId, campaignId) {
    const container = document.getElementById(containerId);
    if (!container) return;
    
    container.querySelector('#btnGenerateMap')?.addEventListener('click', () => {
      const styleSelect = container.querySelector('#mapStyleSelect');
      const style = styleSelect?.value || 'continent';
      this.generateRegionMap({ campaignId, style });
      this.renderRegionMapUI(containerId, campaignId);
    });
    
    container.querySelector('#btnRegenerateMap')?.addEventListener('click', () => {
      if (confirm('Regenerate the region map? This will replace all existing regions and paths.')) {
        const currentMap = this.getRegionMapForCampaign(campaignId);
        this.regenerateMap(campaignId, { style: currentMap?.style });
        this.renderRegionMapUI(containerId, campaignId);
      }
    });
    
    container.querySelector('#btnAutoLink')?.addEventListener('click', () => {
      const count = this.autoLinkSessionEntries(campaignId);
      alert(`Auto-linked ${count} pinned entries to regions.`);
      this.renderRegionMapUI(containerId, campaignId);
    });
    
    container.querySelector('#btnAddRegion')?.addEventListener('click', () => {
      this.showAddRegionDialog(campaignId, containerId);
    });
    
    container.querySelector('#btnAddPath')?.addEventListener('click', () => {
      this.showAddPathDialog(campaignId, containerId);
    });
    
    container.querySelectorAll('.btn-view-region, .region-node').forEach(el => {
      el.addEventListener('click', (e) => {
        const regionId = el.dataset.regionId || el.closest('[data-region-id]')?.dataset.regionId;
        if (regionId) {
          this.showRegionDetail(campaignId, regionId);
        }
      });
    });
    
    container.querySelectorAll('.btn-delete-region').forEach(btn => {
      btn.addEventListener('click', (e) => {
        e.stopPropagation();
        const regionId = btn.dataset.regionId;
        if (regionId && confirm('Delete this region?')) {
          this.removeRegion(campaignId, regionId);
          this.renderRegionMapUI(containerId, campaignId);
        }
      });
    });
  },

  showRegionDetail(campaignId, regionId) {
    const map = this.getRegionMapForCampaign(campaignId);
    if (!map) return;
    
    const region = map.regions.find(r => r.id === regionId);
    if (!region) return;
    
    this.state.selectedRegionId = regionId;
    
    const modal = document.getElementById('regionDetailModal');
    const title = document.getElementById('regionDetailTitle');
    const content = document.getElementById('regionDetailContent');
    
    if (!modal || !content) return;
    
    const linkedEntries = this.getLinkedEntries(campaignId, regionId);
    const neighbors = this.getNeighbors(campaignId, regionId);
    
    title.textContent = region.name;
    
    content.innerHTML = `
      <div class="region-detail">
        <div class="region-detail-section">
          <label>Name</label>
          <input type="text" id="regionNameInput" value="${this.escapeHtml(region.name)}" class="region-input">
        </div>
        
        <div class="region-detail-section">
          <label>Biome</label>
          <select id="regionBiomeSelect" class="region-select">
            ${Object.keys(this.BIOME_NAMES).map(b => `
              <option value="${b}" ${b === region.biome ? 'selected' : ''}>${b}</option>
            `).join('')}
          </select>
        </div>
        
        <div class="region-detail-section">
          <label>Danger Level: <span id="dangerLevelValue">${region.dangerLevel}</span></label>
          <input type="range" id="regionDangerSlider" min="1" max="5" value="${region.dangerLevel}" class="region-slider">
        </div>
        
        <div class="region-detail-section">
          <label>Notes</label>
          <textarea id="regionNotesInput" rows="3" class="region-textarea">${this.escapeHtml(region.notes || '')}</textarea>
        </div>
        
        <div class="region-detail-section">
          <label>Connected Regions (${neighbors.length})</label>
          <div class="region-neighbors-list">
            ${neighbors.length > 0 
              ? neighbors.map(n => `<span class="neighbor-badge">${this.escapeHtml(n.name)}</span>`).join('')
              : '<span class="no-neighbors">No connections</span>'
            }
          </div>
        </div>
        
        <div class="region-detail-section">
          <label>Linked Content (${linkedEntries.length})</label>
          <div class="region-linked-list">
            ${linkedEntries.length > 0 
              ? linkedEntries.map(e => `
                  <div class="linked-entry-item" data-entry-id="${e.id}">
                    <span>${CampaignManager.getEntryTypeIcon(e.type)} ${this.escapeHtml(e.label)}</span>
                    <button class="btn btn-xs btn-danger btn-unlink" data-entry-id="${e.id}">×</button>
                  </div>
                `).join('')
              : '<span class="no-linked">No linked content</span>'
            }
          </div>
        </div>
        
        <div class="region-detail-actions">
          <button id="btnSaveRegion" class="btn btn-primary">Save Changes</button>
          <button id="btnCloseRegion" class="btn btn-secondary">Close</button>
        </div>
      </div>
    `;
    
    modal.style.display = 'flex';
    
    document.getElementById('regionDangerSlider')?.addEventListener('input', (e) => {
      document.getElementById('dangerLevelValue').textContent = e.target.value;
    });
    
    document.getElementById('btnSaveRegion')?.addEventListener('click', () => {
      const name = document.getElementById('regionNameInput')?.value || region.name;
      const biome = document.getElementById('regionBiomeSelect')?.value || region.biome;
      const dangerLevel = parseInt(document.getElementById('regionDangerSlider')?.value) || region.dangerLevel;
      const notes = document.getElementById('regionNotesInput')?.value || '';
      
      this.updateRegion(campaignId, regionId, { name, biome, dangerLevel, notes });
      this.closeRegionDetail();
      
      const container = document.querySelector('.region-map-container')?.parentElement;
      if (container) {
        this.renderRegionMapUI(container.id, campaignId);
      }
    });
    
    document.getElementById('btnCloseRegion')?.addEventListener('click', () => {
      this.closeRegionDetail();
    });
    
    content.querySelectorAll('.btn-unlink').forEach(btn => {
      btn.addEventListener('click', () => {
        const entryId = btn.dataset.entryId;
        if (entryId) {
          this.unlinkLocationFromRegion(campaignId, regionId, entryId);
          this.showRegionDetail(campaignId, regionId);
        }
      });
    });
    
    content.querySelectorAll('.linked-entry-item').forEach(item => {
      item.addEventListener('click', (e) => {
        if (e.target.classList.contains('btn-unlink')) return;
        const entryId = item.dataset.entryId;
        if (entryId && typeof SessionDashboard !== 'undefined') {
          SessionDashboard.selectEntry(entryId);
          this.closeRegionDetail();
        }
      });
    });
  },

  closeRegionDetail() {
    const modal = document.getElementById('regionDetailModal');
    if (modal) {
      modal.style.display = 'none';
    }
    this.state.selectedRegionId = null;
  },

  showAddRegionDialog(campaignId, containerId) {
    const map = this.getRegionMapForCampaign(campaignId);
    if (!map) return;
    
    const name = prompt('Enter region name:', 'New Region');
    if (!name) return;
    
    const biome = this.randomChoice(Object.keys(this.BIOME_NAMES));
    const dangerLevel = this.randomInt(1, 5);
    
    const region = {
      id: this.generateId('region'),
      name: name,
      biome: biome,
      themeTags: map.regions[0]?.themeTags || [],
      dangerLevel: dangerLevel,
      notes: '',
      linkedLocationIds: [],
      linkedDungeonIds: [],
      gridPosition: { x: map.regions.length % 4, y: Math.floor(map.regions.length / 4) }
    };
    
    this.addRegion(campaignId, region);
    this.renderRegionMapUI(containerId, campaignId);
  },

  showAddPathDialog(campaignId, containerId) {
    const map = this.getRegionMapForCampaign(campaignId);
    if (!map || map.regions.length < 2) {
      alert('Need at least 2 regions to create a path.');
      return;
    }
    
    const regionNames = map.regions.map((r, i) => `${i + 1}. ${r.name}`).join('\n');
    const fromIdx = parseInt(prompt(`Select FROM region (enter number):\n${regionNames}`)) - 1;
    if (isNaN(fromIdx) || fromIdx < 0 || fromIdx >= map.regions.length) return;
    
    const toIdx = parseInt(prompt(`Select TO region (enter number):\n${regionNames}`)) - 1;
    if (isNaN(toIdx) || toIdx < 0 || toIdx >= map.regions.length || toIdx === fromIdx) return;
    
    const existingPath = map.paths.find(p => 
      (p.fromRegionId === map.regions[fromIdx].id && p.toRegionId === map.regions[toIdx].id) ||
      (p.fromRegionId === map.regions[toIdx].id && p.toRegionId === map.regions[fromIdx].id)
    );
    
    if (existingPath) {
      alert('A path already exists between these regions.');
      return;
    }
    
    const path = {
      id: this.generateId('path'),
      fromRegionId: map.regions[fromIdx].id,
      toRegionId: map.regions[toIdx].id,
      travelTimeDays: this.randomInt(1, 5),
      isHazardous: false,
      notes: ''
    };
    
    this.addPath(campaignId, path);
    this.renderRegionMapUI(containerId, campaignId);
  }
};

if (typeof window !== 'undefined') {
  window.RegionMapManager = RegionMapManager;
}
