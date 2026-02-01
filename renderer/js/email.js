/* ========================================
   AiCFO - Email Module
   ======================================== */

const EmailData = {
  emails: [
    {
      id: 1,
      from: 'Diana Curry',
      fromEmail: 'dcurry@numa.com',
      to: 'You (CFO)',
      subject: 'URGENT: Board Meeting Prep - European Exit Strategy',
      preview: 'We need to finalize the presentation for the board regarding the Continental Europe exit...',
      body: `<p>Hi,</p>
<p>As you know, the board meeting is scheduled for next Thursday. We need to finalize the presentation regarding our full exit from Continental Europe.</p>
<p>The key points I need from you:</p>
<p>1. Financial impact analysis - the $400M revenue hit and timeline for offsetting through cost savings<br>
2. Restructuring cost estimates - one-time charges and ongoing savings<br>
3. Updated cash flow projections for the next 8 quarters<br>
4. Risk assessment on covenant compliance with our credit facility</p>
<p>The board will be particularly focused on the debt covenant issue. We're already tight on our leverage ratio, and the revenue drop will make it worse before it gets better.</p>
<p>Please have the initial numbers to me by end of day tomorrow.</p>
<p>Best,<br>Diana</p>`,
      time: '9:15 AM',
      date: 'Today',
      unread: true,
      urgent: true
    },
    {
      id: 2,
      from: 'First National Bank - Loan Admin',
      fromEmail: 'loanadmin@fnb.com',
      to: 'You (CFO)',
      subject: 'Notice: Quarterly Covenant Compliance Review',
      preview: 'This is to inform you that the quarterly covenant compliance review for Numa Corp...',
      body: `<p>Dear CFO,</p>
<p>This is a formal notice that the quarterly covenant compliance review for Numa Corp's $850M revolving credit facility is due within 30 days.</p>
<p>As per Section 6.2 of the Credit Agreement dated March 15, 2028, you are required to submit:</p>
<p>- Certified financial statements for the most recent quarter<br>
- Compliance certificate demonstrating adherence to all financial covenants<br>
- Updated 12-month cash flow forecast</p>
<p>Key covenants under review:</p>
<p>- Maximum Leverage Ratio: 4.5x (Current: 4.2x)<br>
- Minimum Interest Coverage: 2.0x (Current: 2.1x)<br>
- Minimum Liquidity: $150M (Current: $180M)</p>
<p>Please note that failure to submit within the specified timeframe or breach of any covenant may trigger default provisions as outlined in Section 8.1.</p>
<p>Regards,<br>Loan Administration<br>First National Bank</p>`,
      time: '8:30 AM',
      date: 'Today',
      unread: true,
      urgent: true
    },
    {
      id: 3,
      from: 'Marcus Chen',
      fromEmail: 'mchen@grandviewcapital.com',
      to: 'You (CFO)',
      subject: 'Follow-up: Q4 Earnings Concerns',
      preview: 'Adam, I wanted to follow up on our call last week regarding the Q4 numbers...',
      body: `<p>Adam,</p>
<p>I wanted to follow up on our call last week regarding the Q4 numbers. My team has run some models and we have several concerns:</p>
<p>1. The EBITDA trajectory suggests you won't hit breakeven until Q3 2031 at the earliest - that's 6 quarters away. Is this aligned with your internal models?</p>
<p>2. We're seeing increased working capital pressure. Your DSO has crept up from 62 to 78 days. What's driving this?</p>
<p>3. The European exit will create a significant revenue gap. How quickly can you redeploy those resources?</p>
<p>We currently hold 8.2% of outstanding shares. We remain supportive but need confidence in the turnaround plan.</p>
<p>Can we schedule a 30-minute call this week?</p>
<p>Best,<br>Marcus Chen<br>Senior Portfolio Manager<br>Grandview Capital</p>`,
      time: '7:45 AM',
      date: 'Today',
      unread: true,
      urgent: false
    },
    {
      id: 4,
      from: 'Legal Department',
      fromEmail: 'legal@numa.com',
      to: 'You (CFO)',
      subject: 'European Subsidiary Dissolution - Tax Implications',
      preview: 'Per your request, we have completed the preliminary analysis of tax implications...',
      body: `<p>Per your request, we have completed the preliminary analysis of tax implications related to the dissolution of our European subsidiaries.</p>
<p>Key findings:</p>
<p>- Estimated tax write-off from asset disposals: $85M-$110M<br>
- Potential clawback risk on prior transfer pricing arrangements: $15M-$25M<br>
- Employee severance obligations under EU law: approximately $45M<br>
- Lease termination penalties across 12 office locations: $18M</p>
<p>Total estimated exit costs: $163M - $198M</p>
<p>We recommend engaging external tax counsel in Germany and France before proceeding. The transfer pricing exposure is our biggest risk area.</p>
<p>Full report attached (see Artifacts section).</p>
<p>Regards,<br>Legal Department</p>`,
      time: 'Yesterday',
      date: 'Yesterday',
      unread: false,
      urgent: false
    },
    {
      id: 5,
      from: 'HR - Sarah Mitchell',
      fromEmail: 'smitchell@numa.com',
      to: 'You (CFO)',
      subject: 'Restructuring Impact: Headcount Reduction Plan',
      preview: 'Following up on the restructuring plan, here are the headcount reduction numbers...',
      body: `<p>Hi,</p>
<p>Following up on the restructuring discussion, here are the preliminary headcount numbers for the European exit:</p>
<p>Affected employees by region:<br>
- Germany (Berlin, Munich): 820 employees<br>
- France (Paris): 540 employees<br>
- UK (London): 380 employees<br>
- Benelux: 260 employees<br>
<strong>Total: 2,000 employees</strong></p>
<p>Estimated severance costs: $45M (as noted by Legal)<br>
Timeline: 6-9 months for full wind-down<br>
Retention bonuses for key transition staff: $8M</p>
<p>We need your approval on the severance packages before we can proceed with notifications. EU works council consultations must begin 30 days before any formal announcement.</p>
<p>Please review and advise.</p>
<p>Sarah Mitchell<br>VP, Human Resources</p>`,
      time: 'Yesterday',
      date: 'Yesterday',
      unread: false,
      urgent: false
    },
    {
      id: 6,
      from: 'Dr. Elena Vasquez',
      fromEmail: 'evasquez@meridiangrowth.com',
      to: 'You (CFO)',
      subject: 'Disappointed with Q4 Guidance',
      preview: 'I have to be direct - Meridian Growth Fund is deeply concerned about the revised...',
      body: `<p>I have to be direct with you.</p>
<p>Meridian Growth Fund is deeply concerned about the revised Q4 guidance. We've been patient through three consecutive quarters of misses, but the latest revision is a bridge too far.</p>
<p>Our position of 12M shares represents a significant commitment, and frankly, we're evaluating whether to maintain it.</p>
<p>I need to understand:</p>
<p>1. Why the European exit wasn't telegraphed to major shareholders before the public announcement<br>
2. What the realistic path to profitability looks like now<br>
3. Whether the current management team has the capability to execute this turnaround</p>
<p>I expect a call before end of week. This is not optional.</p>
<p>Dr. Elena Vasquez<br>Chief Investment Officer<br>Meridian Growth Fund</p>`,
      time: '2 days ago',
      date: '2 days ago',
      unread: false,
      urgent: true
    }
  ]
};

