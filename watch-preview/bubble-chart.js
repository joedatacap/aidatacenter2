// Chart inputs are reviewed public observations embedded separately from research exports.
let bubbleObserver;
let bubbleSelected = '';
let bubbleReviewed;
function bubbleData() {
  if (!bubbleReviewed) bubbleReviewed = JSON.parse($('bubble-data')?.textContent || '{"metrics":{},"companies":{}}');
  return bubbleReviewed;
}
function bubbleAxisPair(x, y) {
  const data = bubbleData(), keys = Object.keys(data.metrics);
  const defaultPair = data.default_axes || {x:'revenue', y:'growth'};
  const validX = keys.includes(x), validY = keys.includes(y);
  if (!validX && !validY) return defaultPair;
  // Older shared links omit the original revenue or growth default.
  const first = validX ? x : (y === 'revenue' ? 'growth' : 'revenue');
  const second = validY && y !== first ? y :
    ['growth', defaultPair.y, ...keys].find(key => keys.includes(key) && key !== first);
  return {x:first, y:second};
}
function bubbleObservation(company, key) {
  if (state.returns === 'latest' && bubbleData().metrics[key]?.kind === 'return') return company.latest_returns?.[key];
  return company[key];
}
function bubbleRows() {
  const inputs = bubbleData();
  const {x, y} = bubbleAxisPair(state.x, state.y);
  const selected = new Set(tradingViewCompanies().map(c => c.ticker));
  const plotted = [], excluded = [];
  let maxCap = 0;
  for (const ticker of tradingViewFocus) {
    const company = data.companies.find(c => c.ticker === ticker);
    const cap = company && displaySizeObservation(company);
    const capProblem = company ? capPlotOmission(company, cap) : 'No company record';
    if (!capProblem) maxCap = Math.max(maxCap, cap.value);
    const fields = inputs.companies[ticker] || {};
    const reasons = [];
    if (capProblem) reasons.push('market cap: ' + capProblem);
    for (const metric of [x, y]) {
      if (!Number.isFinite(bubbleObservation(fields, metric)?.value)) {
        const latest = state.returns === 'latest' && inputs.metrics[metric].kind === 'return';
        const why = latest ? 'No verified start and end closes on the same share basis for this window.' : fields.missing?.[metric];
        reasons.push(inputs.metrics[metric].label + (why ? ': ' + why : ' unavailable'));
      }
    }
    if (!selected.has(ticker)) reasons.push('outside the selected peers or filters');
    if (reasons.length) excluded.push({ticker, reason:reasons.join(' · ')});
    else plotted.push({company, cap, x:bubbleObservation(fields,x), y:bubbleObservation(fields,y)});
  }
  plotted.sort((a,b) => b.cap.value - a.cap.value);
  return {x, y, plotted, excluded, maxCap};
}
function bubbleFormat(metric, value, exact=false) {
  if (metric.unit === 'USD') return money(value, exact);
  return value.toLocaleString('en-US', {maximumFractionDigits:exact ? 2 : 1}) + '%';
}
function bubbleAxisLabel(metric) {
  return metric.label + ' (' + metric.unit + ')';
}
function bubbleTable(rows, metrics) {
  if (!rows.plotted.length) return '';
  function cell(metric, obs) {
    return `<td>${esc(bubbleFormat(metric, obs.value, true))}<small>${esc(obs.as_of)}</small></td>`;
  }
  const body = rows.plotted.map(({company, cap, x, y}) => `<tr>
    <th scope="row"><button type="button" data-bubble-select="${esc(company.ticker)}">${esc(company.ticker)}</button></th>
    ${cell(metrics[rows.x], x)}${cell(metrics[rows.y], y)}
    <td>${esc(money(cap.value, true))}<small>${esc(cap.as_of)}</small></td>
  </tr>`).join('');
  return `<details class="bubble-table" data-bubble-table><summary>View data table</summary>
    <div class="bubble-table-inner" role="region" aria-label="Plotted observations" tabindex="0">
      <table aria-label="Plotted companies, values and observation dates"><thead><tr>
        <th scope="col">Company</th><th scope="col">${esc(bubbleAxisLabel(metrics[rows.x]))}</th>
        <th scope="col">${esc(bubbleAxisLabel(metrics[rows.y]))}</th><th scope="col">Market cap (USD)</th>
      </tr></thead><tbody>${body}</tbody></table>
    </div></details>`;
}
function bubbleChart() {
  const inputs = bubbleData(), metrics = inputs.metrics;
  if (Object.keys(metrics).length < 2) return '';
  const rows = bubbleRows();
  const optionLabels = {growth:'YoY growth', cash:'Cash & equivalents', rpo:'RPO', revenue:'Revenue'};
  const peers = Object.values(inputs.companies);
  for (const [key, metric] of Object.entries(metrics)) {
    if (metric.kind === 'return') {
      const covered = peers.filter(peer => Number.isFinite(bubbleObservation(peer,key)?.value)).length;
      optionLabels[key] = `${metric.label} (${covered}/${peers.length})`;
    }
  }
  function selector(id, value, other) {
    const options = Object.entries(metrics).map(([key, metric]) =>
      `<option value="${esc(key)}" ${key === value ? 'selected' : ''} ${key === other ? 'disabled' : ''}>${esc(optionLabels[key] || metric.label)}</option>`
    ).join('');
    return `<label for="bubble-${id}">${id.toUpperCase()}-axis<select id="bubble-${id}">${options}</select></label>`;
  }
  const count = rows.plotted.length;
  const returnAxis = [metrics[rows.x], metrics[rows.y]].find(metric => metric.kind === 'return');
  let returnPeriod = '';
  if (returnAxis) {
    const latest = state.returns === 'latest';
    const ends = rows.plotted.map(row => metrics[rows.x].kind === 'return' ? row.x.as_of : row.y.as_of).sort();
    let period = 'US close · ' + esc(returnAxis.as_of);
    if (latest) {
      period = ends.length ? 'Return end dates by company · ' + esc(ends[0]) +
        (ends[0] === ends.at(-1) ? '' : ' to ' + esc(ends.at(-1))) : 'Company-specific US closes';
    }
    returnPeriod = `<div class="bubble-period">
      <label>Return periods <select id="bubble-closes">
        <option value="same" ${latest ? '' : 'selected'}>Same closing date</option>
        <option value="latest" ${latest ? 'selected' : ''}>Latest complete 1W/1M/3M per company</option>
      </select></label>
      <span>${period} · <a data-app href="${esc(href('markets'))}">Current 1W and 1M in TradingView</a></span>
    </div>`;
  }
  const title = returnAxis ? 'Peer scatterplot' : 'Peer fundamentals scatterplot';
  const exclusions = rows.excluded.length ? `<details id="bubble-exclusions">
    <summary>Excluded companies (${rows.excluded.length})</summary>
    <ul>${rows.excluded.map(row => `<li><b>${esc(row.ticker)}</b> · ${esc(row.reason)}</li>`).join('')}</ul>
  </details>` : '';
  const plot = count ? `<div class="bubble-grid"><div class="bubble-chart-area">
      <div class="bubble-canvas"></div><div class="bubble-key"></div>
    </div><aside id="bubble-detail" aria-label="Selected company details"></aside></div>` :
    '<p class="bubble-empty">No companies to plot for this pair and peer selection. Check the missing fields below or broaden the peer filters.</p>';
  return `<section id="bubble-chart" aria-labelledby="bubble-heading">
    <div class="bubble-head"><div><h2 id="bubble-heading">${title}</h2>
      <p id="bubble-count">${count} of 9 companies plotted</p>${returnPeriod}</div>
      <div class="bubble-controls">${selector('x', rows.x, rows.y)}
        <button id="bubble-swap" type="button" title="Swap axes" aria-label="Swap axes">⇄</button>
        ${selector('y', rows.y, rows.x)}
      </div>
    </div>
    ${plot}<div class="bubble-foot">${exclusions}${bubbleTable(rows, metrics)}${bubbleBacklog()}</div>
  </section>`;
}
function bubbleScale(values, ticks) {
  const low = Math.min(0, ...values), high = Math.max(0, ...values);
  const target = (high - low || 1) / ticks;
  const power = 10 ** Math.floor(Math.log10(target));
  const step = [1,2,2.5,5,10].find(v => v * power >= target) * power;
  const from = Math.floor(low / step), to = Math.max(from + 1, Math.ceil(high / step));
  const start = from * step, end = to * step;
  return {start, end, ticks:Array.from({length:to-from+1}, (_,i) => (from+i)*step)};
}
function bubbleRadius(value, maximum) {
  return 25 * Math.sqrt(value / maximum);
}
function bubbleLegend(rows) {
  const metrics = bubbleData().metrics;
  const returnMetric = [metrics[rows.x], metrics[rows.y]].find(metric => metric.kind === 'return');
  const magnitudes = [1e8, 1e9, 1e10].filter(value => value <= rows.maxCap);
  const circles = magnitudes.map(value => {
    const r = bubbleRadius(value, rows.maxCap), size = Math.ceil(2*r+2);
    return '<span><svg aria-hidden="true" width="' + size + '" height="' + size + '"><circle class="bubble-mark" cx="' + size/2 + '" cy="' + size/2 + '" r="' + r + '"/></svg>' + esc(money(value)) + '</span>';
  }).join('');
  return '<strong>Market cap · bubble area</strong>' + circles + (returnMetric ? '<span class="bubble-sign-key">Color by ' + esc(returnMetric.label) + ': <i class="gain"></i>gain / <i class="loss"></i>loss / flat</span>'  : '');
}
// Place each ticker in its own box. Crowded or coincident points can use a leader.
function bubbleLabelPositions(points, bounds) {
  const occupied = [];
  return points.map(point => {
    const width = point.ticker.length * 8 + 8, height = 19;
    const candidates = [];
    for (let cy = bounds.top + height/2; cy <= bounds.bottom - height/2; cy += height+2) {
      for (let left = bounds.left; left <= bounds.right-width; left += 6) {
        const rect = {left, right:left+width, top:cy-height/2, bottom:cy+height/2};
        if (occupied.some(a => rect.left < a.right+3 && rect.right > a.left-3 && rect.top < a.bottom+2 && rect.bottom > a.top-2)) continue;
        const x = left + width/2, dx = x - point.cx, dy = cy - point.cy;
        // Prefer above/right of the mark and avoid obscuring any bubble centers.
        let score = Math.hypot(dx,dy) + (dy > 0 ? 2 : 0) + (dx < 0 ? 1 : 0);
        for (const peer of points) {
          const gap = Math.hypot(Math.max(rect.left-peer.cx,0,peer.cx-rect.right), Math.max(rect.top-peer.cy,0,peer.cy-rect.bottom));
          score += Math.max(0,peer.r+3-gap)*4;
        }
        candidates.push({x,cy,rect,score});
      }
    }
    const best = candidates.reduce((min, current) => !min || current.score < min.score ? current : min, null);
    if (!best) return {x:point.cx, y:point.cy};
    occupied.push(best.rect);
    return {x:best.x, y:best.cy};
  });
}
function bubbleDraw(canvas, rows) {
  const width = Math.max(180, Math.floor(canvas.getBoundingClientRect().width)), compact = width < 520;
  const height = compact ? 272 : 286;
  const left = compact ? 68 : 76, right = width - (compact ? 10 : 24), top = 10, bottom = height-51;
  const xRange = bubbleScale(rows.plotted.map(row => row.x.value), compact ? 3 : 5);
  const yRange = bubbleScale(rows.plotted.map(row => row.y.value), 4);
  const metrics = bubbleData().metrics, xMetric = metrics[rows.x], yMetric = metrics[rows.y];
  const pad = 27;
  const X = v => left + pad + (v-xRange.start)/(xRange.end-xRange.start)*(right-left-2*pad);
  const Y = v => bottom - pad - (v-yRange.start)/(yRange.end-yRange.start)*(bottom-top-2*pad);
  const line = (x1,y1,x2,y2,attrs='') => '<line x1="' + x1 + '" y1="' + y1 + '" x2="' + x2 + '" y2="' + y2 + '" ' + attrs + '/>';
  const txt = (x,y,value,attrs='') => '<text x="' + x + '" y="' + y + '" ' + attrs + '>' + esc(value) + '</text>';
  const grid = xRange.ticks.map(v => line(X(v),top,X(v),bottom,v === 0 ? 'class="bubble-zero" data-axis="x"' : '') + txt(X(v),bottom+16,bubbleFormat(xMetric,v),'text-anchor="middle"')).join('') +
    yRange.ticks.map(v => line(left,Y(v),right,Y(v),v === 0 ? 'class="bubble-zero" data-axis="y"' : '') + txt(left-5,Y(v)+4,bubbleFormat(yMetric,v),'text-anchor="end"')).join('');
  const points = rows.plotted.map(row => ({ticker:row.company.ticker, cx:X(row.x.value), cy:Y(row.y.value), r:bubbleRadius(row.cap.value,rows.maxCap), row}));
  const placements = bubbleLabelPositions(points,{left,right,top,bottom});
  let labels = '';
  const marks = points.map((p,i) => {
    const {x,y} = placements[i];
    const signed = xMetric.kind === 'return' ? p.row.x.value : yMetric.kind === 'return' ? p.row.y.value : 0;
    const tone = signed > 0 ? ' gain' : signed < 0 ? ' loss' : '';
    const attr = 'data-bubble-ticker="' + esc(p.ticker) + '"';
    labels += '<g data-bubble-label="' + esc(p.ticker) + '" aria-hidden="true">' + line(p.cx,p.cy,x,y,'class="bubble-leader"') + txt(x,y+4,p.ticker,'class="bubble-label" text-anchor="middle"') + '</g>';
    return '<g ' + attr + ' tabindex="0" role="button" aria-label="Show ' + esc(p.row.company.name) + ' (' + esc(p.ticker) + ') details" aria-pressed="' + (p.ticker === bubbleSelected) + '"><circle class="bubble-mark' + tone + '" cx="' + p.cx + '" cy="' + p.cy + '" r="' + p.r + '"/><circle class="bubble-hit" cx="' + p.cx + '" cy="' + p.cy + '" r="' + Math.max(p.r,15) + '"/></g>';
  }).join('');
  const axisTitles = txt((left+right)/2,height-4,bubbleAxisLabel(xMetric),'class="bubble-axis-title" data-axis="x" text-anchor="middle"') + '<text class="bubble-axis-title" data-axis="y" font-size="' + (bubbleAxisLabel(yMetric).length > 33 ? 11 : 13) + '" transform="translate(12,' + (bottom+top)/2 + ') rotate(-90)" text-anchor="middle">' + esc(bubbleAxisLabel(yMetric)) + '</text>';
  canvas.innerHTML = '<svg class="bubble-plot" role="group" aria-label="' + esc(xMetric.label + ' versus ' + yMetric.label + ', bubble area represents market cap') + '" viewBox="0 0 ' + width + ' ' + height + '"><g class="bubble-gridlines">' + grid + '</g>' + axisTitles + marks + labels + '</svg>';
}
function bubbleDetails(row, rows) {
  const metrics = bubbleData().metrics;
  const link = (url, label) => '<a href="' + esc(safeURL(url) || '') + '" target="_blank" rel="noopener noreferrer">' + esc(label) + '</a>';
  function observation(axis, key, obs) {
    const metric = metrics[key];
    if (metric.kind === 'return') {
      return `<div class="bubble-readout"><dt>${axis} · ${esc(metric.label)}</dt><dd><strong>${esc(bubbleFormat(metric,obs.value,true))}</strong><span>${link(obs.start_source_url,obs.prior_as_of)} to ${link(obs.source_url,obs.as_of)} · US closes</span></dd></div>`;
    }
    return '<div class="bubble-readout"><dt>' + axis + ' · ' + esc(metric.label) + '</dt><dd><strong>' + esc(bubbleFormat(metric,obs.value,true)) + '</strong><span>' + esc(obs.period_label || '') + (obs.period_label ? ' · ' : '') + esc(obs.as_of) + ' · ' + link(obs.source_url, 'Source ' + obs.published_at) + '</span></dd></div>';
  }
  const cap = row.cap;
  const notes = [[metrics[rows.x].label,row.x.definition || metrics[rows.x].definition,row.x.caveat],[metrics[rows.y].label,row.y.definition || metrics[rows.y].definition,row.y.caveat],['Market cap',[cap.source_excerpt,cap.share_basis].filter(Boolean).join(' '),cap.caveat]];
  const evidence = [row.x, row.y].filter(obs => obs.supporting_passage).map(obs =>
    '<p><b>Filing excerpt.</b> <q>' + esc(obs.supporting_passage) + '</q> ' + esc(obs.source_locator || '') + '</p>'
  ).join('');
  return '<div class="bubble-firm"><strong>' + esc(row.company.ticker) + '</strong><a href="' + esc(profile(row.company)) + '">' + esc(row.company.name) + '</a></div><dl>' + observation('X',rows.x,row.x) + observation('Y',rows.y,row.y) +
    '<div class="bubble-readout"><dt>Area · Market cap</dt><dd><strong>' + esc(money(cap.value,true)) + '</strong><span>' + sizeObservationDate(cap) + ' · ' + link(cap.source_url, (new URL(cap.source_url).hostname === 'stockanalysis.com' ? 'Stock Analysis ' : 'Source ') + cap.source_date) + '</span>' + (sizeQualification(cap) ? '<span>' + esc(sizeQualification(cap)) + '</span>' : '') + '</dd></div></dl><details class="bubble-notes"><summary>Definitions &amp; caveats</summary>' + notes.map(([label,definition,caveat]) => '<p><b>' + esc(label) + '.</b> ' + esc([definition,caveat].filter(Boolean).join(' ')) + '</p>').join('') + evidence + '</details>';
}
function mountBubbleChart() {
  bubbleObserver?.disconnect();
  const root = $('bubble-chart');
  if (!root) return;
  const rows = bubbleRows();
  function change(x,y,focus) {
    navigate('overview',{x,y});
    $(focus)?.focus({preventScroll:true});
  }
  $('bubble-x').addEventListener('change', e => change(e.target.value,rows.y,'bubble-x'));
  $('bubble-y').addEventListener('change', e => change(rows.x,e.target.value,'bubble-y'));
  $('bubble-swap').addEventListener('click', () => change(rows.y,rows.x,'bubble-swap'));
  $('bubble-closes')?.addEventListener('change', e => {
    navigate('overview', {returns:e.target.value});
    $('bubble-closes')?.focus({preventScroll:true});
  });
  if (!rows.plotted.length) return;
  function select(ticker, force=false) {
    const row = rows.plotted.find(r => r.company.ticker === ticker);
    if (!row || (ticker === bubbleSelected && !force)) return;
    bubbleSelected = ticker;
    $('bubble-detail').innerHTML = bubbleDetails(row,rows);
    root.querySelectorAll('[data-bubble-ticker]').forEach(mark => mark.setAttribute('aria-pressed', String(mark.dataset.bubbleTicker === ticker)));
    root.querySelectorAll('[data-bubble-label]').forEach(label => label.classList.toggle('is-selected', label.dataset.bubbleLabel === ticker));
  }
  const canvas = root.querySelector('.bubble-canvas');
  select(rows.plotted.find(r => r.company.ticker === bubbleSelected)?.company.ticker || rows.plotted[0].company.ticker,true);
  let previousWidth = 0;
  function draw() {
    const width = Math.floor(canvas.getBoundingClientRect().width);
    if (width === previousWidth) return;
    previousWidth = width;
    const focusedTicker = canvas.contains(document.activeElement) ? document.activeElement.dataset.bubbleTicker : null;
    bubbleDraw(canvas,rows);
    canvas.querySelector('[data-bubble-label="'+bubbleSelected+'"]')?.classList.add('is-selected');
    if (focusedTicker) canvas.querySelector('[data-bubble-ticker="'+focusedTicker+'"]')?.focus({preventScroll:true});
  }
  draw();
  if (typeof ResizeObserver === 'function') {
    bubbleObserver = new ResizeObserver(draw);
    bubbleObserver.observe(canvas);
  }
  root.querySelector('.bubble-key').innerHTML = bubbleLegend(rows);
  const getTicker = el => {
    const target = el.closest?.('[data-bubble-ticker],[data-bubble-label],[data-bubble-select]');
    return target?.dataset.bubbleTicker || target?.dataset.bubbleLabel || target?.dataset.bubbleSelect;
  };
  root.addEventListener('pointerover', e => { if (e.pointerType === 'mouse') select(getTicker(e.target)); });
  root.addEventListener('focusin', e => select(getTicker(e.target)));
  root.addEventListener('click', e => select(getTicker(e.target)));
  root.addEventListener('keydown', e => {
    if ((e.key === 'Enter' || e.key === ' ') && e.target.matches('[data-bubble-ticker]')) {
      e.preventDefault();
      select(getTicker(e.target));
    }
  });
}

