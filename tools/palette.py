"""Load palette.json and enforce readability and color-vision rules before anything is generated."""
import itertools
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Machado, Oliveira & Fernandes (2009), severity 1.0, applied in linear sRGB.
# Simulating each deficiency is how we prove tokens stay distinct without relying on hue alone.
CVD = {
    "normal": ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
    "deutan": ((0.367, 0.861, -0.228), (0.280, 0.673, 0.047), (-0.012, 0.043, 0.969)),
    "protan": ((0.152, 1.053, -0.205), (0.115, 0.786, 0.099), (-0.004, -0.048, 1.052)),
    "tritan": ((1.256, -0.077, -0.179), (-0.078, 0.931, 0.148), (0.005, 0.691, 0.304)),
}

_HEX = re.compile(r"#?([0-9a-fA-F]{6})")


class PaletteError(ValueError):
    pass


def norm_hex(s: str) -> str:
    m = _HEX.fullmatch(s.strip())
    if not m:
        raise ValueError(f"not a 6-digit hex color: {s!r}")
    return "#" + m.group(1).upper()


def _lin(c: int) -> float:
    c /= 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _rgb_lin(h: str) -> list[float]:
    h = norm_hex(h)
    return [_lin(int(h[i:i + 2], 16)) for i in (1, 3, 5)]


def _luminance(h: str) -> float:
    r, g, b = _rgb_lin(h)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a: str, b: str) -> float:
    hi, lo = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def _lab(v: list[float]) -> tuple[float, float, float]:
    x = 0.4124 * v[0] + 0.3576 * v[1] + 0.1805 * v[2]
    y = 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]
    z = 0.0193 * v[0] + 0.1192 * v[1] + 0.9505 * v[2]

    def f(t):
        return t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116

    fx, fy, fz = f(x / 0.9505), f(y), f(z / 1.089)
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def _simulate(h: str, m) -> list[float]:
    v = _rgb_lin(h)
    return [max(0.0, min(1.0, sum(m[i][j] * v[j] for j in range(3)))) for i in range(3)]


def delta_e(a: str, b: str, vision: str = "normal") -> float:
    m = CVD[vision]
    return math.dist(_lab(_simulate(a, m)), _lab(_simulate(b, m)))


TOKENS = ("keyword", "function", "type", "string", "constant", "comment", "variable")
UI_KEYS = ("panel", "panel_alt", "border", "fg_muted", "selection", "selection_inactive",
           "editor_selection", "caret_row", "line_number", "line_number_active", "diff_inserted", "diff_deleted", "diff_modified")


def _hex_at(d: dict, key: str, path: str) -> str:
    # Name the full key path so a bad edit to palette.json points straight at the line to fix.
    if key not in d:
        raise PaletteError(f"missing {path}.{key}")
    try:
        return norm_hex(d[key])
    except (ValueError, AttributeError) as e:
        raise PaletteError(f"{path}.{key}: {e}") from None


def load_palette(path: Path = ROOT / "palette.json") -> dict:
    p = json.loads(Path(path).read_text())
    variants = p.get("variants", {})
    # dark and hc are the core themes; any extra color variants must have the same shape.
    for name in ("dark", "hc"):
        if name not in variants:
            raise PaletteError(f"missing variants.{name}")
    for name, v in variants.items():
        base = f"variants.{name}"
        for k in ("bg", "fg", "accent"):
            v[k] = _hex_at(v, k, base)
        for t in TOKENS:
            tok = v.get("tokens", {}).get(t)
            if tok is None:
                raise PaletteError(f"missing {base}.tokens.{t}")
            tok["color"] = _hex_at(tok, "color", f"{base}.tokens.{t}")
        ui = v.get("ui", {})
        v["ui"] = {k: _hex_at(ui, k, f"{base}.ui") for k in UI_KEYS}
    return p


def check_palette(p: dict) -> None:
    problems = []
    for vname, v in p["variants"].items():
        for tname, t in v["tokens"].items():
            floor = v["min_contrast_comment"] if tname == "comment" else v["min_contrast"]
            # The caret line is where you type, so tokens must stay readable on it too.
            for bg_name, bg in (("bg", v["bg"]), ("caret_row", v["ui"]["caret_row"])):
                c = contrast(t["color"], bg)
                if c < floor:
                    problems.append(f"{vname}: {tname} {t['color']} on {bg_name} contrast {c:.2f} < {floor}")
        colors = {"text": v["fg"], **{k: t["color"] for k, t in v["tokens"].items()}}
        for (a, ca), (b, cb) in itertools.combinations(colors.items(), 2):
            for vision in CVD:
                d = delta_e(ca, cb, vision)
                if d < p["min_delta_e"]:
                    problems.append(f"{vname}: {a} vs {b} deltaE {d:.1f} < {p['min_delta_e']} ({vision})")
    if problems:
        raise PaletteError("palette check failed:\n  " + "\n  ".join(problems))
