/* ========================================
   AiCFO - Simulation Engine
   ======================================== */

const SimState = {
  day: 1,
  maxDays: 365,
  date: new Date(2030, 0, 1),
  timeRemaining: 790, // seconds in timer
  bonusMultiplier: 1.3,
  bonusTimeRemaining: 1860, // 31 minutes in seconds
  marketConfidence: 68,
  score: 0,
  callActive: true,
  callTimeRemaining: 1529, // 25:29

  // Company data
  company: {
    name: 'Numa Corp',
    industry: 'Technology & SaaS',
    revenue: 1200000000, // $1.2B
    netIncome: -45000000, // -$45M (distressed)
    totalAssets: 2800000000,
    totalDebt: 1400000000,
    cashOnHand: 180000000,
    employees: 4200,
    sharesOutstanding: 150000000,
    stockPrice: 12.45
  },

  // Stakeholders
  stakeholders: [
    {
      id: 'ceo',
      name: 'Diana Curry',
      role: 'CEO, Numa',
      title: 'CEO',
      firm: 'Numa',
      frustration: 0,
      isCFO: false,
      isInternal: true,
      skinTone: 3, hairColor: 1, hairStyle: 2, gender: 'female'
    },
    {
      id: 'cfo',
      name: 'You (CFO)',
      role: 'Interim CFO, Numa',
      title: 'Interim CFO',
      firm: 'Numa',
      frustration: 0,
      isCFO: true,
      isInternal: true,
      skinTone: 2, hairColor: 0, hairStyle: 1, gender: 'male'
    },
    {
      id: 'investor1',
      name: 'Marcus Chen',
      role: 'Senior Portfolio Manager, Grandview Capital',
      title: 'Senior Portfolio Manager',
      firm: 'Grandview Capital',
      frustration: 20,
      skinTone: 2, hairColor: 0, hairStyle: 0, gender: 'male'
    },
    {
      id: 'investor2',
      name: 'Victoria Stanton',
      role: 'Managing Director, Blackrock Equity Research',
      title: 'Managing Director',
      firm: 'Blackrock Equity Research',
      frustration: 25,
      skinTone: 1, hairColor: 2, hairStyle: 3, gender: 'female'
    },
    {
      id: 'investor3',
      name: 'Danny Rodriguez',
      role: 'Principal, Redwood Partners',
      title: 'Principal',
      firm: 'Redwood Partners',
      frustration: 30,
      skinTone: 3, hairColor: 0, hairStyle: 1, gender: 'male'
    },
    {
      id: 'investor4',
      name: 'Sarah Kim',
      role: 'Senior Analyst, Pension Investment Corp',
      title: 'Senior Analyst',
      firm: 'Pension Investment Corp',
      frustration: 30,
      skinTone: 2, hairColor: 0, hairStyle: 2, gender: 'female'
    },
    {
      id: 'investor5',
      name: 'Jake Morrison',
      role: 'Research Associate, Goldman Sachs',
      title: 'Research Associate',
      firm: 'Goldman Sachs',
      frustration: 15,
      skinTone: 1, hairColor: 1, hairStyle: 0, gender: 'male'
    },
    {
      id: 'investor6',
      name: 'Dr. Elena Vasquez',
      role: 'Chief Investment Officer, Meridian Growth Fund',
      title: 'Chief Investment Officer',
      firm: 'Meridian Growth Fund',
      frustration: 35,
      skinTone: 3, hairColor: 2, hairStyle: 3, gender: 'female'
    },
    {
      id: 'investor7',
      name: 'Tommy Chen',
      role: 'Founder, Chen Capital (Family Office)',
      title: 'Founder',
      firm: 'Chen Capital (Family Office)',
      frustration: 20,
      skinTone: 2, hairColor: 0, hairStyle: 1, gender: 'male'
    },
    {
      id: 'investor8',
      name: 'Alex Rivera',
      role: 'PM, Vulture Capital',
      title: 'PM',
      firm: 'Vulture Capital',
      frustration: 15,
      skinTone: 3, hairColor: 0, hairStyle: 0, gender: 'male'
    },
    {
      id: 'investor9',
      name: 'Jennifer Walsh',
      role: 'Senior Analyst, Fidelity Investments',
      title: 'Senior Analyst',
      firm: 'Fidelity Investments',
      frustration: 10,
      skinTone: 1, hairColor: 1, hairStyle: 2, gender: 'female'
    },
    {
      id: 'investor10',
      name: 'Robert Kim',
      role: 'Managing Partner, Shoreline Partners',
      title: 'Managing Partner',
      firm: 'Shoreline Partners',
      frustration: 20,
      skinTone: 2, hairColor: 0, hairStyle: 0, gender: 'male'
    }
  ],

  // Transcript
  transcript: [
    {
      speaker: 'Victoria Stanton',
      speakerId: 'investor2',
      text: "Good morning, Adam. It's Victoria Stanton from Blackrock. Thanks for taking my question and for your time today."
    },
    {
      speaker: 'Victoria Stanton',
      speakerId: 'investor2',
      text: "I want to dig into this full exit from Continental Europe. You're giving up $400 million in revenue there, which is not insignificant. I'm trying to understand the full picture here. Can you walk us through the actual impact this will have on your overall revenue trajectory and, more importantly, the path to profitability, given those one-time restructuring costs?"
    }
  ],

  // Financial statements
  financials: {
    incomeStatement: {
      quarters: ['Q1 2029', 'Q2 2029', 'Q3 2029', 'Q4 2029'],
      revenue:           [310, 295, 288, 307],
      cogs:              [186, 180, 178, 190],
      grossProfit:       [124, 115, 110, 117],
      opex:              [145, 142, 138, 135],
      ebitda:            [-21, -27, -28, -18],
      depreciation:      [18, 18, 19, 19],
      interestExpense:   [22, 22, 23, 23],
      netIncome:         [-61, -67, -70, -60],
    },
    balanceSheet: {
      cash: 180,
      receivables: 245,
      inventory: 92,
      totalCurrentAssets: 517,
      ppe: 890,
      intangibles: 1200,
      totalAssets: 2800,
      currentLiabilities: 420,
      longTermDebt: 1400,
      totalLiabilities: 1950,
      equity: 850
    },
    cashFlow: {
      operatingCF: -35,
      capex: -45,
      acquisitions: 0,
      debtRepayment: -80,
      freeCashFlow: -80,
      endingCash: 180
    }
  }
};

