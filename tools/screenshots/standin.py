#!/usr/bin/python3
# SPDX-FileCopyrightText: 2026 Rok Krajnc <rok.krajnc@gmail.com>
# SPDX-License-Identifier: CC0-1.0
#
# A stand-in for phonekompaniond with one made-up phone, for screenshots.
# STANDIN_SCENE: "" (idle, connected over adb), "in-call" (a call with Ana Novak, audio on the
# computer) or "pairing" (not connected over adb yet, so the mirroring settings can pair).
import json
import os
import dbus
import dbus.service
from dbus.mainloop.glib import DBusGMainLoop
from gi.repository import GLib

SERVICE = "io.github.rkrajnc.phonekompaniond"
PHONE_ID = "a3f1c9e27b5d4e80"
PROPS = "org.freedesktop.DBus.Properties"
SCENE = os.environ.get("STANDIN_SCENE", "")
IN_CALL = SCENE == "in-call"
PAIRING = SCENE == "pairing"
ADB = "" if PAIRING else "192.168.1.23:41235"

APPS = [
    ("Authenticator", "com.google.android.apps.authenticator2"),
    ("Calculator", "com.oneplus.calculator"),
    ("Calendar", "com.google.android.calendar"),
    ("Chrome", "com.android.chrome"),
    ("Clock", "com.google.android.deskclock"),
    ("Maps", "com.google.android.apps.maps"),
    ("Signal", "org.thoughtcrime.securesms"),
    ("Spotify", "com.spotify.music"),
    ("Weather", "net.oneplus.weather"),
]
LAUNCHERS = ["com.google.android.calendar", "org.thoughtcrime.securesms"]

CONTACTS = [
    ("Ana Novak", "+386 41 123 456"),
    ("Bojan Kranjc", "+386 31 234 567"),
    ("Cvetka Zupan", "+386 40 345 678"),
    ("Dragan Horvat", "+386 51 456 789"),
    ("Eva Kos", "+386 41 567 890"),
]


class Obj(dbus.service.Object):
    def __init__(self, bus, path, iface, props, settings=None):
        super().__init__(bus, path)
        self.iface = iface
        self.props = props
        self.sett = settings or {}

    @dbus.service.method(PROPS, in_signature="s", out_signature="a{sv}")
    def GetAll(self, iface):
        return dbus.Dictionary(self.props if iface == self.iface else {}, signature="sv")

    @dbus.service.method(PROPS, in_signature="ss", out_signature="v")
    def Get(self, iface, name):
        return self.props[name]


class Phones(Obj):
    IFACE = "io.github.rkrajnc.phonekompanion.phones"

    def __init__(self, bus):
        super().__init__(bus, "/phones", self.IFACE,
                         {"phones": dbus.Array([PHONE_ID], signature="s"), "kdeConnectRunning": True})

    @dbus.service.signal(IFACE)
    def phonesChanged(self):
        pass


class Phone(Obj):
    IFACE = "io.github.rkrajnc.phonekompanion.phone"

    def __init__(self, bus):
        super().__init__(bus, "/phones/" + PHONE_ID, self.IFACE, {
            "name": "OnePlus 13", "reachable": True, "callsConnected": True,
            "messagesAvailable": True, "filesAvailable": True})

    @dbus.service.method(IFACE, out_signature="s")
    def browseFiles(self):
        return ""


class Calls(Obj):
    IFACE = "io.github.rkrajnc.phonekompanion.calls"

    def __init__(self, bus):
        super().__init__(bus, "/phones/%s/calls" % PHONE_ID, self.IFACE, {
            "gatewayConnected": True, "telephonyAvailable": True,
            "pairedPhones": dbus.Dictionary({"AA:BB:CC:DD:EE:FF": "OnePlus 13"}, signature="sv"),
            "connectedPhones": dbus.Array(["AA:BB:CC:DD:EE:FF"], signature="s"),
            "callState": "active" if IN_CALL else "", "callName": "Ana Novak" if IN_CALL else "",
            "callNumber": "+386 41 123 456" if IN_CALL else "", "audioOnPc": IN_CALL,
            "microphoneMuted": False, "microphoneMuteSupported": True},
            {"useThisComputer": True, "autoConnect": True, "bluetoothPhone": ""})

    @dbus.service.method(IFACE, out_signature="a{sv}")
    def settings(self):
        return dbus.Dictionary(self.sett, signature="sv")

    @dbus.service.method(IFACE, in_signature="s", out_signature="s")
    def searchContacts(self, query):
        q = query.strip().lower()
        return json.dumps([{"name": n, "number": num} for n, num in CONTACTS if q in n.lower()])

    @dbus.service.signal(IFACE)
    def statusChanged(self):
        pass

    @dbus.service.signal(IFACE)
    def settingsChanged(self):
        pass


class Scrcpy(Obj):
    IFACE = "io.github.rkrajnc.phonekompanion.scrcpy"

    def __init__(self, bus):
        super().__init__(bus, "/phones/%s/scrcpy" % PHONE_ID, self.IFACE, {
            "missingTools": dbus.Array([], signature="s"), "networkReachable": True,
            "adbDevices": dbus.Array([ADB] if ADB else [], signature="s"),
            "adbSerial": ADB, "webcamDevice": "/dev/video10",
            "webcamName": "OnePlus 13 Camera", "webcamActive": False,
            "unavailableReason": "Turn on Wireless debugging on OnePlus 13, in Developer options or with the "
                                 "Wireless debugging quick settings tile." if PAIRING else ""},
            {"audio": True, "turnScreenOff": True, "keyboard": "", "extraOptions": "",
             "appDisplay": "phone", "appDensity": 0, "camera": "back", "cameraRotation": 0, "adbSerial": ""})

    @dbus.service.method(IFACE, out_signature="a{sv}")
    def settings(self):
        return dbus.Dictionary(self.sett, signature="sv")

    @dbus.service.method(IFACE)
    def findTools(self):
        pass

    @dbus.service.method(IFACE, out_signature="s")
    def apps(self):
        return json.dumps([{"name": n, "package": p} for n, p in APPS])

    @dbus.service.method(IFACE, out_signature="s")
    def refreshApps(self):
        # An empty answer, then appsChanged as the daemon does once adb listed them
        GLib.timeout_add(300, lambda: self.appsChanged("") and False)
        return ""

    @dbus.service.signal(IFACE, signature="s")
    def appsChanged(self, error):
        pass

    @dbus.service.method(IFACE, out_signature="as")
    def launchers(self):
        return dbus.Array(LAUNCHERS, signature="s")

    @dbus.service.method(IFACE, out_signature="s")
    def startQrPairing(self):
        # As adb's QR code for Wireless debugging, with a made-up name and password
        return "WIFI:T:ADB;S:studio-pk7Qz2;P:m4Xq81vTcB;;"

    @dbus.service.method(IFACE)
    def stopQrPairing(self):
        pass

    @dbus.service.signal(IFACE)
    def statusChanged(self):
        pass

    @dbus.service.signal(IFACE)
    def settingsChanged(self):
        pass


DBusGMainLoop(set_as_default=True)
bus = dbus.SessionBus()
name = dbus.service.BusName(SERVICE, bus)
objs = [Phones(bus), Phone(bus), Calls(bus), Scrcpy(bus)]
print("standin ready", flush=True)
GLib.MainLoop().run()
