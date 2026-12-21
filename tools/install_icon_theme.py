#!/usr/bin/env python3
"""Transactionally install the final user-owned Tactile Icons theme."""

from __future__ import annotations

import configparser
import os
from pathlib import Path
import shutil
import sys
import tempfile
import uuid
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "icons" / "Tactile-Icons"
THEME_DIR = "Tactile-Icons"
MARKER = ".tactile-kde-icons-installed"
MARKER_TEXT = "Owned by Tactile KDE install_icon_theme.py\n"


def main() -> int:
    data_home = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share"))
    if not data_home.is_absolute():
        print("XDG_DATA_HOME must be an absolute path", file=sys.stderr)
        return 2
    target = data_home / "icons" / THEME_DIR
    if not (SOURCE / "index.theme").is_file():
        print(f"Missing icon theme source: {SOURCE}", file=sys.stderr)
        return 2
    if target.is_symlink():
        print(f"Refusing to replace symlink: {target}", file=sys.stderr)
        return 1
    if target.exists():
        marker = target / MARKER
        if not target.is_dir() or not marker.is_file() or marker.read_text() != MARKER_TEXT:
            print(f"Refusing to replace an unowned path: {target}", file=sys.stderr)
            return 1

    target.parent.mkdir(parents=True, exist_ok=True)
    stage_root = Path(tempfile.mkdtemp(prefix=f".{THEME_DIR}.stage-", dir=target.parent))
    staged = stage_root / THEME_DIR
    backup = target.parent / f".{THEME_DIR}.backup-{uuid.uuid4().hex}"
    old_moved = False
    try:
        shutil.copytree(SOURCE, staged, symlinks=True)
        (staged / MARKER).write_text(MARKER_TEXT, encoding="utf-8")
        index = configparser.ConfigParser(interpolation=None)
        if not index.read(staged / "index.theme") or "Icon Theme" not in index:
            raise RuntimeError("staged theme has an invalid index.theme")
        directories = [part.strip() for part in index["Icon Theme"].get("Directories", "").split(",") if part.strip()]
        if not directories or any(not (staged / part).is_dir() for part in directories):
            raise RuntimeError("staged theme is missing a declared icon directory")
        broken = [str(path.relative_to(staged)) for path in staged.rglob("*") if path.is_symlink() and not path.exists()]
        if broken:
            raise RuntimeError("staged theme has broken symlinks: " + ", ".join(broken[:10]))
        for svg in staged.rglob("*.svg"):
            if not svg.is_symlink():
                ET.parse(svg)

        if target.exists():
            target.rename(backup)
            old_moved = True
        try:
            staged.rename(target)
        except Exception:
            if old_moved:
                backup.rename(target)
                old_moved = False
            raise
        if old_moved:
            shutil.rmtree(backup)
            old_moved = False
    except Exception as error:
        if old_moved and backup.exists() and not target.exists():
            backup.rename(target)
        print(f"Install failed; previous installation was preserved: {error}", file=sys.stderr)
        return 1
    finally:
        shutil.rmtree(stage_root, ignore_errors=True)

    print(f"Installed {target}")
    print("The theme was not activated; select it in System Settings when ready.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
