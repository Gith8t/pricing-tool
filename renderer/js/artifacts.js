/* ========================================
   AiCFO - Artifacts Module
   ======================================== */

const ArtifactsData = {
  documents: [
    {
      id: 'credit-agreement',
      title: 'Credit Agreement - First National Bank',
      desc: '$850M revolving credit facility agreement with all covenant details and terms.',
      type: 'contract',
      date: 'March 15, 2028',
      tag: 'Active',
      content: `<h3>REVOLVING CREDIT AGREEMENT</h3>
<p>Between Numa Corp ("Borrower") and First National Bank ("Lender")</p>
<p>Effective Date: March 15, 2028</p>

<h3>Section 1 - Facility Terms</h3>
<p>Total Commitment: $850,000,000</p>
<p>Maturity Date: March 15, 2033</p>
<p>Interest Rate: SOFR + 275 bps (currently ~8.0%)</p>
<p>Commitment Fee: 0.50% on unused portion</p>

<h3>Section 6.2 - Financial Covenants</h3>
<table>
  <tr><th>Covenant</th><th>Requirement</th><th>Current</th></tr>
  <tr><td>Maximum Leverage Ratio</td><td>&le; 4.5x</td><td>4.2x</td></tr>
  <tr><td>Minimum Interest Coverage</td><td>&ge; 2.0x</td><td>2.1x</td></tr>
  <tr><td>Minimum Liquidity</td><td>&ge; $150M</td><td>$180M</td></tr>
  <tr><td>Maximum Capital Expenditure</td><td>&le; $200M/year</td><td>$180M</td></tr>
</table>

<h3>Section 8.1 - Events of Default</h3>
<p>An Event of Default shall occur if:</p>
<p>(a) Borrower fails to maintain any financial covenant for two consecutive quarters</p>
<p>(b) Borrower fails to deliver compliance certificate within 30 days of quarter end</p>
<p>(c) Material adverse change in Borrower's financial condition</p>
<p>(d) Cross-default with any other indebtedness exceeding $50M</p>

<h3>Section 9 - Remedies</h3>
<p>Upon Event of Default, Lender may:</p>
<p>(a) Accelerate all outstanding obligations</p>
<p>(b) Terminate the commitment</p>
<p>(c) Exercise security interest in collateral</p>`
    },
    {
      id: 'restructuring-plan',
      title: 'European Exit - Restructuring Plan',
      desc: 'Comprehensive plan for exiting Continental European operations.',
      type: 'report',
      date: 'Updated Today',
      tag: 'Draft',
      content: `<h3>NUMA CORP - EUROPEAN EXIT RESTRUCTURING PLAN</h3>
<p>Classification: CONFIDENTIAL</p>
<p>Status: DRAFT v3.2</p>

<h3>Executive Summary</h3>
<p>This plan outlines the complete exit from Continental European operations, affecting $400M in annual revenue and approximately 2,000 employees across 12 office locations.</p>

<h3>Financial Impact</h3>
<table>
  <tr><th>Item</th><th>Low Estimate</th><th>High Estimate</th></tr>
  <tr><td>Revenue Lost (Annual)</td><td>$380M</td><td>$420M</td></tr>
  <tr><td>Cost Savings (Annual, post-exit)</td><td>$290M</td><td>$310M</td></tr>
  <tr><td>Net Annual Impact</td><td>($90M)</td><td>($110M)</td></tr>
  <tr><td>One-Time Restructuring Costs</td><td>$163M</td><td>$198M</td></tr>
  <tr><td>Breakeven Timeline</td><td>18 months</td><td>24 months</td></tr>
</table>

<h3>One-Time Costs Breakdown</h3>
<table>
  <tr><th>Category</th><th>Amount</th></tr>
  <tr><td>Employee Severance</td><td>$45M</td></tr>
  <tr><td>Tax Write-offs / Asset Disposal</td><td>$85M - $110M</td></tr>
  <tr><td>Transfer Pricing Exposure</td><td>$15M - $25M</td></tr>
  <tr><td>Lease Termination Penalties</td><td>$18M</td></tr>
  <tr><td>Retention Bonuses (Key Staff)</td><td>$8M</td></tr>
</table>

<h3>Timeline</h3>
<p>Phase 1 (Months 1-3): Works council consultations, legal proceedings</p>
<p>Phase 2 (Months 3-6): Employee notifications, begin wind-down</p>
<p>Phase 3 (Months 6-9): Complete exit, transfer remaining obligations</p>`
    },
    {
      id: 'tax-analysis',
      title: 'European Tax Implications Analysis',
      desc: 'Legal analysis of tax exposure from subsidiary dissolution.',
      type: 'analysis',
      date: 'Yesterday',
      tag: 'Final',
      content: `<h3>TAX IMPLICATIONS - EUROPEAN SUBSIDIARY DISSOLUTION</h3>
<p>Prepared by: Legal Department</p>

<h3>Summary of Tax Exposure</h3>
<p>The dissolution of European subsidiaries creates several tax events requiring careful management.</p>

<h3>Transfer Pricing Risk</h3>
<p>Our most significant exposure relates to historical transfer pricing arrangements between the US parent and European subsidiaries. German and French tax authorities have been increasingly aggressive in challenging intercompany pricing.</p>
<p>Estimated exposure: $15M - $25M</p>
<p>Recommendation: Engage Clifford Chance (London) before proceeding.</p>

<h3>Asset Disposal Write-offs</h3>
<p>Tax basis of European assets: approximately $320M</p>
<p>Estimated fair market value: $210M - $235M</p>
<p>Resulting tax write-off: $85M - $110M</p>

<h3>Employee-Related Tax Obligations</h3>
<p>Various EU jurisdictions require employer contributions to social security and pension funds during the notice period. Estimated additional costs: $12M</p>`
    },
    {
      id: 'board-presentation',
      title: 'Board Presentation - Q4 Review',
      desc: 'Draft presentation for the upcoming board meeting on Q4 results and strategic direction.',
      type: 'report',
      date: '2 days ago',
      tag: 'Draft',
      content: `<h3>BOARD OF DIRECTORS MEETING</h3>
<p>Q4 2029 Review & Strategic Update</p>

<h3>Agenda</h3>
<p>1. Q4 Financial Results Review</p>
<p>2. European Exit Strategy Update</p>
<p>3. Covenant Compliance Status</p>
<p>4. 2030 Budget & Forecasts</p>
<p>5. Capital Allocation Decisions</p>

<h3>Key Discussion Points</h3>
<p>- Revenue declined 1.6% QoQ; 4th consecutive quarter of losses</p>
<p>- EBITDA margin of -5.9%, an improvement from -9.7% in Q3</p>
<p>- European exit decision: rationale, costs, and timeline</p>
<p>- Bank covenant near-breach: proposed remediation plan</p>
<p>- Management recommendation: pursue covenant waiver + amendment</p>

<h3>Action Items for Board Approval</h3>
<p>1. Authorize European exit restructuring (est. $163M-$198M)</p>
<p>2. Approve covenant waiver request to First National Bank</p>
<p>3. Review and approve revised 2030 budget</p>
<p>4. Consider additional cost reduction measures</p>`
    },
    {
      id: 'investor-deck',
      title: 'Investor Relations - Turnaround Deck',
      desc: 'Key talking points and data for investor communications.',
      type: 'memo',
      date: '3 days ago',
      tag: 'Confidential',
      content: `<h3>INVESTOR COMMUNICATIONS - TURNAROUND NARRATIVE</h3>
<p>FOR INTERNAL USE ONLY</p>

<h3>Key Messages</h3>
<p>1. The European exit is a decisive action to improve profitability, not a sign of weakness</p>
<p>2. We expect $290M-$310M in annual cost savings once the exit is complete</p>
<p>3. Path to EBITDA breakeven: Q3 2031 (18 months)</p>
<p>4. Balance sheet remains adequate; covenant compliance will be maintained</p>

<h3>Anticipated Investor Questions</h3>
<p>Q: Why wasn't this communicated earlier?</p>
<p>A: The board only recently approved the strategic review. We moved quickly once the decision was made.</p>

<p>Q: How does this affect the dividend?</p>
<p>A: The dividend was suspended last quarter. Reinstatement depends on achieving positive FCF.</p>

<p>Q: Is management change on the table?</p>
<p>A: The board has full confidence in the current team's ability to execute the turnaround plan.</p>

<p>Q: What about the debt covenants?</p>
<p>A: We are in proactive discussions with our banking partners. We expect to secure appropriate covenant relief.</p>`
    },
    {
      id: 'org-chart',
      title: 'Finance Team Org Chart',
      desc: 'Current organizational structure of the finance and treasury teams.',
      type: 'spreadsheet',
      date: '1 week ago',
      tag: 'Current',
      content: `<h3>FINANCE ORGANIZATION</h3>

<h3>Direct Reports to CFO</h3>
<table>
  <tr><th>Name</th><th>Title</th><th>Responsibility</th></tr>
  <tr><td>James Park</td><td>Controller</td><td>Accounting, Reporting, Internal Controls</td></tr>
  <tr><td>Lisa Wong</td><td>Treasurer</td><td>Cash Management, Debt, Banking Relationships</td></tr>
  <tr><td>Patricia Hayes</td><td>VP Investor Relations</td><td>Shareholder Communications, Analyst Coverage</td></tr>
  <tr><td>Michael Torres</td><td>VP FP&A</td><td>Budgeting, Forecasting, Strategic Analysis</td></tr>
  <tr><td>Amanda Fisher</td><td>Director of Tax</td><td>Tax Strategy, Compliance, Transfer Pricing</td></tr>
</table>

<h3>Total Finance Headcount: 85</h3>
<p>- Accounting & Reporting: 32</p>
<p>- Treasury & Cash Management: 12</p>
<p>- FP&A: 18</p>
<p>- Tax: 8</p>
<p>- Investor Relations: 6</p>
<p>- Internal Audit: 9</p>`
    }
  ]
};

