"""Copy palette.json and its checks from the JetBrains repo, the single source of truth."""
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "netstack-theme-jetbrains"

sys.path.insert(0, str(SRC / "tools"))
from palette import check_palette, load_palette  # noqa: E402

# Refuse to import a palette that fails its own checks, so a broken edit can't spread.
check_palette(load_palette(SRC / "palette.json"))
shutil.copy2(SRC / "palette.json", ROOT / "palette.json")
shutil.copy2(SRC / "tools/palette.py", ROOT / "tools/palette.py")
print(f"synced palette from {SRC}")
