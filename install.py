#!/usr/bin/env python3
"""Install the Tactile KDE collection for the current user."""

from __future__ import annotations

import argparse
import configparser
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import uuid
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parent
KVANTUM_THEMES = (
    (ROOT / "qt/Kvantum/TactileLight", "KvOxyliteTactile", "TactileLight"),
    (ROOT / "qt/Kvantum/TactileDark", "KvOxyliteTactileDark", "TactileDark"),
)
MARKER = ".tactile-kde-installed"
MARKER_TEXT = "Owned by the Tactile KDE collection installer\n"


def data_home() -> Path:
    value = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share"))
    if not value.is_absolute():
        raise RuntimeError("XDG_DATA_HOME must be an absolute path")
    return value


def config_home() -> Path:
    value = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    if not value.is_absolute():
        raise RuntimeError("XDG_CONFIG_HOME must be an absolute path")
    return value


def validate_sources() -> tuple[list[Path], list[tuple[Path, str]]]:
    colors = sorted((ROOT / "qt/ColorSchemes").glob("*.colors"))
    terminals = sorted((ROOT / "qt/Konsole").glob("*.colorscheme"))
    if len(colors) < 2:
        raise RuntimeError("both KDE color schemes must be present under qt/ColorSchemes")
    if not terminals:
        raise RuntimeError("add at least one Konsole color scheme under qt/Konsole")
    for path in colors:
        parser = configparser.ConfigParser(interpolation=None)
        parser.read(path, encoding="utf-8")
        if "General" not in parser or not parser["General"].get("Name"):
            raise RuntimeError(f"invalid KDE color scheme: {path}")
    for source, source_name, _theme_name in KVANTUM_THEMES:
        svg = source / f"{source_name}.svg"
        kvconfig = source / f"{source_name}.kvconfig"
        palette = source / f"{source_name}.colors"
        if not all(path.is_file() for path in (svg, kvconfig, palette)):
            raise RuntimeError(f"incomplete Kvantum package: {source}")
        ET.parse(svg)
    return terminals, KVANTUM_THEMES


def preflight_file(source: Path, target: Path) -> None:
    if target.is_symlink():
        raise RuntimeError(f"refusing to replace symlink: {target}")
    if target.exists() and target.read_bytes() != source.read_bytes():
        raise RuntimeError(f"target already exists with different content: {target}")


def package_matches(source: Path, target: Path) -> bool:
    return all(
        (target / relative).is_file()
        and (target / relative).read_bytes() == path.read_bytes()
        for path in source.rglob("*")
        if path.is_file()
        for relative in (path.relative_to(source),)
    )


def install_package(source: Path, source_name: str, target: Path) -> None:
    marker = target / MARKER
    if target.is_symlink():
        raise RuntimeError(f"refusing to replace symlink: {target}")
    if target.exists() and marker.is_file() and marker.read_text(encoding="utf-8") != MARKER_TEXT:
        raise RuntimeError(f"unrecognized ownership marker in {target}")
    if target.exists() and not marker.exists() and not package_matches(source, target):
        raise RuntimeError(f"refusing to replace an unowned Kvantum theme: {target}")

    target.parent.mkdir(parents=True, exist_ok=True)
    stage_root = Path(tempfile.mkdtemp(prefix=f".{target.name}.stage-", dir=target.parent))
    staged = stage_root / target.name
    backup = target.parent / f".{target.name}.backup-{uuid.uuid4().hex}"
    moved_old = False
    try:
        if target.exists():
            shutil.copytree(target, staged)
            for file in source.iterdir():
                if file.is_file():
                    destination_name = file.name.replace(source_name, target.name)
                    shutil.copy2(file, staged / destination_name)
        else:
            shutil.copytree(source, staged)
            for file in source.iterdir():
                if file.is_file() and source_name in file.name:
                    (staged / file.name).rename(staged / file.name.replace(source_name, target.name))
        (staged / MARKER).write_text(MARKER_TEXT, encoding="utf-8")
        if target.exists():
            target.rename(backup)
            moved_old = True
        staged.rename(target)
        if moved_old:
            shutil.rmtree(backup)
    except Exception:
        if moved_old and backup.exists():
            if target.exists():
                shutil.rmtree(target)
            backup.rename(target)
        raise
    finally:
        shutil.rmtree(stage_root, ignore_errors=True)


def install_file(source: Path, target: Path) -> None:
    preflight_file(source, target)
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        return
    temp_path = target.with_name(f".{target.name}.tactile-tmp")
    shutil.copy2(source, temp_path)
    temp_path.replace(target)


def run(script: str, *args: str, env: dict[str, str]) -> None:
    subprocess.run([sys.executable, str(ROOT / "tools" / script), *args], check=True, env=env)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="validate and list targets without installing")
    args = parser.parse_args()
    try:
        terminal_schemes, themes = validate_sources()
        data = data_home()
        config = config_home()
        for color in sorted((ROOT / "qt/ColorSchemes").glob("*.colors")):
            preflight_file(color, data / "color-schemes" / color.name)
        for scheme in terminal_schemes:
            preflight_file(scheme, data / "konsole" / scheme.name)
        for source, _source_name, theme_name in themes:
            target = config / "Kvantum" / theme_name
            if target.exists() and not (target / MARKER).exists() and not package_matches(source, target):
                raise RuntimeError(f"refusing to replace an unowned Kvantum theme: {target}")

        print("Tactile KDE components:")
        print(f"  icon theme -> {data / 'icons' / 'Tactile-Icons'}")
        print(f"  Plasma light/dark styles -> {data / 'plasma' / 'desktoptheme'}")
        print(f"  KDE color schemes -> {data / 'color-schemes'}")
        print(
            "  Kvantum TactileLight/TactileDark -> "
            f"{config / 'Kvantum' / 'TactileLight'} and {config / 'Kvantum' / 'TactileDark'}"
        )
        print(f"  Konsole color schemes ({len(terminal_schemes)}) -> {data / 'konsole'}")
        print("  Plasma QML component overlay -> included")
        if args.dry_run:
            print("Dry run complete; no files were changed.")
            return 0

        env = os.environ.copy()
        env["XDG_DATA_HOME"] = str(data)
        env["XDG_CONFIG_HOME"] = str(config)
        run("install_icon_theme.py", env=env)
        run("install_plasma_style.py", env=env)
        run("install_plasma_style.py", "--dark", env=env)
        run("install_plasma_qml_overlay.py", env=env)
        for source, source_name, theme_name in themes:
            install_package(source, source_name, config / "Kvantum" / theme_name)
        for color in sorted((ROOT / "qt/ColorSchemes").glob("*.colors")):
            install_file(color, data / "color-schemes" / color.name)
        for scheme in terminal_schemes:
            install_file(scheme, data / "konsole" / scheme.name)
    except (OSError, RuntimeError, subprocess.CalledProcessError, configparser.Error, ET.ParseError) as error:
        print(f"Install stopped: {error}", file=sys.stderr)
        return 1

    print("Tactile KDE installed for this user; no themes or color schemes were activated.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
