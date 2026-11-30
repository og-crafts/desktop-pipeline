"""Creating an app and keeping its kit current."""
import datetime, importlib.util, json, re, shutil, subprocess
from pathlib import Path
from . import tokens
ROOT = Path(__file__).resolve().parent.parent
KIT, TEMPLATE = ROOT / "kit", ROOT / "template"
_s = importlib.util.spec_from_file_location("kit_verify", KIT / "checks/verify.py"); verify = importlib.util.module_from_spec(_s); _s.loader.exec_module(verify)
AUTHOR = ("OG Crafts", "ogcrafts20@gmail.com")  # owner, 2026-11-30; older commits use the og-crafterr noreply address
PRIVATE = re.compile(r"/home/[a-z]+|qualys|tailscale|100\.\d+\.\d+\.\d+", re.I)

def info(app): return json.loads((app / "app.json").read_text())
def write_tokens(app): (app / "src/tokens.css").write_text(tokens.css(info(app)))
def sync(app, force=False):
    dst = app / "kit"
    if dst.exists():
        bad = verify.problems(dst) if (dst / "MANIFEST.json").exists() else ["kit has no manifest"]
        if bad and not force: raise SystemExit("Local edits in the kit; move them to the pipeline first, or --force to drop them:\n  " + "\n  ".join(bad))
        shutil.rmtree(dst)
    shutil.copytree(KIT, dst, ignore=shutil.ignore_patterns("__pycache__", "target", "Cargo.lock", "MANIFEST.json"))
    (dst / "MANIFEST.json").write_text(json.dumps(verify.manifest(KIT), indent=1) + "\n")
    write_tokens(app)
def stale(app):
    f = app / "kit/MANIFEST.json"
    if not f.exists(): return ["no kit"]
    have, want = json.loads(f.read_text()), verify.manifest(KIT)
    return [k for k in sorted(set(have) | set(want)) if have.get(k) != want.get(k)]

def new(slug, name, accent, tagline, parent):
    if not re.fullmatch(r"[a-z][a-z0-9-]{1,30}", slug): raise SystemExit("slug: lower case letters, digits and dashes")
    for label, v in (("name", name), ("tagline", tagline)):
        if not v or re.search(r'["\\<>{}`\n]', v): raise SystemExit(f"{label}: plain text, without quotes or brackets")
    try: bad = tokens.contrast({"accent": accent})
    except ValueError as e: raise SystemExit(str(e))
    if bad: raise SystemExit("That accent can't be used:\n  " + "\n  ".join(bad))
    app = Path(parent).resolve() / slug
    if app.exists(): raise SystemExit(f"{app} already exists")
    today = datetime.date.today()
    subs = {"__NAME__": name, "__SLUG__": slug, "__LIB__": slug.replace("-", "_"), "__ACCENT__": accent, "__TAGLINE__": tagline,
            "__DATE__": today.isoformat(), "__YEAR__": str(today.year), "__PORT__": str(5200 + sum(map(ord, slug)) % 700)}
    shutil.copytree(TEMPLATE, app, ignore=shutil.ignore_patterns("node_modules", "target", "dist", "__pycache__"))
    for p in list(app.rglob("*")):
        if not p.is_file(): continue
        t = p.read_text()
        for k, v in subs.items(): t = t.replace(k, v)
        p.write_text(t)
    (app / "gitignore").rename(app / ".gitignore"); (app / "gitattributes").rename(app / ".gitattributes")
    sync(app)
    for c in (["git", "init", "-q", "-b", "main"], ["git", "config", "user.name", AUTHOR[0]], ["git", "config", "user.email", AUTHOR[1]]): subprocess.run(c, cwd=app, check=True)
    return app

def bump(app, version):
    if not re.fullmatch(r"\d+\.\d+\.\d+", version): raise SystemExit("version: X.Y.Z (a suffix belongs on the tag only)")
    old = json.loads((app / "package.json").read_text())["version"]; slug = info(app)["slug"]
    def sub(f, pat, rep, n=1):
        p = app / f; t, k = re.subn(pat, rep, p.read_text(), count=n, flags=re.M)
        if not k: raise SystemExit(f"{f}: version not found")
        p.write_text(t)
    o = re.escape(old)
    sub("package.json", rf'"version": *"{o}"', f'"version": "{version}"'); sub("package-lock.json", rf'"version": *"{o}"', f'"version": "{version}"', 2)
    sub("src-tauri/tauri.conf.json", rf'"version": *"{o}"', f'"version": "{version}"'); sub("src-tauri/Cargo.toml", rf'^version = "{o}"', f'version = "{version}"')
    sub("Cargo.lock", rf'(name = "{slug}"\nversion = )"{o}"', rf'\g<1>"{version}"')
    p = app / "changelog.json"; c = json.loads(p.read_text())
    if c["releases"][0]["version"] != version:
        c["releases"].insert(0, {"version": version, "date": datetime.date.today().isoformat(), "title": "", "changes": []}); p.write_text(json.dumps(c, indent=2, ensure_ascii=False) + "\n")
    return old
