#!/usr/bin/env python3
"""Transactionally install a Tactile KDE Plasma Style without activating it."""

from __future__ import annotations

import configparser
import argparse
import gzip
import json
import os
from pathlib import Path
import shutil
import tempfile
import uuid
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
THEMES = {
    "light": ("Tactile-Light", "Tactile-Light", "tactile-light"),
    "dark": ("Tactile-Dark", "Tactile-Dark", "tactile-dark"),
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dark", action="store_true", help="install Tactile Dark instead of Tactile Light")
    args = parser.parse_args()
    variant = "dark" if args.dark else "light"
    source_name, theme_name, plugin_id = THEMES[variant]
    source = ROOT / "plasma" / source_name
    marker = ".tactile-light-installed" if variant == "light" else ".tactile-dark-installed"
    marker_text = (
        "Owned by Tactile KDE install_plasma_style.py\n"
        if variant == "light"
        else "Owned by Tactile KDE install_plasma_style.py (dark)\n"
    )
    data_home = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share"))
    if not data_home.is_absolute():
        print("XDG_DATA_HOME must be an absolute path")
        return 2
    target = data_home / "plasma" / "desktoptheme" / theme_name
    metadata_path = source / "metadata.json"
    if not metadata_path.is_file():
        print(f"Missing Plasma Style package: {source}")
        return 2
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    if metadata.get("KPlugin", {}).get("Id") != plugin_id:
        print("Unexpected Plasma Style plugin ID")
        return 2
    if target.is_symlink():
        print(f"Refusing to replace symlink: {target}")
        return 1
    if target.exists() and (not (target / marker).is_file() or (target / marker).read_text() != marker_text):
        print(f"Refusing to replace an unowned theme directory: {target}")
        return 1

    target.parent.mkdir(parents=True, exist_ok=True)
    stage_root = Path(tempfile.mkdtemp(prefix=f".{theme_name}.stage-", dir=target.parent))
    staged = stage_root / theme_name
    backup = target.parent / f".{theme_name}.backup-{uuid.uuid4().hex}"
    old_moved = False
    try:
        shutil.copytree(source, staged, symlinks=False)
        (staged / marker).write_text(marker_text, encoding="utf-8")
        if not (staged / "widgets" / "panel-background.svgz").is_file():
            raise RuntimeError("the package has no Plasma panel background")
        if not (staged / "dialogs" / "background.svgz").is_file():
            raise RuntimeError("the package has no dialog background")
        required_surfaces = (
            "translucent/dialogs/background.svgz",
            "widgets/background.svgz",
            "translucent/widgets/background.svgz",
            "widgets/translucentbackground.svgz",
            "widgets/tooltip.svgz",
            "translucent/widgets/tooltip.svgz",
            "widgets/panel-background.svgz",
            "translucent/widgets/panel-background.svgz",
        )
        missing = [path for path in required_surfaces if not (staged / path).is_file()]
        if missing:
            raise RuntimeError(f"the package is missing visible popup surfaces: {', '.join(missing)}")
        for asset in staged.rglob("*.svgz"):
            ET.fromstring(gzip.decompress(asset.read_bytes()))
        for asset in staged.rglob("*.svg"):
            ET.parse(asset)
        if any(asset.is_symlink() for asset in staged.rglob("*")):
            raise RuntimeError("symlinks are not allowed in Plasma 6 theme packages")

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
    except Exception as error:
        if old_moved and backup.exists() and not target.exists():
            backup.rename(target)
        print(f"Install failed; previous theme was preserved: {error}")
        return 1
    finally:
        shutil.rmtree(stage_root, ignore_errors=True)

    print(f"Installed Plasma Style package: {target}")
    print("The install left all Plasma, icon, application-style, and color-scheme selections unchanged.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
