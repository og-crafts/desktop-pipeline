"""The definition of done. Static checks on any OGCrafts desktop app; builds on request."""
import json, os, re, shutil, subprocess, tempfile
from pathlib import Path
from . import sync, tokens
PATHS = os.pathsep.join([str(Path.home() / ".local/node/bin"), str(Path.home() / ".cargo/bin"), os.environ.get("PATH", "")])
NICE = ["nice"] if shutil.which("nice") else []  # Windows has no nice
def exe(cmd): return [shutil.which(cmd[0], path=PATHS) or cmd[0], *cmd[1:]]  # npm and npx are .cmd files on Windows
SCALE = {0, 1, 2, 4, 6, 8, 12, 16, 20, 24, 32, 48}; TYPE = {11, 12, 13, 14, 15, 20, 28}; RADIUS = {0, 1, 2, 4, 6, 8, 12, 14, 999}
COMPARE = re.compile(r"\b(?i:alternative to|replacement for|clone of|better than|unlike|instead of)\s+[A-Z][a-z]+|\b(?i:drop-in replacement)\b")
FILES = ["CLAUDE.md", "STATUS.md", "LICENSE", "SECURITY.md", "CONTRIBUTING.md", "THIRD-PARTY-NOTICES.txt", "changelog.json", "docs/RELEASING.md", ".github/dependabot.yml", ".github/workflows/build.yml"]

def git(app, *a): return subprocess.run(["git", *a], cwd=app, capture_output=True, text=True).stdout.strip()
def text(p):
    try: return p.read_text()
    except (OSError, UnicodeDecodeError): return ""
def app_css(app): return [p for p in (app / "src").rglob("*.css") if p.name != "tokens.css"]

def css_problems(name, raw):
    out = []; t = re.sub(r"/\*.*?\*/", lambda m: "\n" * m[0].count("\n"), raw, flags=re.S)
    def at(m): return f"{name}:{t.count(chr(10), 0, m.start()) + 1}"
    for m in re.finditer(r"#[0-9a-fA-F]{3,8}\b(?=[^{}]*[;}])|\b(?:rgba?|hsla?)\(", t): out.append(f"{at(m)} raw colour {m[0]}; use a token")
    for m in re.finditer(r"(?<![\w-])(padding|margin|gap|row-gap|column-gap|font-size|border-radius|font)(-[a-z-]+)?\s*:\s*([^;}]+)", t):
        allowed = TYPE if m[1] in ("font-size", "font") else RADIUS if m[1] == "border-radius" else SCALE
        for n in re.findall(r"(?<![\w.-])-?(\d+(?:\.\d+)?)px", m[3]):
            if float(n) not in allowed: out.append(f"{at(m)} {m[1]} {n}px is off the scale")
    for m in re.finditer(r"z-index\s*:\s*(\d+)", t):
        if int(m[1]) > 5: out.append(f"{at(m)} z-index {m[1]}; use --z-*")
    for m in re.finditer(r"font-weight\s*:\s*(\d+)", t):
        if m[1] not in ("400", "500", "600"): out.append(f"{at(m)} weight {m[1]}; use 400, 500 or 600")
    for m in re.finditer(r"\.k-[\w-]+[^{}]*\{", t): out.append(f"{at(m)} restyles the kit ({m[0].split('{')[0].strip()[:40]})")
    return out

# Packages that only work on one major together. Dependabot has moved one without the others (Dispatch, 2026-12-04).
SETS = [("react", "react-dom", "@types/react", "@types/react-dom")]

def lock_problems(pkg, lock):
    """package.json against package-lock.json: the lock's own copy of the wanted ranges, and sets on one major."""
    out = []; got = lock.get("packages", {}); root = got.get("", {})
    for k in ("dependencies", "devDependencies"):
        want, have = pkg.get(k) or {}, root.get(k) or {}
        if names := sorted(n for n in set(want) | set(have) if want.get(n) != have.get(n)):
            out.append(f"package-lock.json does not match package.json ({k}: {', '.join(names)}): npm install")
    for group in SETS:
        v = {n: got[f"node_modules/{n}"]["version"] for n in group if "version" in got.get(f"node_modules/{n}", {})}
        if len({x.split(".")[0] for x in v.values()}) > 1:
            out.append("these move together, but are on different majors: " + ", ".join(f"{n} {x.split('.')[0]}" for n, x in v.items()))
    return out

