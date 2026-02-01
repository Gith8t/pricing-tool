/* ========================================
   AiCFO - Chat Module
   ======================================== */

const ChatData = {
  contacts: [
    {
      id: 'ceo',
      name: 'Diana Curry',
      role: 'CEO',
      lastMessage: 'Have you seen the bank covenant notice?',
      time: '10 min ago',
      unread: 2,
      messages: [
        { from: 'Diana Curry', text: 'Good morning. Did you get a chance to review the Q4 numbers?', time: '8:30 AM', incoming: true },
        { from: 'You', text: 'Yes, I\'m going through them now. The EBITDA miss is concerning.', time: '8:45 AM', incoming: false },
        { from: 'Diana Curry', text: 'Agreed. The board is going to want answers. We need to show a clear path forward with the European exit.', time: '9:00 AM', incoming: true },
        { from: 'Diana Curry', text: 'Have you seen the bank covenant notice?', time: '9:15 AM', incoming: true },
      ]
    },
    {
      id: 'controller',
      name: 'James Park',
      role: 'Controller',
      lastMessage: 'The revised projections are ready for your review',
      time: '25 min ago',
      unread: 1,
      messages: [
        { from: 'James Park', text: 'I\'ve updated the cash flow model with the European exit assumptions.', time: '8:00 AM', incoming: true },
        { from: 'You', text: 'Great. What does the runway look like?', time: '8:10 AM', incoming: false },
        { from: 'James Park', text: 'Not great. Without the European revenue, we drop below the $150M liquidity covenant by Q3 unless we find offsets.', time: '8:20 AM', incoming: true },
        { from: 'James Park', text: 'The revised projections are ready for your review', time: '8:35 AM', incoming: true },
      ]
    },
    {
      id: 'treasurer',
      name: 'Lisa Wong',
      role: 'Treasurer',
      lastMessage: 'The revolver draw schedule needs your approval',
      time: '1 hr ago',
      unread: 0,
      messages: [
        { from: 'Lisa Wong', text: 'Good morning. We need to discuss the revolver strategy.', time: '7:30 AM', incoming: true },
        { from: 'You', text: 'What\'s the current drawn amount?', time: '7:35 AM', incoming: false },
        { from: 'Lisa Wong', text: '$320M drawn on the $850M facility. We have $530M available but covenant headroom is tight.', time: '7:40 AM', incoming: true },
        { from: 'You', text: 'Let\'s be conservative. No new draws until we have the covenant waiver conversation.', time: '7:50 AM', incoming: false },
        { from: 'Lisa Wong', text: 'The revolver draw schedule needs your approval', time: '8:00 AM', incoming: true },
      ]
    },
    {
      id: 'ir',
      name: 'Patricia Hayes',
      role: 'VP Investor Relations',
      lastMessage: 'Elena Vasquez is demanding a call ASAP',
      time: '2 hrs ago',
      unread: 0,
      messages: [
        { from: 'Patricia Hayes', text: 'Heads up - we\'re getting a lot of inbound from investors after the guidance revision.', time: '7:00 AM', incoming: true },
        { from: 'You', text: 'How many requests?', time: '7:05 AM', incoming: false },
        { from: 'Patricia Hayes', text: '14 meeting requests in the last 24 hours. 6 are from our top 20 shareholders.', time: '7:10 AM', incoming: true },
        { from: 'Patricia Hayes', text: 'Elena Vasquez is demanding a call ASAP', time: '7:15 AM', incoming: true },
      ]
    },
    {
      id: 'legal',
      name: 'Robert Chen',
      role: 'General Counsel',
      lastMessage: 'Transfer pricing exposure is bigger than we thought',
      time: '3 hrs ago',
      unread: 0,
      messages: [
        { from: 'Robert Chen', text: 'We\'ve completed the preliminary legal review on the European dissolution.', time: '6:30 AM', incoming: true },
        { from: 'Robert Chen', text: 'Transfer pricing exposure is bigger than we thought', time: '6:35 AM', incoming: true },
        { from: 'You', text: 'How much are we talking?', time: '7:00 AM', incoming: false },
        { from: 'Robert Chen', text: 'Worst case $25M. We need to engage Clifford Chance in London before we proceed.', time: '7:05 AM', incoming: true },
      ]
    }
  ],
  activeContact: null
};

function initChat() {
  renderChatContacts();
  initChatInput();
}

