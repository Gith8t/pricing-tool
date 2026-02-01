/* ========================================
   AiCFO - Numbers / Financial Dashboard
   ======================================== */

function initNumbers() {
  renderNumbersOverview();
  initNumbersTabs();
}

function initNumbersTabs() {
  document.querySelectorAll('.numbers-tab').forEach(tab => {
    tab.addEventListener('click', () => {
      document.querySelectorAll('.numbers-tab').forEach(t => t.classList.remove('active'));
      tab.classList.add('active');
      const tabName = tab.getAttribute('data-tab');
      switch (tabName) {
        case 'overview': renderNumbersOverview(); break;
        case 'income': renderIncomeStatement(); break;
        case 'balance': renderBalanceSheet(); break;
        case 'cashflow': renderCashFlow(); break;
      }
    });
  });
}

function renderNumbersOverview() {
  const content = document.getElementById('numbersContent');
  if (!content) return;

  const f = SimState.financials;
  const bs = f.balanceSheet;
  const is = f.incomeStatement;
  const lastQ = is.revenue.length - 1;

  content.innerHTML = `
    <div class="kpi-grid">
      <div class="kpi-card">
        <div class="kpi-label">Revenue (Last Quarter)</div>
        <div class="kpi-value">$${is.revenue[lastQ]}M</div>
        <div class="kpi-change ${is.revenue[lastQ] > is.revenue[lastQ - 1] ? 'positive' : 'negative'}">
          ${is.revenue[lastQ] > is.revenue[lastQ - 1] ? '+' : ''}${((is.revenue[lastQ] - is.revenue[lastQ - 1]) / is.revenue[lastQ - 1] * 100).toFixed(1)}% vs prior quarter
        </div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">EBITDA (Last Quarter)</div>
        <div class="kpi-value" style="color:${is.ebitda[lastQ] < 0 ? 'var(--danger)' : 'var(--text)'}">($${Math.abs(is.ebitda[lastQ])}M)</div>
        <div class="kpi-change ${is.ebitda[lastQ] > is.ebitda[lastQ - 1] ? 'positive' : 'negative'}">
          ${is.ebitda[lastQ] > is.ebitda[lastQ - 1] ? 'Improving' : 'Worsening'} vs prior quarter
        </div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Cash on Hand</div>
        <div class="kpi-value">$${bs.cash}M</div>
        <div class="kpi-change negative">
          Covenant minimum: $150M
        </div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Total Debt</div>
        <div class="kpi-value">$${(bs.longTermDebt / 1000).toFixed(1)}B</div>
        <div class="kpi-change negative">
          Leverage ratio: ${(bs.longTermDebt / Math.abs(is.ebitda.reduce((a, b) => a + b, 0) * -1)).toFixed(1)}x
        </div>
      </div>
    </div>

    <!-- Revenue Chart -->
    <div class="chart-container">
      <div class="chart-title">Quarterly Revenue & EBITDA ($M)</div>
      <div class="chart-placeholder">
        ${is.quarters.map((q, i) => `
          <div class="chart-bar-group">
            <div class="chart-bar" style="height:${(is.revenue[i] / 350) * 180}px;" title="Revenue: $${is.revenue[i]}M"></div>
            <div class="chart-bar secondary" style="height:${Math.max(4, (Math.abs(is.ebitda[i]) / 30) * 40)}px;opacity:${is.ebitda[i] < 0 ? 0.6 : 1}" title="EBITDA: $${is.ebitda[i]}M"></div>
            <div class="chart-bar-label">${q}</div>
          </div>
        `).join('')}
      </div>
      <div style="display:flex;gap:16px;justify-content:center;margin-top:12px;">
        <span style="font-size:11px;color:var(--text-muted);display:flex;align-items:center;gap:4px;">
          <span style="width:12px;height:12px;background:var(--primary);border-radius:2px;"></span> Revenue
        </span>
        <span style="font-size:11px;color:var(--text-muted);display:flex;align-items:center;gap:4px;">
          <span style="width:12px;height:12px;background:var(--primary-light);border:1px solid var(--primary);border-radius:2px;"></span> EBITDA
        </span>
      </div>
    </div>

    <!-- Key Metrics Table -->
    <div class="fin-table-container">
      <div class="fin-table-header">
        <span class="fin-table-title">Key Operating Metrics</span>
      </div>
      <table class="fin-table">
        <thead>
          <tr>
            <th>Metric</th>
            <th>Current</th>
            <th>Covenant / Target</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td class="row-header">Leverage Ratio (Debt/EBITDA)</td>
            <td>4.2x</td>
            <td>Max 4.5x</td>
            <td><span style="color:var(--warning);font-weight:600;">&#9888; Warning</span></td>
          </tr>
          <tr>
            <td class="row-header">Interest Coverage Ratio</td>
            <td>2.1x</td>
            <td>Min 2.0x</td>
            <td><span style="color:var(--warning);font-weight:600;">&#9888; Warning</span></td>
          </tr>
          <tr>
            <td class="row-header">Minimum Liquidity</td>
            <td>$180M</td>
            <td>$150M</td>
            <td><span style="color:var(--warning);font-weight:600;">&#9888; Warning</span></td>
          </tr>
          <tr>
            <td class="row-header">Gross Margin</td>
            <td>${((is.grossProfit[lastQ] / is.revenue[lastQ]) * 100).toFixed(1)}%</td>
            <td>45%</td>
            <td><span style="color:var(--danger);font-weight:600;">&#10007; Below</span></td>
          </tr>
          <tr>
            <td class="row-header">DSO (Days Sales Outstanding)</td>
            <td>78 days</td>
            <td>60 days</td>
            <td><span style="color:var(--danger);font-weight:600;">&#10007; Above</span></td>
          </tr>
          <tr>
            <td class="row-header">Employee Count</td>
            <td>4,200</td>
            <td>—</td>
            <td><span style="color:var(--text-muted);">—</span></td>
          </tr>
        </tbody>
      </table>
    </div>
  `;
}