function bubbleBacklog() {
  const selected = tradingViewCompanies();
  if (!selected.length) return '';
  const input = bubbleData();
  const rpoCount = selected.filter(company => Number.isFinite(input.companies[company.ticker]?.rpo?.value)).length;
  const coreweave = selected.find(company => company.ticker === 'CRWV');
  const backlog = coreweave && context(coreweave, 'contracts').find(fact =>
    fact.label === 'Revenue backlog' && fact.status === 'reported' && fact.as_of === '2026-09-30');
  const source = sourceIds(backlog).map(id => sources.get(id)).find(item => item?.published_at && safeURL(item.url));
  const rpo = input.companies.CRWV?.rpo;
  const includesRpo = backlog && rpo?.as_of === backlog.as_of && Number.isFinite(rpo.value)
    ? ' That includes ' + esc(money(rpo.value)) + ' in remaining performance obligations (RPO).' : '';
  const disclosure = backlog && source
    ? `<p>CoreWeave reported approximately <strong>${esc(backlog.display)}</strong> in revenue backlog on ${day(backlog.as_of)}.${includesRpo} The balance also includes estimated revenue from committed contracts. Recognition depends on delivery and service availability. <a href="${esc(source.url)}" target="_blank" rel="noopener noreferrer">CoreWeave release · ${day(source.published_at)}</a></p>`
    : '<p>No comparable issuer-defined backlog has been verified for the selected peers.</p>';
  const compare = rpoCount > 0 && input.metrics.rpo && input.metrics.revenue
    ? `<p><a data-app href="${esc(href('overview',{x:'revenue', y:'rpo'}))}">Plot revenue versus RPO</a> · ${rpoCount} of ${selected.length} selected companies report comparable RPO.</p>` : '';
  return `<details class="bubble-notes" id="bubble-backlog"><summary>Reported backlog &amp; RPO</summary>${disclosure}${compare}</details>`;
}
