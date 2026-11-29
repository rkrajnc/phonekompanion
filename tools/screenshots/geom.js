// SPDX-FileCopyrightText: 2026 Rok Krajnc <rok.krajnc@gmail.com>
// SPDX-License-Identifier: CC0-1.0
//
// Filled in by geom.sh
const W = %W%, H = %H%, PID = %PID%;
for (const w of workspace.windowList()) {
    if (w.pid === PID && w.normalWindow) {
        w.frameGeometry = {x: 200, y: 120, width: W, height: H};
        workspace.activeWindow = w;
    }
}
