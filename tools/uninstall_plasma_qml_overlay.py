#!/usr/bin/env python3
"""Remove only the user-local Plasma QML overlay installed by this project."""

from __future__ import annotations

import os
from pathlib import Path
import shutil

TARGET_NAME = "oxylite-tactile-qml"
OWNER_MARKER = ".oxylite-tactile-qml-owned"
OWNER_TEXT = "Owned by oxylite-skeuomorphic-kde install_plasma_qml_overlay.py\n"
ENV_MARKER = "# Oxylite Tactile Plasma components; remove with uninstall_plasma_qml_overlay.py"


def main() -> int:
    data_home = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share"))
    config_home = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    target = data_home / TARGET_NAME
    marker = target / OWNER_MARKER
    env_file = config_home / "plasma-workspace" / "env" / "oxylite-tactile-qml.sh"
    if not marker.is_file() or marker.read_text(encoding="utf-8") != OWNER_TEXT:
        print(f"Refusing to remove an unowned QML overlay: {target}")
        return 1
    if env_file.exists() and ENV_MARKER not in env_file.read_text(encoding="utf-8"):
        print(f"Refusing to remove an unrelated Plasma environment script: {env_file}")
        return 1

    if env_file.exists():
        env_file.unlink()
    shutil.rmtree(target)
    try:
        env_dir = env_file.parent
        if env_dir.exists() and not any(env_dir.iterdir()):
            env_dir.rmdir()
    except OSError:
        pass
    print(f"Removed user-local Plasma QML overlay: {target}")
    print("Log out and back in to return to Plasma's shipped component package.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
