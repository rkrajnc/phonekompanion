<!--
SPDX-FileCopyrightText: 2026 Rok Krajnc <rok.krajnc@gmail.com>
SPDX-License-Identifier: CC0-1.0
-->

# Screenshots

The screenshots in `docs/images` and `doc/` show one made-up phone, the "OnePlus 13", with
made-up contacts, apps and numbers. These scripts make them again, in a running Plasma 6 Wayland
session:

```
tools/screenshots/make-all.sh                     # all of them
tools/screenshots/make-all.sh tray-menu files     # some of them
APP=~/build/phonekompanion/bin/phonekompanion tools/screenshots/make-all.sh
```

Windows open and close on the desktop while it runs; leave the mouse and the keyboard alone
until it is done. It needs `python3-dbus-python`, `python3-gobject` with AT-SPI (`typelib-1_0-Atspi-2_0`),
`python3-PyQt6`, ImageMagick, Spectacle and Dolphin.

## How

- **The window** (`shoot.sh`): the app from the build runs on its own D-Bus session bus
  (`dbus-run-session`), next to `standin.py`, which answers for phonekompaniond with the phone,
  so the real service and phones are not touched. The app gets its own configuration directories,
  with a copy of `kdeglobals` for the colors and fonts. A KWin script (`geom.sh`) sizes and
  activates the window, found by its process id, and Spectacle takes it with its frame and
  shadow. The image is scaled down to a scale of 1, as the others are.
- **Scenes**: `STANDIN_SCENE=in-call` gives a call with Ana Novak, `pairing` a phone not yet
  connected over adb. Pages the command line does not open are reached by pressing their
  buttons over AT-SPI: `PRESS='"Pair…" "Show QR Code"'` (`press.py`; `atspi-tree.py` lists
  the names). `AGAIN` starts the app a second time with other arguments once the window is up.
- **Files** (`files.sh`): Dolphin, with its own configuration, in made-up folders. A Places
  entry "OnePlus 13" points at them, so the breadcrumb reads as with KDE Connect's
  `kdeconnect://` place. The Devices and Remote groups of Places are hidden, so the computer's
  own drives and network shares stay out.
- **The tray menu** (`tray-menu.py`, through `mockup.sh`): a real `QMenu` in the Breeze style,
  rendered offscreen with the entries of `src/daemon/tray.cpp`, over a drawn panel. The tray
  menu lives in plasmashell, so it cannot be taken from the app.

`messages.png`, `call-notification.png` and `krunner.png` are older mockups, not made here:
the conversations come from KDE Connect, and the notification and KRunner live in plasmashell.

## Known quirks

- `--apps` on the first start leaves the window on the phone's page, so `open-app` starts the
  app a second time with `--apps`.
- The Mirroring Settings page is wider than its column, so `mirroring-settings` shows its right
  edge cut off.