function renderChatContacts() {
  const container = document.getElementById('chatContacts');
  if (!container) return;

  container.innerHTML = '';
  ChatData.contacts.forEach(contact => {
    const el = document.createElement('div');
    el.className = 'chat-contact' + (ChatData.activeContact === contact.id ? ' active' : '');
    el.setAttribute('data-id', contact.id);

    const stakeholder = SimState.stakeholders.find(s => s.id === contact.id);

    el.innerHTML = `
      <div class="chat-contact-avatar">${stakeholder ? '' : '<div style="width:40px;height:40px;background:var(--primary-light);border-radius:50%;display:flex;align-items:center;justify-content:center;color:var(--primary);font-weight:700;">' + contact.name.charAt(0) + '</div>'}</div>
      <div class="chat-contact-info">
        <div class="chat-contact-name">${contact.name}</div>
        <div class="chat-contact-preview">${contact.lastMessage}</div>
      </div>
      <div style="display:flex;flex-direction:column;align-items:flex-end;gap:4px;">
        <span class="chat-contact-time">${contact.time}</span>
        ${contact.unread > 0 ? `<span class="chat-unread-badge">${contact.unread}</span>` : ''}
      </div>
    `;

    // Generate avatar if stakeholder exists
    if (stakeholder) {
      const avatarContainer = el.querySelector('.chat-contact-avatar');
      const canvas = AvatarGen.createAvatarElement({
        skinTone: stakeholder.skinTone,
        hairColor: stakeholder.hairColor,
        hairStyle: stakeholder.hairStyle,
        gender: stakeholder.gender
      }, 40);
      avatarContainer.appendChild(canvas);
    }

    el.addEventListener('click', () => openChat(contact));
    container.appendChild(el);
  });
}

function openChat(contact) {
  ChatData.activeContact = contact.id;
  contact.unread = 0;

  renderChatContacts();

  // Update header
  const header = document.getElementById('chatHeader');
  if (header) {
    const stakeholder = SimState.stakeholders.find(s => s.id === contact.id);
    header.innerHTML = `
      <div class="chat-header-avatar" id="chat-header-av"></div>
      <div>
        <div class="chat-header-name">${contact.name}</div>
        <div class="chat-header-role">${contact.role}</div>
      </div>
    `;
    if (stakeholder) {
      const avContainer = document.getElementById('chat-header-av');
      if (avContainer) {
        const canvas = AvatarGen.createAvatarElement({
          skinTone: stakeholder.skinTone,
          hairColor: stakeholder.hairColor,
          hairStyle: stakeholder.hairStyle,
          gender: stakeholder.gender
        }, 32);
        avContainer.appendChild(canvas);
      }
    }
  }

  // Render messages
  const messagesEl = document.getElementById('chatMessages');
  if (messagesEl) {
    messagesEl.innerHTML = '';
    contact.messages.forEach(msg => {
      const div = document.createElement('div');
      div.className = 'chat-message ' + (msg.incoming ? 'incoming' : 'outgoing');
      div.innerHTML = `
        <div class="chat-msg-content">
          <div class="chat-msg-text">${msg.text}</div>
          <div class="chat-msg-time">${msg.time}</div>
        </div>
      `;
      messagesEl.appendChild(div);
    });
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  // Show input
  const inputBar = document.getElementById('chatInputBar');
  if (inputBar) inputBar.style.display = 'flex';
}

function initChatInput() {
  const input = document.getElementById('chatInput');
  const btnSend = document.getElementById('btnSend');

  function sendMessage() {
    if (!input || !input.value.trim() || !ChatData.activeContact) return;
    const text = input.value.trim();
    const contact = ChatData.contacts.find(c => c.id === ChatData.activeContact);
    if (!contact) return;

    const now = new Date();
    const time = now.getHours() + ':' + now.getMinutes().toString().padStart(2, '0') + (now.getHours() >= 12 ? ' PM' : ' AM');

    contact.messages.push({ from: 'You', text, time, incoming: false });
    input.value = '';
    openChat(contact);

    // Simulate response after delay
    setTimeout(() => {
      const responses = [
        "I'll look into that right away.",
        "Let me check the numbers and get back to you.",
        "Understood. I'll have an update within the hour.",
        "Good point. We should discuss this in more detail.",
        "I'll loop in the relevant team members on this.",
        "Agreed. Let's set up a meeting to go through the details."
      ];
      const response = responses[Math.floor(Math.random() * responses.length)];
      contact.messages.push({ from: contact.name, text: response, time: 'Just now', incoming: true });
      contact.lastMessage = response;
      if (ChatData.activeContact === contact.id) {
        openChat(contact);
      }
      renderChatContacts();
    }, 2000 + Math.random() * 3000);
  }

  if (btnSend) btnSend.addEventListener('click', sendMessage);
  if (input) {
    input.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') sendMessage();
    });
  }
}