function initArtifacts() {
  renderArtifactsList();
}

function renderArtifactsList() {
  const grid = document.getElementById('artifactsGrid');
  const viewer = document.getElementById('artifactViewer');
  if (!grid) return;

  grid.style.display = 'grid';
  if (viewer) viewer.style.display = 'none';

  grid.innerHTML = '';
  ArtifactsData.documents.forEach(doc => {
    const card = document.createElement('div');
    card.className = 'artifact-card';
    card.innerHTML = `
      <div class="artifact-icon ${doc.type}">
        ${getArtifactIcon(doc.type)}
      </div>
      <div class="artifact-title">${doc.title}</div>
      <div class="artifact-desc">${doc.desc}</div>
      <div class="artifact-meta">
        <span class="artifact-tag">${doc.tag}</span>
        <span>${doc.date}</span>
      </div>
    `;
    card.addEventListener('click', () => openArtifact(doc));
    grid.appendChild(card);
  });
}

function getArtifactIcon(type) {
  const icons = {
    contract: '&#128196;',
    report: '&#128202;',
    analysis: '&#128200;',
    legal: '&#9878;',
    memo: '&#128221;',
    spreadsheet: '&#128203;'
  };
  return icons[type] || '&#128196;';
}

function openArtifact(doc) {
  const grid = document.getElementById('artifactsGrid');
  const viewer = document.getElementById('artifactViewer');
  const title = document.getElementById('artifactTitle');
  const content = document.getElementById('artifactContent');

  if (grid) grid.style.display = 'none';
  if (viewer) viewer.style.display = 'block';
  if (title) title.textContent = doc.title;
  if (content) content.innerHTML = doc.content;

  const btnBack = document.getElementById('btnBackArtifacts');
  if (btnBack) {
    btnBack.onclick = () => renderArtifactsList();
  }
}