function renderIncomeStatement() {
  const content = document.getElementById('numbersContent');
  if (!content) return;
  const is = SimState.financials.incomeStatement;

  content.innerHTML = `
    <div class="fin-table-container">
      <div class="fin-table-header">
        <span class="fin-table-title">Consolidated Income Statement ($M)</span>
      </div>
      <table class="fin-table">
        <thead>
          <tr>
            <th style="width:30%">Line Item</th>
            ${is.quarters.map(q => `<th>${q}</th>`).join('')}
            <th>FY 2029</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td class="row-header">Revenue</td>
            ${is.revenue.map(v => `<td>$${v}</td>`).join('')}
            <td><strong>$${is.revenue.reduce((a, b) => a + b, 0)}</strong></td>
          </tr>
          <tr>
            <td class="row-header">Cost of Goods Sold</td>
            ${is.cogs.map(v => `<td class="negative">($${v})</td>`).join('')}
            <td class="negative"><strong>($${is.cogs.reduce((a, b) => a + b, 0)})</strong></td>
          </tr>
          <tr class="row-subtotal">
            <td class="row-header">Gross Profit</td>
            ${is.grossProfit.map(v => `<td>$${v}</td>`).join('')}
            <td><strong>$${is.grossProfit.reduce((a, b) => a + b, 0)}</strong></td>
          </tr>
          <tr>
            <td class="row-header">Operating Expenses</td>
            ${is.opex.map(v => `<td class="negative">($${v})</td>`).join('')}
            <td class="negative"><strong>($${is.opex.reduce((a, b) => a + b, 0)})</strong></td>
          </tr>
          <tr class="row-subtotal">
            <td class="row-header">EBITDA</td>
            ${is.ebitda.map(v => `<td class="${v < 0 ? 'negative' : 'positive'}">${v < 0 ? '($' + Math.abs(v) + ')' : '$' + v}</td>`).join('')}
            <td class="negative"><strong>($${Math.abs(is.ebitda.reduce((a, b) => a + b, 0))})</strong></td>
          </tr>
          <tr>
            <td class="row-header">Depreciation & Amortization</td>
            ${is.depreciation.map(v => `<td class="negative">($${v})</td>`).join('')}
            <td class="negative"><strong>($${is.depreciation.reduce((a, b) => a + b, 0)})</strong></td>
          </tr>
          <tr>
            <td class="row-header">Interest Expense</td>
            ${is.interestExpense.map(v => `<td class="negative">($${v})</td>`).join('')}
            <td class="negative"><strong>($${is.interestExpense.reduce((a, b) => a + b, 0)})</strong></td>
          </tr>
          <tr class="row-total">
            <td class="row-header">Net Income</td>
            ${is.netIncome.map(v => `<td class="negative">($${Math.abs(v)})</td>`).join('')}
            <td class="negative"><strong>($${Math.abs(is.netIncome.reduce((a, b) => a + b, 0))})</strong></td>
          </tr>
        </tbody>
      </table>
    </div>

    <div style="margin-top:16px;padding:16px;background:var(--warning-light);border:1px solid var(--warning);border-radius:var(--radius-md);">
      <strong style="color:#b8860b;">&#9888; Key Observation:</strong>
      <span style="font-size:13px;color:var(--text);">
        Four consecutive quarters of net losses totaling $${Math.abs(is.netIncome.reduce((a, b) => a + b, 0))}M.
        EBITDA margins remain negative. The European exit will initially worsen these figures before cost savings materialize.
      </span>
    </div>
  `;
}

