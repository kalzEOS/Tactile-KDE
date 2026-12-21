#!/usr/bin/env python3
"""Remove only this project's final icon theme, refusing while it is active."""

from __future__ import annotations

import configparser
import os
from pathlib import Path
import shutil
import sys

THEME_DIR = "Tactile-Icons"
MARKER = ".tactile-kde-icons-installed"
MARKER_TEXT = "Owned by Tactile KDE install_icon_theme.py\n"


def main() -> int:
    data_home = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share"))
    config_home = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    target = data_home / "icons" / THEME_DIR
    if target.is_symlink() or not target.is_dir():
        print(f"No installed final theme at {target}", file=sys.stderr)
        return 1
    marker = target / MARKER
    if not marker.is_file() or marker.read_text() != MARKER_TEXT:
        print(f"Refusing to remove an unowned path: {target}", file=sys.stderr)
        return 1

    settings = configparser.ConfigParser(interpolation=None)
    settings.read(config_home / "kdeglobals")
    selected = settings.get("Icons", "Theme", fallback="").strip()
    index = configparser.ConfigParser(interpolation=None)
    index.read(target / "index.theme")
    display_name = index.get("Icon Theme", "Name", fallback="").strip()
    if selected.casefold() in {THEME_DIR.casefold(), display_name.casefold()}:
        print(f"Refusing to remove the active icon theme ({selected}). Select another theme first.", file=sys.stderr)
        return 1

    shutil.rmtree(target)
    print(f"Removed {target}; no other icon themes or system files were changed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
