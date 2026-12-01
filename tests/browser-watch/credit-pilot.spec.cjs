const {test, expect} = require('./support.cjs');
const fs = require('node:fs');
const {execFileSync} = require('node:child_process');

const stages = ['proposed_usd_m', 'marketed_usd_m', 'committed_usd_m', 'drawn_usd_m', 'seller_claim_usd_m'];
const locations = {
  'crwv-dalton': '/research/crwv/#credit-instruments',
  'lambda-compute-i': '/research/credit/lambda-compute-i/',
  'agpu-georgia': '/research/agpu/#credit-instruments',
};
const money = value => value === null ? 'Not verified'
  : (value < 0 ? '−$' : '$') + Math.abs(value).toLocaleString('en-US', {minimumFractionDigits: 3, maximumFractionDigits: 3}) + 'M';

async function payload(page, path) {
  const response = await page.request.get(path);
  expect(response.ok(), path).toBe(true);
  return (await response.json()).data;
}

test('research discovers the three scoped credit records and exact public JSON', async ({page}) => {
  await page.goto('/research/');
  await page.getByRole('link', {name: 'Instrument credit pilot · CRWV Dalton, Lambda Compute I and AGPU Georgia'}).click();
  expect(new URL(page.url()).pathname).toBe('/research/credit/');
  const pilot = await payload(page, '/api/v1/credit/instruments.json');
  await expect(page.locator('[data-credit-index]')).toHaveCount(pilot.instruments.length);
  for (const record of pilot.instruments) {
    const card = page.locator('[data-credit-index="' + record.id + '"]');
    await expect(card.locator('[data-credit-status]')).toHaveAttribute('data-credit-status', record.projection.status);
    await expect(card.locator('h3 a')).toHaveAttribute('href', locations[record.id]);
    for (const stage of stages) {
      await expect(card.locator('[data-credit-stage="' + stage + '"] strong')).toHaveText(money(record.projection[stage]));
    }
  }
  const companySnapshot = await payload(page, '/api/v1/snapshot.json');
  expect(Object.keys(companySnapshot.companies)).toHaveLength(9);
  expect(companySnapshot.companies).not.toHaveProperty('Lambda');
  await expect(page.locator('[data-credit-json]').first()).toHaveAttribute('href', '/api/v1/credit/instruments.json');
});

test('issuer and private comparable terms, history and pricing match the same sourced projection', async ({page}) => {
  const pilot = await payload(page, '/api/v1/credit/instruments.json');
  for (const record of pilot.instruments) {
    expect(await payload(page, '/api/v1/credit/instruments/' + record.id + '.json')).toEqual(record);
    await page.goto(locations[record.id]);
    const article = page.locator('[data-credit-instrument="' + record.id + '"]');
    await expect(article).toBeVisible();
    await expect(article.locator('[data-credit-status]')).toHaveAttribute('data-credit-status', record.projection.status);
    await expect(article.locator('.cp-history>li')).toHaveCount(record.projection.event_history.length);
    await article.locator('.cp-terms>summary').click();
    for (const [key, term] of Object.entries(record.terms)) {
      const cell = article.locator('.cp-terms [data-credit-term="' + key + '"]');
      await expect(cell.locator('[data-credit-value]')).toHaveText(term.value === null ? 'Not verified' : term.value);
      const evidence = cell.locator('.cp-evidence');
      await evidence.locator('summary').click();
      for (const id of term.source_ids) {
        const source = record.sources[id], citation = evidence.locator('[data-credit-source="' + id + '"]');
        await expect(citation.locator('a')).toHaveAttribute('href', source.url);
        await expect(citation).toContainText(source.published);
        await expect(citation).toContainText(source.locator);
        if (source.excerpt) await expect(citation.locator('blockquote')).toHaveText(source.excerpt);
      }
      await evidence.locator('summary').click();
    }
    await article.locator('.cp-terms>summary').click();
    if (record.pricing_observations?.length) {
      await article.locator('.cp-pricing>summary').click();
      const rows = article.locator('.cp-pricing tbody tr');
      await expect(rows).toHaveCount(record.pricing_observations.length);
      for (let i = 0; i < record.pricing_observations.length; i++) {
        const observation = record.pricing_observations[i], row = rows.nth(i);
        await expect(row.locator('[data-credit-price-kind]')).toHaveAttribute('data-credit-price-kind', observation.kind);
        for (const [column, key] of [[2, 'low'], [3, 'high']]) {
          await expect(row.locator('td').nth(column)).toHaveText(observation[key] === null ? 'Not verified (null)' : String(observation[key]));
        }
      }
    }
    await expect(article.locator('[data-credit-json]')).toHaveAttribute('href', '/api/v1/credit/instruments/' + record.id + '.json');
    const summary = article.locator('.cp-grid .cp-evidence>summary').first();
    await summary.focus();
    await page.keyboard.press('Enter');
    await expect(summary.locator('..')).toHaveAttribute('open', '');
  }
  await page.goto('/research/agpu/');
  const issuer = await payload(page, '/api/v1/companies/AGPU.json');
  await expect(page.locator('.call').first()).toContainText(issuer.report.rating);
  await expect(page.locator('.call').first()).toContainText(issuer.report.thesis);
});

