// Run against a Sphinx build, with the network disabled.
const assert = require('node:assert/strict');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright');
const url = pathToFileURL(path.resolve(process.argv[2], 'index.html')).href;

async function check(browser, mobile) {
  const page = await browser.newPage({
    viewport: {width: mobile ? 390 : 1280, height: 844},
    colorScheme: mobile ? 'dark' : 'light',
    hasTouch: mobile,
    offline: true,
  });
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  await page.goto(url);
  const plot = name => page.locator(`[data-plot="${name}"]`);
  const read = name => plot(name).locator('.ep-readout').innerText();
  const choose = async (name, label) => {
    const button = plot(name).getByRole('button', {name: label, exact: true});
    if (mobile) await button.tap();
    else await button.click();
  };
  assert.equal(await page.locator('.ep-readout:visible').count(), 5);
  assert.equal(await page.locator('#ep-applications').getByText(/generated natively in Energia/).count(), 1);
  assert.equal(await page.locator('.ep-app').evaluateAll(rows =>
    rows.every(row => row.scrollWidth <= row.clientWidth + 1)), true);

  const storage = plot('storage_inventory');
  await choose('storage_inventory', '5');
  assert.match(await read('storage_inventory'), /Inventory\s+0\.000\s+0\.000/);
  await storage.getByRole('button', {name: '5'}).press('ArrowRight');
  assert.match(await read('storage_inventory'), /Inventory\s+0\.000\s+3\.000/);

  await choose('industrial_dispatch', '1');
  assert.match(await read('industrial_dispatch'), /Grid\s+0\.000\s+4\.667/);
  assert.doesNotMatch(await read('industrial_dispatch'), /-0\.000/);
  assert.equal(await plot('industrial_dispatch').locator('.ep-selection').count(), 6);
  await choose('regional_shipments', 'Rail only');
  assert.match(await read('regional_shipments'), /Total sent\s+39\.362\s+0\.000/);
  await choose('regional_shipments', 'Rail + grid');
  assert.match(await read('regional_shipments'), /Total sent\s+10\.948\s+551\.773/);

  const hydrogen = plot('hydrogen_regions');
  await choose('hydrogen_regions', 'Solar limit');
  assert.match(await read('hydrogen_regions'), /Solar at capacity/);
  await hydrogen.locator('#ep-water-slider').press('End');
  await hydrogen.locator('#ep-demand-slider').press('ArrowRight');
  assert.match(await read('hydrogen_regions'), /Wind generation\s+0\.053 MWh/);
  await choose('hydrogen_regions', 'Solar + wind');
  assert.match(await read('hydrogen_regions'), /72,485\.54 CU/);
  await hydrogen.locator('#ep-water').fill('17.999');
  assert.match(await read('hydrogen_regions'), /Insufficient water/);
  assert.match(await read('hydrogen_regions'), /Minimum cost\s+—/);
  await hydrogen.locator('#ep-water-slider').press('ArrowRight');
  assert.match(await read('hydrogen_regions'), /Wind generation\s+30\.263 MWh/);

  // Hit the saved 0.75 t, 9 t point in the plotted area on both screen sizes.
  const map = hydrogen.locator('.ep-plot');
  await map.scrollIntoViewIfNeeded();
  const {width, height} = await map.boundingBox();
  const position = {x: width * 0.199, y: height * 0.755};
  if (mobile) await map.tap({position});
  else await map.hover({position});
  assert.match(await read('hydrogen_regions'), /Solar generation\s+39\.474 MWh/);
  await choose('mobility_frontier', '73.14%');
  assert.match(await read('mobility_frontier'), /Annual cost\s+160\.334 billion USD/);
  assert.match(await read('mobility_frontier'), /Cost above baseline\s+59\.349 billion USD/);
  await page.emulateMedia({media: 'print'});
  assert.equal(await page.locator('.ep-plot-controls:visible').count(), 0);
  assert.equal(await page.locator('.ep-result-figure:visible').count(), 5);
  assert.deepEqual(errors, []);
  await page.close();
}

(async () => {
  const browser = await chromium.launch();
  try {
    await check(browser, false);
    await check(browser, true);
    const page = await browser.newPage({javaScriptEnabled: false, offline: true});
    await page.goto(url);
    assert.equal(await page.locator('.ep-plot-controls:visible').count(), 0);
    assert.equal(await page.locator('.ep-result-figure:visible').count(), 5);
    await page.locator('.ep-result-figure').evaluateAll(images =>
      Promise.all(images.map(image => { image.loading = 'eager'; return image.decode(); })));
    console.log('Passed all five inline plots, keyboard, touch, print and static images.');
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
