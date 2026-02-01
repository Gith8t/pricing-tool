/* ========================================
   AiCFO - Main Application Entry Point
   ======================================== */

(function () {
  'use strict';

  // Load saved state
  loadProgress();

  // Initialize all modules
  initNavigation();
  initHome();
  initEmail();
  initChat();
  initNumbers();
  initArtifacts();
  initLessons();

  // Update displays
  updateDayDisplay();
  updateMarketConfidence(0);
  updateEmailBadge();

  // Start timers
  startSimTimer();
  startCallTimer();

  // Handle Electron IPC if available
  if (window.electronAPI) {
    window.electronAPI.onSaveProgress(() => saveProgress());
    window.electronAPI.onNewSimulation(() => {
      showModal('New Simulation', `
        <p style="margin-bottom:12px;">Start a new simulation from Day 1? This will reset all progress.</p>
        <p style="font-size:13px;color:var(--text-muted);">Your current progress will be lost unless you save first.</p>
      `, `
        <button class="btn" onclick="closeModal()">Cancel</button>
        <button class="btn" onclick="saveProgress();closeModal();showToast('Progress saved','success')">Save First</button>
        <button class="btn btn-danger" onclick="localStorage.removeItem('aicfo-state');location.reload();">Reset & Start New</button>
      `);
    });
    window.electronAPI.onResetDay(() => {
      SimState.timeRemaining = 790;
      SimState.bonusTimeRemaining = 1860;
      showToast('Day timer reset', 'info');
    });
    window.electronAPI.onShowHelp(() => {
      showModal('Keyboard Shortcuts', `
        <table style="width:100%;font-size:13px;">
          <tr><td style="padding:6px 12px;"><kbd style="background:var(--bg);padding:2px 6px;border-radius:3px;border:1px solid var(--border);">Ctrl+1-6</kbd></td><td style="padding:6px 12px;">Navigate between pages</td></tr>
          <tr><td style="padding:6px 12px;"><kbd style="background:var(--bg);padding:2px 6px;border-radius:3px;border:1px solid var(--border);">Ctrl+S</kbd></td><td style="padding:6px 12px;">Save progress</td></tr>
          <tr><td style="padding:6px 12px;"><kbd style="background:var(--bg);padding:2px 6px;border-radius:3px;border:1px solid var(--border);">Ctrl+N</kbd></td><td style="padding:6px 12px;">New simulation</td></tr>
          <tr><td style="padding:6px 12px;"><kbd style="background:var(--bg);padding:2px 6px;border-radius:3px;border:1px solid var(--border);">Esc</kbd></td><td style="padding:6px 12px;">Close modal/dialog</td></tr>
        </table>
      `, '<button class="btn" onclick="closeModal()">Close</button>');
    });
  }

  // AI Assistant button
  const btnAssistant = document.getElementById('btnAssistant');
  if (btnAssistant) {
    btnAssistant.addEventListener('click', () => {
      showModal('AI CFO Assistant', `
        <div style="margin-bottom:16px;">
          <p style="font-size:13px;color:var(--text-muted);margin-bottom:12px;">
            Your AI assistant can help you analyze financials, prepare for negotiations, and think through strategic decisions.
          </p>
          <div style="background:var(--bg);border-radius:var(--radius-md);padding:12px;max-height:300px;overflow-y:auto;margin-bottom:12px;" id="assistantHistory">
            <div style="font-size:13px;color:var(--text-muted);text-align:center;padding:20px;">
              Start a conversation with your AI assistant
            </div>
          </div>
          <div style="display:flex;gap:8px;">
            <input type="text" id="assistantInput" style="flex:1;padding:10px 14px;border:1px solid var(--border);border-radius:20px;font-size:13px;" placeholder="Ask anything about the simulation...">
            <button class="btn btn-primary" style="border-radius:20px;padding:8px 20px;" onclick="handleAssistantMessage()">Ask</button>
          </div>
        </div>
        <div style="font-size:11px;color:var(--text-light);">
          Try: "What should I prioritize today?" or "Analyze the covenant situation"
        </div>
      `, '');
      setTimeout(() => {
        const input = document.getElementById('assistantInput');
        if (input) {
          input.focus();
          input.addEventListener('keydown', (e) => {
            if (e.key === 'Enter') handleAssistantMessage();
          });
        }
      }, 100);
    });
  }

  // Show welcome message
  setTimeout(() => {
    showToast('Welcome to AiCFO - Day ' + SimState.day + '. You have an investor call in progress.', 'info');
  }, 500);

  console.log('AiCFO Desktop Platform initialized');
})();

