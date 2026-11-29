#!/usr/bin/python3
# SPDX-FileCopyrightText: 2026 Rok Krajnc <rok.krajnc@gmail.com>
# SPDX-License-Identifier: CC0-1.0
#
# A mockup of the tray icon's menu during a call: the menu is a real QMenu in the Breeze style,
# with the entries of src/daemon/tray.cpp, over a made-up desktop and panel.
# Run through mockup.sh, which sets the Breeze style, colors and icons.
import sys
from PyQt6.QtCore import Qt, QRect, QRectF, QPoint
from PyQt6.QtGui import QColor, QPalette, QFont, QIcon, QImage, QLinearGradient, QPainter, QPainterPath, QPen
from PyQt6.QtWidgets import QApplication, QMenu

OUT = sys.argv[1]
W, H, PANEL = 560, 460, 44

app = QApplication(sys.argv)
menu = QMenu()
# Offscreen the menu is never the active window; draw it as Plasma shows an open menu
pal = menu.palette()
for role in QPalette.ColorRole:
    if role != QPalette.ColorRole.NColorRoles:
        pal.setColor(QPalette.ColorGroup.Inactive, role, pal.color(QPalette.ColorGroup.Active, role))
menu.setPalette(pal)


def add(icon, text):
    return menu.addAction(QIcon.fromTheme(icon), text)


add("window", "Open Phone Kompanion")
menu.addSection("OnePlus 13")
add("call-outgoing", "Phone Calls…")
hang_up = add("call-stop", "Hang Up Call with Ana Novak")
add("microphone-sensitivity-high", "Mute Microphone")
add("dialog-messages", "Messages…")
add("document-open-folder", "Browse Files")
add("video-display", "Mirror Screen")
# Plasma finds view-app-grid as its -symbolic icon; QIcon alone does not
add("view-app-grid-symbolic", "Open App…")
add("camera-photo", "Show Camera")
add("camera-web", "Use Camera as Webcam")
menu.addSeparator()
add("application-exit", "Quit")
menu.ensurePolished()
menu.adjustSize()
menu.setActiveAction(hang_up)
menu_image = menu.grab().toImage()

image = QImage(W, H, QImage.Format.Format_ARGB32_Premultiplied)
p = QPainter(image)
p.setRenderHint(QPainter.RenderHint.Antialiasing)

# The desktop
g = QLinearGradient(0, 0, W, H)
g.setColorAt(0, QColor("#1d3557"))
g.setColorAt(0.6, QColor("#2a2550"))
g.setColorAt(1, QColor("#3b2350"))
p.fillRect(image.rect(), g)

# The panel, with the tray icons and the clock
pal = app.palette()
p.fillRect(0, H - PANEL, W, PANEL, pal.window())
p.setPen(QColor(255, 255, 255, 25))
p.drawLine(0, H - PANEL, W, H - PANEL)
icons = ["smartphone", "audio-volume-high", "network-wireless-signal-excellent", "battery-080"]
x = 322
for i, icon in enumerate(icons):
    r = QRect(x + i * 39, H - PANEL + 6, 32, 32)
    if i == 0:
        # The tray icon whose menu is open
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(255, 255, 255, 30))
        p.drawRoundedRect(QRectF(r), 3, 3)
    QIcon.fromTheme(icon).paint(p, r.adjusted(8, 8, -8, -8))
font = QFont(app.font())
p.setFont(font)
p.setPen(pal.windowText().color())
p.drawText(QRect(470, H - PANEL + 4, 80, 18), Qt.AlignmentFlag.AlignCenter, "14:32")
p.drawText(QRect(470, H - PANEL + 22, 80, 18), Qt.AlignmentFlag.AlignCenter, "29/11/2026")

# The menu above the tray icon, with a shadow and rounded corners as Plasma draws it
mw, mh = menu_image.width(), menu_image.height()
mx = 338 - mw // 2 if 338 - mw // 2 + mw < W - 8 else W - 8 - mw
mx = max(8, min(mx, 150))
my = H - PANEL - 8 - mh
for i in range(12, 0, -1):
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(0, 0, 0, 7))
    p.drawRoundedRect(QRectF(mx - i, my - i + 4, mw + 2 * i, mh + 2 * i), 6 + i, 6 + i)
clip = QPainterPath()
clip.addRoundedRect(QRectF(mx, my, mw, mh), 5, 5)
p.save()
p.setClipPath(clip)
p.drawImage(QPoint(mx, my), menu_image)
p.restore()
p.setBrush(Qt.BrushStyle.NoBrush)
p.setPen(QPen(QColor(255, 255, 255, 40), 1))
p.drawRoundedRect(QRectF(mx + 0.5, my + 0.5, mw - 1, mh - 1), 5, 5)
p.end()
image.save(OUT)
print(OUT, mw, mh)