def cargo_lock_problem(crate):
    """None when Cargo.lock still fits Cargo.toml. A lock merged from two PRs can look clean to git and still not fit."""
    r = run(crate, ["cargo", "metadata", "--locked", "--format-version", "1"], 600)
    if r.returncode == 0: return None
    return f"Cargo.lock does not match Cargo.toml: cargo update -w, then commit the lock. {tail(r)}"

def static(app):
    """(failures, warnings). Reads only."""
    bad, warn = [], []
    bad += [f"missing {f}" for f in FILES if not (app / f).exists()]
    if not (app / "app.json").exists(): bad.append("no app.json: not on the kit yet")
    else:
        try: i = sync.info(app); bad += tokens.contrast(i)
        except (ValueError, KeyError) as e: bad.append(f"app.json: {e}"); i = None
        if i and text(app / "src/tokens.css") != tokens.css(i): bad.append("src/tokens.css is not what the kit generates: desk tokens")
        if (app / "kit/MANIFEST.json").exists(): bad += sync.verify.problems(app / "kit")
        if s := sync.stale(app): bad.append(f"kit is behind the pipeline ({len(s)} files): desk sync")
    for p in app_css(app): bad += css_problems(str(p.relative_to(app)), text(p))
    if (app / "package-lock.json").exists():
        try: bad += lock_problems(json.loads(text(app / "package.json")), json.loads(text(app / "package-lock.json")))
        except ValueError: bad.append("package.json or package-lock.json can't be read")
    src = list((app / "src").rglob("*.ts*"))
    for p in src:
        if re.search(r"\beval\(|new Function\(|dangerouslySetInnerHTML", text(p)): bad.append(f"{p.relative_to(app)} uses eval or raw HTML")
        if "/core/" in p.as_posix() and re.search(r"from ['\"]react", text(p)): bad.append(f"{p.relative_to(app)}: core must not import React")
    try: conf = json.loads(text(app / "src-tauri/tauri.conf.json"))
    except ValueError: conf = {}; bad.append("src-tauri/tauri.conf.json can't be read")
    csp = str(conf.get("app", {}).get("security", {}).get("csp") or "")
    if not csp: bad.append("no content policy")
    if "unsafe-eval" in csp: bad.append("content policy allows eval")
    for w in conf.get("app", {}).get("windows", []):
        if w.get("dragDropEnabled") is not False: bad.append("dragDropEnabled must be false, or drag and drop in the page fails on Windows")
    if conf.get("bundle", {}).get("windows", {}).get("nsis", {}).get("installMode") != "currentUser": bad.append("Windows setup must install per user (nsis.installMode currentUser)")
    if not conf.get("plugins", {}).get("updater", {}).get("pubkey"): warn.append("no update key yet: copies released now can never update themselves")
    for p in (app / "src-tauri/capabilities").glob("*.json"):
        extra = [x for x in json.loads(text(p)).get("permissions", []) if x != "core:default"]
        if extra: bad.append(f"{p.name} gives the window {extra}; use own commands")
    rust = "".join(text(p) for p in (app / "src-tauri/src").rglob("*.rs"))
    if "ogc_kit::builder()" not in rust and "single_instance::init" not in rust: bad.append("a second launch would start a second copy (use ogc_kit::builder())")
    wf = "".join(text(p) for p in (app / ".github/workflows").glob("*.yml"))
    for u in re.findall(r"uses:\s*(\S+)", wf):
        if not re.search(r"@[0-9a-f]{40}$", u) and not u.startswith("./"): bad.append(f"workflow action not pinned to a commit: {u}")
    if wf and "contents: read" not in wf: bad.append("workflow token is not read-only by default")
    for f in [app / "README.md", app / "app.json", app / "changelog.json", *src, *(app / "site").rglob("*.html")]:
        for m in COMPARE.finditer(text(f)): bad.append(f"{f.relative_to(app)} compares with another product? '{m[0]}'")
    for f, n in (("STATUS.md", 80), ("CLAUDE.md", 120)):
        if (k := text(app / f).count("\n")) > n: bad.append(f"{f} has {k} lines, limit {n}: move history out")
    tracked = git(app, "ls-files").split("\n")
    for f in tracked:
        if f.endswith((".key", ".pem", ".p12", ".pfx")) or Path(f).name == ".env": bad.append(f"{f} looks like a secret and is tracked")
    log = git(app, "log", "--no-merges", "--format=%H%x09%ae%x09%s")
    base = git(app, "merge-base", "HEAD", "origin/main"); recent = git(app, "log", "--no-merges", "--format=%H", f"{base}..HEAD").split() if base else [l.split("\t")[0] for l in log.split("\n") if l]
    for l in filter(None, log.split("\n")):
        h, mail, subj = l.split("\t", 2)
        if mail != sync.AUTHOR[1] and not mail.endswith("@users.noreply.github.com"): bad.append(f"{h[:7]} commit email is not {sync.AUTHOR[1]} or a GitHub noreply address")
        if h in recent and re.match(r"(?i)fix(es|ed)?\b", subj):
            names = git(app, "show", "--name-only", "--format=", h).split("\n"); body = git(app, "show", "-s", "--format=%B", h)
            code = [n for n in names if n.endswith((".ts", ".tsx", ".rs")) and "test" not in n]
            rust_test = any(n.endswith(".rs") for n in code) and re.search(r"^\+.*#\[(tokio::)?test\]", git(app, "show", "--format=", h), re.M)
            if code and not any("test" in n or n.startswith("lab/") for n in names) and not rust_test and "No-test:" not in body: bad.append(f"{h[:7]} fixes code without a test. Add one, or a 'No-test: <reason>' line.")
    if not log: warn.append("no commits yet")
    elif git(app, "status", "--porcelain"): warn.append("uncommitted changes")
    return list(dict.fromkeys(bad)), warn

