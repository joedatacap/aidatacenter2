const fs = require('node:fs');
const {test, expect} = require('./support.cjs');

const chart = page => page.locator('#bubble-chart');
const marks = page => chart(page).locator('g[data-bubble-ticker]');
const xAxis = page => chart(page).getByRole('combobox', {name: 'X-axis', exact: true});
const yAxis = page => chart(page).getByRole('combobox', {name: 'Y-axis', exact: true});
async function supportedAxes(page) {
  // A selector can omit its peer's current metric or disable that option.
  return [...new Set([
    ...await xAxis(page).locator('option').evaluateAll(nodes => nodes.map(node => node.value)),
    ...await yAxis(page).locator('option').evaluateAll(nodes => nodes.map(node => node.value))
  ])];
}

async function stored(page, id) {
  return JSON.parse(await page.locator('#' + id).textContent());
}

async function plotted(page) {
  return marks(page).evaluateAll(groups => groups.map(group => ({
    ticker: group.dataset.bubbleTicker,
    radius: Number(group.querySelector('.bubble-mark').getAttribute('r')),
    hit: Number(group.querySelector('.bubble-hit').getAttribute('r')),
    cx: Number(group.querySelector('.bubble-mark').getAttribute('cx')),
    cy: Number(group.querySelector('.bubble-mark').getAttribute('cy')),
    gain: group.querySelector('.bubble-mark').classList.contains('gain'),
    loss: group.querySelector('.bubble-mark').classList.contains('loss'),
    caption: group.closest('svg').querySelector('[data-bubble-label="' + group.dataset.bubbleTicker + '"] .bubble-label').textContent
  })));
}

function fixture(page, transform, id = 'bubble-data') {
  // Mutate the local first-party snapshot before application initialization. No
  // fixture financials enter the generated Site or a third-party data product.
  return page.route('**/overview/**', async route => {
    if (!route.request().isNavigationRequest()) return route.continue();
    const response = await route.fetch();
    const html = (await response.text()).replace(
      new RegExp('(<script[^>]+id="' + id + '"[^>]*>)([\\s\\S]*?)(</script>)'),
      (_, open, text, close) => {
        const data = JSON.parse(text);
        transform(data);
        return open + JSON.stringify(data).replaceAll('<', '\\u003c') + close;
      });
    await route.fulfill({response, body: html});
  });
}

test('revenue versus growth default, cohort count, native comparison and chart screenshots', async ({page}, info) => {
  await page.goto('/');
  const catalog = await stored(page, 'bubble-data');
  await expect(xAxis(page)).toHaveValue('revenue');
  await expect(yAxis(page)).toHaveValue('growth');
  const peers = Object.values(catalog.companies);
  for (const [key, metric] of Object.entries(catalog.metrics).filter(([,m]) => m.kind === 'return')) {
    const count = peers.filter(peer => Number.isFinite(peer[key]?.value)).length;
    await expect(xAxis(page).locator('option[value="' + key + '"]')).toHaveText(`${metric.label} (${count}/${peers.length})`);
  }
  const points = await plotted(page);
  expect(points.length).toEqual(peers.filter(peer => Number.isFinite(peer.revenue?.value) && Number.isFinite(peer.growth?.value)).length);
  await expect(chart(page).locator('#bubble-count')).toContainText(points.length + ' of 9 companies plotted');
  await expect(chart(page)).toContainText(/market cap/i);
  await expect(chart(page)).toContainText(/return/i);
  await expect(page.locator('#market-cap-chart')).toBeVisible();
  await expect(page.locator('#tradingview-market-data')).toHaveCount(1);
  expect(await chart(page).evaluate(el => el.compareDocumentPosition(document.querySelector('#overview-comparison')) & Node.DOCUMENT_POSITION_FOLLOWING)).toBeTruthy();
  await chart(page).screenshot({path: 'work/watch-bubble-' + info.project.name + '.png', animations: 'disabled'});
});

