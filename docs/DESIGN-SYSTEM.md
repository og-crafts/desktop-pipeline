# Desktop design system, extracted from Dispatch

**Now built:** `kit/tokens.json` and `kit/ui/` are the standard. This file says where it came from; values below are Dispatch's.

Source: `og-crafts/dispatch` `origin/main` 944dc02 (2026-11-25), `src/ui/app.css` (1,112 lines) and `src/ui/`.
Each item is marked **keep**, **fix** (carry over, but not as it is) or **Dispatch only**.

## 1. Principles (keep)

1. Local-first and quiet: solid surfaces and hairlines. No glass, glow or gradient in the default look (the 2026-11-18 redesign removed them).
2. One accent per app, taken from its logo. Colour otherwise carries meaning only: good, warn, danger, info.
3. One signature element per app, made from what the app is about. Dispatch has the response "postmark" (status · time · size). Breakwright's fault strip is the same idea.
4. Every colour is a token. A look is a set of token values, so a new look restyles the app without new markup.
5. State is never colour alone: text, shape or an accessible name says it too.
6. Sentence case, weights 400–600, plain warm words. No comparison with other products.

## 2. Tokens

Names below are the contract. Values are the Dispatch look.

| Role | Token | Light | Dark |
|---|---|---|---|
| Window | `--bg` | #f4f4f5 | #0f0f10 |
| Panel | `--surface` | #ffffff | #161617 |
| Popover, dialog | `--surface-solid` | #ffffff | #1c1c1e |
| Field, card | `--field` | #fafafa | #1e1e20 |
| Button, selected tab | `--raised` | #f0f0f1 | #232325 |
| Hover, code | `--sunken` | ink at 4% | ink at 4% |
| Hairline | `--outline` | ink at 10% | ink at 9% |
| Text | `--ink` / `--muted` / `--faint` | #171717 / #525252 / #737373 | #ededed / #a1a1a6 / #85858b |
| Accent mark, focus | `--primary` | #a86500 | #ffb020 |
| Accent fill | `--primary-strong` | #ffb020 | #ffb020 |
| Text on the fill | `--on-primary` | #1c1c1e | #1c1c1e |
| Selected row, halo | `--primary-soft` | amber at 16% | amber at 14% |
| Link | `--link` | #8a5300 | #ffc24d |
| Good | `--good` | #15803d | #4cc38a |
| Warn | `--warn` | #965400 | #e2a336 |
| Danger | `--danger` | #c4262b | #f0686c |
| Info | `--info` | #1d5fa8 | #6aa8f0 |

Each status colour also has a `-soft` fill. Others: `--shadow`, `--ease` `cubic-bezier(.22,1,.36,1)`, `--sans`, `--mono`,
`--cm-*` (code), `--series-1/2` and `--chart-err` (charts).
**Dispatch only:** `--m-*` method colours; the Grove extras `--wash`, `--sel`, `--chip`, `--send-glow`.

**Accent rule (keep):** a bright accent needs three values: a fill with dark text on it, a deeper mark for light surfaces, and a
link colour. Amber as text on white fails, so one value cannot serve all three.

### Contrast, measured for this report

Tested pairs pass. These untested pairs fall below 4.5:1 in the light Dispatch look:

| Pair | Ratio | Where it shows |
|---|---|---|
| `--faint` on `--bg` | 4.31 | status bar text, 12px |
| `--faint` on `--raised` | 4.16 | where faint text sits on raised |
| `--good` on `--good-soft` over a panel | 4.45 | status pills, "pass" boxes |
| `--good` on `--raised` | 4.40 | where good text sits on raised |
| `--primary` on `--bg` / `--field` / `--raised` | 4.22 / 4.44 / 4.07 | allowed for marks and focus (3:1); never for text |

Dark: only `--faint` on `--raised` (4.28). Grove light and dark: none.
`--outline` on a field is 1.23–1.53:1, so a resting field or button edge is below the 3:1 for control outlines.
**Fix:** test every text token on every surface token, and add a stronger `--control-outline`.

## 3. Scales (fix: the rule exists in prose, not in tokens)

