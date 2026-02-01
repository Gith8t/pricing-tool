/* ========================================
   AiCFO - Navigation Controller
   ======================================== */

function initNavigation() {
  const navItems = document.querySelectorAll('.nav-item');
  const pages = document.querySelectorAll('.page');

  navItems.forEach(item => {
    item.addEventListener('click', () => {
      const page = item.getAttribute('data-page');
      navigateTo(page);
    });
  });

  // Modal close
  const modalClose = document.getElementById('modalClose');
  const modalOverlay = document.getElementById('modalOverlay');
  if (modalClose) {
    modalClose.addEventListener('click', closeModal);
  }
  if (modalOverlay) {
    modalOverlay.addEventListener('click', (e) => {
      if (e.target === modalOverlay) closeModal();
    });
  }

  // Keyboard shortcuts
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      closeModal();
    }
    // Ctrl+1-6 for quick nav
    if (e.ctrlKey || e.metaKey) {
      const pageMap = { '1': 'lessons', '2': 'home', '3': 'email', '4': 'chat', '5': 'numbers', '6': 'artifacts' };
      if (pageMap[e.key]) {
        e.preventDefault();
        navigateTo(pageMap[e.key]);
      }
    }
  });

  // Feedback button
  const btnFeedback = document.getElementById('btnFeedback');
  if (btnFeedback) {
    btnFeedback.addEventListener('click', () => {
      showModal('Feedback', `
        <p style="margin-bottom:16px;color:var(--text-muted);">Help us improve AiCFO. Share your thoughts or report issues.</p>
        <textarea style="width:100%;height:120px;padding:12px;border:1px solid var(--border);border-radius:var(--radius-md);font-family:inherit;font-size:13px;resize:vertical;" placeholder="What's on your mind?"></textarea>
        <div style="margin-top:12px;">
          <label style="font-size:12px;color:var(--text-muted);">Category:</label>
          <select style="margin-left:8px;padding:4px 8px;border:1px solid var(--border);border-radius:var(--radius-sm);font-size:12px;">
            <option>Bug Report</option>
            <option>Feature Request</option>
            <option>Scenario Feedback</option>
            <option>General</option>
          </select>
        </div>
      `, '<button class="btn btn-primary" onclick="closeModal();showToast(\'Feedback submitted! Thank you.\',\'success\')">Submit</button>');
    });
  }

  // Account menu
  const accountMenu = document.getElementById('accountMenu');
  if (accountMenu) {
    accountMenu.addEventListener('click', () => {
      showModal('Account', `
        <div style="text-align:center;margin-bottom:20px;">
          <div style="width:64px;height:64px;border-radius:50%;background:var(--primary-light);border:3px solid var(--primary);margin:0 auto 12px;"></div>
          <h3 style="font-size:18px;margin-bottom:4px;">CFO Trainee</h3>
          <p style="font-size:13px;color:var(--text-muted);">Level 1 - Day ${SimState.day}</p>
        </div>
        <div style="background:var(--bg);border-radius:var(--radius-md);padding:16px;margin-bottom:16px;">
          <div style="display:flex;justify-content:space-between;margin-bottom:8px;">
            <span style="font-size:13px;color:var(--text-muted);">Score</span>
            <span style="font-size:13px;font-weight:600;">${SimState.score} pts</span>
          </div>
          <div style="display:flex;justify-content:space-between;margin-bottom:8px;">
            <span style="font-size:13px;color:var(--text-muted);">Market Confidence</span>
            <span style="font-size:13px;font-weight:600;">${SimState.marketConfidence}%</span>
          </div>
          <div style="display:flex;justify-content:space-between;">
            <span style="font-size:13px;color:var(--text-muted);">Simulation Day</span>
            <span style="font-size:13px;font-weight:600;">Day ${SimState.day} / ${SimState.maxDays}</span>
          </div>
        </div>
      `, '<button class="btn" onclick="closeModal()">Close</button> <button class="btn btn-primary" onclick="saveProgress();closeModal();">Save Progress</button>');
    });
  }
}

function navigateTo(page) {
  // Update nav items
  document.querySelectorAll('.nav-item').forEach(item => {
    item.classList.toggle('active', item.getAttribute('data-page') === page);
  });

  // Update pages
  document.querySelectorAll('.page').forEach(p => {
    p.classList.toggle('active', p.id === 'page-' + page);
  });

  // Show/hide call bar (only on home page)
  const callBar = document.getElementById('callBar');
  if (callBar) {
    callBar.style.display = (page === 'home' && SimState.callActive) ? 'flex' : 'none';
  }
}
