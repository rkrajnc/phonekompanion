#!/usr/bin/python3
# SPDX-FileCopyrightText: 2026 Rok Krajnc <rok.krajnc@gmail.com>
# SPDX-License-Identifier: CC0-1.0
#
# press.py <name>...: presses the app's visible controls with these names in turn, through
# AT-SPI, waiting for each to show up; for pages the command line does not open. "name@2"
# presses the second control of that name, in the order of the accessibility tree.
import sys
import time
import gi
gi.require_version("Atspi", "2.0")
from gi.repository import Atspi

def press_index(node):
    action = node.get_action_iface()
    if not action:
        return -1
    names = [action.get_action_name(i) for i in range(action.get_n_actions())]
    return names.index("Press") if "Press" in names else -1


def find_all(node, name, found, depth=0):
    if node is None or depth > 60:
        return found
    try:
        if node.get_name() == name and press_index(node) >= 0 \
                and node.get_state_set().contains(Atspi.StateType.SHOWING):
            found.append(node)
        for i in range(node.get_child_count()):
            find_all(node.get_child_at_index(i), name, found, depth + 1)
    except gi.repository.GLib.Error:
        pass
    return found


def find(node, spec):
    name, _, nth = spec.rpartition("@") if "@" in spec and spec.rpartition("@")[2].isdigit() else (spec, "", "1")
    found = find_all(node, name, [])
    return found[int(nth) - 1] if len(found) >= int(nth) else None


def app():
    desktop = Atspi.get_desktop(0)
    for i in range(desktop.get_child_count()):
        a = desktop.get_child_at_index(i)
        if a and a.get_name() == "phonekompanion":
            return a
    return None


for name in sys.argv[1:]:
    for _ in range(100):
        a = app()
        target = find(a, name) if a else None
        if target:
            target.get_action_iface().do_action(press_index(target))
            print("pressed", name, flush=True)
            break
        time.sleep(0.1)
    else:
        print("not found:", name, file=sys.stderr, flush=True)
        sys.exit(1)
    time.sleep(0.8)
