"""Reel 13 (comic-art cast, no dialogue): "Amma vs the TV remote".
Comic-strip pages of two panels each, sound-effect lettering, burst backgrounds.
P1 Ravi watching the last over -> P2 Amma demands the remote -> P3 chappal threat, remote flies ->
P4 serial triple zoom DHAN DHAN DHAN -> P5 phone: India won on the last ball -> P6 ad break, remote back,
CLICK: MATCH ENDED -> Ravi drops out of frame -> end card."""
import cairo, math, sys, subprocess
from render import W, H, FPS, clamp, lerp, seg, ease, back_out, hexc, rrect, text, text_width, draw_emoji
from comic import draw_bust, hand, INK, ellipse, fill_ink, ink

DUR = 17.6
PAGE_B, PAGE_C, T_END = 5.4, 10.6, 15.6
FLIP = 0.35
TOP = (20, 214, 680, 500)
BOT = (20, 734, 680, 500)
ANTON = "Anton"

# ---------------- helpers ----------------
def burst(c, cx, cy, col, t, spin=0.05):
    c.set_source_rgba(*hexc(col)); c.paint()
    for i in range(24):
        a = i * math.pi / 12 + t * spin
        c.move_to(cx, cy); c.line_to(cx + 900 * math.cos(a), cy + 900 * math.sin(a)); c.line_to(cx + 900 * math.cos(a + 0.12), cy + 900 * math.sin(a + 0.12)); c.close_path()
    c.set_source_rgba(1, 1, 1, 0.25); c.fill()

