#!/usr/bin/python3
# SPDX-FileCopyrightText: 2026 Rok Krajnc <rok.krajnc@gmail.com>
# SPDX-License-Identifier: CC0-1.0
#
# atspi-tree.py: prints the accessible objects of the apps on the session bus, with their names
# and actions, to find the names for PRESS; run it inside the private bus, as a PRESS command does
import gi
gi.require_version("Atspi", "2.0")
from gi.repository import Atspi
def walk(n, d=0):
    if n is None or d > 40: return
    try:
        print("  " * d + f"{n.get_role_name()} {n.get_name()!r} showing={n.get_state_set().contains(Atspi.StateType.SHOWING)} actions={[n.get_action_iface().get_action_name(j) for j in range(n.get_action_iface().get_n_actions())] if n.get_action_iface() else []}")
        for i in range(n.get_child_count()): walk(n.get_child_at_index(i), d + 1)
    except Exception as e: print("  " * d + "ERR", e)
desk = Atspi.get_desktop(0)
for i in range(desk.get_child_count()):
    walk(desk.get_child_at_index(i))
