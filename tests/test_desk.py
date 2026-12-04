import json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); sys.dont_write_bytecode = True
from desklib import gate, sync, tokens

class Tokens(unittest.TestCase):
    def test_current_apps_accents_pass(self):
        for a in ("#FFB020", "#55c3ab", "#1d5bbf"): self.assertEqual(tokens.contrast({"accent": a}), [], a)
    def test_unreadable_accents_are_refused(self):
        for a in ("#777777", "#ffffff"): self.assertTrue(tokens.contrast({"accent": a}), a)
    def test_known_ratios(self):
        self.assertAlmostEqual(tokens.ratio(tokens.parse("#000000"), tokens.parse("#ffffff")), 21, 2)
        self.assertAlmostEqual(tokens.ratio(tokens.parse("#737373"), tokens.parse("#f4f4f5")), 4.31, 2)  # Dispatch's status bar miss
    def test_bad_colour(self):
        for c in ("#fff", "#12345g", "#1234567"):
            with self.assertRaises(ValueError): tokens.parse(c)
    def test_both_dark_copies_match(self):
        css = tokens.css({"accent": "#FFB020"}); a = css.split('not([data-theme="light"]) {')[1].split("}")[0]; b = css.split(':root[data-theme="dark"] {')[1].split("}")[0]
        self.assertEqual(a.split(), b.split())
    def test_kit_css_uses_only_defined_tokens(self):
        import re
        css = (sync.KIT / "ui/kit.css").read_text()
        self.assertEqual(set(re.findall(r"var\(--([\w-]+)", css)) - set(re.findall(r"--([\w-]+):", tokens.css({"accent": "#FFB020"}))), set())
        self.assertEqual([p for p in gate.css_problems("kit.css", css) if "restyles the kit" not in p], [])
class Looks(unittest.TestCase):
    APP = {"accent": "#FFB020", "tokens": {"light": {"term": "#fafafa"}, "dark": {"term": "#121213"}}, "surfaceTokens": ["term"], "looks": {"grove": {"accent": {"light": "#1c2a22", "dark": "#6ee7a0"}, "dark": {"bg": "#0a0d0b", "term": "#0d1410", "muted": "#b4b4b9"}, "scales": {"r-panel": "22px"}}}}
    def test_css(self):
        css = tokens.css(self.APP); self.assertEqual(tokens.contrast(self.APP), [])
        g = css.split(':root[data-look="grove"][data-theme="dark"] {')[1].split("}")[0]
        for x in ("--bg: #0a0d0b", "--term: #0d1410", "--primary-strong: #6ee7a0"): self.assertIn(x, g)
        self.assertIn("--r-panel: 22px", css); self.assertLess(css.index(':root[data-theme="dark"]'), css.index("data-look"))
    def test_a_bad_look_is_caught(self):
        import copy
        a = copy.deepcopy(self.APP); a["looks"]["grove"]["dark"]["muted"] = "#333333"; self.assertIn("grove, dark: --muted", "\n".join(tokens.contrast(a)))
        for f in (lambda a: a["tokens"]["light"].update(ink="#000000"), lambda a: a["looks"]["grove"]["dark"].update(nope="#000000"), lambda a: a["tokens"]["dark"].pop("term"), lambda a: a["looks"]["grove"]["scales"].update(x="1px")):
            a = copy.deepcopy(self.APP); f(a)
            with self.assertRaises(ValueError): tokens.contrast(a)
    def test_comparison_needs_a_name(self):
        self.assertIsNone(gate.COMPARE.search("split sideways instead of nesting")); self.assertIsNotNone(gate.COMPARE.search("An Alternative to Postman"))
class Public(unittest.TestCase):
    def test_kit_and_template_name_nothing_private(self):
        import re
        for d in (sync.KIT, sync.TEMPLATE):
            for p in d.rglob("*"):
                if p.is_file() and "__pycache__" not in p.parts: self.assertIsNone(re.search(r"linehouse|shardglass|qualys|predator|homelab|tail38|/home/[a-z]", p.read_text(errors="ignore"), re.I), p)
class Node(unittest.TestCase):
    def test_counts(self): self.assertEqual(gate.node_counts('x\n\x1b[34mℹ tests 93\x1b[39m\nℹ pass 92\n# skipped 1\nℹ duration_ms 8.1\n'), {'tests': 93, 'pass': 92, 'skipped': 1})
