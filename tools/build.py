"""Check the palette, then write every VS Code theme. Nothing is written if a check fails."""
import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from gen_vscode import FILES, load_template, render  # noqa: E402
from palette import ROOT, PaletteError, check_palette, load_palette  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--palette", type=Path, default=ROOT / "palette.json")
    ap.add_argument("--out", type=Path, default=ROOT / "themes")
    args = ap.parse_args(argv)
    try:
        p = load_palette(args.palette)
        check_palette(p)
        tpl = load_template()
        # Render all variants in memory first so a failure never leaves a half-updated set.
        files = {FILES[name]: json.dumps(render(tpl, name, p), indent=2) + "\n" for name in FILES}
    except (PaletteError, KeyError) as e:
        print(e if isinstance(e, PaletteError) else f"missing palette key {e}", file=sys.stderr)
        return 1
    args.out.mkdir(parents=True, exist_ok=True)
    for fname, text in files.items():
        fd, tmp = tempfile.mkstemp(dir=args.out, suffix=".tmp")
        with os.fdopen(fd, "w") as f:
            f.write(text)
        os.replace(tmp, args.out / fname)
        print(args.out / fname)
    return 0


if __name__ == "__main__":
    sys.exit(main())
