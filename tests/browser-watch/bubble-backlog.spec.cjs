const {test, expect} = require('./support.cjs');

test('issuer backlog stays separate and the RPO comparison follows selected peers', async ({page}) => {
  await page.goto('/overview/');
  const note = page.locator('#bubble-backlog');
  await note.locator('summary').click();
  await expect(note).toContainText('$132.5B');
  await expect(note).toContainText('$132.3B');
  await expect(note).toContainText('6 of 9');
  await expect(note.getByRole('link', {name:/CoreWeave release/})).toHaveAttribute('href', /sec\.gov\/Archives\/.+coreweave3q26earningspress/);

  await page.goto('/overview/?peers=iren,apld');
  await note.locator('summary').click();
  await expect(note).toContainText('1 of 2');
  await expect(note).not.toContainText('CoreWeave');
  await note.getByRole('link', {name:'Plot revenue versus RPO'}).click();
  await expect(page.locator('#bubble-x')).toHaveValue('revenue');
  await expect(page.locator('#bubble-y')).toHaveValue('rpo');
  await expect(page.locator('#bubble-count')).toHaveText('1 of 9 companies plotted');
  await expect(page).toHaveURL(/peers=iren(?:%2C|,)apld/i);
});