// Simulation timer
let simTimerInterval = null;
let callTimerInterval = null;

function formatTime(seconds) {
  const m = Math.floor(seconds / 60);
  const s = seconds % 60;
  return `${m}:${s.toString().padStart(2, '0')}`;
}

function formatDate(date) {
  return `(${date.getMonth() + 1}/${date.getDate()}/${date.getFullYear()})`;
}

function formatCurrency(value, inMillions) {
  if (inMillions) {
    return `$${value.toFixed(0)}M`;
  }
  if (Math.abs(value) >= 1e9) {
    return `$${(value / 1e9).toFixed(1)}B`;
  }
  if (Math.abs(value) >= 1e6) {
    return `$${(value / 1e6).toFixed(0)}M`;
  }
  return `$${value.toLocaleString()}`;
}

function startSimTimer() {
  if (simTimerInterval) clearInterval(simTimerInterval);
  simTimerInterval = setInterval(() => {
    if (SimState.timeRemaining > 0) {
      SimState.timeRemaining--;
      const timerEl = document.getElementById('timerText');
      if (timerEl) timerEl.textContent = formatTime(SimState.timeRemaining);
    }
    if (SimState.bonusTimeRemaining > 0) {
      SimState.bonusTimeRemaining--;
      const bonusEl = document.getElementById('bonusBadge');
      if (bonusEl) {
        const mins = Math.floor(SimState.bonusTimeRemaining / 60);
        bonusEl.textContent = `+${Math.round((SimState.bonusMultiplier - 1) * 100)}% bonus (${mins} min remaining for this bonus)`;
      }
    }
  }, 1000);
}