def run(app, cmd, timeout=1800):
    try: return subprocess.run(exe(cmd), cwd=app, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout, env={**os.environ, "PATH": PATHS, "CARGO_BUILD_JOBS": "2"})
    except subprocess.TimeoutExpired: return subprocess.CompletedProcess(cmd, 124, "", f"no answer in {timeout} s")
    except FileNotFoundError as e: return subprocess.CompletedProcess(cmd, 127, "", str(e))
def tail(r): return " | ".join([l for l in re.sub(r"\x1b\[[0-9;]*m", "", r.stdout + r.stderr).split("\n") if l.strip()][-8:])[-700:]

def node_counts(out):
    """Node's own runner ends with lines such as `ℹ pass 93` (or `# pass 93`)."""
    return {k: int(v) for k, v in re.findall(r"^(?:[ℹ#] )?(tests|pass|fail|cancelled|skipped|todo) (\d+)$", re.sub(r"\x1b\[[0-9;]*m", "", out), re.M)}

def build(app, rust=False):
    bad, notes = [], []
    if not (app / "node_modules").exists(): return ["node_modules missing: npm ci"], notes
    for c in (["npm", "run", "-s", "typecheck"], ["npm", "run", "-s", "build"]):
        r = run(app, c)
        if r.returncode: bad.append(f"{c[-1]}: {tail(r)}")
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "r.json"; r = run(app, ["npx", "vitest", "run", "--reporter=json", f"--outputFile={f}"])
        try: j = json.loads(f.read_text())
        except (OSError, ValueError): j = None
        if j is None: bad.append(f"tests gave no result: {tail(r)}")
        else:
            node = sync.info(app).get("tests") == "node" if (app / "app.json").exists() else False
            on_disk = {p.resolve() for b in (("kit/checks",) if node else ("tests", "kit/checks")) for p in (app / b).rglob("*.test.ts*")}
            ran = {Path(x["name"]).resolve() for x in j["testResults"]}
            bad += [f"test file never ran: {p.relative_to(app.resolve())}" for p in sorted(on_disk - ran)]
            skipped = j["numPendingTests"] + j.get("numTodoTests", 0)
            if r.returncode or not j["success"]: bad.append(f"tests: {j['numFailedTests']} failed, {j['numFailedTestSuites']} files failed. {tail(r)}")
            notes.append(f"tests: {j['numPassedTests']} passed in {len(ran)} files, {skipped} skipped")
            if node:
                r = run(app, ["npm", "test"]); n = node_counts(r.stdout)
                if r.returncode or not n.get("tests") or n.get("fail") or n.get("cancelled"): bad.append(f"npm test: {tail(r)}")
                skipped += n.get("skipped", 0) + n.get("todo", 0); notes.append(f"npm test: {n.get('pass', 0)} passed, {n.get('skipped', 0)} skipped")
            if skipped: notes.append("skipped tests are not passes")
    if rust:
        if p := cargo_lock_problem(app): bad.append(p)
        for c in (["cargo", "test", "--workspace"], ["cargo", "clippy", "--workspace", "--all-targets", "--", "-D", "warnings"]):
            r = run(app, [*NICE, *c], 3600)
            if r.returncode: bad.append(f"{' '.join(c[:2])}: {tail(r)}")
        n = "rust tests and clippy ran"
    else: n = "rust NOT run (--rust)"
    notes.append(n); return bad, notes
