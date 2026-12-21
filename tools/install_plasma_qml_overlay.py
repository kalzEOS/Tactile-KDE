#!/usr/bin/env python3
"""Install a reversible user-local Plasma QML overlay for raised idle ToolButtons."""

from __future__ import annotations

import os
from pathlib import Path
import shutil
import tempfile
import uuid

ROOT = Path(__file__).resolve().parents[1]
OVERRIDE = ROOT / "plasma" / "qml" / "FlatButtonBackground.qml"
MODULE_RELATIVE = Path("org/kde/plasma/components")
TARGET_NAME = "oxylite-tactile-qml"
OWNER_MARKER = ".oxylite-tactile-qml-owned"
OWNER_TEXT = "Owned by oxylite-skeuomorphic-kde install_plasma_qml_overlay.py\n"
ENV_MARKER = "# Oxylite Tactile Plasma components; remove with uninstall_plasma_qml_overlay.py"


def qml_source() -> Path:
    for candidate in (
        Path("/usr/lib/qt6/qml/org/kde/plasma/components"),
        Path("/usr/lib64/qt6/qml/org/kde/plasma/components"),
    ):
        if (candidate / "qmldir").is_file():
            return candidate
    raise RuntimeError("Could not locate the installed Plasma 6 components QML module")


def main() -> int:
    data_home = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share"))
    config_home = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    if not data_home.is_absolute() or not config_home.is_absolute():
        print("XDG_DATA_HOME and XDG_CONFIG_HOME must be absolute paths")
        return 2
    source = qml_source()
    source_qmldir = (source / "qmldir").read_text(encoding="utf-8")
    prefer_line = "prefer :/qt/qml/org/kde/plasma/components/"
    if prefer_line not in source_qmldir or "internal FlatButtonBackground" not in source_qmldir:
        print("The installed Plasma components qmldir has an unexpected layout")
        return 2
    if not OVERRIDE.is_file():
        print(f"Missing local QML override: {OVERRIDE}")
        return 2

    target = data_home / TARGET_NAME
    marker = target / OWNER_MARKER
    env_file = config_home / "plasma-workspace" / "env" / "oxylite-tactile-qml.sh"
    env_path = target / "qml"
    env_contents = (
        f"{ENV_MARKER}\n"
        f"oxylite_qml_path={env_path}\n"
        'case ":${QML_IMPORT_PATH-}:" in\n'
        '    *":$oxylite_qml_path:"*) ;;\n'
        '    *) export QML_IMPORT_PATH="$oxylite_qml_path${QML_IMPORT_PATH:+:$QML_IMPORT_PATH}" ;;\n'
        "esac\n"
        "unset oxylite_qml_path\n"
    )
    if target.is_symlink():
        print(f"Refusing to replace symlink: {target}")
        return 1
    if target.exists() and (not marker.is_file() or marker.read_text(encoding="utf-8") != OWNER_TEXT):
        print(f"Refusing to replace an unowned QML overlay: {target}")
        return 1
    if env_file.exists():
        current_env = env_file.read_text(encoding="utf-8")
        if ENV_MARKER not in current_env:
            print(f"Refusing to replace an existing Plasma environment script: {env_file}")
            return 1

    target.parent.mkdir(parents=True, exist_ok=True)
    env_file.parent.mkdir(parents=True, exist_ok=True)
    stage_root = Path(tempfile.mkdtemp(prefix=f".{TARGET_NAME}.stage-", dir=target.parent))
    staged = stage_root / TARGET_NAME
    backup = target.parent / f".{TARGET_NAME}.backup-{uuid.uuid4().hex}"
    old_target_moved = False
    old_env = env_file.read_bytes() if env_file.exists() else None
    try:
        module = staged / "qml" / MODULE_RELATIVE
        module.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(source, module, symlinks=False)
        local_qmldir = module / "qmldir"
        local_qmldir.write_text(
            "\n".join(line for line in source_qmldir.splitlines() if line != prefer_line) + "\n",
            encoding="utf-8",
        )
        shutil.copy2(OVERRIDE, module / "private" / "FlatButtonBackground.qml")
        (staged / OWNER_MARKER).write_text(OWNER_TEXT, encoding="utf-8")

        staged_qmldir = (module / "qmldir").read_text(encoding="utf-8")
        if "prefer :/qt/qml/org/kde/plasma/components/" in staged_qmldir:
            raise RuntimeError("the module still redirects QML to its compiled resource")
        if not (module / "liborg_kde_plasmacomponents3.so").is_file():
            raise RuntimeError("the staged Plasma components module has no native plugin")

        if target.exists():
            target.rename(backup)
            old_target_moved = True
        staged.rename(target)
        env_file.write_text(env_contents, encoding="utf-8")
        env_file.chmod(0o644)
        if old_target_moved:
            shutil.rmtree(backup)
    except Exception as error:
        if env_file.exists() and env_file.read_text(encoding="utf-8").startswith(ENV_MARKER):
            if old_env is None:
                env_file.unlink()
            else:
                env_file.write_bytes(old_env)
        if old_target_moved and backup.exists():
            if target.exists():
                shutil.rmtree(target)
            backup.rename(target)
        elif target.exists() and marker.exists():
            shutil.rmtree(target)
        print(f"Install failed; previous user overlay was preserved: {error}")
        return 1
    finally:
        shutil.rmtree(stage_root, ignore_errors=True)

    print(f"Installed user-local Plasma QML overlay: {target}")
    print(f"Added a Plasma-session import path: {env_file}")
    print("The override changes idle flat-button surfaces only; existing hover and pressed layers stay in Plasma QML.")
    print("Log out and back in for Plasma to load the added import path. No system files were changed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