test('all supported axis pairs preserve proportional area and individually accessible records', async ({page}) => {
  await page.goto('/overview/');
  const data = await stored(page, 'watch-data');
  const capByTicker = new Map(data.companies.map(company => [company.ticker, company.size_observation]));
  const axisIds = await supportedAxes(page);
  expect(axisIds).toEqual(expect.arrayContaining(['revenue','growth','cash']));
  expect(axisIds).not.toContain('cap');
  const facts = await stored(page, 'bubble-data');
  const initialRadius = new Map();
  for (const axis of axisIds) {
    const coverage = Object.values(facts.companies).filter(row => Number.isFinite(row[axis]?.value));
    expect(coverage.length, axis + ' coverage').toBeGreaterThanOrEqual(3);
  }
  test.setTimeout(Math.max(60_000, 4_000 * axisIds.length * (axisIds.length - 1)));
  for (const x of axisIds) {
    for (const y of axisIds.filter(id => id !== x)) {
      await page.goto('/overview/?x=' + x + '&y=' + y);
      await expect(xAxis(page)).toHaveValue(x);
      await expect(yAxis(page)).toHaveValue(y);
      for (const [selector, disallowed] of [[xAxis(page), y], [yAxis(page), x]]) {
        const enabled = await selector.locator('option:enabled').evaluateAll(nodes => nodes.map(node => node.value));
        expect(enabled.sort()).toEqual(axisIds.filter(id => id !== disallowed).sort());
      }
      const points = await plotted(page);
      const expectedTickers = Object.keys(facts.companies).filter(ticker =>
        Number.isFinite(facts.companies[ticker][x]?.value) &&
        Number.isFinite(facts.companies[ticker][y]?.value) &&
        Number(capByTicker.get(ticker)?.value_usd) > 0);
      expect(points.map(p => p.ticker).sort()).toEqual(expectedTickers.sort());
      if (!points.length) {
        await expect(chart(page)).toContainText(/no companies to plot/i);
        continue;
      }
      const xZero = Number(await chart(page).locator('.bubble-zero[data-axis=x]').getAttribute('x1'));
      const yZero = Number(await chart(page).locator('.bubble-zero[data-axis=y]').getAttribute('y1'));
      for (const [direction, key] of [['x',x],['y',y]]) {
        const metric = facts.metrics[key];
        await expect(chart(page).locator('.bubble-axis-title[data-axis=' + direction + ']')).toHaveText(metric.label + ' (' + metric.unit + ')');
      }
      // The two independent reference scales recover every point from its raw
      // value and origin, including negative and zero-valued observations.
      const xRef = points.find(p => facts.companies[p.ticker][x].value !== 0);
      const yRef = points.find(p => facts.companies[p.ticker][y].value !== 0);
      const xSlope = (xRef.cx - xZero) / facts.companies[xRef.ticker][x].value;
      const ySlope = (yRef.cy - yZero) / facts.companies[yRef.ticker][y].value;
      expect(xSlope).toBeGreaterThan(0);
      expect(ySlope).toBeLessThan(0);
      const basis = points[0].radius ** 2 / Number(capByTicker.get(points[0].ticker).value_usd);
      for (const point of points) {
        expect(point.caption).toBe(point.ticker);
        expect(point.cx).toBeCloseTo(xZero + xSlope * facts.companies[point.ticker][x].value, 4);
        expect(point.cy).toBeCloseTo(yZero + ySlope * facts.companies[point.ticker][y].value, 4);
        expect(point.radius).toBeGreaterThan(0);
        expect(point.hit).toBeGreaterThanOrEqual(point.radius);
        const cap = Number(capByTicker.get(point.ticker).value_usd);
        expect(point.radius).toBeCloseTo(Math.sqrt(basis * cap), 3);
        if (initialRadius.has(point.ticker)) expect(point.radius).toBeCloseTo(initialRadius.get(point.ticker), 4);
        initialRadius.set(point.ticker, point.radius);
      }
      const returnKey = [x,y].find(key => facts.metrics[key].kind === 'return');
      const signedLegend = chart(page).locator('.bubble-sign-key');
      if (returnKey) await expect(signedLegend).toContainText(facts.metrics[returnKey].label);
      else await expect(signedLegend).toHaveCount(0);
      for (const point of points) {
        const signed = returnKey ? facts.companies[point.ticker][returnKey].value : 0;
        expect(point.gain).toBe(signed > 0);
        expect(point.loss).toBe(signed < 0);
      }
      const first = points[0].ticker;
      await chart(page).locator('[data-bubble-ticker="' + first + '"]').focus();
      const detail = chart(page).locator('#bubble-detail');
      for (const key of [x,y]) {
        const obs = facts.companies[first][key];
        await expect(detail).toContainText(obs.as_of);
        if (facts.metrics[key].kind === 'return') {
          for (const [date,url] of [[obs.prior_as_of,obs.start_source_url], [obs.as_of,obs.source_url]]) {
            await expect(detail.getByRole('link', {name:date, exact:true}).and(detail.locator('a[href="' + url + '"]')).first()).toBeVisible();
          }
          await expect(chart(page).locator('.bubble-period')).toContainText(obs.as_of);
        } else {
          await expect(detail).toContainText(obs.published_at);
          await expect(detail.getByRole('link', {name:'Source ' + obs.published_at}).and(detail.locator('a[href="' + obs.source_url + '"]')).first()).toBeVisible();
        }
        if (key === 'rpo') {
          expect(obs.caveat).toBeTruthy();
          await expect(detail).toContainText(obs.caveat);
        }
      }
      const sortedCaps = points.map(point => Number(capByTicker.get(point.ticker).value_usd));
      expect(sortedCaps).toEqual([...sortedCaps].sort((a,b) => b-a));
      const table = chart(page).locator('details[data-bubble-table]');
      await table.locator('summary').click();
      await expect(table.getByRole('table')).toBeVisible();
      await expect(table.locator('tbody tr')).toHaveCount(points.length);
    }
  }
});

