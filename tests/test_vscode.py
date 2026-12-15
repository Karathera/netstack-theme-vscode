import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from palette import check_palette, load_palette  # noqa: E402

P = load_palette(ROOT / "palette.json")
THEMES = {"dark": "netstack-color-theme.json", "hc": "netstack-hc-color-theme.json",
          "red": "netstack-red-color-theme.json", "yellow": "netstack-yellow-color-theme.json",
          "blue": "netstack-blue-color-theme.json"}


def build(out):
    return subprocess.run([sys.executable, str(ROOT / "tools/build.py"), "--out", str(out)],
                          capture_output=True, text=True)


@pytest.fixture(scope="module")
def themes(tmp_path_factory):
    out = tmp_path_factory.mktemp("themes")
    r = build(out)
    assert r.returncode == 0, r.stderr
    return {k: json.loads((out / f).read_text()) for k, f in THEMES.items()}


def test_palette_matches_jetbrains_copy():
    jb = ROOT.parent / "netstack-theme-jetbrains" / "palette.json"
    if not jb.exists():
        pytest.skip("JetBrains repo not checked out next to this one")
    assert json.loads(jb.read_text()) == json.loads((ROOT / "palette.json").read_text())
    check_palette(P)


def test_template_has_no_raw_palette_token_colors():
    t = json.loads((ROOT / "templates/netstack.template.json").read_text())
    for rule in t["tokenColors"]:
        fg = rule["settings"].get("foreground")
        if fg:
            assert fg.startswith("{{"), rule


def test_all_five_themes_generated(themes):
    assert set(themes) == set(THEMES)
    assert themes["dark"]["name"] == "Netstack Dark" and themes["hc"]["type"] == "hc"
    assert themes["red"]["type"] == "dark"


@pytest.mark.parametrize("variant", list(THEMES))
def test_no_placeholders_left(themes, variant):
    assert "{{" not in json.dumps(themes[variant])


@pytest.mark.parametrize("variant", list(THEMES))
def test_token_foregrounds_are_palette_colors(themes, variant):
    v = P["variants"][variant]
    allowed = {v["fg"], v["accent"], *(t["color"] for t in v["tokens"].values())}
    for rule in themes[variant]["tokenColors"]:
        fg = rule["settings"].get("foreground")
        if fg:
            assert fg.upper()[:7] in allowed, (rule.get("name"), fg)


@pytest.mark.parametrize("variant", list(THEMES))
def test_editor_keys_follow_variant(themes, variant):
    v, c = P["variants"][variant], themes[variant]["colors"]
    assert c["editor.background"].upper() == v["bg"]
    assert c["editorCursor.foreground"].upper() == v["accent"]
    assert c["editor.lineHighlightBackground"].upper() == v["ui"]["caret_row"]
    assert c["editorLineNumber.activeForeground"].upper() == v["ui"]["line_number_active"]


def test_keywords_bold_operators_not(themes):
    kw = P["variants"]["dark"]["tokens"]["keyword"]["color"]
    rules = themes["dark"]["tokenColors"]
    named = {r.get("name"): r for r in rules}
    assert "bold" in named["Keywords"]["settings"].get("fontStyle", "")
    for r in rules:
        scope = r.get("scope")
        scopes = [scope] if isinstance(scope, str) else (scope or [])
        if scopes and all(s.startswith("keyword.operator") for s in scopes):
            assert "bold" not in r["settings"].get("fontStyle", ""), r.get("name")


def test_build_failure_writes_nothing(tmp_path):
    bad = json.loads((ROOT / "palette.json").read_text())
    bad["variants"]["blue"]["tokens"]["string"]["color"] = "#101010"
    (tmp_path / "p.json").write_text(json.dumps(bad))
    out = tmp_path / "out"
    out.mkdir()
    r = subprocess.run([sys.executable, str(ROOT / "tools/build.py"), "--palette", str(tmp_path / "p.json"),
                        "--out", str(out)], capture_output=True, text=True)
    assert r.returncode == 1 and "string" in r.stderr and list(out.iterdir()) == []


def test_package_json_lists_five_themes():
    pkg = json.loads((ROOT / "package.json").read_text())
    entries = pkg["contributes"]["themes"]
    assert {e["path"].split("/")[-1] for e in entries} == set(THEMES.values())
    ui = {e["label"]: e["uiTheme"] for e in entries}
    assert ui["Netstack High Contrast"] == "hc-black" and ui["Netstack Red"] == "vs-dark"
    assert pkg["version"] == "0.2.0"
