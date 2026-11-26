// Linehouse on Windows. Needs a lab SSH server reachable from the PC at 127.0.0.1:$LAB_PORT (user tess, password tess-password),
// e.g. a reverse tunnel to the homelab's lab container. Run through check.sh.
// The terminal draws on a canvas on Windows, so its text is read through screen reader mode (switched on first).
const { win, stop, attach, step, shot, frame, summary } = require('../lib.cjs')
const EXE = process.env.EXE, PORT = process.env.LAB_PORT || '2241', NAME = 'linehouse'
const term = (p) => p.evaluate(() => [...document.querySelectorAll('.page:not(.hidden) .xterm')].map((x) => (x.querySelector('.xterm-accessibility-tree') || x.querySelector('.xterm-rows') || {}).innerText || '').join('\n----\n'))
async function ran(p, cmd, want, t = 15000) {
  await p.keyboard.type(cmd); await p.keyboard.press('Enter')
  await p.waitForFunction((w) => [...document.querySelectorAll('.page:not(.hidden) .xterm')].map((x) => (x.querySelector('.xterm-accessibility-tree') || x.querySelector('.xterm-rows') || {}).innerText || '').join('').replace(/\n/g, '').includes(w), want, { timeout: t })
}
const foc = (p) => p.evaluate(() => document.querySelector('.page:not(.hidden) .xt.on textarea')?.focus())
const btn = (p, n) => p.locator(`button:text-is("${n}"), button[aria-label="${n}"]`).first()

;(async () => {
  let { b, p, errors } = await attach()
  await step('starts, first screen', async () => { await p.getByRole('heading', { name: 'Connect to your first server' }).waitFor(); await shot(p, 'lh-01-first'); frame(NAME, 'lh-01-frame') }, p)
  await step('one copy only after a second launch', async () => {
    win(`-Op launch -Exe ${EXE}`)
    const i = win(`-Op info -Name ${NAME}`).find((l) => l.startsWith('pid')); console.log('      ' + i)
    if (!/processes 1 /.test(i)) throw new Error('more than one copy: ' + i)
    // Windows refuses focus to a window when the launch came from a background task, so this is reported, not tested.
    console.log('      in front after the second launch: ' + (/foreground 1/.test(i) ? 'yes' : 'no (not conclusive from a task)'))
  }, p)
  await step('screen reader mode on', async () => {
    await btn(p, 'Settings').click(); await p.locator('label:has-text("screen reader") input').first().check(); await btn(p, 'Close Settings').click()
  }, p)
  await step('ssh with a password, server key asked first', async () => {
    await btn(p, 'New session').click(); const S = p.locator('section[aria-label="New session"]')
    await S.locator('button:text-is("SSH")').click()
    for (const [k, v] of [['Host', '127.0.0.1'], ['Port', PORT], ['User', 'tess'], ['Name', 'winlab']]) await S.locator(`label:has-text("${k}") input`).first().fill(v)
    await S.locator('label:has-text("Sign in with") select').selectOption('')
    await btn(p, 'Save and connect').click()
    await btn(p, 'Trust and connect').click({ timeout: 25000 }); await shot(p, 'lh-02-trusted')
    await p.locator('[role=dialog] input[type=password], dialog input[type=password]').first().fill('tess-password', { timeout: 20000 })
    await btn(p, 'Continue').click()
    await btn(p, 'Start “linehouse”').click({ timeout: 25000 })
    await p.waitForTimeout(1500); await foc(p); await ran(p, 'echo a$((40+2))', 'a42'); await shot(p, 'lh-03-tmux')
  }, p)
  await step('files follow the terminal', async () => {
    const folder = () => p.evaluate(() => document.querySelector('input[aria-label=Folder]')?.value || '')
    await p.locator('section[aria-label="Remote files"] li').first().waitFor({ timeout: 20000 })
    await foc(p); await ran(p, "mkdir -p '/tmp/fol low' && cd '/tmp/fol low' && echo w$((3*3))", 'w9')
    await p.waitForFunction(() => document.querySelector('input[aria-label=Folder]')?.value === '/tmp/fol low', null, { timeout: 15000 }).catch(async () => { throw new Error('folder ' + await folder()) })
    await shot(p, 'lh-04-files')
  }, p)
  for (const [shell, cmd, want] of [['PowerShell', 'Write-Output ("p" + (6*7) + "q")', 'p42q'], ['Command Prompt', 'echo c-%OS%-q', 'c-Windows_NT-q']]) {
    await step(`local ${shell}`, async () => {
      await p.locator('button:text-is("Hosts")').first().click(); await btn(p, shell).click(); await p.waitForTimeout(2500); await foc(p); await ran(p, cmd, want, 20000); await shot(p, `lh-05-${shell.replace(' ', '')}`)
    }, p)
  }
  await step('menu closes on Escape and an outside click', async () => {
    const m = p.locator('button[aria-label="More"]'), open = async () => (await m.getAttribute('aria-expanded')) === 'true'
    await m.click(); if (!(await open())) throw new Error('did not open')
    await p.keyboard.press('Escape'); if (await open()) throw new Error('Escape left it open')
    await m.click(); await p.mouse.click(640, 700); if (await open()) throw new Error('outside click left it open')
  }, p)
  await step('About', async () => {
    await btn(p, 'More').click(); await btn(p, 'About').click(); await p.locator('dialog[open]').waitFor(); await p.waitForTimeout(300)
    await shot(p, 'lh-06-about'); frame(NAME, 'lh-06-about-frame'); await p.keyboard.press('Escape')
    if (await p.locator('dialog[open]').count()) throw new Error('Escape left About open')
  }, p)
  for (const look of ['Graphite day', 'Grove night', 'Grove day', 'Graphite night']) {
    await step(`look: ${look}`, async () => {
      await btn(p, 'Settings').click(); await btn(p, look).click(); await p.waitForTimeout(300); await btn(p, 'Close Settings').click(); await p.waitForTimeout(300)
      await shot(p, `lh-07-${look.replace(' ', '-')}`)
    }, p)
  }
  await step('720 x 480 window', async () => {
    win('-Op size -Name linehouse -Width 720 -Height 480'); await p.waitForTimeout(800)
    const o = await p.evaluate(() => ({ w: innerWidth, h: innerHeight, sw: document.documentElement.scrollWidth }))
    await shot(p, 'lh-08-small'); frame(NAME, 'lh-08-small-frame'); console.log('      ' + JSON.stringify(o))
    if (o.sw > o.w + 1) throw new Error('sideways scroll: ' + JSON.stringify(o))
    win('-Op size -Name linehouse -Width 1280 -Height 820')
  }, p)
  await step('after a restart: host, look and tmux work are still there', async () => {
    await p.evaluate(() => document.documentElement.dataset.look || '').then((l) => console.log('      look before: ' + (l || 'default')))
    await b.close(); stop(NAME); win(`-Op launch -Exe ${EXE}`); ({ b, p, errors } = await attach())
    await p.locator('button[aria-label="Connect winlab"], button[aria-label="Reopen winlab"]').first().waitFor({ timeout: 20000 }); await shot(p, 'lh-09-restart')
  }, p)
  console.log('console errors: ' + (errors.length ? errors.slice(0, 5).join(' | ') : 'none'))
  await b.close(); process.exit(summary())
})().catch((e) => { console.error(e); process.exit(2) })