test('details work with a pointer, touch, keyboard and company links', async ({page}, info) => {
  // These axes allow the dated AGPU cap caveat to be checked independently of
  // whether AGPU has a usable growth base.
  await page.goto('/overview/?x=revenue&y=cash');
  const company = (await stored(page, 'watch-data')).companies.find(c => c.id === 'agpu');
  const group = chart(page).locator('[data-bubble-ticker="AGPU"]');
  await expect(group).toHaveAttribute('tabindex', '0');
  await expect(group).toHaveAttribute('role', 'button');
  const label = chart(page).locator('[data-bubble-label="AGPU"] .bubble-label');
  if (info.project.name === 'mobile') await label.tap();
  else await label.hover();
  const details = chart(page).locator('#bubble-detail');
  await expect(details).toContainText(/Axe Compute/i);
  await expect(details).toContainText(/Provider-reported; share basis unresolved/i);
  await expect(details).toContainText(company.size_observation.as_of);
  await expect(details.getByRole('link').first()).toBeVisible();
  expect(await details.locator('a').evaluateAll(links => links.filter(link => link.href.startsWith('https://')).length)).toBeGreaterThanOrEqual(3);
  await expect(details.locator('a[href="' + company.size_observation.source_url + '"]')).toBeVisible();
  await group.focus();
  await page.keyboard.press('Enter');
  await expect(details).toContainText('AGPU');
  const table = chart(page).locator('details[data-bubble-table]');
  await table.locator('summary').click();
  const other = table.locator('[data-bubble-select]').filter({hasNotText:/AGPU/}).first();
  const ticker = await other.getAttribute('data-bubble-select');
  await other.focus();
  await page.keyboard.press('Enter');
  await expect(details).toContainText(ticker);
  const profile = details.locator('a[href*="/companies/"]');
  await profile.focus();
  await page.keyboard.press('Enter');
  await expect(page).toHaveURL(new RegExp('/companies/' + ticker.toLowerCase() + '/'));
});

