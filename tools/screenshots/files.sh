#!/bin/bash
# SPDX-FileCopyrightText: 2026 Rok Krajnc <rok.krajnc@gmail.com>
# SPDX-License-Identifier: CC0-1.0
#
# files.sh <out.png>: Dolphin showing a made-up phone's storage, as Browse Files opens it.
# KDE Connect adds the phone to Places and redirects into its single storage, so the breadcrumb
# reads "OnePlus 13 > Internal storage"; here a Places entry of that name points at local folders.
set -e
S=$(realpath "$(dirname "$0")")
export WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT
PHONE=$WORK/phone
STORAGE="$PHONE/Internal storage"
for d in Alarms Android Audiobooks DCIM Documents Download Movies Music Notifications Pictures Podcasts Recordings Ringtones; do
    mkdir -p "$STORAGE/$d"
done
mkdir -p "$WORK/config" "$WORK/data" "$WORK/home"
cp ~/.config/kdeglobals "$WORK/config/"
cat > "$WORK/config/dolphinrc" <<EOT
[General]
ShowSpaceInfo=false
ShowZoomSlider=true
RememberOpenedTabs=false
Version=202

[MainWindow]
MenuBar=Disabled
EOT
# Without a saved state Dolphin shows all its panels, the terminal too; this one has only Places
mkdir -p "$WORK/state"
cat > "$WORK/state/dolphinstaterc" <<EOT
[State]
RestorePositionForNextInstance=false
State=AAAA/wAAAAD9AAAAAwAAAAAAAAC0AAABbfwCAAAAAvsAAAAWAGYAbwBsAGQAZQByAHMARABvAGMAawAAAAAuAAAAsQAAAFMA////+wAAABQAcABsAGEAYwBlAHMARABvAGMAawEAAADgAAAAuwAAAFMA////AAAAAQAAALQAAAFt/AIAAAAB+wAAABAAaQBuAGYAbwBEAG8AYwBrAAAAAC4AAAFtAAABDAD///8AAAADAAAD6AAAALT8AQAAAAH7AAAAGAB0AGUAcgBtAGkAbgBhAGwARABvAGMAawAAAAAAAAAD6AAAAK0A////AAACfgAAAW0AAAAEAAAABAAAAAgAAAAI/AAAAAEAAAACAAAAAQAAABYAbQBhAGkAbgBUAG8AbwBsAEIAYQByAQAAAAD/////AAAAAAAAAAA=
EOT
place() { # url title icon id
    cat <<EOT
 <bookmark href="$1">
  <title>$2</title>
  <info>
   <metadata owner="http://freedesktop.org"><bookmark:icon name="$3"/></metadata>
   <metadata owner="http://www.kde.org"><ID>1700000000/$4</ID><isSystemItem>true</isSystemItem></metadata>
  </info>
 </bookmark>
EOT
}
{
    cat <<EOT
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE xbel>
<xbel xmlns:bookmark="http://www.freedesktop.org/standards/desktop-bookmarks" xmlns:kdepriv="http://www.kde.org/kdepriv" xmlns:mime="http://www.freedesktop.org/standards/shared-mime-info">
 <info>
  <metadata owner="http://www.kde.org">
   <kde_places_version>4</kde_places_version>
   <GroupState-Remote-IsHidden>true</GroupState-Remote-IsHidden>
   <GroupState-Devices-IsHidden>true</GroupState-Devices-IsHidden>
   <GroupState-RemovableDevices-IsHidden>true</GroupState-RemovableDevices-IsHidden>
   <GroupState-Tags-IsHidden>true</GroupState-Tags-IsHidden>
   <GroupState-RecentlySaved-IsHidden>true</GroupState-RecentlySaved-IsHidden>
   <GroupState-SearchFor-IsHidden>true</GroupState-SearchFor-IsHidden>
   <withRecentlyUsed>false</withRecentlyUsed>
   <withBaloo>false</withBaloo>
  </metadata>
 </info>
EOT
    place "file://$WORK/home" Home user-home 0
    place "file://$WORK/home/Desktop" Desktop user-desktop 1
    place "file://$WORK/home/Documents" Documents folder-documents 2
    place "file://$WORK/home/Downloads" Downloads folder-downloads 3
    place "file://$PHONE" "OnePlus 13" smartphone 4
    place "trash:/" Trash user-trash 5
    # Hidden, as KDE adds them otherwise; the hidden groups keep the computer's own drives and shares out
    place "recentlyused:/files" "Recent Files" document-open-recent 6 | sed 's|<isSystemItem>true</isSystemItem>|&<IsHidden>true</IsHidden>|'
    place "recentlyused:/locations" "Recent Locations" folder-open-recent 7 | sed 's|<isSystemItem>true</isSystemItem>|&<IsHidden>true</IsHidden>|'
    echo '</xbel>'
} > "$WORK/data/user-places.xbel"
mkdir -p "$WORK/home/"{Desktop,Documents,Downloads}
"$S/shoot.sh" "$1" 1000 620 dolphin --new-window "$STORAGE"
