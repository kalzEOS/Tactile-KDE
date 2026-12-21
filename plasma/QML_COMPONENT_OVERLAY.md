# User-local Plasma component overlay

Plasma 6's `FlatButtonBackground.qml` intentionally leaves flat ToolButtons
transparent at rest. When a theme supplies `toolbutton-hover`, Plasma also
suppresses its `shadow` frame at rest. The Plasma Style SVG alone therefore
cannot show the idle raised face while retaining the existing custom hover
surface.

The small override in `qml/FlatButtonBackground.qml` enables the theme's
existing `widgets/button.svgz` shadow only while the flat control is idle. The
existing hover, checked, pressed, focus, padding, and geometry paths remain in
Plasma's QML component. The Plasma Style also gives the formerly transparent
`viewitem` normal state a restrained raised surface; this covers flat rows and
tiles throughout Plasma while leaving their hover/selection states unchanged.

The installer copies the installed `org.kde.plasma.components` module into the
user data directory, removes its Qt resource `prefer` directive so the local
QML sources are used, replaces only `FlatButtonBackground.qml`, and adds that
directory to `QML_IMPORT_PATH` through one owned Plasma session environment
script. System Plasma files and theme/color selections are not modified.

Install and remove with:

```sh
python3 tools/install_plasma_qml_overlay.py
python3 tools/uninstall_plasma_qml_overlay.py
```

Plasma reads the import-path script at session startup, so sign out and back in
after either operation. Re-run the installer after a Plasma component package
update to refresh the copied module against the installed version. The copied
QML source retains KDE's LGPL notices; its native plugin is copied from the
same installed Plasma module.
