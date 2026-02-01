/* ========================================
   AiCFO - Lessons Module
   ======================================== */

const LessonsData = {
  lessons: [
    {
      id: 1,
      title: 'Understanding Your Company',
      desc: 'Review Numa Corp\'s financial position, key stakeholders, and the current crisis. This is your foundation.',
      duration: '15 min',
      status: 'completed',
      steps: [
        { title: 'Review the Company Profile', desc: 'Understand Numa\'s business model, revenue streams, and competitive position in the market.' },
        { title: 'Analyze Financial Statements', desc: 'Examine the income statement, balance sheet, and cash flow to identify key problem areas.' },
        { title: 'Map Key Stakeholders', desc: 'Identify internal team members, board members, and major investors you\'ll interact with.' },
        { title: 'Assess the Crisis', desc: 'Understand why the company is distressed and what decisions led to the current situation.' }
      ],
      progress: 100
    },
    {
      id: 2,
      title: 'Reading the Financial Statements',
      desc: 'Deep dive into income statement, balance sheet, and cash flow analysis for a distressed company.',
      duration: '25 min',
      status: 'completed',
      steps: [
        { title: 'Income Statement Analysis', desc: 'Identify revenue trends, margin compression, and cost structure issues.' },
        { title: 'Balance Sheet Deep Dive', desc: 'Analyze asset quality, debt structure, and working capital management.' },
        { title: 'Cash Flow Statement', desc: 'Understand operating, investing, and financing cash flows. Identify the cash burn rate.' },
        { title: 'Ratio Analysis', desc: 'Calculate and interpret key financial ratios: leverage, coverage, liquidity, and efficiency.' }
      ],
      progress: 100
    },
    {
      id: 3,
      title: 'Bank Covenant Negotiations',
      desc: 'Learn how to negotiate with lenders when your company is approaching covenant breaches.',
      duration: '30 min',
      status: 'in-progress',
      steps: [
        { title: 'Understanding Your Covenants', desc: 'Review the credit agreement terms, financial covenants, and default triggers.' },
        { title: 'Preparing Your Case', desc: 'Build a credible turnaround narrative with supporting financial projections.' },
        { title: 'Negotiation Strategies', desc: 'Learn techniques for requesting waivers, amendments, and covenant relief.' },
        { title: 'Live Negotiation Practice', desc: 'Engage in a simulated negotiation call with bank representatives.' }
      ],
      progress: 50
    },
    {
      id: 4,
      title: 'Investor Relations Under Pressure',
      desc: 'Master the art of communicating with frustrated investors during a turnaround.',
      duration: '30 min',
      status: 'available',
      steps: [
        { title: 'Crafting the Narrative', desc: 'Develop clear, honest messaging about the company\'s challenges and path forward.' },
        { title: 'Handling Tough Questions', desc: 'Practice responding to aggressive investor questions about losses, management, and strategy.' },
        { title: 'The Investor Call', desc: 'Participate in a live simulated investor call with multiple stakeholders.' },
        { title: 'Post-Call Follow-Up', desc: 'Learn how to manage investor relationships after difficult conversations.' }
      ],
      progress: 0
    },
    {
      id: 5,
      title: 'Restructuring & Cost Reduction',
      desc: 'Develop and execute a restructuring plan that addresses the European exit and overall cost reduction.',
      duration: '35 min',
      status: 'available',
      steps: [
        { title: 'Restructuring Framework', desc: 'Learn the key components of a successful corporate restructuring.' },
        { title: 'Cost Analysis', desc: 'Identify and prioritize cost reduction opportunities across the organization.' },
        { title: 'Implementation Planning', desc: 'Create a detailed timeline with milestones, costs, and expected savings.' },
        { title: 'Stakeholder Management', desc: 'Manage the human side of restructuring - employees, unions, and regulators.' }
      ],
      progress: 0
    },
    {
      id: 6,
      title: 'Board Management & Governance',
      desc: 'Navigate board meetings, manage expectations, and drive strategic decisions during a crisis.',
      duration: '25 min',
      status: 'locked',
      steps: [
        { title: 'Board Communication', desc: 'Prepare effective board presentations that focus on key decisions and risks.' },
        { title: 'Managing Board Dynamics', desc: 'Handle different director perspectives and build consensus for difficult decisions.' },
        { title: 'The Board Meeting', desc: 'Present the turnaround plan to a simulated board with challenging questions.' },
        { title: 'Post-Meeting Follow-Through', desc: 'Execute on board decisions and maintain accountability.' }
      ],
      progress: 0
    },
    {
      id: 7,
      title: 'M&A and Strategic Alternatives',
      desc: 'Evaluate potential acquisitions, divestitures, and other strategic options for the company.',
      duration: '30 min',
      status: 'locked',
      steps: [
        { title: 'Strategic Options Framework', desc: 'Evaluate the full range of strategic alternatives available to the company.' },
        { title: 'Valuation Fundamentals', desc: 'Apply DCF, comparable company, and precedent transaction analysis.' },
        { title: 'Deal Negotiation', desc: 'Practice negotiating deal terms with potential buyers or targets.' },
        { title: 'Integration Planning', desc: 'Plan for successful post-deal integration or separation.' }
      ],
      progress: 0
    },
    {
      id: 8,
      title: 'Cash Flow Crisis Management',
      desc: 'When cash is running out, every decision matters. Learn to manage liquidity in a crisis.',
      duration: '30 min',
      status: 'locked',
      steps: [
        { title: '13-Week Cash Flow Model', desc: 'Build a detailed short-term cash forecast to manage daily liquidity.' },
        { title: 'Working Capital Optimization', desc: 'Accelerate collections, manage payables, and optimize inventory.' },
        { title: 'Emergency Measures', desc: 'Evaluate last-resort options: asset sales, emergency credit, DIP financing.' },
        { title: 'Stakeholder Communication', desc: 'Communicate transparently about cash position with key stakeholders.' }
      ],
      progress: 0
    }
  ]
};