test('actual-source draw replay preserves cumulative postings without adding a second draw', async ({page}) => {
  const replay = await payload(page, '/api/v1/credit/replay.json');
  await page.goto('/research/credit/#credit-replay');
  const region = page.locator('#credit-replay'), rows = region.locator('table tbody tr');
  await expect(rows).toHaveCount(replay.steps.length);
  await expect(region).toContainText('Rows are separate replay states and are not additive');
  for (let i = 0; i < replay.steps.length; i++) {
    const step = replay.steps[i], row = rows.nth(i);
    await expect(row).toContainText(step.label);
    await expect(row).toContainText(step.as_of);
    for (const [column, key] of [[1, 'committed_usd_m'], [2, 'project_gross_cash_inflow_usd_m'], [3, 'debt_added_usd_m'], [4, 'parent_unrestricted_cash_added_usd_m'], [5, 'net_project_cash_usd_m']]) {
      await expect(row.locator('td').nth(column)).toHaveText(money(step[key]));
    }
    await row.locator('.cp-evidence>summary').click();
    for (const id of step.source_ids) await expect(row.locator('[data-credit-source="' + id + '"] a')).toHaveAttribute('href', replay.sources[id].url);
  }
  await expect(region.locator('[data-credit-json]')).toHaveAttribute('href', '/api/v1/credit/replay.json');
});

test('credit pages fit phone and desktop and remain usable in the offline artifact', async ({page}) => {
  for (const width of [320, 390, 768, 1440]) {
    await page.setViewportSize({width, height: 1000});
    for (const route of ['/research/credit/', ...Object.values(locations)]) {
      await page.goto(route);
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth), route + ' at ' + width).toBe(true);
    }
  }
  const requests = [];
  page.on('request', request => requests.push(request.url()));
  await page.context().setOffline(true);
  await page.setContent(fs.readFileSync('work/NCW-Equity-Research.html', 'utf8'));
  await expect(page.locator('article.pane')).toHaveCount(9);
  await expect(page.locator('[data-credit-instrument]')).toHaveCount(3);
  const card = page.locator('[data-credit-index="agpu-georgia"]');
  await expect(card.locator('h3 a')).toHaveAttribute('href', '#agpu-credit-instruments');
  await card.locator('h3 a').click();
  await expect(page.locator('#agpu-credit-instruments')).toBeInViewport();
  await expect(page.locator('#credit-lambda-compute-i')).toHaveCount(1);
  expect(requests).toEqual([]);
});

test('credit links respect a configurable hosted subpath', async ({page}, info) => {
  const segment = 'credit-qa-' + info.project.name;
  const base = '/' + segment + '/', output = 'work/neocloud-watch-site/' + segment;
  try {
    execFileSync('python3', ['scripts/build_neocloud_watch.py', '--base-path', base, '--output', output], {env: {...process.env, PYTHONPATH: process.cwd()}});
    await page.goto(base + 'research/credit/');
    const lambda = page.locator('[data-credit-index="lambda-compute-i"] h3 a');
    await expect(lambda).toHaveAttribute('href', base + 'research/credit/lambda-compute-i/');
    await lambda.click();
    await expect(page.locator('[data-credit-instrument="lambda-compute-i"]')).toBeVisible();
    await expect(page.locator('[data-credit-json]')).toHaveAttribute('href', base + 'api/v1/credit/instruments/lambda-compute-i.json');
    expect((await payload(page, base + 'api/v1/credit/instruments/lambda-compute-i.json')).id).toBe('lambda-compute-i');
    await page.reload();
    await expect(page.locator('[data-credit-instrument="lambda-compute-i"]')).toBeVisible();
  } finally { fs.rmSync(output, {recursive: true, force: true}); }
});
