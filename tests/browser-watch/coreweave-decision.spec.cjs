const {test, expect} = require('./support.cjs');
const fs = require('node:fs');
const {execFileSync} = require('node:child_process');

const endpoint = '/api/v1/companies/CRWV/decision-bridge.json';
const format = (value, kind) => {
  if (value === null || value === undefined) return 'Not established';
  if (kind === 'percent') return value.toFixed(2) + '%';
  if (kind === 'points') return value === 0 ? '0 pp' : (value > 0 ? '+' : '') + value.toFixed(2) + ' pp';
  if (kind === 'shares') return value.toLocaleString('en-US', {maximumFractionDigits: 2}) + 'M';
  return (value < 0 ? '−$' : '$') + Math.abs(value).toLocaleString('en-US', {minimumFractionDigits: kind === 'price' ? 2 : 0, maximumFractionDigits: 2}) + (kind === 'price' ? '' : 'M');
};
const movements = {
  actual_incremental_unrestricted_cash_usd_m: 'money', actual_incremental_restricted_cash_usd_m: 'money',
  actual_incremental_debt_usd_m: 'money', modeled_new_debt_delta_usd_m: 'money', modeled_equity_delta_usd_m: 'money',
  modeled_new_shares_delta_m: 'shares', modeled_dilution_delta_pct: 'points', modeled_value_per_share_delta: 'price',
};
const funding = {
  funding_gap: 'money', gross_equity: 'money', issuance_fees: 'money', new_debt: 'money',
  scheduled_principal_repayment: 'money', modeled_new_facility_amortization: 'money', total_principal_repayment: 'money',
  cash_interest: 'money', new_shares: 'shares', post_financing_shares: 'shares', dilution_pct: 'percent',
  financing_dilution_pct: 'percent', target_debt: 'money', target_cash: 'money', value_per_share: 'price', return_pct: 'percent',
};

async function payload(page, route = endpoint) {
  const response = await page.request.get(route);
  expect(response.ok(), route).toBe(true);
  return (await response.json()).data;
}

async function comparisonJSON(page) {
  return JSON.parse(await page.locator('#cdb-comparison-json').textContent());
}

async function enterComparison(page, date, price) {
  await page.locator('#cdb-comparison-date').fill(date);
  await page.locator('#cdb-comparison-price').fill(String(price));
}

test('CoreWeave opens with the sourced change and distinct holder/new-money decision', async ({page}, info) => {
  const decision = await payload(page), company = await payload(page, '/api/v1/companies/CRWV.json');
  expect(company.decision_bridge).toEqual(decision);
  expect(decision.reference.price).toBeNull();
  await page.goto('/research/crwv/');
  const opening = page.locator('[data-decision-opening]');
  await expect(opening).toBeVisible();
  await expect(opening.locator('[data-decision-change]')).toHaveText(decision.change_summary || decision.call.summary);
  await expect(opening).toContainText(decision.review_date);
  await expect(opening).toContainText(decision.cutoff);
  for (const [key, action] of [['holder', decision.holder], ['new-money', decision.new_money]]) {
    const card = opening.locator('[data-decision-action="' + key + '"]');
    await expect(card.locator('h3')).toHaveText(action.label);
    await expect(card.locator('strong')).toHaveText(action.assessment);
    if (info.project.name === 'mobile') await expect(card).toBeInViewport({ratio: 1});
  }
  if (info.project.name === 'mobile') await expect(opening.locator('[data-decision-change]')).toBeInViewport({ratio: 1});
  for (const record of decision.instruments) {
    const link = opening.locator('.cdb-change-links a[href="#crwv-decision-instrument-' + record.id + '"]');
    await expect(link).toHaveText(record.name);
  }
  await expect(opening.locator('[data-decision-prior]')).toContainText(decision.prior_call.as_of);
  await expect(opening.locator('[data-decision-prior]')).toContainText(decision.prior_call.rating);
  await opening.locator('details>summary').focus();
  await page.keyboard.press('Enter');
  await expect(opening.locator('details')).toHaveAttribute('open', '');
  await expect(opening).toContainText(decision.call.strongest_objection);
  await expect(opening).toContainText(decision.prior_call.content_sha256);
  await expect(page.locator('.cdb-prior-boundary')).toContainText(company.underwriting.cutoff);
});

