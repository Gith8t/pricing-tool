/* ========================================
   AiCFO - Home / Investor Call Module
   ======================================== */

function initHome() {
  renderStakeholders();
  renderTranscript();
  initCallControls();
}

function renderStakeholders() {
  const grid = document.getElementById('stakeholderGrid');
  if (!grid) return;

  grid.innerHTML = '';
  SimState.stakeholders.forEach((s, idx) => {
    const card = document.createElement('div');
    card.className = 'stakeholder-card' + (s.isCFO ? ' cfo-card' : '');
    card.setAttribute('data-id', s.id);

    const avatarDiv = document.createElement('div');
    avatarDiv.className = 'stakeholder-avatar';
    const canvas = AvatarGen.createAvatarElement({
      skinTone: s.skinTone,
      hairColor: s.hairColor,
      hairStyle: s.hairStyle,
      gender: s.gender,
      shirtColor: idx
    }, 48);
    avatarDiv.appendChild(canvas);

    const info = document.createElement('div');
    info.className = 'stakeholder-info';
    info.innerHTML = `
      <div class="stakeholder-name">${s.name}</div>
      <div class="stakeholder-role">${s.role}</div>
      ${!s.isInternal ? `
        <div class="stakeholder-frustration">
          <span class="frustration-label">Frustration:</span>
          <span class="frustration-badge ${getFrustrationClass(s.frustration)}">${s.frustration}%</span>
        </div>
      ` : ''}
    `;

    card.appendChild(avatarDiv);
    card.appendChild(info);

    // Click to see stakeholder details
    card.addEventListener('click', () => {
      showStakeholderDetail(s);
    });

    grid.appendChild(card);
  });
}

function showStakeholderDetail(s) {
  const body = `
    <div style="display:flex;gap:16px;align-items:center;margin-bottom:20px;">
      <div id="modal-avatar-${s.id}" style="width:64px;height:64px;border-radius:50%;overflow:hidden;image-rendering:pixelated;"></div>
      <div>
        <h3 style="font-size:18px;margin-bottom:2px;">${s.name}</h3>
        <p style="font-size:13px;color:var(--text-muted);">${s.role}</p>
      </div>
    </div>
    ${!s.isInternal ? `
      <div style="background:var(--bg);border-radius:var(--radius-md);padding:16px;margin-bottom:16px;">
        <div style="display:flex;justify-content:space-between;align-items:center;">
          <span style="font-size:13px;color:var(--text-muted);">Frustration Level</span>
          <span class="frustration-badge ${getFrustrationClass(s.frustration)}" style="font-size:14px;padding:4px 12px;">${s.frustration}%</span>
        </div>
        <div style="margin-top:8px;height:8px;background:var(--border);border-radius:4px;overflow:hidden;">
          <div style="height:100%;width:${s.frustration}%;background:${s.frustration <= 20 ? 'var(--success)' : s.frustration <= 40 ? 'var(--warning)' : 'var(--danger)'};border-radius:4px;transition:width 0.3s;"></div>
        </div>
      </div>
      <div style="background:var(--bg);border-radius:var(--radius-md);padding:16px;">
        <h4 style="font-size:14px;margin-bottom:8px;">Investment Profile</h4>
        <p style="font-size:13px;color:var(--text-muted);line-height:1.5;">
          ${s.title} at ${s.firm}. Key focus areas include portfolio risk assessment,
          restructuring outcomes, and long-term value creation. Monitor frustration to
          maintain productive dialogue.
        </p>
      </div>
    ` : `
      <div style="background:var(--primary-light);border-radius:var(--radius-md);padding:16px;">
        <p style="font-size:13px;color:var(--primary);line-height:1.5;">
          ${s.isCFO ? 'You are the Interim CFO. Your decisions directly impact the company\'s future and investor confidence.' : 'Internal team member. Works closely with you on strategic decisions.'}
        </p>
      </div>
    `}
  `;
  showModal(s.name, body, '<button class="btn" onclick="closeModal()">Close</button>');

  // Render avatar in modal
  setTimeout(() => {
    const container = document.getElementById('modal-avatar-' + s.id);
    if (container) {
      const canvas = AvatarGen.createAvatarElement({
        skinTone: s.skinTone,
        hairColor: s.hairColor,
        hairStyle: s.hairStyle,
        gender: s.gender
      }, 64);
      container.appendChild(canvas);
    }
  }, 50);
}

function renderTranscript() {
  const container = document.getElementById('transcriptContent');
  if (!container) return;

  container.innerHTML = '';
  SimState.transcript.forEach(entry => {
    const s = SimState.stakeholders.find(st => st.id === entry.speakerId);
    const div = document.createElement('div');
    div.className = 'transcript-entry' + (entry.isUser ? ' user-entry' : '');

    const avatarDiv = document.createElement('div');
    avatarDiv.className = 'transcript-avatar';
    if (s) {
      const canvas = AvatarGen.createAvatarElement({
        skinTone: s.skinTone,
        hairColor: s.hairColor,
        hairStyle: s.hairStyle,
        gender: s.gender
      }, 32);
      avatarDiv.appendChild(canvas);
    }

    const bubble = document.createElement('div');
    bubble.className = 'transcript-bubble';
    bubble.innerHTML = `
      <div class="transcript-speaker">${entry.speaker}</div>
      <div class="transcript-text">${entry.text}</div>
    `;

    div.appendChild(avatarDiv);
    div.appendChild(bubble);
    container.appendChild(div);
  });

  container.scrollTop = container.scrollHeight;
}

function addTranscriptEntry(speaker, speakerId, text, isUser) {
  SimState.transcript.push({ speaker, speakerId, text, isUser: !!isUser });
  renderTranscript();
}

function initCallControls() {
  const btnMic = document.getElementById('btnMic');
  const btnEndCall = document.getElementById('btnEndCall');

  if (btnMic) {
    let muted = false;
    btnMic.addEventListener('click', () => {
      muted = !muted;
      btnMic.classList.toggle('muted', muted);
      showToast(muted ? 'Microphone muted' : 'Microphone unmuted', 'info');
    });
  }

  if (btnEndCall) {
    btnEndCall.addEventListener('click', () => {
      showModal('End Call?', `
        <p style="margin-bottom:12px;">Are you sure you want to end the investor call?</p>
        <p style="font-size:13px;color:var(--text-muted);">Ending the call early may increase investor frustration. You have ${formatTime(SimState.callTimeRemaining)} remaining.</p>
      `, `
        <button class="btn" onclick="closeModal()">Continue Call</button>
        <button class="btn btn-danger" onclick="endCall()">End Call</button>
      `);
    });
  }
}

function endCall() {
  SimState.callActive = false;
  if (callTimerInterval) clearInterval(callTimerInterval);
  const callBar = document.getElementById('callBar');
  if (callBar) callBar.style.display = 'none';
  closeModal();
  showToast('Investor call ended', 'warning');

  // Increase frustration for ending early
  if (SimState.callTimeRemaining > 300) {
    SimState.stakeholders.forEach(s => {
      if (!s.isInternal) {
        s.frustration = Math.min(100, s.frustration + 5);
      }
    });
    updateMarketConfidence(-3);
    renderStakeholders();
    showToast('Investors are unhappy the call ended early', 'error');
  }
}
