import { useState } from 'react'
import { AboutDialog, app, device, Shell, ThemePicker, UpdateButton, UpdateNotice, useDialogs, useMenuDismiss, useTheme, useToast, useUpdates } from '../kit/ui'

export function App() {
  useMenuDismiss()
  const [page, setPage] = useState('home'), [about, setAbout] = useState(false)
  const [checks, setChecksState] = useState(() => device.get('updateChecks', true))
  const setChecks = (on: boolean) => { setChecksState(on); device.set('updateChecks', on) }
  const { theme, setTheme } = useTheme(), dialogs = useDialogs(), toast = useToast()
  const updates = useUpdates(checks, setChecks, toast.notify, dialogs.confirm)
  return (
    <>
      <Shell active={page} onPick={setPage} onBrand={() => setPage('home')}
        sections={[{ id: 'home', label: 'Home', icon: 'home' }, { id: 'items', label: 'Items', icon: 'collections', library: <p className="k-muted k-small">Nothing here yet.</p> }, { id: 'settings', label: 'Settings', icon: 'settings' }]}
        top={<><span className="k-grow" /><UpdateButton updates={updates} />
          <details className="k-menu"><summary aria-label="Menu">☰</summary><div className="k-menuList">
            {updates.configured && <button type="button" onClick={() => void updates.checkNow()}>Check for updates…</button>}
            <button type="button" onClick={(e) => { e.currentTarget.closest('details')!.open = false; setAbout(true) }}>About {app().name}</button>
          </div></details></>}
        work={<><UpdateNotice updates={updates} />
          {page === 'home' && <section className="k-page" aria-label="Home"><div><h1>{app().name}</h1><p className="k-muted">{app().tagline}</p></div></section>}
          {page === 'items' && <div className="k-empty"><p>Choose an item.</p></div>}
          {page === 'settings' && <section className="k-page" aria-label="Settings"><h1>Settings</h1><div><h2>Theme</h2><ThemePicker theme={theme} setTheme={setTheme} /></div>
            {updates.configured && <label className="k-row"><input type="checkbox" checked={checks} onChange={(e) => setChecks(e.target.checked)} />Look for new versions</label>}</section>}</>}
        status={<span>{app().name} {app().version}</span>} />
      {about && <AboutDialog onClose={() => setAbout(false)} notify={toast.notify} />}
      {dialogs.node}{toast.node}
    </>
  )
}