function initLessons() {
  renderLessonsList();
}

function renderLessonsList() {
  const grid = document.getElementById('lessonsGrid');
  if (!grid) return;

  grid.innerHTML = '';
  LessonsData.lessons.forEach(lesson => {
    const card = document.createElement('div');
    card.className = 'lesson-card' + (lesson.status === 'completed' ? ' completed' : '') + (lesson.status === 'locked' ? ' locked' : '');

    card.innerHTML = `
      <div class="lesson-header">
        <div class="lesson-number">${lesson.status === 'completed' ? '&#10003;' : (lesson.status === 'locked' ? '&#128274;' : lesson.id)}</div>
        <div class="lesson-info">
          <div class="lesson-title">${lesson.title}</div>
          <div class="lesson-desc">${lesson.desc}</div>
          ${lesson.progress > 0 && lesson.progress < 100 ? `
            <div class="lesson-progress">
              <div class="lesson-progress-fill" style="width:${lesson.progress}%"></div>
            </div>
          ` : ''}
        </div>
      </div>
      <div class="lesson-footer">
        <span class="lesson-duration">&#9201; ${lesson.duration}</span>
        <span class="lesson-status ${lesson.status}">${formatLessonStatus(lesson.status)}</span>
      </div>
    `;

    if (lesson.status !== 'locked') {
      card.addEventListener('click', () => openLesson(lesson));
    }

    grid.appendChild(card);
  });
}

function formatLessonStatus(status) {
  const labels = {
    completed: 'Completed',
    'in-progress': 'In Progress',
    available: 'Start',
    locked: 'Locked'
  };
  return labels[status] || status;
}

function openLesson(lesson) {
  const body = `
    <div style="margin-bottom:20px;">
      <p style="color:var(--text-muted);font-size:13px;line-height:1.5;">${lesson.desc}</p>
      <div style="display:flex;gap:16px;margin-top:12px;font-size:12px;color:var(--text-muted);">
        <span>&#9201; ${lesson.duration}</span>
        <span>${lesson.steps.length} steps</span>
        <span class="lesson-status ${lesson.status}" style="margin:0;">${formatLessonStatus(lesson.status)}</span>
      </div>
    </div>
    ${lesson.progress > 0 && lesson.progress < 100 ? `
      <div style="margin-bottom:20px;">
        <div style="font-size:12px;color:var(--text-muted);margin-bottom:4px;">Progress: ${lesson.progress}%</div>
        <div class="lesson-progress" style="height:6px;">
          <div class="lesson-progress-fill" style="width:${lesson.progress}%"></div>
        </div>
      </div>
    ` : ''}
    <div>
      ${lesson.steps.map((step, i) => `
        <div class="lesson-step">
          <div class="lesson-step-number">${i + 1}</div>
          <div class="lesson-step-content">
            <h4>${step.title}</h4>
            <p>${step.desc}</p>
          </div>
        </div>
      `).join('')}
    </div>
  `;

  const footer = lesson.status === 'completed'
    ? '<button class="btn" onclick="closeModal()">Close</button> <button class="btn btn-primary" onclick="closeModal();showToast(\'Lesson replaying...\',\'info\')">Replay Lesson</button>'
    : '<button class="btn" onclick="closeModal()">Close</button> <button class="btn btn-primary" onclick="closeModal();showToast(\'Lesson started!\',\'success\')">' + (lesson.status === 'in-progress' ? 'Continue' : 'Start Lesson') + '</button>';

  showModal('Lesson ' + lesson.id + ': ' + lesson.title, body, footer);
}