test('every evidence row retains its legal scope, source metadata and cash/model reconciliation', async ({page}) => {
  const decision = await payload(page);
  await page.goto('/research/crwv/#crwv-decision-evidence');
  await expect(page.locator('[data-decision-instrument]')).toHaveCount(decision.instruments.length);
  for (const record of decision.instruments) {
    const row = page.locator('[data-decision-instrument="' + record.id + '"]');
    await expect(row.locator('[data-decision-status]')).toHaveAttribute('data-decision-status', record.status);
    await expect(row).toContainText(record.period);
    await expect(row).toContainText(record.amount_basis);
    await expect(row).toContainText(format(record.amount_usd_m, 'money'));
    await expect(row.locator('[data-decision-effect]')).toBeVisible();
    await row.locator('.cdb-movements>summary').click();
    for (const [key, kind] of Object.entries(movements)) {
      await expect(row.locator('[data-decision-movement="' + key + '"] td').nth(1)).toHaveText(format(record.movements[key], kind));
    }
    await row.locator('.cdb-sources>summary').click();
    for (const id of record.source_ids) {
      const source = record.source_register[id], citation = row.locator('[data-decision-source="' + id + '"]');
      await expect(citation.locator('a')).toHaveAttribute('href', source.url);
      await expect(citation).toContainText(source.published || source.publication_date);
      await expect(citation).toContainText(source.locator || source.section);
    }
  }
});

test('before-after values, triggers and reproducible prior match the public bridge', async ({page}) => {
  const decision = await payload(page);
  await page.goto('/research/crwv/#crwv-decision-funding');
  await page.locator('.cdb-funding-extra>summary').click();
  for (const [key, kind] of Object.entries(funding)) {
    const row = page.locator('[data-decision-funding="' + key + '"]');
    await expect(row.locator('.cdb-before')).toHaveText(format(decision.funding.base[key], kind));
    await expect(row.locator('.cdb-after')).toHaveText(format(decision.funding.after_evidenced_events[key], kind));
    await expect(row.locator('.cdb-delta')).toHaveText(format(decision.funding.delta[key], kind === 'percent' ? 'points' : kind));
  }
  await expect(page.locator('[data-decision-trigger]')).toHaveCount(decision.triggers.length);
  for (const trigger of decision.triggers) {
    const card = page.locator('[data-decision-trigger="' + trigger.id + '"]');
    await expect(card).toContainText(trigger.threshold);
    await expect(card).toContainText(trigger.status);
    await card.locator('.cdb-sources>summary').click();
    for (const id of trigger.source_ids) {
      await expect(card.locator('[data-decision-source="' + id + '"] a')).toHaveAttribute('href', decision.sources[id].url);
    }
  }
  await expect(page.locator('[data-decision-json]')).toHaveAttribute('href', endpoint);
  const reference = decision.prior_call;
  expect(reference.reproducible).toBe(true);
  const archived = JSON.parse(fs.readFileSync(reference.source_path, 'utf8'));
  expect(archived.version_id).toBe(reference.version_id);
});

test('decision is usable at phone widths and inside the offline nine-company research file', async ({page}) => {
  for (const width of [320, 390, 768, 1440]) {
    await page.setViewportSize({width, height: 1000});
    await page.goto('/research/crwv/');
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth), 'CRWV at ' + width).toBe(true);
  }
  const requests = [];
  page.on('request', request => requests.push(request.url()));
  await page.context().setOffline(true);
  await page.setContent(fs.readFileSync('work/NCW-Equity-Research.html', 'utf8'));
  await expect(page.locator('article.pane')).toHaveCount(9);
  await expect(page.locator('[data-decision-bridge]')).toHaveCount(1);
  await page.locator('.cdb-nav a[href="#crwv-decision-evidence"]').click();
  await expect(page.locator('#crwv-decision-evidence h2')).toBeInViewport();
  await expect(page.locator('.cdb')).toContainText('Hosted JSON: ' + endpoint);
  await expect(page.locator('.cdb [data-decision-json]')).toHaveCount(0);
  await expect(page.locator('[data-price-comparison]')).toHaveAttribute('data-comparison-ready', 'true');
  await enterComparison(page, '2026-11-26', '37.38');
  expect((await comparisonJSON(page)).comparison.meets_price_hurdle).toBe(true);
  expect(requests).toEqual([]);
});

