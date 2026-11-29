#!/bin/bash
# SPDX-FileCopyrightText: 2026 Rok Krajnc <rok.krajnc@gmail.com>
# SPDX-License-Identifier: CC0-1.0
#
# geom.sh <width> <height> <pid>: sizes the window of the process and activates it, with a KWin script
S=$(realpath "$(dirname "$0")")
JS=$(mktemp --suffix=.js)
sed "s/%W%/$1/;s/%H%/$2/;s/%PID%/$3/" "$S/geom.js" > "$JS"
qdbus6 org.kde.KWin /Scripting org.kde.kwin.Scripting.unloadScript pkgeom >/dev/null
id=$(qdbus6 org.kde.KWin /Scripting org.kde.kwin.Scripting.loadScript "$JS" pkgeom)
qdbus6 org.kde.KWin /Scripting/Script$id org.kde.kwin.Script.run
sleep 0.5
qdbus6 org.kde.KWin /Scripting org.kde.kwin.Scripting.unloadScript pkgeom >/dev/null
rm -f "$JS"
