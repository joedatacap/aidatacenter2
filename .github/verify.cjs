const assert = require("node:assert/strict");
const { mkdir } = require("node:fs/promises");
const { chromium } = require("playwright-core");

async function verify() {
  const base = "https://raw.githubusercontent.com/joedatacap/aidatacenter2/" + process.env.GITHUB_SHA + "/";
  const issuer = "https://htmlpreview.github.io/?" + base + "research/crwv/index.html";
  const api = base + "api/v1/companies/CRWV/decision-bridge.json";
  const browser = await chromium.launch({executablePath: "/usr/bin/google-chrome"});
  try {
    await mkdir("screenshots", {recursive:true});
    for (const [label, width, height] of [["desktop",1440,1000],["mobile",390,844]]) {
      const page = await browser.newPage({viewport:{width,height}});
      await page.goto(issuer);
      const panel = page.locator('[data-decision-bridge="CRWV"]');
      await panel.waitFor();
      const link = await panel.locator("[data-decision-json]").evaluate(element => element.href);
      assert.equal(link, api);
      const response = await page.request.get(link);
      assert(response.ok());
      const {data, edition} = await response.json();
      const pkg = await page.request.get(base + "api/v1/companies/CRWV.json");
      assert.deepEqual(data, (await pkg.json()).data.decision_bridge);
      assert.equal(edition, data.review_date);
      assert.equal(data.funding.delta.value_per_share, 0);
      assert.equal(data.funding.delta.new_shares, 0);
      const target = data.funding.after_evidenced_events.value_per_share;
      assert((await panel.innerText()).includes("$" + target.toFixed(2)));
      for (const row of data.instruments) {
        const item = panel.locator('[data-decision-instrument="'+row.id+'"]');
        assert((await item.innerText()).includes(row.name));
        assert(await item.locator("a").count() > 0);
      }
      assert(await page.evaluate(()=> document.documentElement.scrollWidth <= window.innerWidth));
      const comparison = page.locator("#crwv-price-comparison");
      const snapshot = async () => JSON.parse(await comparison.locator("#cdb-comparison-json").textContent());
      const spec = data.price_comparison;
      assert.deepEqual(await snapshot(), spec);
      assert.equal(spec.original.date, "2026-11-25");
      assert.equal(spec.max_whole_cent_price_usd, 37.38);
      await comparison.locator("#cdb-comparison-date").fill("2026-12-01");
      for (const [entered, qualifies] of [["37.38", true], ["37.39", false]]) {
        await comparison.locator("#cdb-comparison-price").fill(entered);
        const submit = comparison.locator('button[type="submit"]');
        if (await submit.count()) await submit.click();
        const readout = await snapshot();
        assert.deepEqual(readout.original, spec.original);
        assert.equal(readout.comparison.date, "2026-12-01");
        assert.equal(readout.comparison.price_usd, Number(entered));
        assert.equal(readout.comparison.meets_price_hurdle, qualifies);
        const exactReturn = 100 * (spec.base_value_usd / Number(entered) - 1);
        assert(Math.abs(readout.comparison.return_pct - exactReturn) < 1e-8);
        assert((await comparison.locator("#cdb-comparison-result").innerText()).includes(exactReturn.toFixed(2)));
      }
      assert(await page.evaluate(()=> document.documentElement.scrollWidth <= window.innerWidth));
      await comparison.scrollIntoViewIfNeeded();
      await page.screenshot({path:"screenshots/"+label+".png"});
      console.log(label, "matched issuer decisions, financing records and target to public JSON", edition);
      await page.close();
    }
  } finally { await browser.close(); }
}
verify().catch(e=>{console.error(e);process.exitCode=1;});