test('decision JSON and source links survive a hosted subpath and direct refresh', async ({page}, info) => {
  const segment = 'coreweave-qa-' + info.project.name, base = '/' + segment + '/', output = 'work/neocloud-watch-site/' + segment;
  try {
    execFileSync('python3', ['scripts/build_neocloud_watch.py', '--base-path', base, '--output', output], {env: {...process.env, PYTHONPATH: process.cwd()}});
    await page.goto(base + 'research/crwv/');
    await expect(page.locator('[data-decision-json]')).toHaveAttribute('href', base + endpoint.slice(1));
    expect((await payload(page, base + endpoint.slice(1))).ticker).toBe('CRWV');
    await page.reload();
    await expect(page.locator('[data-decision-opening]')).toBeVisible();
    await expect(page.locator('.cdb-nav a').last()).toHaveAttribute('href', base + 'research/');
    await expect(page.locator('script[src$="coreweave-price-comparison.js"]')).toHaveAttribute('src', base + 'research/coreweave-price-comparison.js');
    await expect(page.locator('[data-price-comparison]')).toHaveAttribute('data-comparison-ready', 'true');
    await enterComparison(page, '2026-11-26', '37.38');
    expect((await comparisonJSON(page)).comparison.meets_price_hurdle).toBe(true);
  } finally { fs.rmSync(output, {recursive: true, force: true}); }
});

test('original reference and independently dated local comparison stay separate at the exact cent hurdle', async ({page}) => {
  const decision = await payload(page), seed = decision.price_comparison;
  await page.goto('/research/crwv/');
  await page.locator('[data-decision-opening] a[href="#crwv-price-comparison"]').click();
  const component = page.locator('#crwv-price-comparison');
  await expect(component).toHaveAttribute('data-comparison-ready', 'true');
  await expect(component.locator('[data-original-reference-date]')).toHaveText('2026-11-25');
  await expect(component.locator('[data-original-reference-price]')).toHaveText('$42.57');
  await expect(component.locator('[data-original-reference-return]')).toHaveText('+14.17%');
  await expect(component.locator('[data-original-reference-source]')).toHaveAttribute('href', seed.original.source_url);
  await expect(component.locator('[data-comparison-cent-threshold]')).toHaveText('$37.38');
  expect(await comparisonJSON(page)).toEqual(seed);
  const url = page.url();
  await page.waitForLoadState('networkidle');
  const requests = [];
  page.on('request', request => requests.push(request.url()));
  await enterComparison(page, '2026-11-26', seed.max_whole_cent_price_usd.toFixed(2));
  await component.getByRole('button', {name: 'Compare price', exact: true}).click();
  let result = await comparisonJSON(page);
  expect(result.original).toEqual(seed.original);
  expect(result.original.price_usd).toBeNull();
  expect(result.comparison).toMatchObject({basis: 'reader_entered', date: '2026-11-26', price_usd: 37.38, meets_price_hurdle: true});
  expect(result.comparison.return_pct).toBeCloseTo(100 * (seed.base_value_usd / 37.38 - 1), 10);
  await expect(component.locator('form #cdb-comparison-result')).toContainText('2026-11-26');
  await expect(component.locator('[data-comparison-upside]')).toHaveText('+' + result.comparison.return_pct.toFixed(2) + '%');
  await expect(component.locator('#cdb-comparison-result')).toContainText('Price hurdle met (inclusive)');
  await page.locator('#cdb-comparison-price').fill('37.39');
  result = await comparisonJSON(page);
  expect(result.comparison.meets_price_hurdle).toBe(false);
  await expect(component.locator('#cdb-comparison-result')).toContainText('Price hurdle not met');
  await page.locator('#cdb-comparison-price').fill('1000000000');
  expect((await comparisonJSON(page)).comparison.price_usd).toBe(1000000000);
  expect(requests).toEqual([]);
  expect(page.url()).toBe(url);
  expect(await payload(page)).toEqual(decision);
});

test('missing, invalid and future observations immediately clear stale local outputs', async ({page}) => {
  const seed = (await payload(page)).price_comparison;
  await page.goto('/research/crwv/');
  await expect(page.locator('[data-price-comparison]')).toHaveAttribute('data-comparison-ready', 'true');
  await enterComparison(page, '2026-11-26', '37.38');
  expect((await comparisonJSON(page)).comparison.meets_price_hurdle).toBe(true);
  for (const price of ['0', '-1', 'Infinity', 'NaN', '37.385']) {
    await page.locator('#cdb-comparison-price').fill(price);
    expect((await comparisonJSON(page)).comparison).toEqual(seed.comparison);
    await expect(page.locator('#cdb-comparison-price')).toHaveAttribute('aria-invalid', 'true');
  }
  await enterComparison(page, seed.original.date, '37.38');
  expect((await comparisonJSON(page)).comparison).toEqual(seed.comparison);
  await expect(page.locator('#cdb-comparison-error')).toContainText('later than');
  const future = new Date(Date.now() + 86400000).toISOString().slice(0, 10);
  await enterComparison(page, future, '37.38');
  expect((await comparisonJSON(page)).comparison).toEqual(seed.comparison);
  await expect(page.locator('#cdb-comparison-error')).toContainText('today in UTC');
  await enterComparison(page, '2026-11-26', '37.38');
  await page.locator('#cdb-comparison-date').fill('');
  expect((await comparisonJSON(page)).comparison).toEqual(seed.comparison);
  await expect(page.locator('[data-original-reference-return]')).toHaveText('+14.17%');
  await page.getByRole('button', {name: 'Clear', exact: true}).click();
  expect(await comparisonJSON(page)).toEqual(seed);
  await expect(page.locator('#cdb-comparison-date')).toHaveValue('');
  await expect(page.locator('#cdb-comparison-price')).toHaveValue('');
});

