/* Requires Playwright via NODE_PATH; see docs/verification.md. Uses real APIs. */
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { execFileSync } = require('node:child_process');

const args = process.argv.slice(2);
const option = (key, fallback) => args.includes(key) ? args[args.indexOf(key) + 1] : fallback;
const fixture = JSON.parse(fs.readFileSync(option('--state', 'test-results/browser-fixture.json'), 'utf8'));
const output = option('--output', 'test-results/integration-browser');
const python = option('--python', path.resolve('.venv/Scripts/python.exe'));
fs.mkdirSync(output, { recursive: true });

(async () => {
  const browser = await chromium.launch({ channel: 'msedge', headless: true });
  const context = await browser.newContext({ viewport: { width: 1440, height: 1050 }, reducedMotion: 'reduce', acceptDownloads: true });
  const page = await context.newPage();
  const errors = [], external = [], checks = [], runs = {};
  context.on('page', p => p.on('pageerror', e => errors.push(e.message)));
  page.on('pageerror', e => errors.push(e.message));
  await context.route('**/*', route => {
    if (!route.request().url().startsWith(fixture.url + '/')) {
      external.push(route.request().url());
      return route.abort();
    }
    return route.continue();
  });
  const wait = async (p, selector, value) => p.waitForFunction(([s, v]) => document.querySelector(s)?.textContent.includes(v), [selector, value]);
  const json = async endpoint => {
    const response = await page.request.get(fixture.url + endpoint);
    assert.equal(response.status(), 200, endpoint);
    return response.json();
  };
  const upload = async (p, file = 'data/samples/students.csv') => {
    await p.locator('[data-view-link="overview"]').click();
    await p.locator('#csv-file').setInputFiles(file);
    assert.equal(await p.locator('#run-button').isDisabled(), true);
    await p.locator('#upload-form button').click();
    await wait(p, '#csv-state', '60');
    await p.waitForFunction(() => !document.querySelector('#run-button').disabled);
  };
  const start = async p => {
    const previous = await p.locator('#detail-title').getAttribute('title');
    await p.locator('[data-view-link="overview"]').click();
    await p.waitForFunction(() => !document.querySelector('#run-button').disabled);
    await p.locator('#run-button').click();
    await p.waitForFunction(old => document.querySelector('#detail-title').title && document.querySelector('#detail-title').title !== old, previous);
    return p.locator('#detail-title').getAttribute('title');
  };
  const complete = async id => {
    await wait(page, '#lineage-state', '120');
    const run = await json(`/api/runs/${id}`);
    assert.equal(run.status, 'completed');
    assert.equal(run.artifacts_ready, true);
    assert.equal(run.stats.rejected, 17);
    return run;
  };
  const flag = name => path.join(fixture.work, name);
  const removeFlag = name => { if (fs.existsSync(flag(name))) fs.unlinkSync(flag(name)); };
  let sourceRenamed = false;
  const renameSource = restore => {
    execFileSync(python, ['-c',
      'import sqlite3,sys; c=sqlite3.connect(sys.argv[1]); c.execute(sys.argv[2]); c.commit(); c.close()',
      fixture.source_db, restore ? 'ALTER TABLE browser_unavailable RENAME TO payments_source' : 'ALTER TABLE payments_source RENAME TO browser_unavailable']);
    sourceRenamed = !restore;
  };
  try {
    await page.goto(fixture.url);
    await wait(page, '#health', 'sẵn sàng');
    assert.equal(await page.locator('#student-count').innerText(), '0');
    assert.equal(await page.locator('#run-button').isDisabled(), true);
    await page.locator('#csv-file').setInputFiles({ name: 'bad.csv', mimeType: 'text/csv', buffer: Buffer.from('code\n1\n') });
    await page.locator('#upload-form button').click();
    await page.waitForSelector('#notice.error');
    assert.equal(await page.locator('#run-button').isDisabled(), true);
    checks.push('Empty state and invalid CSV: actual API error, start remains disabled');

    await upload(page);
    await page.locator('#preview-payments').click();
    await wait(page, '#source-payment-info', '60');
    runs.first = await start(page);
    const first = await complete(runs.first);
    assert.deepEqual(first.stats.actions, { inserted: 103, rejected: 2 });
    const snapshot1 = await json(`/api/runs/${runs.first}/artifacts/load/target_snapshot.json`);
    assert.equal((await json(`/api/runs/${runs.first}/actions`)).length, 105);
    assert.equal((await json(`/api/runs/${runs.first}/rejections`)).length, 17);
    assert.equal((await json(`/api/runs/${runs.first}/artifacts`)).length, 8);
    await page.locator('#lineage-search').fill('PAY001');
    await wait(page, '#lineage-target', '10000');
    assert.ok((await page.locator('#lineage-raw').innerText()).includes(' sv001 '));
    await page.locator('#lineage-search').fill('SV002');
    await page.locator('#lineage-record').selectOption({ index: 1 });
    await wait(page, '#lineage-raw', 'sv002');
    assert.ok((await page.locator('#lineage-state').innerText()).includes('120'));
    await page.screenshot({ path: path.join(output, 'lineage.png'), fullPage: true });
    checks.push('KT1/KT2: real raw/clean/snapshot, duplicate lineage, 120 input/17 rejected/105 actions/8 files');

    runs.second = await start(page);
    const second = await complete(runs.second);
    assert.deepEqual(second.stats.actions, { unchanged: 103, rejected: 2 });
    assert.deepEqual(await json(`/api/runs/${runs.second}/artifacts/load/target_snapshot.json`), snapshot1);
    await page.reload();
    await wait(page, '#lineage-state', '120');
    assert.equal(await page.locator('#detail-title').getAttribute('title'), runs.second);
    await page.locator('#history-search').fill(runs.first);
    await page.locator('#history button').click();
    await wait(page, '#lineage-state', '120');
    assert.equal(await page.locator('#detail-title').getAttribute('title'), runs.first);
    await page.locator('#history-search').fill('');
    await page.locator('#tab-files').click();
    const downloaded = page.waitForEvent('download');
    await page.locator(`a[href$="/load/target_snapshot.json"]`).click();
    const download = await downloaded;
    await download.saveAs(path.join(output, 'downloaded-snapshot.json'));
    assert.deepEqual(JSON.parse(fs.readFileSync(path.join(output, 'downloaded-snapshot.json'), 'utf8')), snapshot1);
    await page.locator('#tab-files').focus();
    await page.keyboard.press('Home');
    assert.equal(await page.locator('#tab-lineage').getAttribute('aria-selected'), 'true');
    checks.push('KT3: second UI run unchanged; refresh/run switching; native snapshot download; keyboard tabs');

    const secondTab = await context.newPage();
    await secondTab.goto(fixture.url);
    await wait(secondTab, '#health', 'sẵn sàng');
    await secondTab.locator('[data-view-link="overview"]').click();
    fs.writeFileSync(flag('hold-extract'), 'hold');
    try {
      runs.concurrent = await start(page);
      assert.equal(await page.locator('#run-button').isDisabled(), true);
      if (await secondTab.locator('#run-button').isEnabled()) {
        await secondTab.locator('#run-button').click();
        await wait(secondTab, '#notice-message', 'Đang có');
      }
      const uploadId = await secondTab.evaluate(() => localStorage.getItem('etlUploadId'));
      const conflict = await secondTab.request.post(fixture.url + '/api/runs', { data: { upload_id: uploadId } });
      assert.equal(conflict.status(), 409);
      assert.equal((await json('/api/runs')).filter(r => ['queued', 'running'].includes(r.status)).length, 1);
      checks.push('Two real tabs: double start disabled/busy handled; competing POST 409; only one active run');
    } finally { removeFlag('hold-extract'); }
    await complete(runs.concurrent);
    await secondTab.close();

    fs.writeFileSync(flag('fail-actions'), 'fail');
    try {
      runs.exportWarning = await start(page);
      await wait(page, '#run-error-title', 'Dữ liệu đã nạp');
      await wait(page, '#run-error-message', 'đã commit');
      const run = await json(`/api/runs/${runs.exportWarning}`);
      assert.equal(run.status, 'completed');
      assert.equal(run.artifacts_ready, false);
      assert.equal((await json(`/api/runs/${runs.exportWarning}/actions`)).length, 105);
      await page.locator('#tab-actions').click();
      await wait(page, '#actions', 'SV001');
      await page.locator('#tab-files').click();
      assert.equal(await page.locator('#artifact-links a').count(), 0);
      await wait(page, '#artifact-links', 'sau khi commit');
      assert.equal((await page.request.get(`${fixture.url}/api/runs/${runs.exportWarning}/artifacts`)).status(), 409);
      assert.equal((await json('/api/overview')).total_amount, '16310000.00');
      await page.screenshot({ path: path.join(output, 'export-warning.png'), fullPage: true });
      checks.push('Post-commit disk fault: real completed warning, DB audit retained, artifacts blocked, total preserved');
    } finally { removeFlag('fail-actions'); }

    renameSource(false);
    try {
      runs.sourceFailure = await start(page);
      await wait(page, '#run-error-title', 'Đọc nguồn');
      await wait(page, '#detail-status', 'Thất bại');
      assert.equal(await page.locator('#lineage-search').isDisabled(), true);
      await page.locator('#tab-files').click();
      await wait(page, '#artifact-links', 'chưa sẵn sàng');
      assert.equal((await page.request.get(`${fixture.url}/api/runs/${runs.sourceFailure}/artifacts/summary.json`)).status(), 409);
      await page.screenshot({ path: path.join(output, 'source-error.png'), fullPage: true });
      checks.push('Real source table failure: correct error step, old lineage cleared, partial artifacts inaccessible');
    } finally { renameSource(true); }
    runs.recovery = await start(page);
    await complete(runs.recovery);
    assert.deepEqual(await json(`/api/runs/${runs.recovery}/artifacts/load/target_snapshot.json`), snapshot1);
    checks.push('Next run succeeds after both faults; full business snapshot unchanged');

    await page.locator('[data-view-link="target"]').click();
    await page.locator('#student-search').fill('SV001');
    await page.locator('#search-form button').click();
    await page.waitForFunction(() => document.querySelectorAll('#payments tbody tr').length === 2);
    assert.equal(await page.locator('#students tbody tr').count(), 1);
    for (const width of [1440, 768, 390]) {
      await page.setViewportSize({ width, height: 1050 });
      for (const view of ['overview', 'results', 'target']) {
        await page.locator(`[data-view-link="${view}"]`).click();
        assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true, `${width}/${view}`);
        if (width !== 768 && view === 'overview') await page.screenshot({ path: path.join(output, `${width}-overview.png`), fullPage: true });
      }
    }
    assert.deepEqual(errors, []);
    assert.deepEqual(external, []);
    checks.push('Target search, 1440/768/390px with no document overflow; no JS errors/external requests');
    fs.writeFileSync(path.join(output, 'checks.json'), JSON.stringify({ passed: true, executor: 'Codex acting across three review roles; not personal signatures', backend: fixture.backend, runs, checks, errors, external }, null, 2));
    console.log(`PASS browser acceptance: ${checks.length} groups; ${output}/checks.json`);
  } catch (error) {
    await page.screenshot({ path: path.join(output, 'failure.png'), fullPage: true });
    console.error({ checks, runs, errors });
    throw error;
  } finally {
    removeFlag('hold-extract'); removeFlag('fail-actions');
    if (sourceRenamed) renameSource(true);
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
