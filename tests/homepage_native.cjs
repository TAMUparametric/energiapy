// Verify that the compact graphs are the native exports, including their patterns.
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const path = require('node:path');
const {pathToFileURL, fileURLToPath} = require('node:url');
const {chromium} = require('playwright');
const url = pathToFileURL(path.resolve(process.argv[2], 'index.html')).href;

async function inspect(browser, mobile) {
  const page = await browser.newPage({
    viewport: {width: mobile ? 390 : 1280, height: 844},
    hasTouch: mobile, colorScheme: mobile ? 'dark' : 'light', offline: true,
  });
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  page.setDefaultTimeout(5000);
  await page.goto(url);
  const examples = page.locator('.ep-app');
  assert.equal(await examples.count(), 5);
  assert.equal(await examples.locator('iframe[src]').count(), 0);
  for (const article of await examples.all()) {
    const name = await article.getAttribute('data-plot');
    const plot = article.locator('.ep-result-figure');
    const svg = await plot.evaluate(img => img.src);
    const button = article.locator('.ep-inspect');
    const toggle = () => mobile ? button.tap() : button.click();
    await toggle();
    const view = article.frameLocator('iframe');
    const image = await view.locator('img:visible').getAttribute('src');
    assert.deepEqual(readFileSync(fileURLToPath(svg)), Buffer.from(image.split(',')[1], 'base64'), name);
    assert.equal(await button.getAttribute('aria-expanded'), 'true');
    assert.equal(await plot.isVisible(), false);
    assert.equal(await article.locator('.ep-app-copy h4').isVisible(), false);
    if (name === 'hydrogen_regions') {
      const inputs = view.locator('.map input');
      const result = view.locator('output');
      await inputs.first().fill('2');
      await inputs.last().fill('17.999');
      assert.equal(await result.textContent(), 'Outside plotted regions');
      await inputs.last().fill('18');
      assert.equal(await result.textContent(), 'Region 2');
      await inputs.first().fill('1.425');
      await inputs.last().fill('12.825');
      assert.equal(await result.textContent(), 'Region 1 · Region 2');
    } else {
      const coordinate = view.locator('section select');
      const before = await view.locator('tbody').innerText();
      await coordinate.selectOption({index: name === 'storage_inventory' ? 6 : 1});
      assert.notEqual(await view.locator('tbody').innerText(), before, name);
    }
    await view.getByRole('button', {name: 'Full precision'}).click();
    assert.ok(await view.locator('body').evaluate(body => body.scrollWidth <= innerWidth), name);
    assert.ok(await article.evaluate(row => row.scrollWidth <= row.clientWidth + 1), name);
    await toggle();
    assert.equal(await button.getAttribute('aria-expanded'), 'false');
    assert.ok(await plot.isVisible());
    assert.ok(await article.locator('.ep-readout').isVisible());
  }
  assert.deepEqual(errors, []);
  await page.close();
}

(async () => {
  const browser = await chromium.launch();
  try {
    await inspect(browser, false);
    await inspect(browser, true);
    console.log('All five native plots match the inline SVGs and work offline on desktop and mobile.');
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
