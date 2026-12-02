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
  } finally { fs.rmSync(output, {recursive: true, force: true}); }
});
