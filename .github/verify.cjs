const assert = require('node:assert/strict');
const { chromium } = require('playwright-core');
(async () => {
  const base='https://raw.githubusercontent.com/joedatacap/aidatacenter2/'+process.env.GITHUB_SHA+'/';
  const viewer='https://htmlpreview.github.io/?'+base;
  const browser=await chromium.launch({executablePath:'/usr/bin/google-chrome'});
  try {
    for (const width of [390,1440]) {
      const page=await browser.newPage({viewport:{width,height:900}});
      for (const id of ['crwv-dalton','lambda-compute-i','agpu-georgia']) {
        await page.goto(viewer+'research/credit/index.html');
        const link=page.locator('[data-credit-index="'+id+'"] h3 a');
        await link.click();
        const row=page.locator('[data-credit-instrument="'+id+'"]');
        await row.waitFor({state:'attached'});
        const response=await page.request.get(base+'api/v1/credit/instruments/'+id+'.json');
        assert(response.ok());
        const r=(await response.json()).data;
        assert.equal((await row.locator('[data-credit-status]').getAttribute('data-credit-status')),r.projection.status);
        const borrower=await row.locator('section[data-credit-term="borrower"] > [data-credit-value]').textContent();
        assert.equal(borrower, r.terms.borrower.value ?? 'Not verified');
        const jsonLink=await row.getByRole('link',{name:'Instrument JSON',exact:true}).evaluate(e=>e.href);
        assert.equal(jsonLink,base+'api/v1/credit/instruments/'+id+'.json');
        assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
        console.log(width,id,r.projection.status,borrower,'matched JSON');
      }
      await page.goto(viewer+'research/credit/index.html');
      await page.locator('#credit-replay').waitFor({state:'attached'});
      const result=await page.request.get(base+'api/v1/credit/replay.json');
      assert.deepEqual((await result.json()).data.steps.map(s=>s.debt_added_usd_m),[0,1200,1200,0]);
      await page.close();
    }
  } finally { await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1});
