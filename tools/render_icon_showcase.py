#!/usr/bin/env python3
"""Render a small showcase of Tactile Icons at common desktop sizes."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QGuiApplication, QImage, QPainter, QPen
from PySide6.QtSvg import QSvgRenderer


ROOT = Path(__file__).resolve().parents[1]
THEME = ROOT / "icons" / "Tactile-Icons"
OUTPUT = ROOT / "docs" / "screenshots" / "icon-showcase.png"
ICONS = (
    ("Firefox", "firefox.svg"),
    ("Dolphin", "org.kde.dolphin.svg"),
    ("Steam", "steam.svg"),
    ("VLC", "vlc.svg"),
    ("Spotify", "spotify-client.svg"),
    ("Octopi", "octopi.svg"),
    ("Kvantum", "kvantum.svg"),
    ("Windscribe", "windscribe.svg"),
)


def main() -> int:
    QGuiApplication([])
    width, height = 1120, 650
    margin, gap, card_width, card_height = 32, 16, 252, 224
    image = QImage(width, height, QImage.Format.Format_ARGB32_Premultiplied)
    image.fill(QColor("#eaf4f5"))

    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    painter.setPen(QColor("#214952"))
    painter.setFont(QFont("Noto Sans", 24, QFont.Weight.Bold))
    painter.drawText(QRectF(margin, 24, width - 2 * margin, 42), "Tactile Icons")
    painter.setPen(QColor("#54777c"))
    painter.setFont(QFont("Noto Sans", 12))
    painter.drawText(
        QRectF(margin, 67, width - 2 * margin, 28),
        "Dimensional favorites at application and panel scale",
    )

    for index, (label, filename) in enumerate(ICONS):
        path = THEME / "apps" / filename
        renderer = QSvgRenderer(str(path))
        if not path.is_file() or not renderer.isValid():
            painter.end()
            raise RuntimeError(f"Missing or invalid icon: {path}")
        col, row = index % 4, index // 4
        x = margin + col * (card_width + gap)
        y = 112 + row * (card_height + gap)
        card = QRectF(x, y, card_width, card_height)
        painter.setPen(QPen(QColor("#c5dcdd"), 1.2))
        painter.setBrush(QColor("#f9fdfd"))
        painter.drawRoundedRect(card, 16, 16)
        renderer.render(painter, QRectF(x + 56, y + 24, 140, 140))
        painter.setPen(QColor("#24464d"))
        painter.setFont(QFont("Noto Sans", 14, QFont.Weight.DemiBold))
        painter.drawText(
            QRectF(x + 12, y + 177, card_width - 24, 30),
            Qt.AlignmentFlag.AlignCenter,
            label,
        )

    painter.end()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    if not image.save(str(OUTPUT), "PNG"):
        raise RuntimeError(f"Could not save {OUTPUT}")
    print(f"Rendered {len(ICONS)} Tactile Icons to {OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