function renderBalanceSheet() {
  const content = document.getElementById('numbersContent');
  if (!content) return;
  const bs = SimState.financials.balanceSheet;

  content.innerHTML = `
    <div class="fin-table-container">
      <div class="fin-table-header">
        <span class="fin-table-title">Consolidated Balance Sheet ($M) - As of Q4 2029</span>
      </div>
      <table class="fin-table">
        <thead>
          <tr><th colspan="2">Assets</th></tr>
        </thead>
        <tbody>
          <tr><td class="row-header">Cash & Cash Equivalents</td><td>$${bs.cash}</td></tr>
          <tr><td class="row-header">Accounts Receivable</td><td>$${bs.receivables}</td></tr>
          <tr><td class="row-header">Inventory</td><td>$${bs.inventory}</td></tr>
          <tr class="row-subtotal"><td class="row-header">Total Current Assets</td><td>$${bs.totalCurrentAssets}</td></tr>
          <tr><td class="row-header">Property, Plant & Equipment</td><td>$${bs.ppe}</td></tr>
          <tr><td class="row-header">Intangible Assets & Goodwill</td><td>$${bs.intangibles}</td></tr>
          <tr class="row-total"><td class="row-header">Total Assets</td><td><strong>$${(bs.totalAssets / 1000).toFixed(1)}B</strong></td></tr>
        </tbody>
      </table>
      <table class="fin-table" style="margin-top:0;">
        <thead>
          <tr><th colspan="2">Liabilities & Equity</th></tr>
        </thead>
        <tbody>
          <tr><td class="row-header">Current Liabilities</td><td>$${bs.currentLiabilities}</td></tr>
          <tr><td class="row-header">Long-Term Debt</td><td>$${(bs.longTermDebt / 1000).toFixed(1)}B</td></tr>
          <tr class="row-subtotal"><td class="row-header">Total Liabilities</td><td>$${(bs.totalLiabilities / 1000).toFixed(1)}B</td></tr>
          <tr><td class="row-header">Shareholders' Equity</td><td>$${bs.equity}</td></tr>
          <tr class="row-total"><td class="row-header">Total Liabilities & Equity</td><td><strong>$${(bs.totalAssets / 1000).toFixed(1)}B</strong></td></tr>
        </tbody>
      </table>
    </div>

    <div class="kpi-grid" style="margin-top:16px;">
      <div class="kpi-card">
        <div class="kpi-label">Debt-to-Equity</div>
        <div class="kpi-value">${(bs.longTermDebt / bs.equity).toFixed(1)}x</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Current Ratio</div>
        <div class="kpi-value">${(bs.totalCurrentAssets / bs.currentLiabilities).toFixed(2)}</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Book Value/Share</div>
        <div class="kpi-value">$${(bs.equity / 150).toFixed(2)}</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Net Debt</div>
        <div class="kpi-value">$${((bs.longTermDebt - bs.cash) / 1000).toFixed(1)}B</div>
      </div>
    </div>
  `;
}