test('production CSP permits the external calculator without inline execution or data submission', async ({page}) => {
  const headers = fs.readFileSync('work/neocloud-watch-site/_headers', 'utf8');
  const policy = headers.match(/Content-Security-Policy:\s*([^\r\n]+)/i)[1];
  expect(policy).not.toMatch(/script-src[^;]*unsafe-inline/);
  await page.addInitScript(() => {
    window.comparisonCspErrors = [];
    document.addEventListener('securitypolicyviolation', event => window.comparisonCspErrors.push(event.effectiveDirective));
  });
  await page.route('**/research/crwv/', async route => {
    const response = await route.fetch();
    await route.fulfill({response, headers: {...response.headers(), 'content-security-policy': policy}});
  });
  await page.goto('/research/crwv/');
  await expect(page.locator('[data-price-comparison]')).toHaveAttribute('data-comparison-ready', 'true');
  await expect(page.locator('script:not([src])')).toHaveCount(0);
  await enterComparison(page, '2026-11-26', '37.38');
  await page.getByRole('button', {name: 'Compare price', exact: true}).click();
  expect((await comparisonJSON(page)).comparison.meets_price_hurdle).toBe(true);
  expect(await page.evaluate(() => window.comparisonCspErrors)).toEqual([]);
});

test('pending models preserve the original call and mismatched human quotes are withheld', async ({page}) => {
  const script = [
    'import json',
    'from copy import deepcopy',
    'from neocloud.coreweave_decision_pages import CSS, price_comparison',
    'from neocloud.underwriting import load_underwriting',
    "data=json.load(open('work/neocloud-watch-site/api/v1/companies/CRWV/decision-bridge.json'))['data']",
    "model=load_underwriting('CRWV')",
    "ref={**model['reference'],'source_url':model['sources'][model['reference']['source']]['url']}",
    'variants={}',
    "for key in ('date','source','corrected','pending'):",
    '    item=deepcopy(data)',
    '    human=deepcopy(ref)',
    "    if key=='date':human['as_of']='2026-11-26'",
    "    if key=='source':human['source_url']='https://example.com/different-source'",
    "    if key=='corrected':human['price']+=0.01",
    "    if key=='pending':",
    "        for field in ('base_value_usd','threshold_usd','max_whole_cent_price_usd'):item['price_comparison'][field]=None",
    "    variants[key]='<style>'+CSS+'</style>'+price_comparison(item,human)",
    'print(json.dumps(variants))',
  ].join('\n');
  const variants = JSON.parse(execFileSync('python3', ['-c', script], {env: {...process.env, PYTHONPATH: process.cwd()}}).toString());
  const js = fs.readFileSync('neocloud/static/coreweave-price-comparison.js', 'utf8');
  for (const key of ['date', 'source', 'corrected']) {
    await page.setContent(variants[key]);
    await expect(page.locator('[data-original-reference-price]')).toHaveCount(0);
    await expect(page.locator('[data-original-reference-date]')).toHaveText('2026-11-25');
    await expect(page.locator('[data-original-reference-return]')).toHaveText('+14.17%');
  }
  await page.setContent(variants.pending + '<script>' + js + '</script>');
  await expect(page.locator('[data-price-comparison]')).toHaveAttribute('data-comparison-ready', 'true');
  await enterComparison(page, '2026-11-26', '37.38');
  const result = await comparisonJSON(page);
  expect(result.comparison).toMatchObject({date: '2026-11-26', price_usd: 37.38, return_pct: null, meets_price_hurdle: null});
  await expect(page.locator('#cdb-comparison-result')).toContainText('not established');
  await expect(page.locator('[data-original-reference-return]')).toHaveText('+14.17%');
});
