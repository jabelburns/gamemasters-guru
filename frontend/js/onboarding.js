/**
 * Onboarding Module for GameMasters.guru
 * 
 * Provides:
 * - First-time user detection
 * - Onboarding wizard (multi-step modal)
 * - Guided interactive tour with spotlight system
 * - Help system integration
 */

const Onboarding = {
  ONBOARD_KEY: 'GMG_ONBOARD_DONE_V1',
  TOUR_KEY: 'GMG_TOUR_DONE_V1',
  
  state: {
    isOnboarded: false,
    hasTakenTour: false,
    wizardStep: 1,
    tourStep: 0,
    isTourActive: false,
    isWizardOpen: false
  },
  
  tourSteps: [
    {
      target: '#onboardingStartGame',
      title: 'Start a New Game',
      content: 'Create a world, campaign, and starting content. This wizard walks you through setting up everything you need for your first session.',
      position: 'bottom'
    },
    {
      target: '#onboardingGMScreen',
      title: 'GM Screen',
      content: 'Your command center during play. Track NPCs, manage encounters, view pinned items, and generate content on the fly.',
      position: 'bottom'
    },
    {
      target: '#onboardingCampaigns',
      title: 'View Campaigns',
      content: 'Switch between campaigns, review session history, and manage all your generated content in one place.',
      position: 'bottom'
    },
    {
      target: '.quickstart-rail',
      title: 'Quick Tools',
      content: 'Jump straight into creating creatures, dungeons, and quests. Perfect for one-shot sessions or quick prep.',
      position: 'top'
    }
  ],
  
  gmScreenTourSteps: [
    {
      target: '.session-quick-actions',
      title: 'Quick Actions',
      content: 'Generate NPCs, quests, encounters, and more on the fly during your session. One click creates new content.',
      position: 'bottom'
    },
    {
      target: '.session-pinned-panel',
      title: 'Pinned Items',
      content: 'Your most important items stay visible here. Pin NPCs, locations, or items for quick reference.',
      position: 'right'
    },
    {
      target: '.session-detail-pane',
      title: 'Detail View',
      content: 'Click any entry to see full details. Add GM notes that auto-save, export to markdown, or print.',
      position: 'left'
    },
    {
      target: '.session-log',
      title: 'Session Log',
      content: 'Every piece of content you generate is tracked here. Filter by session or search through your history.',
      position: 'top'
    }
  ],

  init() {
    this.loadState();
    this.createWizardHTML();
    this.createTourHTML();
    this.bindEvents();
    
    console.log('[Onboarding] Initialized:', {
      isOnboarded: this.state.isOnboarded,
      hasTakenTour: this.state.hasTakenTour
    });
  },

  loadState() {
    try {
      this.state.isOnboarded = localStorage.getItem(this.ONBOARD_KEY) === 'yes';
      this.state.hasTakenTour = localStorage.getItem(this.TOUR_KEY) === 'yes';
    } catch (e) {
      console.warn('[Onboarding] Failed to load state:', e);
    }
  },

  setOnboarded() {
    try {
      localStorage.setItem(this.ONBOARD_KEY, 'yes');
      this.state.isOnboarded = true;
    } catch (e) {
      console.warn('[Onboarding] Failed to save onboard state:', e);
    }
  },

  setTourComplete() {
    try {
      localStorage.setItem(this.TOUR_KEY, 'yes');
      this.state.hasTakenTour = true;
    } catch (e) {
      console.warn('[Onboarding] Failed to save tour state:', e);
    }
  },

  resetOnboarding() {
    try {
      localStorage.removeItem(this.ONBOARD_KEY);
      localStorage.removeItem(this.TOUR_KEY);
      this.state.isOnboarded = false;
      this.state.hasTakenTour = false;
      console.log('[Onboarding] Reset complete');
    } catch (e) {
      console.warn('[Onboarding] Failed to reset:', e);
    }
  },

  hasCampaigns() {
    if (typeof CampaignManager !== 'undefined' && CampaignManager.state?.campaigns) {
      return CampaignManager.state.campaigns.length > 0;
    }
    return false;
  },

  getActiveCampaign() {
    if (typeof CampaignManager !== 'undefined') {
      return CampaignManager.getActiveCampaign?.() || null;
    }
    return null;
  },

  shouldShowOnboarding() {
    return !this.state.isOnboarded && !this.hasCampaigns();
  },

  createWizardHTML() {
    if (document.getElementById('onboardingWizardModal')) return;
    
    const modal = document.createElement('div');
    modal.id = 'onboardingWizardModal';
    modal.className = 'onboarding-modal';
    modal.innerHTML = `
      <div class="onboarding-modal-backdrop"></div>
      <div class="onboarding-modal-content">
        <button class="onboarding-close-btn" onclick="Onboarding.closeWizard()">&times;</button>
        <div id="wizardContent"></div>
      </div>
    `;
    document.body.appendChild(modal);
  },

  createTourHTML() {
    if (document.getElementById('tourSpotlight')) return;
    
    const spotlight = document.createElement('div');
    spotlight.id = 'tourSpotlight';
    spotlight.className = 'tour-spotlight';
    spotlight.innerHTML = `
      <div class="tour-backdrop" onclick="Onboarding.skipTour()"></div>
      <div class="tour-highlight"></div>
      <div class="tour-tooltip">
        <div class="tour-tooltip-arrow"></div>
        <h4 class="tour-tooltip-title"></h4>
        <p class="tour-tooltip-content"></p>
        <div class="tour-tooltip-actions">
          <button class="tour-btn-skip" onclick="Onboarding.skipTour()">Skip Tour</button>
          <div class="tour-progress"></div>
          <button class="tour-btn-next" onclick="Onboarding.nextTourStep()">Next</button>
        </div>
      </div>
    `;
    document.body.appendChild(spotlight);
  },

  bindEvents() {
    document.querySelector('.onboarding-modal-backdrop')?.addEventListener('click', () => {
      this.closeWizard();
    });
  },

  openWizard() {
    this.state.wizardStep = 1;
    this.state.isWizardOpen = true;
    this.renderWizardStep();
    document.getElementById('onboardingWizardModal').classList.add('active');
    document.body.style.overflow = 'hidden';
  },

  closeWizard() {
    this.state.isWizardOpen = false;
    document.getElementById('onboardingWizardModal').classList.remove('active');
    document.body.style.overflow = '';
  },

  renderWizardStep() {
    const container = document.getElementById('wizardContent');
    if (!container) return;
    
    switch (this.state.wizardStep) {
      case 1:
        container.innerHTML = this.renderWizardStep1();
        break;
      case 2:
        container.innerHTML = this.renderWizardStep2();
        break;
      case 3:
        container.innerHTML = this.renderWizardStep3();
        break;
    }
  },

  renderWizardStep1() {
    return `
      <div class="wizard-step wizard-welcome">
        <div class="wizard-icon">🎲</div>
        <h2>Welcome to GameMasters.guru!</h2>
        <p class="wizard-subtitle">Your AI-powered toolkit for running amazing TTRPG sessions</p>
        
        <div class="wizard-features">
          <div class="wizard-feature">
            <span class="feature-icon">🌍</span>
            <span>Create entire worlds with one click</span>
          </div>
          <div class="wizard-feature">
            <span class="feature-icon">🎭</span>
            <span>Generate NPCs, quests, and encounters instantly</span>
          </div>
          <div class="wizard-feature">
            <span class="feature-icon">📋</span>
            <span>Run sessions with a dedicated GM screen</span>
          </div>
          <div class="wizard-feature">
            <span class="feature-icon">☁️</span>
            <span>Auto-save everything to the cloud</span>
          </div>
        </div>
        
        <p class="wizard-time">Takes less than 30 seconds to get started</p>
        
        <div class="wizard-actions">
          <button class="wizard-btn-primary" onclick="Onboarding.wizardNext()">Let's Go!</button>
          <button class="wizard-btn-secondary" onclick="Onboarding.skipOnboarding()">Skip for now</button>
        </div>
      </div>
    `;
  },

  renderWizardStep2() {
    return `
      <div class="wizard-step wizard-choose-path">
        <h2>How would you like to start?</h2>
        <p class="wizard-subtitle">Choose your path to get the most out of GMG</p>
        
        <div class="wizard-paths">
          <button class="wizard-path-card" onclick="Onboarding.choosePathNewGame()">
            <div class="path-icon">🚀</div>
            <h3>Start a New Game</h3>
            <p>Create a campaign, choose your theme, and get playing fast</p>
            <span class="path-badge">Recommended</span>
          </button>
          
          <button class="wizard-path-card" onclick="Onboarding.choosePathTour()">
            <div class="path-icon">🗺️</div>
            <h3>Explore the Tools</h3>
            <p>Take a quick tour to see what GMG can do</p>
          </button>
          
          <button class="wizard-path-card" onclick="Onboarding.choosePathBrowse()">
            <div class="path-icon">🔧</div>
            <h3>Just Browse</h3>
            <p>Jump in and explore on your own</p>
          </button>
        </div>
      </div>
    `;
  },

  renderWizardStep3() {
    return `
      <div class="wizard-step wizard-complete">
        <div class="wizard-icon success">✓</div>
        <h2>You're All Set!</h2>
        <p class="wizard-subtitle">You can always access help and retake the tour from the menu.</p>
        
        <div class="wizard-final-actions">
          <button class="wizard-btn-primary" onclick="Onboarding.finishAndGoToGMScreen()">Open GM Screen</button>
          <button class="wizard-btn-secondary" onclick="Onboarding.finishAndStayHome()">Stay on Home</button>
        </div>
      </div>
    `;
  },

  wizardNext() {
    this.state.wizardStep++;
    this.renderWizardStep();
  },

  skipOnboarding() {
    this.setOnboarded();
    this.closeWizard();
  },

  choosePathNewGame() {
    this.setOnboarded();
    this.closeWizard();
    
    if (typeof CampaignManager !== 'undefined' && CampaignManager.openNewGameWizard) {
      navigateTo('campaign-manager');
      setTimeout(() => {
        CampaignManager.openNewGameWizard();
      }, 300);
    } else {
      navigateTo('campaign-manager');
    }
  },

  choosePathTour() {
    this.setOnboarded();
    this.closeWizard();
    setTimeout(() => {
      this.startTour();
    }, 300);
  },

  choosePathBrowse() {
    this.setOnboarded();
    this.closeWizard();
  },

  finishAndGoToGMScreen() {
    this.setOnboarded();
    this.closeWizard();
    navigateTo('session');
  },

  finishAndStayHome() {
    this.setOnboarded();
    this.closeWizard();
  },

  startTour(steps = null) {
    const tourSteps = steps || this.tourSteps;
    this.currentTourSteps = tourSteps;
    this.state.tourStep = 0;
    this.state.isTourActive = true;
    
    document.getElementById('tourSpotlight').classList.add('active');
    document.body.style.overflow = 'hidden';
    
    this.showTourStep();
  },

  startGMScreenTour() {
    this.startTour(this.gmScreenTourSteps);
  },

  showTourStep() {
    const steps = this.currentTourSteps || this.tourSteps;
    const step = steps[this.state.tourStep];
    if (!step) {
      this.endTour();
      return;
    }
    
    const target = document.querySelector(step.target);
    const spotlight = document.getElementById('tourSpotlight');
    const highlight = spotlight.querySelector('.tour-highlight');
    const tooltip = spotlight.querySelector('.tour-tooltip');
    const titleEl = spotlight.querySelector('.tour-tooltip-title');
    const contentEl = spotlight.querySelector('.tour-tooltip-content');
    const progressEl = spotlight.querySelector('.tour-progress');
    const nextBtn = spotlight.querySelector('.tour-btn-next');
    
    titleEl.textContent = step.title;
    contentEl.textContent = step.content;
    progressEl.textContent = `${this.state.tourStep + 1} of ${steps.length}`;
    nextBtn.textContent = this.state.tourStep === steps.length - 1 ? 'Finish' : 'Next';
    
    if (target) {
      const rect = target.getBoundingClientRect();
      const padding = 8;
      
      highlight.style.top = `${rect.top - padding + window.scrollY}px`;
      highlight.style.left = `${rect.left - padding}px`;
      highlight.style.width = `${rect.width + padding * 2}px`;
      highlight.style.height = `${rect.height + padding * 2}px`;
      highlight.style.display = 'block';
      
      this.positionTooltip(tooltip, rect, step.position);
      
      target.scrollIntoView({ behavior: 'smooth', block: 'center' });
    } else {
      highlight.style.display = 'none';
      tooltip.style.top = '50%';
      tooltip.style.left = '50%';
      tooltip.style.transform = 'translate(-50%, -50%)';
    }
  },

  positionTooltip(tooltip, targetRect, position) {
    const tooltipWidth = 320;
    const tooltipHeight = 180;
    const gap = 16;
    
    tooltip.className = 'tour-tooltip';
    
    let top, left;
    
    switch (position) {
      case 'top':
        top = targetRect.top + window.scrollY - tooltipHeight - gap;
        left = targetRect.left + targetRect.width / 2 - tooltipWidth / 2;
        tooltip.classList.add('position-top');
        break;
      case 'bottom':
        top = targetRect.bottom + window.scrollY + gap;
        left = targetRect.left + targetRect.width / 2 - tooltipWidth / 2;
        tooltip.classList.add('position-bottom');
        break;
      case 'left':
        top = targetRect.top + window.scrollY + targetRect.height / 2 - tooltipHeight / 2;
        left = targetRect.left - tooltipWidth - gap;
        tooltip.classList.add('position-left');
        break;
      case 'right':
        top = targetRect.top + window.scrollY + targetRect.height / 2 - tooltipHeight / 2;
        left = targetRect.right + gap;
        tooltip.classList.add('position-right');
        break;
      default:
        top = targetRect.bottom + window.scrollY + gap;
        left = targetRect.left + targetRect.width / 2 - tooltipWidth / 2;
        tooltip.classList.add('position-bottom');
    }
    
    left = Math.max(16, Math.min(left, window.innerWidth - tooltipWidth - 16));
    top = Math.max(16, top);
    
    tooltip.style.top = `${top}px`;
    tooltip.style.left = `${left}px`;
    tooltip.style.transform = 'none';
  },

  nextTourStep() {
    const steps = this.currentTourSteps || this.tourSteps;
    this.state.tourStep++;
    
    if (this.state.tourStep >= steps.length) {
      this.endTour();
    } else {
      this.showTourStep();
    }
  },

  skipTour() {
    this.endTour();
  },

  endTour() {
    this.state.isTourActive = false;
    this.setTourComplete();
    document.getElementById('tourSpotlight').classList.remove('active');
    document.body.style.overflow = '';
    
    if (!this.hasCampaigns()) {
      setTimeout(() => {
        this.showPostTourPrompt();
      }, 300);
    }
  },

  showPostTourPrompt() {
    const modal = document.getElementById('onboardingWizardModal');
    const content = document.getElementById('wizardContent');
    
    content.innerHTML = `
      <div class="wizard-step wizard-post-tour">
        <div class="wizard-icon">🎯</div>
        <h2>Ready to Create?</h2>
        <p class="wizard-subtitle">Now that you've seen the tools, let's set up your first campaign!</p>
        
        <div class="wizard-actions">
          <button class="wizard-btn-primary" onclick="Onboarding.choosePathNewGame()">Start a New Game</button>
          <button class="wizard-btn-secondary" onclick="Onboarding.closeWizard()">Maybe Later</button>
        </div>
      </div>
    `;
    
    modal.classList.add('active');
    document.body.style.overflow = 'hidden';
  },

  updateLandingPageUI() {
    const hasCampaigns = this.hasCampaigns();
    const activeCampaign = this.getActiveCampaign();
    
    const gmScreenBtn = document.getElementById('onboardingGMScreen');
    const welcomeBack = document.getElementById('welcomeBackBanner');
    const onboardingPrompt = document.getElementById('onboardingPrompt');
    
    if (gmScreenBtn) {
      if (!hasCampaigns) {
        gmScreenBtn.classList.add('btn-disabled');
        gmScreenBtn.setAttribute('title', 'Create a campaign first');
      } else {
        gmScreenBtn.classList.remove('btn-disabled');
        gmScreenBtn.removeAttribute('title');
      }
    }
    
    if (welcomeBack && activeCampaign) {
      welcomeBack.style.display = 'block';
      const campaignName = welcomeBack.querySelector('.campaign-name');
      if (campaignName) {
        campaignName.textContent = activeCampaign.name;
      }
    } else if (welcomeBack) {
      welcomeBack.style.display = 'none';
    }
    
    if (onboardingPrompt) {
      onboardingPrompt.style.display = this.shouldShowOnboarding() ? 'block' : 'none';
    }
    
    if (this.shouldShowOnboarding()) {
      setTimeout(() => {
        this.openWizard();
      }, 500);
    }
  },

  addTooltip(element, text) {
    if (!element) return;
    
    const existing = element.querySelector('.info-tooltip');
    if (existing) return;
    
    const tooltip = document.createElement('span');
    tooltip.className = 'info-tooltip';
    tooltip.innerHTML = `
      <span class="info-icon">?</span>
      <span class="info-text">${text}</span>
    `;
    element.appendChild(tooltip);
  },

  addGMScreenTooltips() {
    this.addTooltip(
      document.querySelector('.session-quick-actions-header'),
      'Generate NPCs, quests, encounters on the fly'
    );
    this.addTooltip(
      document.querySelector('.session-pinned-header'),
      'Pinned items stay visible through your whole session'
    );
    this.addTooltip(
      document.querySelector('.session-detail-header'),
      'View details, add GM notes, print/export'
    );
  }
};

if (typeof window !== 'undefined') {
  window.Onboarding = Onboarding;
}