test('shareable axis and peer choices survive navigation, reload and invalid pairs', async ({page}) => {
  await page.goto('/overview/?x=return1m&y=return1w');
  await expect(xAxis(page)).toHaveValue('return1m');
  await expect(yAxis(page)).toHaveValue('return1w');
  await expect(chart(page).getByRole('link',{name:'Current 1W and 1M in TradingView'})).toHaveAttribute('href', /markets\//);
  // This exact link was published in V1, where revenue was the implicit X axis.
  await page.goto('/overview/?y=cash');
  await expect(xAxis(page)).toHaveValue('revenue');
  await expect(yAxis(page)).toHaveValue('cash');
  await expect(marks(page)).toHaveCount(9);
  await page.goto('/overview/?peers=crwv,nbis&x=growth&y=cash');
  const axisIds = await supportedAxes(page);
  const before = await plotted(page);
  expect(before.map(point => point.ticker).sort()).toEqual(['CRWV','NBIS']);
  await xAxis(page).selectOption('revenue');
  expect(new URL(page.url()).searchParams.get('peers')).toBe('crwv,nbis');
  await page.reload();
  await expect(xAxis(page)).toHaveValue('revenue');
  await expect(yAxis(page)).toHaveValue('cash');
  await page.locator('#peer-picker summary').click();
  await page.getByRole('checkbox', {name: 'Select NBIS', exact:true}).uncheck();
  expect(new URL(page.url()).searchParams.get('peers')).toBe('crwv');
  const after = await plotted(page);
  // A small selection may be represented by its explicit insufficient-data state.
  if (after.length) {
    expect(after.map(point => point.ticker)).toEqual(['CRWV']);
    expect(after[0].radius).toBeCloseTo(before.find(point => point.ticker === 'CRWV').radius, 4);
  } else {
    await expect(chart(page)).toContainText(/insufficient|select|at least/i);
  }
  for (const query of ['x=removed&y=retired','x=cash&y=cash']) {
    await page.goto('/overview/?' + query);
    const x = await xAxis(page).inputValue(), y = await yAxis(page).inputValue();
    expect(axisIds).toContain(x);
    expect(axisIds).toContain(y);
    expect(x).not.toBe(y);
    await expect(marks(page).first()).toBeVisible();
  }
  await page.goto('/overview/?q=not-a-company');
  await expect(marks(page)).toHaveCount(0);
  await expect(chart(page)).toContainText(/no |0 of 9/i);
});

test('per-company closing dates preserve complete matched horizons and shareable selections', async ({page}) => {
  await page.goto('/overview/?x=return1w&y=return1m');
  const catalog = await stored(page,'bubble-data');
  const closes = chart(page).getByRole('combobox',{name:'Return periods'});
  await expect(closes).toHaveValue('same');
  await closes.selectOption('latest');
  await page.reload();
  await expect(closes).toHaveValue('latest');
  const specs = ['return1w','return1m','return3m'];
  for (const x of specs) {
    for (const y of specs.filter(key => key !== x)) {
      await page.goto('/overview/?returns=latest&x=' + x + '&y=' + y);
      await expect(marks(page)).toHaveCount(9);
      const dates = Object.values(catalog.companies).map(row => row.latest_returns[x].as_of).sort();
      await expect(chart(page).locator('.bubble-period')).toContainText(dates[0] + ' to ' + dates.at(-1));
    }
  }
  await page.goto('/overview/?returns=latest&x=return1m&y=return3m&peers=crwv');
  const detail = chart(page).locator('#bubble-detail');
  const selected = catalog.companies.CRWV.latest_returns;
  for (const key of ['return1m','return3m']) {
    await expect(detail).toContainText(selected[key].prior_as_of);
    await expect(detail.getByRole('link',{name:selected[key].as_of}).first()).toHaveAttribute('href',selected[key].source_url);
  }
  await closes.selectOption('same');
  expect(new URL(page.url()).searchParams.get('peers')).toBe('crwv');
  expect(new URL(page.url()).searchParams.has('returns')).toBe(false);
  await page.goto('/overview/?returns=unknown&x=return1m&y=return1w');
  await expect(closes).toHaveValue('same');
});

test('labels fit the plot and do not collide at narrow mobile through desktop widths', async ({page}) => {
  await page.goto('/overview/');
  for (const width of [320,390,768,1440]) {
    await page.setViewportSize({width, height: 960});
    await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
    const sizes = await chart(page).evaluate(root => {
      const bounds = node => {
        const {left,right,top,bottom} = node.getBoundingClientRect();
        return {left,right,top,bottom};
      };
      return {
        overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
        plot: bounds(root.querySelector('.bubble-plot')),
        labels: [...root.querySelectorAll('.bubble-label')].map(bounds)
      };
    });
    expect(sizes.overflow, 'page overflow at ' + width).toBeLessThanOrEqual(1);
    expect(sizes.labels.length).toBeGreaterThanOrEqual(3);
    for (const [i,a] of sizes.labels.entries()) {
      expect(a.left).toBeGreaterThanOrEqual(sizes.plot.left - 1);
      expect(a.right).toBeLessThanOrEqual(sizes.plot.right + 1);
      expect(a.top).toBeGreaterThanOrEqual(sizes.plot.top - 1);
      expect(a.bottom).toBeLessThanOrEqual(sizes.plot.bottom + 1);
      for (const b of sizes.labels.slice(i + 1)) {
        const dx = Math.min(a.right,b.right) - Math.max(a.left,b.left);
        const dy = Math.min(a.bottom,b.bottom) - Math.max(a.top,b.top);
        expect(Math.min(dx,dy), 'ticker labels overlap at width ' + width).toBeLessThanOrEqual(0.5);
      }
    }
  }
});

test('missing fields, genuine zero and negative growth, and coincident points', async ({page}) => {
  await fixture(page, data => {
    // Use the same complete pair for both companies, preserving public source
    // metadata in the isolated test. The third company has a missing metric.
    const source = data.companies.CRWV;
    for (const ticker of ['CRWV','NBIS']) {
      data.companies[ticker].revenue = {...source.revenue, value: 0};
      data.companies[ticker].growth = {...source.growth, value: -10};
    }
    data.companies.IREN.growth = null;
  });
  await page.goto('/overview/?x=revenue&y=growth&peers=crwv,nbis,iren');
  const points = await plotted(page);
  expect(points.map(p => p.ticker).sort()).toEqual(['CRWV','NBIS']);
  expect(points[0].cx).toBe(points[1].cx);
  expect(points[0].cy).toBe(points[1].cy);
  const zeroX = Number(await chart(page).locator('.bubble-zero[data-axis=x]').getAttribute('x1'));
  const zeroY = Number(await chart(page).locator('.bubble-zero[data-axis=y]').getAttribute('y1'));
  expect(points[0].cx).toBeCloseTo(zeroX, 5);
  expect(points[0].cy).toBeGreaterThan(zeroY);
  expect(await chart(page).locator('.bubble-mark.loss').count()).toBe(0);
  const exclusions = chart(page).locator('#bubble-exclusions');
  await exclusions.locator('summary').click();
  await expect(exclusions.getByRole('listitem').filter({hasText:'IREN'})).toContainText(/growth/i);
  const captions = await chart(page).locator('.bubble-label').evaluateAll(labels => labels.map(el => {
    const {x,y,width,height} = el.getBoundingClientRect();
    return {x,y,width,height};
  }));
  const [a,b] = captions;
  expect(a.x+a.width <= b.x+0.5 || b.x+b.width <= a.x+0.5 ||
         a.y+a.height <= b.y+0.5 || b.y+b.height <= a.y+0.5).toBe(true);
});

test('return colors use the first return axis, including gains, declines and zero', async ({page}) => {
  // Deliberately opposing signs expose an accidental use of the other return axis.
  await fixture(page, catalog => {
    for (const key of ['return1m','return1w']) {
      catalog.metrics[key] = {label:key, unit:'%', kind:'return', definition:'Test-only return'};
    }
    for (const [ticker, month, week] of [['CRWV',10,-5], ['NBIS',-8,6], ['IREN',0,0]]) {
      const row = catalog.companies[ticker];
      row.return1m = {...row.growth, value:month};
      row.return1w = {...row.growth, value:week};
    }
  });
  await page.goto('/overview/?x=return1m&y=return1w&peers=crwv,nbis,iren');
  const tones = async () => Object.fromEntries((await plotted(page)).map(p =>
    [p.ticker, p.gain ? 'gain' : p.loss ? 'loss' : 'flat']));
  expect(await tones()).toEqual({CRWV:'gain', NBIS:'loss', IREN:'flat'});
  await xAxis(page).selectOption('revenue');
  expect(await tones()).toEqual({CRWV:'loss', NBIS:'gain', IREN:'flat'});
});

test('a missing dated cap is excluded even when another historical cap exists', async ({page}) => {
  await fixture(page, data => {
    const axe = data.companies.find(c => c.ticker === 'AGPU');
    axe.size_observation.value_usd = null;
    axe.size_observation.value = null;
    axe.size_observation.status = 'unavailable';
  }, 'watch-data');
  await page.goto('/overview/?peers=agpu&x=revenue&y=cash');
  await expect(marks(page)).toHaveCount(0);
  await expect(chart(page).locator('#bubble-count')).toHaveText('0 of 9 companies plotted');
  const exclusions = chart(page).locator('#bubble-exclusions');
  await exclusions.locator('summary').click();
  await expect(exclusions.getByRole('listitem').filter({hasText:'AGPU'})).toContainText(/market cap/i);
  await expect(page.locator('#overview-comparison [data-company=agpu]')).toHaveCount(1);
});
