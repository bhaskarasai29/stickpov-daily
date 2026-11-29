"""Character sheet for the comic cast: python3 comic_sheet.py out.png"""
import sys, math, cairo
from render import hexc, rrect, text
from comic import draw_bust, CAST, INK

CW, CH, G, TOP = 330, 380, 18, 190
EXPRS = [("happy", "HAPPY", "#FFE066"), ("shock", "SHOCK!", "#8FD3FF"), ("angry", "ANGRY!!", "#FF8A80"), ("cry", "CRYING", "#C3B1FF")]
WHO = ["hero", "manager", "amma", "gf"]
SW = G + len(EXPRS) * (CW + G) + 220
SH = TOP + len(WHO) * (CH + G) + G

surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, SW, SH)
c = cairo.Context(surf)
c.set_source_rgba(*hexc("#FFF6E0")); c.paint()
for y in range(0, SH, 16):           # halftone page
    for x in range(0, SW, 16):
        c.arc(x + (8 if (y // 16) % 2 else 0), y, 2.2, 0, 2 * math.pi)
c.set_source_rgba(0, 0, 0, 0.06); c.fill()
# title
c.save(); c.translate(SW / 2, 95); c.rotate(-0.015)
rrect(c, -560, -62, 1120, 124, 16); c.set_source_rgba(*hexc("#FF3B5C")); c.fill_preserve(); c.set_source_rgba(*INK); c.set_line_width(8); c.stroke()
text(c, "STICK POV  •  COMIC CAST", 0, 32, 84, (1, 1, 1, 1), font="Anton")
c.restore()
for r, who in enumerate(WHO):
    y0 = TOP + r * (CH + G)
    # name tag column
    rrect(c, G, y0, 200, CH, 14); c.set_source_rgba(*hexc("#1E1F29")); c.fill_preserve(); c.set_source_rgba(*INK); c.set_line_width(6); c.stroke()
    name = CAST[who]["name"].split(" (")[0]
    role = CAST[who]["name"].split(" (")[1][:-1] if "(" in CAST[who]["name"] else {"manager": "manager", "amma": "mom"}[who]
    text(c, name.upper(), G + 100, y0 + CH / 2 + 10, 46, (1, 1, 1, 1), font="Anton")
    text(c, role, G + 100, y0 + CH / 2 + 50, 24, hexc("#FFD23F"))
    for k, (ex, label, col) in enumerate(EXPRS):
        x0 = G + 200 + G + k * (CW + G)
        c.save(); rrect(c, x0, y0, CW, CH, 14); c.clip()
        c.set_source_rgba(*hexc(col)); c.paint()
        cx, cy = x0 + CW / 2, y0 + CH / 2 + 20
        for i in range(24):          # comic burst lines
            a = i * math.pi / 12
            c.move_to(cx, cy); c.line_to(cx + 600 * math.cos(a), cy + 600 * math.sin(a)); c.line_to(cx + 600 * math.cos(a + 0.12), cy + 600 * math.sin(a + 0.12)); c.close_path()
        c.set_source_rgba(1, 1, 1, 0.22); c.fill()
        c.save(); c.translate(cx, y0 + 175); c.scale(0.95, 0.95); draw_bust(c, who, ex, 0.3, (4, 2)); c.restore()
        c.restore()
        rrect(c, x0, y0, CW, CH, 14); c.set_source_rgba(*INK); c.set_line_width(7); c.stroke()
        c.save(); c.translate(x0 + 18, y0 + 16); c.rotate(-0.05)
        w = len(label) * 19 + 26
        rrect(c, 0, 0, w, 48, 8); c.set_source_rgba(1, 1, 1, 1); c.fill_preserve(); c.set_source_rgba(*INK); c.set_line_width(5); c.stroke()
        text(c, label, w / 2, 37, 34, INK, font="Anton")
        c.restore()
surf.write_to_png(sys.argv[1])
print(SW, SH)
