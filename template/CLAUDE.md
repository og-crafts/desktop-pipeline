# __NAME__ (OGCrafts)
Desktop app: Tauri 2, React/TypeScript, Rust. Follow the `desktop-pipeline` skill. Resume from STATUS.md.
- `kit/` and `src/tokens.css` are copies or generated: never edit them here. Change `~/projects/desktop-pipeline`, then `desk sync`.
- `src/core` has no React. Secrets go to Rust and don't come back to the window. No eval. Only `core:default` permissions.
- App styles use tokens only. Class names starting with `k-` belong to the kit.
- Public words start from the person's problem; never compare with another product.
- node is in `~/.local/node/bin`, cargo in `~/.cargo/bin`; one build at a time, `CARGO_BUILD_JOBS=2 nice`.
- Commits: OG Crafts <ogcrafts20@gmail.com>. Push, merge, tag and publish only when the owner asks.
