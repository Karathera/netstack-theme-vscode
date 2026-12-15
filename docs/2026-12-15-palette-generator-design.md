# Netstack — palette generator and color variants (design + plan)

Date: 2026-12-15 · Status: approved 2026-12-15, implemented

## Intent
Bring the tuned Netstack palette from the JetBrains port into the VS Code theme, generated from the
same `palette.json`, so both editors look identical and stay in sync.

## Goals
- Five themes in both editors: **Netstack Dark** (replaces current `netstack`), **Netstack High Contrast**,
  and three color variants: **Netstack Red**, **Netstack Yellow**, **Netstack Blue**.
- Each variant recolors the IDE and the editor: background tint, panels, caret, current line, selection,
  line numbers, active tab and focus. Syntax colors keep their roles and pass the same checks per variant.
- Keep the owner's existing ~240 per-language token rules and ~250 UI colors; only their colors change.
- Same contrast and colorblind checks as JetBrains; the build fails and writes nothing if they fail.
- Reproducible: `python3 tools/build.py` regenerates both theme files.

## Non-goals
- Re-designing per-language rules; README/marketing copy; publishing (owner does `vsce publish`).

## Approaches (owner picked 1)
1. **Generate from shared palette.json** — template + generator + checks; adds HC variant.
2. One-time color swap in the existing JSON — fast, but drifts from JetBrains; no HC.
3. Rebuild rule set from scratch — cleaner, loses per-language tweaks.

## Variants (tuned 2026-12-15; syntax worst-pair ΔE 15.6 in each)
| Variant | Editor bg | Current line | Accent (caret, tab, focus, active line no.) | Selection | Line numbers | Syntax change |
|---|---|---|---|---|---|---|
| Red | `#130A0B` | `#1D1012` | `#FF0500` | `#3E1A1F` | `#7A3A40` | none |
| Yellow | `#121109` | `#1C1A10` | `#F5E400` | `#3A3712` | `#7E7830` | keyword `#FF1D01` |
| Blue | `#080D16` | `#0F1622` | `#2D9BFF` | `#16304F` | `#3F6A9E` | none |
Panels and borders are darker/lighter steps of the same tint. Variants are dark only; High Contrast stays a single theme.

## Design
- `palette.json`, `tools/palette.py`: copied from the JetBrains repo. `tools/sync_palette.py` re-copies them
  from `../netstack-theme-jetbrains` and refuses if the JetBrains copy fails its checks.
- `templates/netstack.template.json`: the current theme with every color that belongs to the palette
  replaced by a role placeholder, e.g. `"{{keyword}}"`, `"{{accent}}80"` (alpha suffix kept).
  Made once by `tools/make_template.py` from the current theme. Mapping (old → role):
  - `#ff0000` and `#f44747` → keyword · `#ff30f2` → function · `#00e7ff` and `#00ffff` → type
  - `#ff924c` → string · `#ffff4e` → constant · `#1cd677` → comment · `#ffffff` → variable · `#cbcbcb` → fg
  - `#0f0f0f` → bg · `#0a0a0a`, `#151515` → ui.panel / ui.panel_alt (nearest) · `#ff0000` in UI keys → accent
  - Any other UI color (VS Code defaults like `#cccccc`, `#75beff`) stays literal in both variants and is
    listed in the make_template report.
- `tools/gen_vscode.py`: fills the template per variant → `themes/netstack-color-theme.json` (Dark),
  `themes/netstack-hc-color-theme.json` (HC); keyword rules for keyword/storage scopes get `bold`
  (same colorblind backup as JetBrains); comments stay italic.
- `palette.json` gains `red`, `yellow`, `blue` variants (same shape as `dark`); generators already loop over variants.
- `package.json`: five `contributes.themes` entries (four `vs-dark`, one `hc-black`); version 0.2.0; CHANGELOG entry.
- JetBrains repo: same palette via sync; `plugin.xml` gains three `themeProvider` entries; version 0.2.0
  (submitted after JetBrains approves 0.1.0).

## Plan (TDD; tests with pytest in `tests/`)
1. Copy palette + checks; test the shipped palette passes and equals the JetBrains copy.
2. `make_template.py`: test every palette-colored value becomes a placeholder; report lists leftovers.
3. `gen_vscode.py` + `build.py`: tests — both files valid JSON; no `{{` left; every token foreground is a
   palette color; keyword/storage rules bold; failed check writes nothing.
4. `package.json` + CHANGELOG; test both theme paths exist and `uiTheme` values are right.
5. Add the three variants to `palette.json` in the JetBrains repo (tests: each passes checks; all five
   themes generated; plugin.xml lists five providers), then sync to VS Code (test: five themes generated).
6. Render a preview PNG per theme and hand off; 0.2.0 in both repos.

## Decisions log
| # | Decision | Rejected | Why |
|---|----------|----------|-----|
| 1 | Generate from shared palette.json | One-time swap; rebuild rules | Owner's pick; keeps editors in sync, adds HC |
| 2 | Map by exact color; keep unmatched UI colors literal | Remap every UI color | Owner's per-key UI choices preserved; leftovers are VS Code defaults |
| 3 | `#00ffff` (active line number, tab top) → type cyan | Separate second accent | JetBrains uses type cyan for the active line number |
| 4 | Vendored palette copy + sync script | Git submodule | Two small files; no submodule friction |
| 5 | Variant names Netstack Red / Yellow / Blue | Game company names; mood names | Owner's pick: no third-party trademarks, clear in theme pickers |
| 6 | Variants recolor editor + UI; syntax roles unchanged, shades re-tuned only if a check fails | Recolor syntax per variant | Keeps code readable and consistent across variants |
| 7 | Variants dark only; one High Contrast theme | HC per variant (8 themes) | Avoids theme-picker clutter; add later if wanted |
| 8 | Palette source of truth = JetBrains repo; VS Code syncs from it | Separate palettes | One place to edit colors |
| 9 | Dark keeps theme id `netstack`; label becomes "Netstack Dark" | Rename id | `workbench.colorTheme` stores the id, so existing users aren't reset |
| 10 | 176 UI colors kept literal (listed in templates/literal-ui-colors.txt) | Map every UI color | They're VS Code defaults with no palette role; estimate of ~100 was low |
| 11 | Theme name/type placeholders are `{{theme_name}}`/`{{theme_type}}` | `{{name}}`/`{{type}}` | `{{type}}` collided with the type syntax color (caught by tests) |
| 12 | Active line number uses new palette key `line_number_active` | Always cyan | Variants put their accent there, per the approved preview |
