# Tactile KDE
This is a collection of color schemes, themes, and icons that I put together primarily for my own personal use and uploaded here as a backup and to share with anyone who might enjoy them. It's an ongoing personal project, so some things may be imperfect or inconsistent, and that's okay. Feel free to use, modify, or build upon it to suit your own preferences.
Tactile KDE is an independent collection of dimensional themes for KDE Plasma
6. It brings a shared tactile style to Plasma, Qt applications, icons, and
Konsole, with light and dark variants where applicable.

![Tactile Light Plasma preview](docs/screenshots/plasma-style-ksvg-preview.png)

![Tactile Dark Plasma preview](docs/screenshots/plasma-style-ksvg-preview-dark.png)

![Tactile Icons showcase: Firefox, Dolphin, Steam, VLC, Spotify, Octopi, Kvantum, and Windscribe](docs/screenshots/icon-showcase.png)

## Included

- **Plasma Style:** Tactile Light and Tactile Dark
- **Icons:** Tactile Icons, shared by both color modes
- **KDE color schemes:** Tactile Light and Tactile Dark
- **Kvantum:** TactileLight and TactileDark (Kvantum identifiers cannot contain spaces)
- **Konsole:** Tactile Light and Tactile Dark
- A Plasma component overlay that gives idle tool buttons the matching raised surface

## Install

Requires KDE Plasma 6 and Python 3. Install for your current user with:

```sh
python3 install.py --dry-run
python3 install.py
```

The installer writes only to your user data and configuration directories. It
does not need `sudo` and does not activate any style or color scheme. Select
the components you want in System Settings, Kvantum Manager, and Konsole.
Sign out and back in after installation so Plasma can load its component
overlay.

The scripts in `tools/` can remove the installed icon theme and Plasma
component overlay. They refuse to remove the icon theme while it is selected.

## Recolor folder icons

Tactile Icons includes the upstream `recolor_folders.py` utility. It changes
the folder colors throughout the SVG theme and updates the generic folder icon
used by Dolphin. It also regenerates matching PNG icons, which requires
`rsvg-convert` from librsvg. It changes the installed theme files, so run it
from your installed copy to keep your Git checkout untouched.

Preview the files that would be changed, then apply a color:

```sh
cd ~/.local/share/icons/Tactile-Icons
python3 recolor_folders.py blue --list
python3 recolor_folders.py blue
```

Available colors are black, blue, brown, cyan, green, grey, lime, magenta,
orange, pink, purple, red, teal, violet, and yellow. The pink, purple, teal,
and lime palettes are derived from the existing folder gradients to preserve
their shading and depth. Replace `blue` with another color to switch palettes.

## Preview rendering

The bundled Plasma previews use KDE's KSvg renderer. On a Plasma 6 system with
PySide6 available, regenerate them from the installed styles with:

```sh
QT_QPA_PLATFORM=offscreen python3 tools/render_plasma_ksvg_preview.py
QT_QPA_PLATFORM=offscreen python3 tools/render_plasma_ksvg_preview.py --dark
```

Regenerate the curated icon showcase with:

```sh
QT_QPA_PLATFORM=offscreen python3 tools/render_icon_showcase.py
```

## Attribution

Tactile KDE is independent and is not affiliated with Oxylite or KDE. The icon
collection retains and adapts artwork from [Oxylite Icons by mx-2 and its
contributors](https://github.com/mx-2/oxylite-icon-theme). Its upstream README
and per-file `licenses.yml` are included with the icon files. The Plasma Style
uses geometry and metrics from KDE's Oxygen theme. See
[`docs/ATTRIBUTION.md`](docs/ATTRIBUTION.md) for notices and redistribution
notes.

Application names, logos, and marks remain the property of their respective
owners. Tactile KDE does not claim ownership of third-party marks.

Tactile KDE's original work is licensed under GPLv3; see [`LICENSE`](LICENSE).
Third-party artwork retains its own license and attribution, as documented in
[`docs/ATTRIBUTION.md`](docs/ATTRIBUTION.md) and the icon theme's
`licenses.yml`.

## Repository layout

- `icons/` — shared Tactile Icons theme
- `plasma/` — light and dark Plasma Styles and QML support
- `qt/` — Kvantum, KDE color schemes, and Konsole schemes
- `tools/` — installers, removers, and the Plasma preview renderer
