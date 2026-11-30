"""Emotional love reel (no dialogue, 25 s), comic-art cast, cinematic close-ups.
"she forgot our 50 years. / so i make her fall in love again. every day."
Sh1 golden-hour room: Ammamma by the window, far away in her thoughts.
Sh2 Thatha at the door with a string of jasmine, smiling.
Sh3 she turns: confused, she does not know him (?) -> his smile breaks, eyes fill up.
Sh4 he sits beside her, offers the jasmine; she hesitates... then a shy smile.
Sh5 sepia flashback: their wedding day, same jasmine, same shy smile.
Sh6 present: jasmine in her hair, her head on his shoulder; he smiles through tears. Petals, warm light.
End: fade to dark."""
import cairo, math, sys, subprocess, random
from render import W, H, FPS, clamp, lerp, seg, ease, back_out, hexc, rrect, text, text_width, draw_emoji
from comic import draw_bust, hand, INK, ellipse, fill_ink, ink
from render12 import GRAIN

DUR = 25.0
SH = [0.0, 4.0, 7.6, 11.6, 15.0, 18.6, 25.0]
XF = 0.55
T_CONFUSED = 8.0
T_HIS_FACE = 9.6
T_SHY = 13.4
T_DARK = 22.8

rnd = random.Random(50)
MOTES = [(rnd.uniform(0, W), rnd.uniform(200, 1100), rnd.uniform(1.5, 4), rnd.uniform(0, 6)) for _ in range(46)]
PETALS = [(rnd.uniform(-40, W), rnd.uniform(0, 1), rnd.uniform(0, 6), rnd.uniform(0.7, 1.3)) for _ in range(22)]

