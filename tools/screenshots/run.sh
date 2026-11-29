#!/bin/bash
# SPDX-FileCopyrightText: 2026 Rok Krajnc <rok.krajnc@gmail.com>
# SPDX-License-Identifier: CC0-1.0
#
# run.sh <pidfile> <program> [arguments...]: inside the private session bus of shoot.sh, starts
# the stand-in daemon and the program, with their own configuration besides the colors and fonts
S=$(realpath "$(dirname "$0")")
PIDFILE=$1
shift
python3 "$S/standin.py" &
sleep 1
export XDG_CONFIG_HOME=$WORK/config XDG_STATE_HOME=$WORK/state XDG_DATA_HOME=$WORK/data XDG_CACHE_HOME=$WORK/cache
echo $$ > "$PIDFILE"
# PRESS: names of controls to press once the window is up, for pages the command line does not open
if [ -n "$PRESS" ]; then
    export QT_LINUX_ACCESSIBILITY_ALWAYS_ON=1
    # The registry is activated through systemd otherwise, which the private bus does not have
    /usr/libexec/at-spi2/at-spi-bus-launcher &
    sleep 0.5
    /usr/libexec/at-spi2/at-spi2-registryd &
    (sleep 3; eval "python3 \"$S/press.py\" $PRESS") &
fi
# AGAIN: arguments for a second start of the program once the window is up, which the first
# instance takes, e.g. --apps, which does not open the apps when the window starts (see README)
if [ -n "$AGAIN" ]; then
    (sleep 3; eval "\"$1\" $AGAIN") &
fi
exec "$@"