function renderCashFlow() {
  const content = document.getElementById('numbersContent');
  if (!content) return;
  const cf = SimState.financials.cashFlow;

  content.innerHTML = `
    <div class="fin-table-container">
      <div class="fin-table-header">
        <span class="fin-table-title">Cash Flow Summary - FY 2029 ($M)</span>
      </div>
      <table class="fin-table">
        <tbody>
          <tr><td class="row-header">Operating Cash Flow</td><td class="${cf.operatingCF < 0 ? 'negative' : 'positive'}">$${cf.operatingCF}</td></tr>
          <tr><td class="row-header">Capital Expenditures</td><td class="negative">($${Math.abs(cf.capex)})</td></tr>
          <tr><td class="row-header">Acquisitions / Divestitures</td><td>$${cf.acquisitions}</td></tr>
          <tr><td class="row-header">Debt Repayment</td><td class="negative">($${Math.abs(cf.debtRepayment)})</td></tr>
          <tr class="row-total"><td class="row-header">Free Cash Flow</td><td class="negative"><strong>($${Math.abs(cf.freeCashFlow)})</strong></td></tr>
          <tr><td class="row-header">Ending Cash Balance</td><td>$${cf.endingCash}</td></tr>
        </tbody>
      </table>
    </div>

    <!-- Cash Flow Waterfall -->
    <div class="chart-container">
      <div class="chart-title">Cash Flow Waterfall ($M)</div>
      <div class="waterfall-container">
        <div class="waterfall-bar">
          <div class="waterfall-fill inflow" style="height:${Math.abs(260) * 0.6}px;"></div>
          <div class="waterfall-label">Beginning Cash<br><strong>$260M</strong></div>
        </div>
        <div class="waterfall-bar">
          <div class="waterfall-fill outflow" style="height:${Math.abs(cf.operatingCF) * 2}px;"></div>
          <div class="waterfall-label">Operating CF<br><strong class="negative">$${cf.operatingCF}M</strong></div>
        </div>
        <div class="waterfall-bar">
          <div class="waterfall-fill outflow" style="height:${Math.abs(cf.capex) * 1.5}px;"></div>
          <div class="waterfall-label">CapEx<br><strong class="negative">($${Math.abs(cf.capex)}M)</strong></div>
        </div>
        <div class="waterfall-bar">
          <div class="waterfall-fill outflow" style="height:${Math.abs(cf.debtRepayment) * 1.2}px;"></div>
          <div class="waterfall-label">Debt Repay<br><strong class="negative">($${Math.abs(cf.debtRepayment)}M)</strong></div>
        </div>
        <div class="waterfall-bar">
          <div class="waterfall-fill net" style="height:${cf.endingCash * 0.7}px;"></div>
          <div class="waterfall-label">Ending Cash<br><strong>$${cf.endingCash}M</strong></div>
        </div>
      </div>
    </div>

    <div style="padding:16px;background:var(--danger-light);border:1px solid var(--danger);border-radius:var(--radius-md);">
      <strong style="color:var(--danger);">&#9888; Cash Runway Alert:</strong>
      <span style="font-size:13px;color:var(--text);">
        At current burn rate, cash will fall below the $150M covenant minimum within 2 quarters.
        The European restructuring costs ($163M-$198M) will further accelerate cash depletion.
        Immediate action required on cost reduction or additional financing.
      </span>
    </div>
  `;
}