# ---------------- props + sets ----------------
def jasmine(c, x, y, rot=0.0, sc=1.0, n=13, curl=1.0, t=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    pts = [(i * 14 * math.cos(0.5 * curl * math.sin(i * 0.4)), 18 * math.sin(i * 0.55 * curl) + i * 3) for i in range(n)]
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.set_source_rgba(*hexc("#3E8E4E")); c.set_line_width(3); c.stroke()
    for i, (px, py) in enumerate(pts):
        for k in range(2):
            a = i * 1.3 + k * math.pi
            ellipse(c, px + 6 * math.cos(a), py + 6 * math.sin(a), 7, 9); fill_ink(c, hexc("#FFFDF4"), 2.5)
        if i % 3 == 0:
            ellipse(c, px, py - 8, 4, 6); c.set_source_rgba(*hexc("#F7E6B0")); c.fill()
    c.restore()

def room(c, t, warm=1.0):
    g = cairo.LinearGradient(0, 0, W, H)
    g.add_color_stop_rgba(0, *hexc("#7A5238")); g.add_color_stop_rgba(0.55, *hexc("#B98457")); g.add_color_stop_rgba(1, *hexc("#5E3E2A"))
    c.set_source(g); c.paint()
    # window (right) with sunset + sheer curtain
    wx, wy, ww, wh = 430, 150, 330, 640
    c.save(); rrect(c, wx, wy, ww, wh, 8); c.clip()
    sg = cairo.LinearGradient(0, wy, 0, wy + wh)
    sg.add_color_stop_rgba(0, *hexc("#F7B267")); sg.add_color_stop_rgba(0.55, *hexc("#F4845F")); sg.add_color_stop_rgba(1, *hexc("#C45B7A"))
    c.set_source(sg); c.paint()
    c.set_source_rgba(1, 0.92, 0.7, 0.95); c.arc(wx + 170, wy + 430, 60, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(*hexc("#6E3B4E", 0.85))
    for bx, bh in ((wx, 120), (wx + 60, 180), (wx + 130, 90), (wx + 190, 150), (wx + 250, 110)):
        c.rectangle(bx, wy + wh - bh, 58, bh); c.fill()
    c.restore()
    c.set_source_rgba(*hexc("#3B2618")); c.set_line_width(18); rrect(c, wx, wy, ww, wh, 8); c.stroke()
    c.set_line_width(10); c.move_to(wx + ww / 2, wy); c.line_to(wx + ww / 2, wy + wh); c.stroke()
    sway = 14 * math.sin(t * 0.9)
    c.move_to(wx - 10, wy - 20)
    for k in range(7): c.line_to(wx + 20 + k * 22 + (sway if k % 2 else -sway) * 0.4, wy + 120 + k * 90)
    c.line_to(wx + 40, wy + wh + 30); c.line_to(wx - 10, wy + wh + 30); c.close_path()
    c.set_source_rgba(1, 0.96, 0.9, 0.35); c.fill()
    # old wedding photo on the wall
    c.save(); c.translate(150, 300); c.rotate(-0.04)
    rrect(c, -80, -95, 160, 190, 6); fill_ink(c, hexc("#4A3020"), 5)
    c.rectangle(-64, -79, 128, 158); c.set_source_rgba(*hexc("#D9C3A0")); c.fill()
    for dx in (-24, 24):
        c.arc(dx, -20, 18, 0, 2 * math.pi); c.set_source_rgba(*hexc("#8C7558")); c.fill()
        c.rectangle(dx - 18, 0, 36, 70); c.fill()
    c.restore()
    # light beam + dust
    c.move_to(wx, wy); c.line_to(wx + ww, wy); c.line_to(80, H); c.line_to(-200, H); c.close_path()
    bg = cairo.LinearGradient(wx, wy, 0, H); bg.add_color_stop_rgba(0, 1, 0.85, 0.55, 0.28 * warm); bg.add_color_stop_rgba(1, 1, 0.8, 0.5, 0)
    c.set_source(bg); c.fill()
    for x, y, r, ph in MOTES:
        yy = (y - t * 12) % 1000 + 150; xx = x + 14 * math.sin(t * 0.7 + ph)
        c.set_source_rgba(1, 0.95, 0.8, 0.35 + 0.3 * math.sin(t * 2 + ph)); c.arc(xx, yy, r, 0, 2 * math.pi); c.fill()

def doorway(c, t):
    c.set_source_rgba(*hexc("#4A3324")); c.paint()
    g = cairo.LinearGradient(0, 0, W, 0); g.add_color_stop_rgba(0, *hexc("#2C1E15")); g.add_color_stop_rgba(1, *hexc("#6B4A32"))
    c.set_source(g); c.rectangle(130, 160, 460, 1200); c.fill()
    c.set_source_rgba(*hexc("#8A5A36")); c.set_line_width(30); c.rectangle(130, 160, 460, 1200); c.stroke()
    gg = cairo.RadialGradient(620, 300, 20, 620, 300, 700)
    gg.add_color_stop_rgba(0, 1, 0.8, 0.5, 0.45); gg.add_color_stop_rgba(1, 1, 0.7, 0.4, 0)
    c.set_source(gg); c.paint()

def mandap(c, t):
    c.set_source_rgba(*hexc("#7A2E1E")); c.paint()
    g = cairo.RadialGradient(W / 2, 500, 40, W / 2, 500, 800)
    g.add_color_stop_rgba(0, 1, 0.75, 0.35, 0.8); g.add_color_stop_rgba(1, 0.5, 0.15, 0.1, 0)
    c.set_source(g); c.paint()
    for k in range(9):   # hanging marigold strings
        x = 40 + k * 82
        for j in range(9):
            c.arc(x + 4 * math.sin(t + k), 120 + j * 34, 13, 0, 2 * math.pi)
            c.set_source_rgba(*hexc("#FFB300" if (j + k) % 2 else "#F57C00")); c.fill()
    for k in range(14):
        p = (t * 0.25 + k / 14) % 1
        c.set_source_rgba(1, 0.85, 0.4, 0.5 * (1 - p)); c.arc(60 + (k * 97) % 620, 1100 - 700 * p, 5, 0, 2 * math.pi); c.fill()

def bust(c, who, expr, x, y, sc, t, look=(0, 0), rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc); draw_bust(c, who, expr, t, look); c.restore()

def qmark(c, t, x, y):
    k = back_out(seg(t, T_CONFUSED + 0.3, T_CONFUSED + 0.6))
    if k < 0.02: return
    c.save(); c.translate(x, y + 4 * math.sin(t * 3)); c.scale(k, k)
    c.select_font_face("Anton", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); c.set_font_size(110)
    c.move_to(-26, 40); c.text_path("?")
    c.set_source_rgba(*INK); c.set_line_width(10); c.stroke_preserve(); c.set_source_rgba(1, 1, 1, 1); c.fill()
    c.restore()

# ---------------- shots ----------------
def sh1(c, t):
    lt = t - SH[0]; z = 1.0 + 0.05 * ease(clamp(lt / 4.6))
    c.save(); c.translate(W / 2, 700); c.scale(z, z); c.translate(-W / 2, -700)
    room(c, t)
    bust(c, "ammamma", "neutral", 300, 690, 2.05, t, look=(14, -6), rot=0.03)
    c.restore()

def sh2(c, t):
    lt = t - SH[1]; z = 1.0 + 0.06 * ease(clamp(lt / 4.2))
    c.save(); c.translate(W / 2, 700); c.scale(z, z); c.translate(-W / 2, -700)
    doorway(c, t)
    bob = 6 * math.sin(lt * 5) * (1 - seg(lt, 1.0, 1.4))
    bust(c, "thatha", "smile", 360, 640 + bob, 1.95, t, look=(-6, 2))
    hand(c, 560, 1010 + bob, -0.15, "thatha", t=t, sc=1.4)
    jasmine(c, 500, 900 + bob, 0.15, 1.6, n=12, t=t)
    c.restore()

def sh3(c, t):
    lt = t - SH[2]
    c.save(); room(c, t)
    if t < T_HIS_FACE:     # her close-up turning to him
        z = 1.04 + 0.05 * ease(clamp(lt / 2.0))
        c.translate(W / 2, 680); c.scale(z, z); c.translate(-W / 2, -680)
        look = (lerp(14, -14, ease(seg(t, SH[2], T_CONFUSED))), 0)
        ex = "neutral" if t < T_CONFUSED else "confused"
        bust(c, "ammamma", ex, 360, 690, 2.25, t, look=look, rot=0.03 - 0.06 * ease(seg(t, SH[2], T_CONFUSED)))
        qmark(c, t, 600, 330)
    else:                  # his close-up: smile breaks, eyes fill up
        c.set_source_rgba(0.2, 0.12, 0.08, 0.35); c.paint()
        z = 1.05 + 0.07 * ease(seg(t, T_HIS_FACE, SH[3]))
        c.translate(W / 2, 680); c.scale(z, z); c.translate(-W / 2, -680)
        ex = "smile" if t < T_HIS_FACE + 0.6 else "teary"
        bust(c, "thatha", ex, 360, 690, 2.25, t, look=(10, 4))
    c.restore()

def sh4(c, t):
    lt = t - SH[3]; z = 1.0 + 0.06 * ease(clamp(lt / 3.6))
    c.save(); c.translate(W / 2, 760); c.scale(z, z); c.translate(-W / 2, -760)
    room(c, t)
    ex_her = "confused" if t < T_SHY else "shy"
    bust(c, "ammamma", ex_her, 500, 760, 1.5, t, look=(-14, 6), rot=0.05)
    bust(c, "thatha", "teary" if t < T_SHY else "smile", 210, 740, 1.55, t, look=(14, 4), rot=-0.05)
    k = ease(seg(t, SH[3] + 0.4, SH[3] + 1.4))
    hx = lerp(260, 380, k)
    hand(c, hx, 1060, 0.9, "thatha", t=t, sc=1.2)
    jasmine(c, hx + 30, 950, -0.3, 1.25, n=10, t=t)
    if t >= T_SHY:   # her hand reaches for it
        kk = ease(seg(t, T_SHY, T_SHY + 0.8))
        hand(c, lerp(620, 490, kk), lerp(1150, 1050, kk), -0.8, "ammamma", t=t, sc=1.15)
    c.restore()

def sh5(c, t):
    lt = t - SH[4]; z = 1.0 + 0.05 * ease(clamp(lt / 3.6))
    c.push_group()
    c.save(); c.translate(W / 2, 760); c.scale(z, z); c.translate(-W / 2, -760)
    mandap(c, t)
    bust(c, "bride", "shy", 500, 760, 1.5, t, look=(-14, 6), rot=0.05)
    bust(c, "groom", "smile", 210, 740, 1.55, t, look=(14, 4), rot=-0.05)
    k = ease(seg(t, SH[4] + 0.3, SH[4] + 1.3))
    hx = lerp(260, 380, k)
    hand(c, hx, 1060, 0.9, "groom", t=t, sc=1.2)
    jasmine(c, hx + 30, 950, -0.3, 1.25, n=10, t=t)
    c.restore()
    c.pop_group_to_source(); c.paint()
    # sepia + flicker + vignette = old film
    fl = 0.04 * math.sin(t * 37) + 0.03 * math.sin(t * 53)
    c.set_source_rgba(0.55, 0.36, 0.16, 0.38 + fl); c.paint()
    c.set_source_rgba(1, 0.9, 0.7, 0.12); c.paint()
    for k in range(3):   # scratches
        x = (k * 233 + int(t * 24) * 97) % W
        c.set_source_rgba(1, 1, 1, 0.18); c.set_line_width(1.5); c.move_to(x, 0); c.line_to(x + 6, H); c.stroke()
    rrect(c, 16, 16, W - 32, H - 32, 30); c.set_source_rgba(1, 0.95, 0.85, 0.3); c.set_line_width(10); c.stroke()

def sh6(c, t):
    lt = t - SH[5]; z = 1.02 + 0.12 * ease(clamp(lt / 4.6))
    c.save(); c.translate(380, 760); c.scale(z, z); c.translate(-380, -760)
    room(c, t, warm=1.3)
    lean = ease(seg(t, SH[5] + 0.8, SH[5] + 2.0))
    # her: closer and leaning on his shoulder, jasmine in her bun
    hx, hy, hr = lerp(500, 462, lean), lerp(760, 782, lean), lerp(0.05, -0.2, lean)
    c.save(); c.translate(hx, hy); c.rotate(hr); c.scale(1.5, 1.5)
    draw_bust(c, "ammamma", "shy", t, (-10, 6))
    for k in range(9):
        a = -2.3 + k * 0.4
        ellipse(c, 70 + 46 * math.cos(a), -88 + 42 * math.sin(a), 8, 9); fill_ink(c, hexc("#FFFDF4"), 2.5)
    c.restore()
    c.save(); c.translate(lerp(230, 205, lean), 740); c.rotate(-0.05 + 0.08 * lean); c.scale(1.55, 1.55)
    draw_bust(c, "thatha", "teary", t, (12, 6)); c.restore()
    # redraw her on top so her head rests on his shoulder
    c.save(); c.translate(hx, hy); c.rotate(hr); c.scale(1.5, 1.5)
    draw_bust(c, "ammamma", "shy", t, (-10, 6))
    for k in range(9):
        a = -2.3 + k * 0.4
        ellipse(c, 70 + 46 * math.cos(a), -88 + 42 * math.sin(a), 8, 9); fill_ink(c, hexc("#FFFDF4"), 2.5)
    c.restore()
    c.restore()
    g = cairo.RadialGradient(360, 600, 40, 360, 600, 700)
    g.add_color_stop_rgba(0, 1, 0.85, 0.55, 0.3 * ease(clamp(lt / 1.2))); g.add_color_stop_rgba(1, 1, 0.8, 0.5, 0)
    c.set_source(g); c.paint()
    for x, ph, rot0, s in PETALS:   # jasmine petals drifting
        p = (lt * 0.12 + ph) % 1
        px = x + 60 * math.sin(t * 0.8 + rot0); py = -40 + 1300 * p
        c.save(); c.translate(px, py); c.rotate(t * s + rot0); c.scale(s, s)
        ellipse(c, 0, 0, 7, 11); c.set_source_rgba(1, 0.99, 0.94, 0.85); c.fill(); c.restore()

SHOTS = [sh1, sh2, sh3, sh4, sh5, sh6]

def caption(c, t):
    fade_end = 1 - 0.7 * ease(seg(t, T_DARK, T_DARK + 0.8))
    lines = [("she forgot our 50 years.", 9.9), ("so i make her fall in love again.", 19.2), ("every day.", 20.4)]
    y0 = 1100
    for i, (line, t0) in enumerate(lines):
        a = ease(seg(t, t0, t0 + 0.9)) * fade_end
        if a <= 0: continue
        y = y0 + i * 48
        for dx, dy in ((2, 3), (-1, 2), (0, 4), (3, 5)):
            text(c, line, W / 2 + dx, y + dy, 33, (0, 0, 0, 0.5 * a))
        text(c, line, W / 2, y, 33, (1, 1, 1, a))
        if i == 2 and a > 0.05:
            tw = text_width(c, line, 33)
            draw_emoji(c, "holding_tears", W / 2 + tw / 2 + 10, y - 30, 38)

def end_overlay(c, t):
    a = ease(seg(t, T_DARK, T_DARK + 0.8))
    if a <= 0: return
    c.set_source_rgba(0.03, 0.02, 0.02, 0.75 * a); c.paint()
    k = ease(seg(t, T_DARK + 0.5, T_DARK + 1.1))
    if k > 0:
        text(c, "@stickpov.daily", W / 2, 600, 36, (1, 1, 1, k))
        text(c, "love is not remembering. it's choosing again.", W / 2, 652, 21, (0.88, 0.85, 0.82, k))
    k2 = ease(seg(t, T_DARK + 1.0, T_DARK + 1.6))
    if k2 > 0:
        pulse = 1 + 0.03 * math.sin(t * 5)
        c.save(); c.translate(W / 2, 740); c.scale(pulse, pulse)
        rrect(c, -110, -30, 220, 60, 30); c.set_source_rgba(1, 1, 1, 0.12 * k2); c.fill()
        text(c, "Follow", -18, 10, 26, (1, 1, 1, k2))
        if k2 > 0.5: draw_emoji(c, "heart", 40, -14, 26)
        c.restore()

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    c.set_antialias(cairo.ANTIALIAS_BEST)
    i = max(k for k in range(6) if t >= SH[k])
    SHOTS[i](c, t)
    if i + 1 < 6 and t >= SH[i + 1] - XF:
        c.push_group(); SHOTS[i + 1](c, t); c.pop_group_to_source()
        c.paint_with_alpha(ease(seg(t, SH[i + 1] - XF, SH[i + 1])))
    # cinematic grade: warm, letterbox-soft vignette, grain
    c.set_source_rgba(1, 0.65, 0.3, 0.06); c.paint()
    g = cairo.RadialGradient(W / 2, H * 0.5, 280, W / 2, H * 0.5, 900)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.62)
    c.set_source(g); c.paint()
    c.save(); c.scale(2, 2); c.set_source_surface(GRAIN[int(t * 12) % len(GRAIN)], 0, 0); c.paint(); c.restore()
    if t < 0.7:
        c.set_source_rgba(0, 0, 0, 1 - ease(seg(t, 0, 0.7))); c.paint()
    caption(c, t)
    end_overlay(c, t)
    return surf

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for tt in map(float, sys.argv[2:]):
            frame(tt).write_to_png(f"s_love_eld_{tt:05.2f}.png")
        sys.exit()
    out = sys.argv[1]
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(bytes(frame(i / FPS).get_data()))
    p.stdin.close(); sys.exit(p.wait())
