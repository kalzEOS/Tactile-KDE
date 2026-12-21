#!/usr/bin/env python3
"""Render the Plasma SVG frames through KDE's installed KSvg QML engine."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

from PySide6.QtCore import QUrl, QTimer
from PySide6.QtGui import QGuiApplication
from PySide6.QtQuick import QQuickView

ROOT = Path(__file__).resolve().parents[1]
QML = ROOT / "tools" / "plasma_style_ksvg_preview.qml"
DEFAULT_THEME = Path.home() / ".local" / "share" / "plasma" / "desktoptheme" / "Tactile-Light"
DEFAULT_DARK_THEME = Path.home() / ".local" / "share" / "plasma" / "desktoptheme" / "Tactile-Dark"
DEFAULT_QML_IMPORT = Path.home() / ".local" / "share" / "oxylite-tactile-qml" / "qml"
DEFAULT_OUTPUT = ROOT / "docs" / "screenshots" / "plasma-style-ksvg-preview.png"
DEFAULT_DARK_OUTPUT = ROOT / "docs" / "screenshots" / "plasma-style-ksvg-preview-dark.png"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dark", action="store_true", help="render the dark style and palette")
    parser.add_argument("--theme", type=Path, help="Theme directory to render")
    parser.add_argument("--output", type=Path, help="Output PNG path")
    parser.add_argument(
        "--qml-import-path", type=Path,
        default=DEFAULT_QML_IMPORT if DEFAULT_QML_IMPORT.is_dir() else None,
        help="Prepend a user QML module overlay for preview",
    )
    args = parser.parse_args()
    theme = (args.theme or (DEFAULT_DARK_THEME if args.dark else DEFAULT_THEME)).resolve()
    output = args.output or (DEFAULT_DARK_OUTPUT if args.dark else DEFAULT_OUTPUT)
    app = QGuiApplication.instance() or QGuiApplication(sys.argv[:1])
    view = QQuickView()
    if args.qml_import_path:
        view.engine().addImportPath(str(args.qml_import_path.resolve()))
    view.engine().rootContext().setContextProperty("themeBase", str(theme.parent))
    view.engine().rootContext().setContextProperty("themeName", theme.name)
    view.engine().rootContext().setContextProperty("previewDark", args.dark)
    view.setResizeMode(QQuickView.ResizeMode.SizeRootObjectToView)
    view.resize(1280, 870)
    view.setSource(QUrl.fromLocalFile(str(QML)))
    if view.status() == QQuickView.Status.Error:
        for error in view.errors():
            print(error.toString(), file=sys.stderr)
        return 1
    view.show()
    QTimer.singleShot(900, app.quit)
    app.exec()
    image = view.grabWindow()
    if image.isNull() or not image.save(str(output), "PNG"):
        print("KSvg did not produce a usable preview image", file=sys.stderr)
        return 1
    print(f"Rendered {theme} with KDE KSvg: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