function initEmail() {
  renderEmailList();
  initEmailFilters();

  const btnCompose = document.getElementById('btnCompose');
  if (btnCompose) {
    btnCompose.addEventListener('click', () => {
      showModal('Compose Email', `
        <div style="margin-bottom:12px;">
          <label style="font-size:12px;color:var(--text-muted);display:block;margin-bottom:4px;">To:</label>
          <input type="text" style="width:100%;padding:8px 12px;border:1px solid var(--border);border-radius:var(--radius-sm);font-size:13px;" placeholder="Recipient email...">
        </div>
        <div style="margin-bottom:12px;">
          <label style="font-size:12px;color:var(--text-muted);display:block;margin-bottom:4px;">Subject:</label>
          <input type="text" style="width:100%;padding:8px 12px;border:1px solid var(--border);border-radius:var(--radius-sm);font-size:13px;" placeholder="Subject...">
        </div>
        <div>
          <label style="font-size:12px;color:var(--text-muted);display:block;margin-bottom:4px;">Message:</label>
          <textarea style="width:100%;height:200px;padding:12px;border:1px solid var(--border);border-radius:var(--radius-sm);font-family:var(--font-mono);font-size:13px;resize:vertical;" placeholder="Write your response..."></textarea>
        </div>
      `, '<button class="btn" onclick="closeModal()">Cancel</button> <button class="btn btn-primary" onclick="closeModal();showToast(\'Email sent\',\'success\')">Send</button>');
    });
  }
}