function handleAssistantMessage() {
  const input = document.getElementById('assistantInput');
  const history = document.getElementById('assistantHistory');
  if (!input || !input.value.trim() || !history) return;

  const question = input.value.trim();
  input.value = '';

  // Add user message
  if (history.querySelector('[style*="text-align:center"]')) {
    history.innerHTML = '';
  }
  history.innerHTML += `
    <div style="margin-bottom:12px;text-align:right;">
      <div style="display:inline-block;background:var(--primary);color:white;padding:8px 14px;border-radius:12px 12px 2px 12px;font-size:13px;max-width:80%;">
        ${question}
      </div>
    </div>
  `;

  // Generate contextual response
  const response = generateAssistantResponse(question);

  setTimeout(() => {
    history.innerHTML += `
      <div style="margin-bottom:12px;">
        <div style="display:inline-block;background:var(--panel);border:1px solid var(--border);padding:8px 14px;border-radius:12px 12px 12px 2px;font-size:13px;max-width:80%;line-height:1.5;">
          ${response}
        </div>
      </div>
    `;
    history.scrollTop = history.scrollHeight;
  }, 800);
}

function generateAssistantResponse(question) {
  const q = question.toLowerCase();

  if (q.includes('priorit') || q.includes('today') || q.includes('focus')) {
    return `Based on your current situation on Day ${SimState.day}, I'd recommend prioritizing:<br><br>
    <strong>1. The investor call</strong> - You're live with key stakeholders. Focus on maintaining market confidence (currently ${SimState.marketConfidence}%).<br><br>
    <strong>2. Bank covenant notice</strong> - Your leverage ratio is 4.2x against a 4.5x max. The European exit will pressure this further. Begin preparing covenant waiver request.<br><br>
    <strong>3. Board meeting prep</strong> - Diana needs the European exit financials. The board meeting is next Thursday.`;
  }

  if (q.includes('covenant') || q.includes('bank') || q.includes('debt')) {
    return `<strong>Covenant Analysis:</strong><br><br>
    Your three financial covenants are all tight:<br>
    - Leverage: 4.2x (max 4.5x) - <strong>only 0.3x headroom</strong><br>
    - Interest Coverage: 2.1x (min 2.0x) - <strong>only 0.1x headroom</strong><br>
    - Liquidity: $180M (min $150M) - <strong>only $30M headroom</strong><br><br>
    The European exit costs ($163M-$198M) will likely trigger a covenant breach. I recommend proactively approaching the bank for a waiver and amendment before the breach occurs.`;
  }

  if (q.includes('investor') || q.includes('confidence') || q.includes('frustration')) {
    const avgFrustration = Math.round(SimState.stakeholders.filter(s => !s.isInternal).reduce((a, s) => a + s.frustration, 0) / SimState.stakeholders.filter(s => !s.isInternal).length);
    return `<strong>Investor Sentiment:</strong><br><br>
    Market Confidence: ${SimState.marketConfidence}%<br>
    Average Frustration: ${avgFrustration}%<br><br>
    Key concerns from investors:<br>
    - Dr. Elena Vasquez (35% frustration) - demanding immediate call<br>
    - Danny Rodriguez and Sarah Kim (30% each) - concerned about Q4<br><br>
    Focus on providing clear, data-driven answers about the European exit and path to profitability.`;
  }

  if (q.includes('european') || q.includes('exit') || q.includes('restructur')) {
    return `<strong>European Exit Summary:</strong><br><br>
    Revenue impact: $380M-$420M annual loss<br>
    Cost savings: $290M-$310M annually (post-exit)<br>
    One-time costs: $163M-$198M<br>
    Breakeven: 18-24 months<br><br>
    Key risks: Transfer pricing exposure ($15-25M), covenant breach, and 2,000 employee severance across 4 regions. EU works council must be notified 30 days before any announcements.`;
  }

  if (q.includes('cash') || q.includes('liquidity') || q.includes('runway')) {
    return `<strong>Cash Position:</strong><br><br>
    Current cash: $180M (covenant minimum: $150M)<br>
    Free cash flow (FY2029): -$80M<br>
    Revolver: $320M drawn of $850M<br><br>
    At current burn rate, you'll breach the $150M minimum within 2 quarters. The restructuring costs will accelerate this. Consider:<br>
    1. Negotiate covenant relief<br>
    2. Accelerate receivables collection (DSO at 78 days)<br>
    3. Defer non-critical capex`;
  }

  return `I can help you analyze the current situation. Try asking about:<br><br>
  - <em>"What should I prioritize today?"</em><br>
  - <em>"Analyze the covenant situation"</em><br>
  - <em>"Investor sentiment overview"</em><br>
  - <em>"European exit summary"</em><br>
  - <em>"Cash flow and liquidity analysis"</em><br><br>
  I'm here to help you make better CFO decisions.`;
}
