// Drives a desktop app on the Windows PC over the webview's debugging port (tunnelled to CDP below). Playwright from any
// local install: NODE_PATH=<project>/node_modules. Pictures go to OUT. Window-level work goes through run.ps1 (see check.sh).
const { chromium } = require('playwright')
const { execFileSync } = require('child_process')
const fs = require('fs')
const CDP = process.env.CDP || 'http://127.0.0.1:19222', OUT = process.env.OUT || 'out', PC = process.env.PC, DIR = process.env.WDIR
fs.mkdirSync(OUT, { recursive: true })
const results = []
function win(line) {  // runs desk.ps1 in the signed-in desktop session; returns its lines
  const o = execFileSync('ssh', ['-o', 'BatchMode=yes', PC, `powershell -NoProfile -ExecutionPolicy Bypass -File ${DIR}\\tools\\run.ps1 -Op desk -Dir ${DIR} -Line "${line}"`], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] })
  const l = o.split(/\r?\n/).filter(Boolean); if (l.some((x) => x.startsWith('error'))) throw new Error(l.join(' | ')); return l
}
function stop(name) { execFileSync('ssh', ['-o', 'BatchMode=yes', PC, `powershell -NoProfile -ExecutionPolicy Bypass -File ${DIR}\\tools\\run.ps1 -Op stop -Dir ${DIR} -Name ${name}`], { stdio: 'ignore' }) }
async function attach(t = 60000) {
  const end = Date.now() + t
  for (;;) {
    try {
      const b = await chromium.connectOverCDP(CDP, { timeout: 10000 }); const p = b.contexts()[0].pages()[0]
      const errors = []; p.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()) }); p.on('pageerror', (e) => errors.push(String(e)))
      return { b, p, errors }
    } catch (e) { if (Date.now() > end) throw e; await new Promise((r) => setTimeout(r, 1000)) }
  }
}
async function step(name, fn, page) {
  const t = Date.now()
  try { await fn(); results.push(['ok', name]); console.log(`ok    ${name} (${((Date.now() - t) / 1000).toFixed(1)} s)`) }
  catch (e) {
    results.push(['FAIL', name, e.message.split('\n')[0]]); console.log(`FAIL  ${name}: ${e.message.split('\n').slice(0, 3).join(' ')}`)
    if (page) await page.screenshot({ path: `${OUT}/fail-${name.replace(/\W+/g, '-')}.png` }).catch(() => {})
  }
}
const shot = (p, n) => p.screenshot({ path: `${OUT}/${n}.png` })
function frame(name, n) { win(`-Op shot -Name ${name} -Out ${DIR}\\${n}.png`); execFileSync('scp', ['-q', `${PC}:${DIR.replace(/\\/g, '/')}/${n}.png`, `${OUT}/${n}.png`]) }
function summary() { const bad = results.filter((r) => r[0] !== 'ok'); console.log(`\n${results.length - bad.length} of ${results.length} steps passed`); return bad.length ? 1 : 0 }
module.exports = { win, stop, attach, step, shot, frame, summary, OUT }