| Scale | Found in `app.css` | Standard |
|---|---|---|
| Spacing | 628 px values, 132 off the 4px grid (21%): 83 are 6px, 26 are 2px | 2, 4, 6, 8, 12, 16, 20, 24, 32, 48 as `--s-*` |
| Type | 19 sizes; 11, 12, 12.5 and 13 all do "small" | 11, 12, 13 (controls), 14 (body), 15, 20, 28 as `--t-*` |
| Radius | 13+ px values from 2 to 22, plus pills | 4 tag, 6 row, 8 control, 12 card, 14 panel and dialog, 999 pill as `--r-*` |
| Weight | 400–800 and 650 in the file; later rules lower most | 400, 500, 600 |
| Layer | 2, 3, 5, 10, 20, 25, 30, 60, 1000 | panel, library, top, toast, menu as `--z-*` |
| Breakpoints | 12 different media queries | 760 stacked, 1000 one column, 1500 side by side |

Structure to leave behind: a "Look" section that overrides the older rules above it (`.side`, `.work`, `.toast` and others are
defined 3–4 times), 419 hand-kept global class names, each dark palette written twice. `cssTokens.test.ts` keeps the two copies
equal; a palette generated from one source needs no test.

## 4. Shell (keep)

```
+---------------------------- top ----------------------------+   8px outer padding, 8px gaps
| brand | workspace | environment          update  menu       |
+------+-----------+------------------------------------------+
| rail | library   | tabs: items, plus one tab for pages      |
| 96px | 200-640px | work: request / response split           |
|      | folds     |                                          |
+------+-----------+------------------------------------------+
| console (30vh, when open)                                   |
| status bar, 12px                                            |
+-------------------------------------------------------------+
```

- Window 1280×820, minimum 720×480. Stacks under 760px.
- Panels are separate surfaces with a 14px radius; each has its own stacking layer so menus open over the next panel.
- A section pressed again folds the library. Pages open as one extra tab, so work is one click away.
- Home: workspace name, recent activity, open items, collections, next actions. No greeting.
- Sizes and folds are remembered per device, never synced.

## 5. Components

| Component | File | Verdict |
|---|---|---|
| Split pane: drag, arrow keys, double-click reset, remembered | `SplitPane.tsx` | keep; parametrise the storage key, label and breakpoints |
| Context menu: keyboard, stays on screen, focus returns, portal | `ContextMenu.tsx` | keep as is |
| Row right-click mirrors the row's ⋯ menu by reading the DOM | `rowMenuItems` | fix: one item list as data, drawn twice |
| Menu dismiss: outside, Escape, window blur | `menus.ts` | keep |
| Promise dialogs on native `<dialog>` | `Dialogs.tsx` | keep the idea; fix: the button label and danger tone are guessed by regex from the message |
| Icons: 24 grid, 1.7 stroke, currentColor, hidden from readers | `Icons.tsx` | keep |
| About + changelog from one `changelog.json` | `AboutDialog.tsx` | keep; parametrise |
| Update button and one-time notice | `useUpdates.ts`, `UpdateNotice.tsx`, `updateSchedule.ts` | keep; parametrise name and URL |
| Privacy question, Send feedback, opt-in telemetry | `PrivacyDialogs.tsx`, `telemetry.ts` | keep where the app has telemetry |
| Theme picker with light and dark thumbnails | `SettingsView.tsx`, `.themeCard` | keep |
| Rename in place (F2, double-click), key/value table, code area | `InlineName`, `KVTable`, `CodeArea` | keep |
| Toast with an action, empty states, pills, tiles, charts | `app.css`, `charts.tsx` | keep |
| Home, rail, sidebar | `HomeView`, `Sidebar` | keep the pattern; today's code is tied to collections |

## 6. Behaviour rules (keep)

- `:focus-visible` 2px accent; a field shows a solid 1px ring plus a soft halo. When a look removes a field's border, its container must show focus (Grove missed this).
- A disabled Save that reads "Saved" until something changes. Deletes are undoable.
- A checkbox keeps its size beside wrapped text. Long names ellipsize with the full name on hover. Long values wrap.
- Decision buttons that write something are dead for 500 ms after they appear or move.
- `prefers-reduced-motion` stops pulses, spins and transitions.
- Give a `<select>` inside a `<label>` its own `aria-label`.

## 7. Looks

- `data-theme` = light or dark, or absent for system. `data-look` = a palette, or absent for the default. An unknown saved look falls back to the default.
- The Grove looks cost 84 lines naming `[data-look…]` because radius, density and type were not tokens. With the scales above a look can be mostly values.
- Fonts are bundled. Nothing is fetched from the network. Font licences go in THIRD-PARTY-NOTICES.