def halftone(c, x, y, w, h, a=0.07):
    for yy in range(int(y), int(y + h), 14):
        for xx in range(int(x), int(x + w), 14):
            c.arc(xx + (7 if (yy // 14) % 2 else 0), yy, 2, 0, 2 * math.pi)
    c.set_source_rgba(0, 0, 0, a); c.fill()

def panel(c, t, rect, t0, bg, fn, burst_at=None):
    if t < t0: return
    x, y, w, h = rect
    k = back_out(seg(t, t0, t0 + 0.28))
    c.save(); c.translate(x + w / 2, y + h / 2); c.scale(k, k); c.rotate(0.04 * (1 - seg(t, t0, t0 + 0.28)))
    c.translate(-w / 2, -h / 2)
    rrect(c, 0, 0, w, h, 14); c.save(); c.clip()
    bx, by = burst_at or (w / 2, h / 2)
    burst(c, bx, by, bg, t)
    halftone(c, 0, 0, w, h)
    fn(c, t, w, h)
    c.restore()
    rrect(c, 0, 0, w, h, 14); c.set_source_rgba(*INK); c.set_line_width(8); c.stroke()
    c.restore()

def sfx_word(c, t, t0, t1, word, x, y, size, col, rot=-0.08):
    if not (t0 <= t < t1): return
    k = back_out(seg(t, t0, t0 + 0.18)) * (1 - seg(t, t1 - 0.12, t1))
    if k < 0.02: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k)
    c.select_font_face(ANTON, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)
    ext = c.text_extents(word)
    c.move_to(-ext.width / 2 - ext.x_bearing, size * 0.35); c.text_path(word)
    c.set_source_rgba(*INK); c.set_line_width(14); c.stroke_preserve()
    c.set_source_rgba(*hexc(col)); c.fill()
    c.restore()

def tv(c, x, y, w, h, screen_fn, t):
    rrect(c, x - 10, y - 10, w + 20, h + 20, 16); fill_ink(c, hexc("#2A2B33"))
    c.save(); rrect(c, x, y, w, h, 8); c.clip(); screen_fn(c, x, y, w, h, t); c.restore()
    rrect(c, x, y, w, h, 8); ink(c, 4)
    c.rectangle(x + w / 2 - 30, y + h + 10, 60, 22); fill_ink(c, hexc("#2A2B33"), 4)

def match_screen(c, x, y, w, h, t):
    g = cairo.LinearGradient(0, y, 0, y + h); g.add_color_stop_rgba(0, *hexc("#3FAE5A")); g.add_color_stop_rgba(1, *hexc("#257A3B"))
    c.set_source(g); c.rectangle(x, y, w, h); c.fill()
    c.set_source_rgba(*hexc("#D9C38A")); c.rectangle(x + w / 2 - 18, y + 20, 36, h - 60); c.fill()
    bx = x + w / 2 + 8 * math.sin(t * 6); by = y + 40 + ((t * 120) % (h - 80))
    c.arc(bx, by, 6, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 1); c.fill()
    c.rectangle(x, y + h - 46, w, 46); c.set_source_rgba(*hexc("#0B1E4A", 0.92)); c.fill()
    text(c, "IND 175/6", x + 12, y + h - 16, 20, (1, 1, 1, 1), anchor="l")
    text(c, "NEED 6 OFF 1", x + w - 10, y + h - 16, 18, hexc("#FFD23F"), anchor="r")
    if int(t * 3) % 2 == 0:
        rrect(c, x + 10, y + 10, 64, 26, 6); c.set_source_rgba(*hexc("#E5484D")); c.fill()
        text(c, "LIVE", x + 42, y + 30, 18, (1, 1, 1, 1))

def serial_screen(c, x, y, w, h, t):
    zooms = [(7.95, 1.0), (8.35, 1.45), (8.75, 2.0), (9.15, 2.7)]
    z = 1.0
    for t0, zz in zooms:
        if t >= t0: z = zz
    burst(c, x + w / 2, y + h / 2, "#B0306A", t, spin=0.6)
    c.save(); c.translate(x + w / 2, y + h * 0.62); c.scale(0.55 * z, 0.55 * z)
    draw_bust(c, "saas", "shock", t, (0, 0)); c.restore()
    c.set_source_rgba(1, 1, 1, 0.5 * max(0, 1 - (t - max([t0 for t0, _ in zooms if t >= t0] or [t - 1])) / 0.15)); c.rectangle(x, y, w, h); c.fill()

def ad_screen(c, x, y, w, h, t):
    if t < 14.05:
        c.set_source_rgba(*hexc("#F2E8D0")); c.rectangle(x, y, w, h); c.fill()
        text(c, "ADVERTISEMENT", x + w / 2, y + h / 2 - 6, 34, hexc("#B0306A"), font=ANTON)
        text(c, "serial will continue...", x + w / 2, y + h / 2 + 34, 20, hexc("#555555"))
    else:
        c.set_source_rgba(*hexc("#0B1E4A")); c.rectangle(x, y, w, h); c.fill()
        text(c, "MATCH ENDED", x + w / 2, y + h / 2 - 4, 46, (1, 1, 1, 1), font=ANTON)
        text(c, "IND WON!  •  Highlights at 11 PM", x + w / 2, y + h / 2 + 34, 17, hexc("#FFD23F"))
        if t < 14.25:
            c.set_source_rgba(1, 1, 1, 1 - (t - 14.05) / 0.2); c.rectangle(x, y, w, h); c.fill()

def bob(t, f=2.2, a=4): return a * math.sin(t * f)

# ---------------- panels ----------------
def p1(c, t, w, h):   # Ravi watching the last over
    tv(c, 30, 60, 300, 200, match_screen, t)
    ex = "happy" if t < 3.0 else "shock"
    jump = abs(math.sin(t * 9)) * 14 if t < 2.85 else 0
    c.save(); c.translate(470, 250 + bob(t) - jump); c.rotate(0.04 * math.sin(t * 9) if t < 2.85 else 0)
    draw_bust(c, "hero", ex, t, (-12, 0)); c.restore()
    hand(c, 360, 470 - jump, 0.25 + (0.15 * math.sin(t * 12) if t < 2.85 else 0), "hero", holding="remote", t=t)
    sfx_word(c, t, 0.4, 2.6, "LAST BALL!", 180, 340, 54, "#FFD23F", -0.06)
    sfx_word(c, t, 3.1, 5.2, "GULP!", 580, 90, 54, "#8FD3FF", 0.1)

def p2(c, t, w, h):   # Amma demands it
    c.save(); c.translate(250, 250 + bob(t, 3)); draw_bust(c, "amma", "angry", t, (12, 0)); c.restore()
    wob = 0.06 * math.sin(t * 9)
    hand(c, 540, 380, -0.35 + wob, "amma", pose="open", t=t, sc=1.05)
    k = back_out(seg(t, 3.4, 3.7))
    if k > 0.02:   # thought bubble with the remote
        c.save(); c.translate(540, 110); c.scale(k * (1 + 0.05 * math.sin(t * 8)), k * (1 + 0.05 * math.sin(t * 8)))
        ellipse(c, 0, 0, 80, 64); fill_ink(c, (1, 1, 1, 1), 6)
        c.move_to(-30, 56); c.line_to(-60, 110); c.line_to(0, 60); c.set_source_rgba(1, 1, 1, 1); c.fill()
        c.save(); c.rotate(0.5); rrect(c, -14, -44, 28, 88, 8); fill_ink(c, hexc("#26262C"), 4)
        c.arc(0, -28, 5, 0, 2 * math.pi); c.set_source_rgba(*hexc("#E5484D")); c.fill(); c.restore()
        c.restore()
    sfx_word(c, t, 2.9, 5.3, "!!!", 90, 90, 80, "#FF3B5C", -0.12)

def p3(c, t, w, h):   # threat: chappal, the remote flies
    ex = "cry" if t < 7.0 else "shock"
    c.save(); c.translate(180, 270 + bob(t, 6, 3)); draw_bust(c, "hero", ex, t, (12, 0)); c.restore()
    if t < 7.0:
        hand(c, 220, 470, -0.2, "hero", holding="remote", t=t)
    c.save(); c.translate(510, 260 + bob(t, 3)); draw_bust(c, "amma", "angry", t, (-12, 0)); c.restore()
    swing = -0.5 + 0.55 * math.sin(t * 7) if t < 7.0 else -0.2
    hand(c, 640, 300, swing, "amma", holding="chappal" if t < 7.0 else "remote", t=t)
    sfx_word(c, t, 5.8, 6.9, "WHOOSH!", 470, 70, 56, "#FFD23F", 0.05)
    if 7.0 <= t < 7.35:   # remote arcs from Ravi to Amma
        k = seg(t, 7.0, 7.35)
        c.save(); c.translate(lerp(240, 620, k), lerp(380, 180, k) - 120 * math.sin(math.pi * k)); c.rotate(k * 8)
        rrect(c, -16, -50, 32, 100, 9); fill_ink(c, hexc("#26262C"), 4); c.restore()
    sfx_word(c, t, 7.0, 7.9, "SNATCH!", 340, 90, 64, "#FF3B5C", -0.1)

def p4(c, t, w, h):   # serial triple zoom
    tv(c, 70, 40, 540, 330, serial_screen, t)
    for i, t0 in enumerate((8.35, 8.75, 9.15)):
        sfx_word(c, t, t0, 10.5, "DHAN!", 170 + i * 170, 320 - i * 8, 58, ["#FFD23F", "#FF8A80", "#8FD3FF"][i], -0.1 + i * 0.1)
    c.save(); c.translate(560, 470); c.scale(0.5, 0.5); draw_bust(c, "amma", "happy", t); c.restore()
    c.save(); c.translate(120, 480); c.scale(0.45, 0.45); draw_bust(c, "hero", "cry", t); c.restore()

def p5(c, t, w, h):   # phone: India won
    c.save(); c.translate(230, 260 + bob(t, 6, 3)); draw_bust(c, "hero", "shock" if t < 11.6 else "cry", t, (14, 4)); c.restore()
    hand(c, 520, 430, 0.1, "hero", holding="phone", t=t, sc=1.1)
    k = back_out(seg(t, 11.0, 11.3))
    if k > 0.02:
        c.save(); c.translate(470, 120); c.scale(k, k); c.rotate(-0.03)
        rrect(c, -190, -66, 380, 132, 18); fill_ink(c, (1, 1, 1, 1), 6)
        draw_emoji(c, "tada", -172, -50, 44)
        text(c, "CRICKET LIVE", -118, -22, 20, hexc("#2F6FDB"), anchor="l")
        text(c, "INDIA WON!", -172, 22, 38, hexc("#2FB463"), anchor="l", font=ANTON)
        text(c, "six on the last ball", -172, 52, 18, hexc("#555555"), anchor="l")
        c.restore()
    sfx_word(c, t, 11.6, 12.8, "SOB!", 560, 300, 62, "#8FD3FF", 0.12)

def p6(c, t, w, h):   # ad break, remote back, CLICK, match ended
    tv(c, 60, 40, 380, 240, ad_screen, t)
    drop = ease(seg(t, 14.6, 15.0))
    ex = "happy" if t < 14.05 else "shock"
    if t < 13.25: ex = "cry"
    c.save(); c.translate(520, 280 + bob(t) + 420 * drop); c.rotate(0.6 * drop); draw_bust(c, "hero", ex, t, (-12, -4)); c.restore()
    if t < 13.6:   # Amma's hand passes the remote across
        k = ease(seg(t, 13.0, 13.4))
        hand(c, lerp(-60, 300, k), 470, 0.9, "amma", holding="remote", t=t)
    elif t < 14.6:
        hand(c, 400, 470 + 420 * drop, 0.3, "hero", holding="remote", t=t)
    sfx_word(c, t, 13.3, 14.0, "YESSS!", 230, 380, 60, "#2FB463", -0.06)
    sfx_word(c, t, 14.0, 14.6, "CLICK!", 300, 330, 56, "#FFFFFF", 0.06)
    sfx_word(c, t, 14.6, 15.6, "THUD!", 470, 380, 78, "#FF3B5C", -0.12)
    if t >= 14.8:
        for i in range(4):
            a = t * 5 + i * math.pi / 2
            draw_emoji(c, "sparkle", 520 + 90 * math.cos(a) - 16, 300 + 24 * math.sin(a) - 16, 32)

# ---------------- page chrome ----------------
def caption(c, t):
    label = "POV: last over vs Amma's serial"
    c.save(); c.translate(W / 2, 112); c.rotate(-0.012)
    tw = text_width(c, label, 30) + 70
    rrect(c, -tw / 2, -44, tw, 88, 10); c.set_source_rgba(*hexc("#FFE066")); c.fill_preserve(); c.set_source_rgba(*INK); c.set_line_width(7); c.stroke()
    text(c, label, -22, 11, 30, INK)
    draw_emoji(c, "skull", tw / 2 - 58, -20, 38)
    c.restore()

def end_card(c, t):
    if t < T_END: return
    a = ease(seg(t, T_END, T_END + 0.3))
    c.set_source_rgba(*hexc("#1E1F29", 0.92 * a)); c.paint()
    burst(c, W / 2, 600, "#1E1F29", t) if a > 0.99 else None
    k = back_out(seg(t, T_END + 0.1, T_END + 0.4))
    if k > 0.02:
        c.save(); c.translate(W / 2, 470); c.scale(k, k); c.rotate(-0.04)
        rrect(c, -300, -110, 600, 220, 20); c.set_source_rgba(*hexc("#FFE066")); c.fill_preserve(); c.set_source_rgba(*INK); c.set_line_width(8); c.stroke()
        text(c, "IN EVERY INDIAN HOUSE:", 0, -36, 34, INK, font=ANTON)
        text(c, "REMOTE = AMMA'S", 0, 36, 64, hexc("#FF3B5C"), font=ANTON)
        text(c, "PROPERTY", 0, 92, 40, INK, font=ANTON)
        c.restore()
    k2 = back_out(seg(t, T_END + 0.6, T_END + 0.95))
    if k2 > 0.02:
        c.save(); c.translate(W / 2, 720); c.scale(k2, k2)
        draw_bust(c, "amma", "happy", t); c.restore()
    k3 = seg(t, T_END + 1.1, T_END + 1.4)
    if k3 > 0:
        c.save(); c.translate(W / 2, 1060); c.scale(1 + 0.04 * math.sin(t * 8), 1 + 0.04 * math.sin(t * 8))
        rrect(c, -230, -40, 460, 80, 40); c.set_source_rgba(1, 1, 1, k3); c.fill()
        text(c, "Follow @stickpov.daily", 0, 12, 32, (0, 0, 0, k3))
        c.restore()

def meanwhile(c, t):
    if not (1.0 <= t < 2.95): return
    x, y, w, h = BOT
    k = back_out(seg(t, 1.0, 1.25)) * (1 - seg(t, 2.8, 2.95))
    c.save(); c.translate(W / 2, y + 120); c.scale(k, k); c.rotate(-0.03)
    rrect(c, -230, -44, 460, 88, 8); c.set_source_rgba(*hexc("#FFE066")); c.fill_preserve(); c.set_source_rgba(*INK); c.set_line_width(7); c.stroke()
    text(c, "MEANWHILE, IN THE KITCHEN...", 0, 14, 30, INK, font=ANTON)
    c.restore()
    for i, t0 in enumerate((1.45, 1.85, 2.25, 2.6)):
        sfx_word(c, t, t0, 2.95, "STOMP!", 160 + (i % 2) * 380, y + 280 + i * 45, 50 + i * 8, "#FF8A80", -0.15 + (i % 2) * 0.3)

def page(c, t, which):
    if which == "A":
        meanwhile(c, t)
        panel(c, t, TOP, 0.0, "#8FD3FF", p1, (470, 250))
        panel(c, t, BOT, 2.85, "#FF8A80", p2, (250, 250))
    elif which == "B":
        panel(c, t, TOP, PAGE_B + 0.05, "#C3B1FF", p3, (340, 260))
        panel(c, t, BOT, 7.9, "#FFE066", p4, (340, 200))
    else:
        panel(c, t, TOP, PAGE_C + 0.05, "#8FD3FF", p5, (230, 260))
        panel(c, t, BOT, 12.9, "#FFE066", p6, (520, 280))

def shake(t):
    for t0, a in ((3.0, 6), (7.0, 10), (8.35, 5), (8.75, 6), (9.15, 8), (11.0, 5), (14.05, 6), (14.6, 12)):
        if t0 <= t < t0 + 0.25: return a * (1 - (t - t0) / 0.25)
    return 0

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    c.set_antialias(cairo.ANTIALIAS_BEST)
    c.set_source_rgba(*hexc("#FFF6E0")); c.paint()
    halftone(c, 0, 0, W, H, 0.06)
    sh = shake(t)
    c.save(); c.translate(sh * math.sin(t * 97), sh * math.cos(t * 83))
    for name, t0, t1 in (("A", 0, PAGE_B), ("B", PAGE_B, PAGE_C), ("C", PAGE_C, DUR)):
        if t0 - FLIP <= t < t1 + FLIP:
            off = 0
            if t < t0: continue
            if t1 <= t < t1 + FLIP: off = -W * ease(seg(t, t1, t1 + FLIP))      # old page slides out left
            if t0 <= t < t0 + FLIP and t0 > 0: off = W * (1 - ease(seg(t, t0, t0 + FLIP)))   # new page slides in
            c.save(); c.translate(off, 0); page(c, t, name); c.restore()
    c.restore()
    caption(c, t)
    end_card(c, t)
    return surf

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for tt in map(float, sys.argv[2:]):
            frame(tt).write_to_png(f"s13_{tt:05.2f}.png")
        sys.exit()
    out = sys.argv[1]
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(bytes(frame(i / FPS).get_data()))
    p.stdin.close(); sys.exit(p.wait())
