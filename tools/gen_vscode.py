"""Fill the theme template with one palette variant."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = {"dark": "netstack-color-theme.json", "hc": "netstack-hc-color-theme.json",
         "red": "netstack-red-color-theme.json", "yellow": "netstack-yellow-color-theme.json",
         "blue": "netstack-blue-color-theme.json"}
PLACEHOLDER = re.compile(r"\{\{([a-z_.]+)\}\}")


def _roles(v: dict) -> dict:
    r = {"fg": v["fg"], "bg": v["bg"], "accent": v["accent"]}
    r.update({k: t["color"] for k, t in v["tokens"].items()})
    r.update({f"ui.{k}": c for k, c in v["ui"].items()})
    return {k: c.lower() for k, c in r.items()}


def _is_keyword_rule(rule: dict) -> bool:
    scope = rule.get("scope")
    scopes = [scope] if isinstance(scope, str) else (scope or [])
    scopes = [p for s in scopes for p in s.split(",")]
    # Bold mirrors the JetBrains theme's colorblind backup, but operators stay regular so math isn't shouty.
    return any(("keyword" in s or "storage" in s) and not s.strip().startswith("keyword.operator") for s in scopes)


def render(template: dict, variant: str, p: dict) -> dict:
    v = p["variants"][variant]
    roles = _roles(v)
    text = json.dumps(template)
    text = text.replace('"{{theme_name}}"', json.dumps(v["name"])).replace('"{{theme_type}}"', '"hc"' if variant == "hc" else '"dark"')
    text = PLACEHOLDER.sub(lambda m: roles[m.group(1)], text)
    theme = json.loads(text)
    kw = roles["keyword"]
    for rule in theme["tokenColors"]:
        s = rule["settings"]
        if s.get("foreground", "").lower() == kw and _is_keyword_rule(rule):
            style = s.get("fontStyle", "")
            if "bold" not in style:
                s["fontStyle"] = (style + " bold").strip()
    return theme


def load_template() -> dict:
    return json.loads((ROOT / "templates/netstack.template.json").read_text())
