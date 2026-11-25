"""One accent colour in, a whole checked palette out. Every text colour is tested on every surface."""
import json, re
from pathlib import Path
KIT = Path(__file__).resolve().parent.parent / "kit"
TEXT = ("ink", "muted", "faint", "danger", "good", "warn", "info", "link")
SURFACES = ("bg", "surface", "surface-solid", "field", "raised")

def parse(c):
    c = c.strip()
    if c.startswith("#"):
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", c): raise ValueError(f"colour must be #rrggbb: {c}")
        return [int(c[i:i + 2], 16) for i in (1, 3, 5)] + [1.0]
    if not c.startswith("rgba("): raise ValueError(f"colour must be #rrggbb: {c}")
    v = [float(x) for x in re.findall(r"[\d.]+", c)]
    return v if len(v) == 4 else v + [1.0]
def over(c, under): return [c[i] * c[3] + under[i] * (1 - c[3]) for i in range(3)] + [1.0]
def lum(c):
    s = [(x / 255) / 12.92 if x / 255 <= .03928 else ((x / 255 + .055) / 1.055) ** 2.4 for x in c[:3]]
    return .2126 * s[0] + .7152 * s[1] + .0722 * s[2]
def ratio(a, b):
    h, l = sorted((lum(a), lum(b)), reverse=True); return (h + .05) / (l + .05)
def hexed(c): return "#" + "".join(f"{round(x):02x}" for x in c[:3])
def mix(c, to, n): return [c[i] + (to - c[i]) * n for i in range(3)] + [1.0]

def accent(fill, p, dark):
    """Fill, the text on it, a mark (3:1), a link (4.5:1, also on a selected row)."""
    if not str(fill).startswith('#'): raise ValueError(f'accent must be #rrggbb: {fill}')
    f = parse(fill); to = 255 if dark else 0
    soft = f"rgba({round(f[0])}, {round(f[1])}, {round(f[2])}, {'.14' if dark else '.16'})"
    def until(need, backs):
        for i in range(101):
            c = mix(f, to, i / 100)
            if all(ratio(parse(hexed(c)), b) >= need for b in backs): return hexed(c)
        return hexed(mix(f, to, 1))
    flat = [parse(p[s]) for s in SURFACES]
    on = max(("#1c1c1e", "#ffffff"), key=lambda c: ratio(parse(c), f))
    return {"primary": until(3.05, flat), "primary-strong": hexed(f), "on-primary": on, "primary-soft": soft,
            "link": until(4.55, flat + [over(parse(soft), b) for b in flat])}

def pick(accent_of, mode): return accent_of[mode] if isinstance(accent_of, dict) else accent_of
def palettes(app, look=None):
    """The base look, or a named one on top of it. app.json: `tokens` are the app's own colours, `looks` other palettes."""
    t = json.loads((KIT / "tokens.json").read_text()); l = app.get("looks", {}).get(look, {}) if look else {}; out = {}
    for m in ("light", "dark"):
        p = {**t[m], **app.get("tokens", {}).get(m, {}), **l.get(m, {})}
        out[m] = {**p, **accent(pick(l.get("accent", app["accent"]), m), p, m == "dark")}
    return out, {**t["scales"], **l.get("scales", {})}

def contrast(app):
    """Problems as text; empty means every pair passes."""
    if not re.fullmatch(r"[a-z-]*", "".join(app.get("looks", {}))): raise ValueError("look names: lower case letters and dashes")
    kit = json.loads((KIT / "tokens.json").read_text()); modes = {"light", "dark"}
    for where in ("tokens", *app.get("looks", {})):
        d = app.get("tokens", {}) if where == "tokens" else app["looks"][where]
        for m in modes & set(d):
            own = set(app.get("tokens", {}).get(m, {}))
            for k in d[m]:
                if where == "tokens" and k in kit[m]: raise ValueError(f"tokens: --{k} belongs to the kit; only a look may change it")
                if where != "tokens" and k not in kit[m] and k not in own: raise ValueError(f"look {where}: unknown token --{k}")
        if where != "tokens" and (x := set(d.get("scales", {})) - set(kit["scales"])): raise ValueError(f"look {where}: unknown scale {sorted(x)}")
    if set(app.get("tokens", {}).get("light", {})) != set(app.get("tokens", {}).get("dark", {})): raise ValueError("tokens: light and dark must have the same names")
    return [f"{f'{look}, ' if look else ''}{x}" for look in (None, *app.get("looks", {})) for x in _contrast(palettes(app, look)[0], app)]

def _contrast(pal, app):
    out = []
    text, surfaces = TEXT + tuple(app.get("textTokens", ())), SURFACES + tuple(app.get("surfaceTokens", ()))
    for mode, p in pal.items():
        flat = {s: parse(p[s]) for s in surfaces}
        for fg in text:
            for s, b in flat.items():
                r = ratio(parse(p[fg]), b)
                if r < 4.5: out.append(f"{mode}: --{fg} on --{s} is {r:.2f}, needs 4.5")
        for k in ("good", "warn", "danger", "info"):
            for s in SURFACES[:4]:
                r = ratio(parse(p[k]), over(parse(p[k + "-soft"]), flat[s]))
                if r < 4.5: out.append(f"{mode}: --{k} on its soft fill over --{s} is {r:.2f}, needs 4.5")
        for fg in ("ink", "muted"):
            for s in SURFACES:
                r = ratio(parse(p[fg]), over(parse(p["primary-soft"]), flat[s]))
                if r < 4.5: out.append(f"{mode}: --{fg} on a selected row over --{s} is {r:.2f}, needs 4.5")
        r = ratio(parse(p["on-primary"]), parse(p["primary-strong"]))
        if r < 4.5: out.append(f"{mode}: text on the accent fill is {r:.2f}, needs 4.5. Pick a lighter or darker accent.")
        for c in ("primary", "control-outline"):
            for s, b in flat.items():
                r = ratio(parse(p[c]), b)
                if r < 3: out.append(f"{mode}: --{c} on --{s} is {r:.2f}, needs 3")
    return out

def css(app):
    def block(d, pad): return "\n".join(f"{pad}--{k}: {v};" for k, v in d.items())
    def part(sel, pal, scales):
        return (f"{sel or ':root'} {{\n{block(scales, '  ')}\n{block(pal['light'], '  ')}\n  color-scheme: light;\n}}\n"
                f"@media (prefers-color-scheme: dark) {{\n  {sel or ':root'}:not([data-theme=\"light\"]) {{\n{block(pal['dark'], '    ')}\n    color-scheme: dark;\n  }}\n}}\n"
                f"{sel or ':root'}[data-theme=\"dark\"] {{\n{block(pal['dark'], '  ')}\n  color-scheme: dark;\n}}\n")
    out = "/* Generated by `desk tokens` from app.json and the kit. Do not edit. */\n" + part("", *palettes(app))
    for look, l in app.get("looks", {}).items(): out += part(f':root[data-look="{look}"]', palettes(app, look)[0], l.get("scales", {}))
    return out
