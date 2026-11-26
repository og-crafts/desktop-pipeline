// Breakwright on Windows: the kit shell plus the main journey (open a project, run a test, check it with faults).
// The demo shop is copied to WDIR\shop with node_modules joined to a folder that has @playwright/test, and the app is
// started with PLAYWRIGHT_BROWSERS_PATH (check.sh does both). Run through check.sh.
const { win, stop, attach, step, shot, frame, summary } = require('../lib.cjs')
const EXE = process.env.EXE, SHOP = process.env.SHOP, ENV = process.env.APP_ENV || '', NAME = process.env.PROC || 'breakwright'
const launch = () => win(`-Op launch -Exe ${EXE}` + (ENV ? ` -Env ${ENV}` : ''))
const btn = (p, n, o = {}) => p.getByRole('button', { name: n, ...o })
// The theme radios sit under their labels (as people click them), so click the label, not the input.
const pick = async (p, t) => { await p.locator('summary[aria-label=Menu]').click(); await p.locator('.k-segmented label').filter({ hasText: new RegExp(`^${t}$`) }).click(); await p.keyboard.press('Escape') }
const val = (p) => p.locator('.k-resizer').getAttribute('aria-valuenow').then(Number)

;(async () => {
  let { b, p, errors } = await attach(); p.setDefaultTimeout(20000)
  await step('starts on the local helper, token not shown', async () => {
    await p.getByLabel('Project folder').waitFor({ timeout: 60000 })
    const u = new URL(p.url()); if (u.hostname !== '127.0.0.1' || p.url().includes('#')) throw new Error(p.url())
    await shot(p, 'bw-01-home'); frame(NAME, 'bw-01-frame')
  }, p)
  await step('the page gets no native commands', async () => {
    for (const c of ['update_check', 'open_url', 'plugin:opener|open_url']) {
      const r = await p.evaluate((c) => { const i = window.__TAURI_INTERNALS__; if (!i) return 'none'; return i.invoke(c, { url: 'https://example.com' }).then(() => 'RAN', () => 'refused') }, c)
      if (r === 'RAN') throw new Error(c + ' ran')
    }
  }, p)
  await step('one copy only after a second launch', async () => {
    launch(); const i = win(`-Op info -Name ${NAME}`).find((l) => l.startsWith('pid')); console.log('      ' + i)
    if (!/processes 1 /.test(i)) throw new Error('more than one copy: ' + i)
  }, p)
  await step('open the demo shop, list its tests', async () => {
    await p.getByLabel('Project folder').fill(SHOP); await btn(p, 'Open folder').click()
    await btn(p, 'add a mug (weak)').click(); await p.getByRole('heading', { name: 'add a mug (weak)' }).waitFor(); await shot(p, 'bw-02-tests')
  }, p)
  await step('run a test', async () => {
    await btn(p, 'Trust and allow running').click(); await btn(p, 'Run', { exact: true }).click()
    await p.getByText(/Passed in/).waitFor({ timeout: 120000 }); await shot(p, 'bw-03-passed')
  }, p)
  await step('check it with faults (the signature strip)', async () => {
    await btn(p, 'Check with faults').click(); await p.getByRole('heading', { name: /faults caught by a check/ }).waitFor({ timeout: 240000 })
    await shot(p, 'bw-04-faults'); frame(NAME, 'bw-04-frame')
  }, p)
  await step('library divider: keys, Home, double-click', async () => {
    const r = p.locator('.k-resizer'); const a = await val(p); await r.focus(); await p.keyboard.press('ArrowRight')
    if ((await val(p)) !== Math.min(640, a + 16)) throw new Error(`ArrowRight ${a} -> ${await val(p)}`)
    await p.keyboard.press('Home'); if ((await val(p)) !== 200) throw new Error('Home ' + (await val(p)))
    await r.dblclick(); if ((await val(p)) !== 300) throw new Error('double-click ' + (await val(p)))
  }, p)
  await step('library divider: mouse drag', async () => {
    const box = await p.locator('.k-resizer').boundingBox(); const x = box.x + box.width / 2, y = box.y + box.height / 2
    await p.mouse.move(x, y); await p.mouse.down(); await p.mouse.move(x + 60, y, { steps: 6 }); await p.mouse.up()
    const v = await val(p); if (Math.abs(v - 360) > 4) throw new Error('drag to ' + v); console.log('      dragged to ' + v)
  }, p)
  await step('section pressed again folds the library', async () => {
    const cur = p.locator('.k-rail button[aria-current=page]'); await cur.click()
    if (await p.locator('.k-library').count()) throw new Error('did not fold'); await cur.click(); await p.locator('.k-library').waitFor()
  }, p)
  await step('menu: Escape returns focus, outside click closes', async () => {
    const m = p.locator('details.k-menu').first(), open = () => m.evaluate((d) => d.open)
    await p.locator('summary[aria-label=Menu]').click(); if (!(await open())) throw new Error('did not open')
    await p.keyboard.press('Escape'); if (await open()) throw new Error('Escape left it open')
    if ((await p.evaluate(() => document.activeElement?.getAttribute('aria-label'))) !== 'Menu') throw new Error('focus not back on the menu button')
    await p.locator('summary[aria-label=Menu]').click(); await p.mouse.click(900, 700); if (await open()) throw new Error('outside click left it open')
  }, p)
  for (const t of ['Light', 'Dark', 'Follow the system']) {
    await step(`theme: ${t}`, async () => {
      await pick(p, t); await p.waitForTimeout(300)
      const th = await p.evaluate(() => document.documentElement.dataset.theme || 'system'); const want = { Light: 'light', Dark: 'dark' }[t] || 'system'
      if (th !== want) throw new Error(`data-theme ${th}, wanted ${want}`)
      await shot(p, `bw-05-${t.split(' ')[0].toLowerCase()}`)
    }, p)
  }
  await step('About: focus on Close, Escape closes', async () => {
    await p.locator('summary[aria-label=Menu]').click(); await btn(p, 'About Breakwright').click(); await p.locator('dialog[open]').waitFor(); await p.waitForTimeout(300)
    if ((await p.evaluate(() => document.activeElement?.textContent)) !== 'Close') throw new Error('focus not on Close')
    await shot(p, 'bw-06-about'); await p.keyboard.press('Escape'); if (await p.locator('dialog[open]').count()) throw new Error('Escape left it open')
  }, p)
  await step('720 x 480 window', async () => {
    win(`-Op size -Name ${NAME} -Width 720 -Height 480`); await p.waitForTimeout(800)
    const o = await p.evaluate(() => ({ w: innerWidth, h: innerHeight, sw: document.documentElement.scrollWidth })); console.log('      ' + JSON.stringify(o))
    await shot(p, 'bw-07-small'); frame(NAME, 'bw-07-small-frame'); if (o.sw > o.w + 1) throw new Error('sideways scroll')
    win(`-Op size -Name ${NAME} -Width 1280 -Height 820`); await p.waitForTimeout(500)
  }, p)
  await step('after a restart: theme and library width remembered', async () => {
    await pick(p, 'Dark')
    const w = await val(p).catch(() => null)
    await b.close(); stop(NAME); launch(); ({ b, p, errors } = await attach()); p.setDefaultTimeout(20000)
    await p.getByLabel('Project folder').waitFor({ timeout: 60000 })
    const th = await p.evaluate(() => document.documentElement.dataset.theme); if (th !== 'dark') throw new Error('theme ' + th)
    const w2 = await val(p).catch(() => null); console.log(`      library width ${w} -> ${w2}`); if (w2 !== null && w !== w2) throw new Error('width not kept')
    await shot(p, 'bw-08-restart')
  }, p)
  // The "no native commands" step makes the page try them; the content policy refusing those is expected, not an error.
  const real = errors.filter((e) => !/ipc\.localhost\/(update_check|open_url|plugin)/.test(e))
  console.log('console errors: ' + (real.length ? real.slice(0, 5).join(' | ') : 'none') + (errors.length - real.length ? ` (${errors.length - real.length} expected refusals)` : ''))
  await b.close(); stop(NAME); process.exit(summary())
})().catch((e) => { console.error(e); process.exit(2) })
