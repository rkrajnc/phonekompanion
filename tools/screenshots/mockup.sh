#!/bin/bash
# SPDX-FileCopyrightText: 2026 Rok Krajnc <rok.krajnc@gmail.com>
# SPDX-License-Identifier: CC0-1.0
#
# mockup.sh <script.py> <out.png>: runs a PyQt6 mockup offscreen with Breeze and the user's colors, at a scale of 1
S=$(realpath "$(dirname "$0")")
CONF=$(mktemp -d)
cp ~/.config/kdeglobals "$CONF/" 2>/dev/null
XDG_CONFIG_HOME=$CONF QT_QPA_PLATFORM=offscreen QT_QPA_PLATFORMTHEME=kde QT_SCALE_FACTOR=1 QT_STYLE_OVERRIDE=Breeze \
    python3 -I "$S/$1" "$2"
rm -rf "$CONF"
