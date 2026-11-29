#!/bin/bash
# SPDX-FileCopyrightText: 2026 Rok Krajnc <rok.krajnc@gmail.com>
# SPDX-License-Identifier: CC0-1.0
#
# make-all.sh [name...]: makes the screenshots in docs/images, and the copies in doc/ that the
# AppStream file and the README use; all of them, or the ones named, e.g. "tray-menu files".
# APP is the phonekompanion to show, by default build/bin/phonekompanion of the repository.
set -e
S=$(realpath "$(dirname "$0")")
REPO=$(realpath "$S/../..")
IMAGES=$REPO/docs/images
APP=${APP:-$REPO/build/bin/phonekompanion}
ID=a3f1c9e27b5d4e80
ALL="screenshot-phone screenshot-dialer in-call open-app mirroring-settings files tray-menu"

if [ ! -x "$APP" ]; then
    echo "No $APP; build it first, or set APP" >&2
    exit 1
fi

for name in ${@:-$ALL}; do
    out=$IMAGES/$name.png
    case $name in
    screenshot-phone)
        "$S/shoot.sh" "$out" 1000 700 "$APP" --phone $ID
        cp "$out" "$REPO/doc/"
        ;;
    screenshot-dialer)
        # A tel: link fills in the search
        "$S/shoot.sh" "$out" 1240 700 "$APP" tel:an
        cp "$out" "$REPO/doc/"
        ;;
    in-call)
        STANDIN_SCENE=in-call "$S/shoot.sh" "$out" 1100 700 "$APP" --dialer
        ;;
    open-app)
        # --apps opens the apps only once the window is up, see the README
        AGAIN="--phone $ID --apps" SHOOT_DELAY=6 "$S/shoot.sh" "$out" 1100 700 "$APP" --phone $ID
        ;;
    mirroring-settings)
        STANDIN_SCENE=pairing PRESS='"Pair…" "Show QR Code"' SHOOT_DELAY=9 \
            "$S/shoot.sh" "$out" 1100 800 "$APP" --phone $ID
        ;;
    files)
        SHOOT_DELAY=6 "$S/files.sh" "$out"
        ;;
    tray-menu)
        "$S/mockup.sh" tray-menu.py "$out"
        ;;
    *)
        echo "Unknown screenshot $name; one of: $ALL" >&2
        exit 1
        ;;
    esac
done
