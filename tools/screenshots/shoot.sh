#!/bin/bash
# SPDX-FileCopyrightText: 2026 Rok Krajnc <rok.krajnc@gmail.com>
# SPDX-License-Identifier: CC0-1.0
#
# shoot.sh <out.png> <width> <height> <program> [arguments...]
# Starts the program next to the stand-in daemon on a private session bus, sizes and activates
# its window, takes a screenshot of the window with its frame and shadow, scaled to 1x, and quits.
# WORK, if set, is a prepared directory with config/, data/, ... for the program; SHOOT_LOG, if
# set, gets the output of the program and the stand-in; SHOOT_DELAY is how long to wait for the window.
set -e
S=$(realpath "$(dirname "$0")")
OUT=$(realpath "$1") W=$2 H=$3
shift 3
OWN_WORK=
if [ -z "$WORK" ]; then
    WORK=$(mktemp -d) OWN_WORK=1
fi
export WORK
mkdir -p "$WORK/config"
[ -e "$WORK/config/kdeglobals" ] || cp ~/.config/kdeglobals "$WORK/config/"
PIDFILE=$WORK/pid
rm -f "$PIDFILE"
setsid dbus-run-session -- "$S/run.sh" "$PIDFILE" "$@" > "$WORK/log" 2>&1 &
PGID=$!
trap 'kill -- -$PGID 2>/dev/null || true; [ -n "$SHOOT_LOG" ] && cp "$WORK/log" "$SHOOT_LOG"; [ -n "$OWN_WORK" ] && rm -rf "$WORK"' EXIT
sleep ${SHOOT_DELAY:-5}
"$S/geom.sh" "$W" "$H" "$(cat "$PIDFILE")"
sleep 1
RAW=$(mktemp --suffix=.png)
spectacle -b -n -a -o "$RAW"
sleep 2
# Spectacle saves in device pixels; the screenshots are at a scale of 1
SCALE=$(qdbus6 org.kde.KWin /KWin org.kde.KWin.supportInformation | sed -n 's/^Scale: *//p' | head -1)
magick "$RAW" -resize "$(awk "BEGIN{print 100/${SCALE:-1}}")%" -strip "$OUT"
rm -f "$RAW"
echo "$OUT: $(magick identify -format '%wx%h' "$OUT")"