class Css(unittest.TestCase):
    def test_catches(self):
        for c in ("a{color:#ff0000}", "a{background:rgba(0,0,0,.1)}", "a{padding:7px}", "a{margin:4px 10px}", "a{font-size:12.5px}", "a{font:500 12.5px x}", "a{border-radius:9px}", "a{z-index:60}", "a{font-weight:700}", ".k-btn{margin:0}", ".x .k-top:hover{margin:0}"):
            self.assertTrue(gate.css_problems("x", c), c)
    def test_allows(self):
        for c in ("a{padding:var(--s-3)}", "a{margin:0 4px -8px}", "/* #fff 7px */a{color:var(--ink)}", "a{width:37px}", "#main{color:var(--ink)}", "a{border-radius:50%}", ".book-k{margin:0}"):
            self.assertEqual(gate.css_problems("x", c), [], c)
class App(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory(); self.app = sync.new("demo", "Demo", "#55c3ab", "A demo", self.d.name); self.commit("Created")
    def tearDown(self): self.d.cleanup()
    def commit(self, msg): subprocess.run(["git", "add", "-A"], cwd=self.app, check=True); subprocess.run(["git", "commit", "-qm", msg], cwd=self.app, check=True)
    def bad(self): return "\n".join(gate.static(self.app)[0])
    def edit(self, f, a, b): p = self.app / f; t = p.read_text(); self.assertIn(a, t); p.write_text(t.replace(a, b))
    def test_new_app_passes(self): self.assertEqual(self.bad(), "")
    def test_no_placeholder_left(self):
        import re
        for p in self.app.rglob("*"):
            if p.is_file() and ".git/" not in p.as_posix(): self.assertIsNone(re.search(r"__[A-Z]+__", p.read_text(errors="ignore").replace("__TAURI_INTERNALS__", "")), p)
    def test_kit_edit_is_caught(self): self.edit("kit/ui/kit.css", "display: flex", "display: grid"); self.assertIn("kit/ui/kit.css was edited", self.bad())
    def test_kit_edit_is_not_lost_by_sync(self):
        self.edit("kit/ui/kit.css", "display: flex", "display: grid")
        with self.assertRaises(SystemExit): sync.sync(self.app)
        sync.sync(self.app, force=True); self.assertEqual(self.bad(), "")
    def test_windows_line_endings_are_not_an_edit(self):
        p = self.app / "kit/ui/kit.css"; p.write_bytes(p.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))  # a Windows checkout may already be CRLF; self.assertEqual(sync.verify.problems(self.app / "kit"), [])
    def test_stale_kit(self):
        m = self.app / "kit/MANIFEST.json"; j = json.loads(m.read_text()); j["ui/kit.css"] = "old"; m.write_text(json.dumps(j)); self.assertIn("kit is behind", self.bad())
    def test_tokens_edit(self): self.edit("src/tokens.css", "#171717", "#222222"); self.assertIn("tokens.css is not", self.bad())
    def test_settings(self):
        for a, b, want in (('"dragDropEnabled": false', '"dragDropEnabled": true', "dragDropEnabled"), ("script-src 'self'", "script-src 'self' 'unsafe-eval'", "allows eval"), ('"currentUser"', '"perMachine"', "per user")):
            self.edit("src-tauri/tauri.conf.json", a, b); self.assertIn(want, self.bad()); self.edit("src-tauri/tauri.conf.json", b, a)
        self.edit("src-tauri/capabilities/default.json", '"core:default"', '"core:default", "fs:default"'); self.assertIn("fs:default", self.bad())
        self.edit("src-tauri/src/lib.rs", "ogc_kit::builder()", "tauri::Builder::default()"); self.assertIn("second launch", self.bad())
    def test_unpinned_action(self): (self.app / ".github/workflows/x.yml").write_text("- uses: a/b@v3\n"); self.assertIn("a/b@v3", self.bad())
    def test_comparison(self): self.edit("app.json", "A demo", "An alternative to Postman"); self.assertIn("compares", self.bad())
    def test_core_react_and_eval(self):
        (self.app / "src/core").mkdir(); (self.app / "src/core/a.ts").write_text("import { useState } from 'react'\nexport const f = new Function('1')\n"); b = self.bad(); self.assertIn("must not import React", b); self.assertIn("uses eval", b)
    def test_long_status(self): (self.app / "STATUS.md").write_text("x\n" * 90); self.assertIn("STATUS.md has 90", self.bad())
    def test_email(self):
        subprocess.run(["git", "-c", "user.email=me@work.example", "commit", "-qm", "x", "--allow-empty"], cwd=self.app, check=True); self.assertIn("noreply", self.bad())
    def test_og_crafts_email_is_fine(self):
        subprocess.run(["git", "-c", "user.email=ogcrafts20@gmail.com", "commit", "-qm", "x", "--allow-empty"], cwd=self.app, check=True); self.assertNotIn("commit email", self.bad())
    def test_fix_needs_test(self):
        (self.app / "src/a.ts").write_text("export const a = 1\n"); self.commit("Fix a"); self.assertIn("without a test", self.bad())
    def test_fix_with_rust_test_or_reason(self):
        (self.app / "src-tauri/src/x.rs").write_text("#[test]\nfn t() {}\n"); self.commit("Fix b"); (self.app / "src/a.ts").write_text("export const a = 2\n"); self.commit("Fix c\n\nNo-test: wording only"); self.assertNotIn("without a test", self.bad())
    def test_tracked_key(self): (self.app / "u.key").write_text("x"); self.commit("x"); self.assertIn("u.key", self.bad())
    def test_bump(self):
        (self.app / "package-lock.json").write_text('{"version": "0.1.0", "packages": {"": {"version": "0.1.0"}, "x": {"version": "0.1.0"}}}'); (self.app / "Cargo.lock").write_text('[[package]]\nname = "demo"\nversion = "0.1.0"\n\n[[package]]\nname = "ogc-kit"\nversion = "0.1.0"\n')
        sync.bump(self.app, "0.2.0"); self.assertEqual(json.loads((self.app / "changelog.json").read_text())["releases"][0]["version"], "0.2.0")
        self.assertIn('name = "ogc-kit"\nversion = "0.1.0"', (self.app / "Cargo.lock").read_text()); self.assertIn('"x": {"version": "0.1.0"}', (self.app / "package-lock.json").read_text())
    def test_bad_input(self):
        for a in (("Bad", "N", "#55c3ab", "t"), ("ok", 'N"', "#55c3ab", "t"), ("ok", "N", "#777777", "t"), ("ok", "N", "teal", "t"), ("demo", "N", "#55c3ab", "t")):
            with self.assertRaises(SystemExit): sync.new(*a, self.d.name)