function startCallTimer() {
  if (callTimerInterval) clearInterval(callTimerInterval);
  callTimerInterval = setInterval(() => {
    if (SimState.callTimeRemaining > 0 && SimState.callActive) {
      SimState.callTimeRemaining--;
      const el = document.getElementById('callTimeRemaining');
      if (el) el.textContent = formatTime(SimState.callTimeRemaining);
    }
  }, 1000);
}

function updateDayDisplay() {
  const dayEl = document.getElementById('simDay');
  const dateEl = document.getElementById('simDate');
  if (dayEl) dayEl.textContent = `Day ${SimState.day}`;
  if (dateEl) dateEl.textContent = formatDate(SimState.date);
}

function advanceDay() {
  if (SimState.day < SimState.maxDays) {
    SimState.day++;
    SimState.date.setDate(SimState.date.getDate() + 1);
    updateDayDisplay();
    showToast(`Day ${SimState.day} - New events available`, 'info');
  }
}

function updateMarketConfidence(delta) {
  SimState.marketConfidence = Math.max(0, Math.min(100, SimState.marketConfidence + delta));
  const fill = document.getElementById('confidenceFill');
  const indicator = document.getElementById('confidenceIndicator');
  if (fill) fill.style.width = SimState.marketConfidence + '%';
  if (indicator) indicator.style.left = SimState.marketConfidence + '%';
}

function updateFrustration(stakeholderId, delta) {
  const s = SimState.stakeholders.find(st => st.id === stakeholderId);
  if (s) {
    s.frustration = Math.max(0, Math.min(100, s.frustration + delta));
    renderStakeholders();
  }
}

function getFrustrationClass(level) {
  if (level <= 20) return 'frustration-low';
  if (level <= 40) return 'frustration-medium';
  return 'frustration-high';
}

function showToast(message, type) {
  type = type || 'info';
  const container = document.getElementById('toastContainer');
  if (!container) return;
  const toast = document.createElement('div');
  toast.className = 'toast ' + type;
  toast.textContent = message;
  container.appendChild(toast);
  setTimeout(() => {
    toast.style.animation = 'slideOut 0.3s ease forwards';
    setTimeout(() => toast.remove(), 300);
  }, 3000);
}

function showModal(title, bodyHtml, footerHtml) {
  const overlay = document.getElementById('modalOverlay');
  const modalTitle = document.getElementById('modalTitle');
  const modalBody = document.getElementById('modalBody');
  const modalFooter = document.getElementById('modalFooter');
  if (modalTitle) modalTitle.textContent = title;
  if (modalBody) modalBody.innerHTML = bodyHtml;
  if (modalFooter) modalFooter.innerHTML = footerHtml || '';
  if (overlay) overlay.style.display = 'flex';
}

function closeModal() {
  const overlay = document.getElementById('modalOverlay');
  if (overlay) overlay.style.display = 'none';
}

// Save/load state
function saveProgress() {
  try {
    localStorage.setItem('aicfo-state', JSON.stringify({
      day: SimState.day,
      score: SimState.score,
      marketConfidence: SimState.marketConfidence,
      stakeholders: SimState.stakeholders.map(s => ({ id: s.id, frustration: s.frustration }))
    }));
    showToast('Progress saved', 'success');
  } catch (e) {
    showToast('Failed to save progress', 'error');
  }
}

function loadProgress() {
  try {
    const saved = localStorage.getItem('aicfo-state');
    if (saved) {
      const data = JSON.parse(saved);
      SimState.day = data.day || 1;
      SimState.score = data.score || 0;
      SimState.marketConfidence = data.marketConfidence || 68;
      if (data.stakeholders) {
        data.stakeholders.forEach(saved => {
          const s = SimState.stakeholders.find(st => st.id === saved.id);
          if (s) s.frustration = saved.frustration;
        });
      }
      SimState.date = new Date(2030, 0, 1);
      SimState.date.setDate(SimState.date.getDate() + SimState.day - 1);
    }
  } catch (e) {
    // ignore
  }
}