function renderEmailList(filter) {
  const list = document.getElementById('emailList');
  if (!list) return;

  let emails = EmailData.emails;
  if (filter === 'unread') emails = emails.filter(e => e.unread);
  if (filter === 'urgent') emails = emails.filter(e => e.urgent);

  list.innerHTML = '';
  emails.forEach(email => {
    const item = document.createElement('div');
    item.className = 'email-item' + (email.unread ? ' unread' : '');
    item.setAttribute('data-id', email.id);
    item.innerHTML = `
      <div class="email-item-header">
        <span class="email-item-from">${email.urgent ? '<span class="email-urgent-dot"></span>' : ''}${email.from}</span>
        <span class="email-item-time">${email.time}</span>
      </div>
      <div class="email-item-subject">${email.subject}</div>
      <div class="email-item-preview">${email.preview}</div>
    `;
    item.addEventListener('click', () => openEmail(email));
    list.appendChild(item);
  });

  updateEmailBadge();
}

function openEmail(email) {
  email.unread = false;

  // Update list item
  document.querySelectorAll('.email-item').forEach(item => {
    item.classList.remove('active');
    if (item.getAttribute('data-id') == email.id) {
      item.classList.add('active');
      item.classList.remove('unread');
    }
  });

  // Show email content
  const reader = document.getElementById('emailReader');
  if (!reader) return;

  reader.innerHTML = `
    <div class="email-reader-content">
      <div class="email-reader-header">
        <h2 class="email-reader-subject">${email.subject}</h2>
        <div class="email-reader-meta">
          <div class="email-reader-avatar">${email.from.charAt(0)}</div>
          <div class="email-reader-from-info">
            <div class="email-reader-from">${email.from}</div>
            <div class="email-reader-to">To: ${email.to} &lt;cfo@numa.com&gt;</div>
          </div>
          <div class="email-reader-date">${email.date} at ${email.time}</div>
        </div>
      </div>
      <div class="email-reader-body">${email.body}</div>
      <div class="email-reply-bar">
        <button class="btn" onclick="composeReply('${email.from}', '${email.subject}')">Reply</button>
        <button class="btn">Forward</button>
        <button class="btn">Archive</button>
      </div>
    </div>
  `;

  updateEmailBadge();
}

function composeReply(to, subject) {
  showModal('Reply: ' + subject, `
    <div style="margin-bottom:12px;">
      <label style="font-size:12px;color:var(--text-muted);display:block;margin-bottom:4px;">To: ${to}</label>
    </div>
    <div>
      <textarea style="width:100%;height:200px;padding:12px;border:1px solid var(--border);border-radius:var(--radius-sm);font-family:var(--font-mono);font-size:13px;resize:vertical;" placeholder="Write your reply..."></textarea>
    </div>
  `, '<button class="btn" onclick="closeModal()">Cancel</button> <button class="btn btn-primary" onclick="closeModal();showToast(\'Reply sent\',\'success\')">Send Reply</button>');
}

function initEmailFilters() {
  document.querySelectorAll('.email-filter').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.email-filter').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      renderEmailList(btn.getAttribute('data-filter'));
    });
  });
}

function updateEmailBadge() {
  const badge = document.getElementById('emailBadge');
  if (badge) {
    const unread = EmailData.emails.filter(e => e.unread).length;
    badge.textContent = unread;
    badge.style.display = unread > 0 ? 'flex' : 'none';
  }
}