class Locks(unittest.TestCase):
    """Dispatch, 2026-12-04: Dependabot moved react to 19 and left react-dom on 18; a lockfile merged from two PRs can disagree."""
    PKG = {"dependencies": {"react": "^19.3.1", "react-dom": "^19.3.1"}, "devDependencies": {"@types/react": "^19.3.3", "@types/react-dom": "^19.3.0"}}
    def lock(self, pkg=None, **versions):
        v = {"react": "19.3.1", "react-dom": "19.3.1", "@types/react": "19.3.3", "@types/react-dom": "19.3.0", **versions}
        root = pkg if pkg is not None else self.PKG
        return {"lockfileVersion": 3, "packages": {"": dict(root), **{f"node_modules/{k}": {"version": x} for k, x in v.items()}}}
    def test_agreeing_lock_passes(self): self.assertEqual(gate.lock_problems(self.PKG, self.lock()), [])
    def test_lock_behind_package_json(self):
        old = {"dependencies": {"react": "^18.3.1", "react-dom": "^19.3.1"}, "devDependencies": self.PKG["devDependencies"]}
        self.assertIn("package-lock.json does not match package.json (dependencies: react): npm install", gate.lock_problems(self.PKG, self.lock(old)))
    def test_a_set_on_two_majors(self):
        out = "\n".join(gate.lock_problems(self.PKG, self.lock(**{"react-dom": "18.3.1", "@types/react-dom": "18.3.7"})))
        self.assertIn("move together", out); self.assertIn("react 19", out); self.assertIn("react-dom 18", out)
    def test_app_without_lock_is_skipped(self):
        d = tempfile.TemporaryDirectory(); self.addCleanup(d.cleanup); app = sync.new("demo", "Demo", "#55c3ab", "A demo", d.name)
        self.assertNotIn("package-lock", "\n".join(gate.static(app)[0]))
        (app / "package-lock.json").write_text(json.dumps(self.lock({"dependencies": {}})))
        self.assertIn("package-lock.json does not match", "\n".join(gate.static(app)[0]))
    @unittest.skipUnless(shutil.which("cargo"), "no cargo")
    def test_cargo_lock_out_of_date(self):
        d = tempfile.TemporaryDirectory(); self.addCleanup(d.cleanup); c = Path(d.name)
        (c / "src").mkdir(); (c / "src/lib.rs").write_text(""); toml = '[package]\nname = "probe"\nversion = "0.1.0"\nedition = "2021"\n'
        (c / "Cargo.toml").write_text(toml); subprocess.run(["cargo", "generate-lockfile", "--offline"], cwd=c, capture_output=True, check=True)
        self.assertIsNone(gate.cargo_lock_problem(c))
        (c / "Cargo.toml").write_text(toml.replace("0.1.0", "0.2.0"))
        self.assertIn("Cargo.lock does not match", gate.cargo_lock_problem(c))
if __name__ == "__main__": unittest.main()
