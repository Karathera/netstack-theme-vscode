"""One-time: turn the hand-made theme into a template whose palette colors are role placeholders.

Kept in the repo so the conversion is reproducible and auditable; re-run only to rebuild the template
from a hand-edited theme file.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# The owner's original token colors -> palette roles. Matching by exact hex keeps every per-language rule.
TOKEN_HEX = {
    "ff0000": "keyword", "f44747": "keyword", "ff30f2": "function", "00e7ff": "type", "00ffff": "type",
    "ff924c": "string", "ffff4e": "constant", "1cd677": "comment", "ffffff": "variable", "cbcbcb": "fg",
}
# Editor keys that must follow each variant regardless of their old value.
KEY_ROLES = {
    "editor.background": "bg", "editor.foreground": "fg", "editorCursor.foreground": "accent",
    "editor.lineHighlightBackground": "ui.caret_row", "editor.selectionBackground": "ui.editor_selection",
    "editorLineNumber.foreground": "ui.line_number", "editorLineNumber.activeForeground": "ui.line_number_active",
    "list.activeSelectionBackground": "ui.selection", "focusBorder": "accent", "tab.activeBorder": "accent",
    "editorGutter.background": "bg", "terminal.background": "bg", "panel.background": "ui.panel",
    "sideBar.background": "ui.panel", "activityBar.background": "ui.panel", "titleBar.activeBackground": "ui.panel",
    "statusBar.background": "ui.panel", "editorGroupHeader.tabsBackground": "ui.panel",
    "tab.inactiveBackground": "ui.panel_alt", "tab.activeBackground": "bg",
}
# Remaining UI colors that belong to the palette (alpha suffix preserved).
UI_HEX = {
    "ff0000": "accent", "00ffff": "ui.line_number_active", "0f0f0f": "bg", "0a0a0a": "ui.panel",
    "151515": "ui.caret_row", "191919": "ui.panel_alt", "1e1e1e": "ui.panel_alt", "242424": "ui.border",
    "282828": "ui.border", "2b2b2b": "ui.border", "800000": "ui.selection", "ff9600": "ui.line_number",
    "cbcbcb": "fg", "ff30f2": "function", "00e7ff": "type", "ff924c": "string", "ffff4e": "constant",
    "1cd677": "comment",
}
HEX = re.compile(r"#([0-9a-fA-F]{6})([0-9a-fA-F]{2})?")


def _sub(value, table):
    m = HEX.fullmatch(value) if isinstance(value, str) else None
    if not m or m.group(1).lower() not in table:
        return value, False
    return "{{" + table[m.group(1).lower()] + "}}" + (m.group(2) or "").lower(), True


def load_jsonc(path: Path) -> dict:
    raw = re.sub(r"^\s*//.*$", "", path.read_text(), flags=re.M)
    return json.loads(re.sub(r",(\s*[}\]])", r"\1", raw))


def make_template(theme: dict) -> tuple[dict, list[str]]:
    leftovers = []
    for rule in theme.get("tokenColors", []):
        s = rule.get("settings", {})
        if "foreground" in s:
            s["foreground"], _ = _sub(s["foreground"], TOKEN_HEX)
    for v in theme.get("semanticTokenColors", {}).values():
        if isinstance(v, dict) and "foreground" in v:
            v["foreground"], _ = _sub(v["foreground"], TOKEN_HEX)
    colors = theme.get("colors", {})
    for k, v in colors.items():
        if k in KEY_ROLES:
            alpha = HEX.fullmatch(v).group(2) if HEX.fullmatch(v or "") and k != "editor.lineHighlightBackground" else None
            colors[k] = "{{" + KEY_ROLES[k] + "}}" + (alpha or "").lower()
            continue
        colors[k], hit = _sub(v, UI_HEX)
        if not hit:
            leftovers.append(f"{k}: {v}")
    theme["name"] = "{{theme_name}}"
    theme["type"] = "{{theme_type}}"
    return theme, leftovers


if __name__ == "__main__":
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "themes/netstack-color-theme.json"
    tpl, left = make_template(load_jsonc(src))
    (ROOT / "templates/netstack.template.json").write_text(json.dumps(tpl, indent=2) + "\n")
    (ROOT / "templates/literal-ui-colors.txt").write_text(
        "# UI colors kept as-is in every variant (not part of the palette)\n" + "\n".join(left) + "\n")
    print(f"template written; {len(left)} UI colors kept literal")
