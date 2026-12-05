/* Real MySQL UI review after scripts.member1_acceptance, on its own sandbox. */
const { chromium } = require('playwright');
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const args = process.argv.slice(2);
const option = (name, fallback) => args.includes(name) ? args[args.indexOf(name) + 1] : fallback;
const base = option('--base-url', 'http://127.0.0.1:18035');
const evidence = option('--evidence');
if (!evidence) throw new Error('Provide --evidence with a successful fresh collector directory');
const collector = JSON.parse(fs.readFileSync(path.join(evidence, 'report.json'), 'utf8'));
assert.equal(collector.machine_checks_passed, true);
const output = option('--output', 'test-results/integration-mysql-browser');
fs.mkdirSync(output, { recursive: true });

(async () => {
  const browser = await chromium.launch({ channel: 'msedge', headless: true });
  const page = await browser.newPage({ viewport: { width: 1440, height: 1050 }, reducedMotion: 'reduce' });
  const errors = [], checks = [], uiRuns = [];
  page.on('pageerror', e => errors.push(e.message));
  const get = async endpoint => {
    const response = await page.request.get(base + endpoint);
    assert.equal(response.status(), 200, endpoint);
    return response.json();
  };
  const wait = (selector, value) => page.waitForFunction(([s, v]) => document.querySelector(s)?.textContent.includes(v), [selector, value]);
  const snapshot = async () => ({
    students: await get('/api/students?limit=500'), payments: await get('/api/payments?limit=500'),
    total: (await get('/api/overview')).total_amount,
  });
  try {
    await page.goto(base);
    await wait('#health', 'sẵn sàng');
    const before = await snapshot();
    assert.equal(before.students.length, 49);
    assert.equal(before.payments.length, 54);
    assert.equal(before.total, '16312345.00');
    for (const file of ['/static/icons.svg', '/static/LUCIDE-LICENSE.txt', '/static/app.js']) {
      assert.equal((await page.request.get(base + file)).status(), 200);
    }
    const cases = [
      ['KT1-KT2', collector.cases['KT1-KT2'].run_id, '10000', 17],
      ['KT3', collector.cases.KT3.run_ids[1], '10000', 17],
      ['KT4a', collector.cases.KT4a.run_id, '12345', 17],
      ['KT4b', collector.cases.KT4b.run_id, '12345', 18],
      ['KT4c', collector.cases.KT4c.run_id, '12345', 17],
      ['KT4d', collector.cases['KT4d-version-only'].run_id, '12345', 17],
    ];
    for (const [name, id, amount, rejected] of cases) {
      await page.evaluate(id => localStorage.setItem('etlSelectedRunId', id), id);
      await page.goto(base + '/#results');
      await page.reload();
      await wait('#lineage-state', '120');
      assert.equal(await page.locator('#detail-title').getAttribute('title'), id);
      assert.equal(await page.locator('#run-rejected').innerText(), String(rejected));
      await page.locator('#lineage-search').fill('PAY001');
      await wait('#lineage-target', amount);
      if (name === 'KT4b') {
        await wait('#lineage-raw', '99999');
        await wait('#lineage-outcome', 'Xung đột');
      }
      if (name === 'KT1-KT2' || name === 'KT4b') await page.screenshot({ path: path.join(output, name + '.png'), fullPage: true });
      checks.push(`${name}: UI uses correct historical run, PAY001 snapshot and rejection count`);
    }
    for (const [name, step] of [['D1-05-rollback', 'Nạp dữ liệu'], ['D1-05-source-unavailable', 'Đọc nguồn']]) {
      const id = collector.cases[name].run_id;
      await page.evaluate(id => localStorage.setItem('etlSelectedRunId', id), id);
      await page.reload();
      await wait('#run-error-title', step);
      assert.equal(await page.locator('#lineage-search').isDisabled(), true);
      await page.locator('#tab-files').click();
      await wait('#artifact-links', 'chưa sẵn sàng');
      checks.push(`${name}: correct failed step and inaccessible artifacts on real MySQL history`);
    }
    await page.locator('[data-view-link="overview"]').click();
    await page.locator('#csv-file').setInputFiles(path.join(evidence, 'students-kt4.csv'));
    await page.locator('#upload-form button').click();
    await wait('#csv-state', '60');
    for (let i = 0; i < 2; i++) {
      await page.locator('[data-view-link="overview"]').click();
      await page.waitForFunction(() => !document.querySelector('#run-button').disabled);
      const old = await page.locator('#detail-title').getAttribute('title');
      await page.locator('#run-button').click();
      await page.waitForFunction(id => document.querySelector('#detail-title').title !== id, old);
      await wait('#lineage-state', '120');
      const id = await page.locator('#detail-title').getAttribute('title');
      const run = await get('/api/runs/' + id);
      assert.deepEqual(run.stats.actions, { unchanged: 103, rejected: 2 });
      uiRuns.push(id);
    }
    assert.deepEqual(await snapshot(), before);
    const [snap1, snap2] = await Promise.all(uiRuns.map(id => get(`/api/runs/${id}/artifacts/load/target_snapshot.json`)));
    assert.deepEqual(snap1, snap2);
    await page.setViewportSize({ width: 390, height: 950 });
    for (const view of ['overview', 'results', 'target']) {
      await page.locator(`[data-view-link="${view}"]`).click();
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
    }
    await page.locator('[data-view-link="overview"]').click();
    await page.screenshot({ path: path.join(output, 'mobile.png'), fullPage: true });
    assert.deepEqual(errors, []);
    checks.push('Two actual UI reruns: 103 unchanged/2 rejected; full snapshot and 49/54/16312345 unchanged; mobile/no JS errors');
    fs.writeFileSync(path.join(output, 'checks.json'), JSON.stringify({ passed: true, executor: 'Codex delegated technical review', base, backend: 'MySQL 8.4.13 via Docker runtime wheel', uiRuns, reviewed: cases.map(([name, run_id]) => ({ name, run_id })), checks, errors }, null, 2));
    console.log(`PASS MySQL browser: ${checks.length} groups; ${output}/checks.json`);
  } catch (error) {
    await page.screenshot({ path: path.join(output, 'failure.png'), fullPage: true });
    console.error({ checks, uiRuns, errors });
    throw error;
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
