"""Reel 7 (Friends): Friend says "I'm 5 mins away".  Outside a cinema; friend's texts arrive as phone
notifications, MEANWHILE insets show him still in bed / in the shower; 1 hour later he arrives."""
import cairo, math, sys, subprocess
from render import (W, H, FPS, FLOOR, SIT_Y, STAND_Y, clamp, lerp, seg, ease, back_out, hexc,
                    draw_emoji, rrect, fill_stroke, text, text_width, limb, draw_char)
from render2 import bubble, banner

DUR = 22.0
T_SHOW = 9.3            # show starts
T_LATER0, T_LATER1 = 13.2, 14.6
T_FR_IN0, T_FR_IN1 = 14.7, 15.4
T_END = 18.4
HERO_X = 190
FR_X = 520

def clock_mins(t):      # minutes after 6:00 PM
    m = 20 + 10 * seg(t, 0, T_SHOW)
    m += 60 * ease(seg(t, T_LATER0, T_LATER1))
    m += 2 * seg(t, T_LATER1, DUR)
    return m
def fmt(m):
    h = 6 + int(m // 60); mm = int(m % 60)
    return f"{h}:{mm:02d} PM"

# ---------------- set ----------------
def bulbs(c, x0, y0, w, h, t):
    for i in range(int(w // 22)):
        for yy in (y0 + 8, y0 + h - 8):
            on = (i + int(t * 6)) % 3 != 0
            c.set_source_rgba(*hexc("#FFE680" if on else "#9C7A2A")); c.arc(x0 + 11 + i * 22, yy, 5, 0, 2 * math.pi); c.fill()

def draw_set(c, t):
    c.set_source_rgba(*hexc("#3B2350")); c.rectangle(0, 0, W, FLOOR); c.fill()      # cinema facade
    c.set_source_rgba(*hexc("#45295D"))
    for x in range(0, W, 60): c.rectangle(x, 0, 28, FLOOR); c.fill()
    c.set_source_rgba(*hexc("#2A1838")); c.rectangle(0, 900, W, FLOOR - 900); c.fill()
    # sidewalk
    c.set_source_rgba(*hexc("#B9B4AA")); c.rectangle(0, FLOOR, W, H - FLOOR); c.fill()
    c.set_source_rgba(*hexc("#9C978D")); c.set_line_width(3)
    for x in range(0, W + 1, 144): c.move_to(x, FLOOR); c.line_to(x - 30, H); c.stroke()
    c.set_source_rgba(*hexc("#6E6A62")); c.rectangle(0, FLOOR - 6, W, 10); c.fill()
    # marquee
    mx, my, mw, mh = 270, 440, 430, 120
    rrect(c, mx, my, mw, mh, 10); fill_stroke(c, hexc("#1B1B22"), 6)
    bulbs(c, mx + 6, my, mw - 12, mh, t)
    text(c, "NOW SHOWING", mx + mw / 2, my + 52, 26, hexc("#FFD23F"))
    text(c, "STICK WARS  •  6:30 PM", mx + mw / 2, my + 92, 24, (1, 1, 1, 1))
    # posters
    for px, col in ((330, "#E04A3F"), (520, "#2F6FDB")):
        rrect(c, px, 600, 130, 190, 6); fill_stroke(c, hexc("#F6F2E6"), 5)
        c.set_source_rgba(*hexc(col)); c.rectangle(px + 10, 610, 110, 150); c.fill()
        c.set_source_rgba(0, 0, 0, 1); c.arc(px + 65, 660, 18, 0, 2 * math.pi); c.fill()
        limb(c, [(px + 65, 678), (px + 65, 725)], 6); limb(c, [(px + 40, 700), (px + 90, 690)], 5)
        text(c, "STICK WARS", px + 65, 782, 16, hexc("#222222"))
    # glass doors
    rrect(c, 470, 900, 230, FLOOR - 900, 4); fill_stroke(c, hexc("#7FB6C9"), 6)
    limb(c, [(585, 900), (585, FLOOR)], 5)
    c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(8)
    for x in (500, 610): c.move_to(x, 960); c.line_to(x + 40, 920); c.stroke()
    # digital clock board
    bx, by = 24, 440
    rrect(c, bx, by, 220, 90, 14); fill_stroke(c, hexc("#262A33"), 6, hexc("#111111"))
    rrect(c, bx + 10, by + 10, 200, 70, 10); c.set_source_rgba(*hexc("#14161C")); c.fill()
    late = clock_mins(t) >= 30
    col = hexc("#FF4444") if late and int(t * 3) % 2 == 0 else (hexc("#FF7A7A") if late else hexc("#3BE07A"))
    text(c, fmt(clock_mins(t)), bx + 110, by + 58, 34, col, font="DejaVu Sans Mono")

def draw_bench(c):
    rrect(c, 40, 1040, 310, 30, 8); fill_stroke(c, hexc("#A0703F"), 5)
    rrect(c, 40, 930, 310, 26, 8); fill_stroke(c, hexc("#A0703F"), 5)
    for x in (60, 330): limb(c, [(x, 1070), (x, FLOOR - 2)], 9)

def draw_tickets(c, x, y, droop=0.0):
    c.save(); c.translate(x, y); c.rotate(-0.3 + 1.2 * droop)
    for i in range(2):
        c.save(); c.translate(i * 10, -i * 8)
        rrect(c, -10, -30, 44, 26, 4); fill_stroke(c, hexc("#FFD23F"), 3)
        limb(c, [(4, -28), (4, -6)], 2)
        c.restore()
    c.restore()

def draw_cap(c, s, facing=-1):
    hx, hy = s["x"], s["hy"]
    c.save(); c.arc(hx, hy, 88, math.pi + 0.35, -0.35); c.close_path(); fill_stroke(c, hexc("#D62828"), 5); c.restore()
    rrect(c, hx - facing * 60 - 38, hy - 52, 76, 16, 8); fill_stroke(c, hexc("#A61E1E"), 4)
    c.set_source_rgba(1, 1, 1, 1); c.arc(hx, hy - 86, 6, 0, 2 * math.pi); c.fill()

def cobwebs(c, t):
    a = seg(t, T_LATER0 + 0.4, T_LATER1)
    if a <= 0: return
    c.set_source_rgba(1, 1, 1, 0.75 * a); c.set_line_width(2)
    cx, cy = 40, 930                         # web in the bench corner
    for i in range(6):
        ang = i * math.pi / 10
        c.move_to(cx, cy); c.line_to(cx + 140 * math.cos(ang), cy + 140 * math.sin(ang)); c.stroke()
    for r in (35, 70, 105, 135):
        c.move_to(cx + r, cy)
        for i in range(1, 6):
            ang = i * math.pi / 10
            c.line_to(cx + r * math.cos(ang), cy + r * math.sin(ang))
        c.stroke()
    hx, hy = HERO_X, SIT_Y                   # web from the head to the bench back
    c.move_to(hx - 70, hy - 50); c.line_to(hx - 150, hy + 140); c.stroke()
    c.move_to(hx - 40, hy - 78); c.line_to(hx - 150, hy + 140); c.stroke()
    sy = hy - 160 + 60 * a + 6 * math.sin(t * 3)   # spider on a thread from the head
    limb(c, [(hx + 30, hy - 84), (hx + 30, sy)], 2)
    c.set_source_rgba(0, 0, 0, a); c.arc(hx + 30, sy + 8, 9, 0, 2 * math.pi); c.fill()
    for side in (-1, 1):
        for k in range(3):
            limb(c, [(hx + 30, sy + 8), (hx + 30 + side * 16, sy + 2 + k * 6)], 2)

# ---------------- characters ----------------
def hero_state(t):
    s = dict(x=HERO_X, hy=STAND_Y, legs="stand", phase=0.0, bag=False, phone=False,
             expr="joy", look=(10, -4), tears=0.0, sweat=0.0, twitch=0.0, slump=0.0)
    x, hy = HERO_X, STAND_Y
    hl = (x - 70, hy + 150); hr = (x + 62, hy + 210)
    if t < 1.0:
        hl = (x - 80, hy + 120 + 6 * math.sin(t * 8))
    elif t < 3.5:                                     # reads the text on his phone
        s["expr"] = "smirk"; s["look"] = (8, -10); s["phone"] = True
        hr = (x + 60, hy + 100)
    elif t < 5.3:
        s["expr"] = "innocent"; s["look"] = (12, -8); s["phone"] = True; hr = (x + 60, hy + 100)
    elif t < T_SHOW:
        s["expr"] = "worried"; s["look"] = (14, 0); s["sweat"] = seg(t, 7.0, 7.4)
        hr = (x + 60, hy + 100); s["phone"] = True
    elif t < T_LATER0:
        s["expr"] = "angry" if t < 10.7 else "angry_closed"; s["look"] = (10, -6); s["steam"] = seg(t, 9.4, 9.6)
        k = ease(seg(t, 9.4, 9.6))
        hr = (lerp(x + 60, x + 150, k), lerp(hy + 100, hy + 20, k)); s["phone"] = True
    else:                                             # sits on the bench, decays
        s["legs"] = "hidden"; s["hy"] = SIT_Y
        hy = SIT_Y
        s["expr"] = "tired"; s["look"] = (10, 0); s["slump"] = seg(t, T_LATER0, T_LATER1)
        hl = (x - 60, hy + 200); hr = (x + 60, hy + 200)
        if t >= 17.0: s["look"] = (14, 0)
    s["hl"], s["hr"] = hl, hr
    return s

def fr_state(t):
    if t < T_FR_IN0: return None
    s = dict(x=FR_X, hy=STAND_Y, legs="stand", phase=0.0, bag=False, phone=False,
             expr="joy", look=(-12, 0), tears=0.0, sweat=0.0, twitch=0.0, slump=0.0,
             body="#F28C28", tie=None)
    if t < T_FR_IN1:
        k = seg(t, T_FR_IN0, T_FR_IN1)
        s["x"] = lerp(820, FR_X, ease(k)); s["legs"] = "walk"; s["phase"] = (t - T_FR_IN0) * 18
        s["hy"] = STAND_Y - abs(math.sin(s["phase"])) * 12
    x, hy = s["x"], s["hy"]
    hl = (x - 60 - 25 * math.sin(s["phase"]), hy + 220); hr = (x + 60 + 25 * math.sin(s["phase"]), hy + 220)
    if t >= T_FR_IN1:
        w = math.sin(t * 10) * 16
        hl = (x - 120 + w, hy + 10); hr = (x + 62, hy + 200)
        s["expr"] = "joy" if t < 17.15 else "shock"
        if t >= 17.15: hl = (x - 62, hy + 200); s["look"] = (-14, -4)
    s["hl"], s["hr"] = hl, hr
    return s

# ---------------- phone notifications (friend's texts) ----------------
NOTIFS = [
    (1.0, 3.5, "Bro! 5 mins! Leaving now", "run"),
    (7.95, 9.25, "Almost there, bro!", "run"),
    (10.8, 13.1, "Just 2 mins! Stuck in traffic", "car"),
]
def notif(c, t):
    for t0, t1, msg, emo in NOTIFS:
        if not (t0 <= t < t1): continue
        k = ease(seg(t, t0, t0 + 0.3)) * (1 - ease(seg(t, t1 - 0.25, t1)))
        y = lerp(160, 290, k)
        c.save(); c.translate(W / 2, y)
        c.push_group()
        rrect(c, -320, -62, 640, 124, 22); fill_stroke(c, hexc("#FFFFFF"), 4, hexc("#C9C9C9"))
        c.arc(-260, -6, 34, 0, 2 * math.pi); fill_stroke(c, hexc("#F28C28"), 4)
        c.set_source_rgba(0, 0, 0, 1); c.arc(-272, -12, 4, 0, 2 * math.pi); c.arc(-248, -12, 4, 0, 2 * math.pi); c.fill()
        limb(c, [(-272, 4), (-260, 10), (-248, 4)], 3)
        c.save(); c.arc(-260, -6, 34, math.pi + 0.4, -0.4); c.close_path(); c.set_source_rgba(*hexc("#D62828")); c.fill(); c.restore()
        text(c, "Rahul (5 mins guy)", -210, -20, 22, hexc("#555555"), anchor="l")
        text(c, "now", 290, -20, 18, hexc("#999999"))
        text(c, msg, -210, 22, 27, hexc("#111111"), anchor="l")
        draw_emoji(c, emo, -210 + text_width(c, msg, 27) + 10, -6, 40)
        c.pop_group_to_source(); c.paint_with_alpha(k)
        c.restore()

# ---------------- MEANWHILE insets ----------------
INSETS = [(5.3, 7.85, "bed"), (11.0, 13.1, "shower")]
def inset(c, t):
    for t0, t1, kind in INSETS:
        if not (t0 <= t < t1): continue
        k = back_out(seg(t, t0, t0 + 0.35)) * (1 - ease(seg(t, t1 - 0.25, t1)))
        if k < 0.02: return
        ix, iy, iw, ih = 300, 600, 400, 380
        c.save(); c.translate(ix + iw / 2, iy + ih / 2); c.scale(k, k); c.rotate(0.02); c.translate(-iw / 2, -ih / 2)
        rrect(c, 0, 0, iw, ih, 22); c.save(); c.clip()
        if kind == "bed":
            c.set_source_rgba(*hexc("#2B3A67")); c.paint()                     # night bedroom
            c.set_source_rgba(*hexc("#FFF4B0")); c.arc(330, 70, 24, 0, 2 * math.pi); c.fill()
            c.set_source_rgba(*hexc("#2B3A67")); c.arc(342, 62, 22, 0, 2 * math.pi); c.fill()
            rrect(c, 20, 240, 360, 100, 14); fill_stroke(c, hexc("#8A5A3B"), 5)    # bed
            rrect(c, 34, 190, 110, 60, 20); fill_stroke(c, hexc("#F6F2E6"), 4)   # pillow
            c.save(); c.translate(98, 182); c.scale(0.55, 0.55)
            draw_char(c, dict(x=0, hy=0, legs="hidden", phase=0, bag=False, phone=False, expr="tired", look=(0, 0),
                              tears=0, sweat=0, twitch=0, slump=0, body="#F28C28", tie=None, hl=(-60, 200), hr=(60, 200)), t)
            c.restore()
            rrect(c, 120, 200, 250, 80, 30); fill_stroke(c, hexc("#4F86C6"), 5)   # blanket
            c.save(); c.translate(150, 190); c.rotate(-0.4)                       # phone glow + typing
            rrect(c, -14, -26, 28, 46, 5); fill_stroke(c, hexc("#20222A"), 3)
            c.set_source_rgba(*hexc("#9AD8FF", 0.8)); c.rectangle(-10, -21, 20, 34); c.fill(); c.restore()
            for i in range(3):
                ph = (t * 0.8 + i / 3) % 1
                text(c, "Z", 150 + 60 * ph + 10 * i, 140 - 90 * ph, 26 + 14 * ph, (1, 1, 1, 1 - ph))
        else:
            c.set_source_rgba(*hexc("#CDEFF5")); c.paint()                     # bathroom tiles
            c.set_source_rgba(*hexc("#A9D9E3")); c.set_line_width(3)
            for x in range(0, iw, 50): c.move_to(x, 0); c.line_to(x, ih); c.stroke()
            for y in range(0, ih, 50): c.move_to(0, y); c.line_to(iw, y); c.stroke()
            limb(c, [(250, 20), (250, 60), (210, 60)], 8)                       # shower head
            c.save(); c.translate(200, 64); c.scale(1, 0.4); c.arc(0, 0, 18, 0, 2 * math.pi); c.restore(); fill_stroke(c, hexc("#B8BCC4"), 4)
            c.set_source_rgba(*hexc("#4FB3F6"))
            for i in range(10):
                ph = (t * 2.5 + i / 10) % 1
                c.arc(180 + (i % 5) * 10, 80 + 220 * ph, 3, 0, 2 * math.pi); c.fill()
            c.save(); c.translate(200, 170); c.scale(0.55, 0.55)
            draw_char(c, dict(x=0, hy=0, legs="hidden", phase=0, bag=False, phone=True, expr="joy", look=(-6, 0),
                              tears=0, sweat=0, twitch=0, slump=0, body="#F28C28", tie=None, hl=(-60, 200), hr=(-150, 60)), t)
            c.restore()
            c.set_source_rgba(*hexc("#F3D35B")); c.move_to(70, 230)            # curtain (with waves)
            for i in range(11): c.line_to(70 + i * 25, 230 + (8 if i % 2 else 0))
            c.line_to(320, ih); c.line_to(70, ih); c.close_path(); c.fill_preserve()
            c.set_source_rgba(0, 0, 0, 1); c.set_line_width(4); c.stroke()
            c.set_source_rgba(1, 1, 1, 0.9)                                     # bubbles
            for i in range(5): c.arc(110 + i * 45, 205 - 12 * math.sin(t * 4 + i), 8, 0, 2 * math.pi); c.fill()
        c.restore()
        rrect(c, 0, 0, iw, ih, 22); c.set_source_rgba(0, 0, 0, 1); c.set_line_width(7); c.stroke()
        c.save(); c.translate(24, -18); c.rotate(-0.05)
        rrect(c, 0, -2, 210, 44, 12); fill_stroke(c, hexc("#FFD23F"), 4)
        text(c, "MEANWHILE...", 105, 29, 24, (0, 0, 0, 1)); c.restore()
        c.restore()

def caption(c):
    label = "POV: Friend says “I'm 5 mins away”"
    size = 29
    tw = text_width(c, label, size)
    bw = tw + 84
    rrect(c, W / 2 - bw / 2, 80, bw, 84, 18); c.set_source_rgba(1, 1, 1, 1); c.fill()
    text(c, label, W / 2 - 22, 133, size, (0, 0, 0, 1))
    draw_emoji(c, "run", W / 2 + tw / 2 - 2, 102, 40)

def end_card(c, t):
    if t < T_END: return
    a = ease(seg(t, T_END, T_END + 0.4))
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, 0.08, 0.03, 0.14, 0.9 * a); g.add_color_stop_rgba(1, 0.03, 0.05, 0.14, 0.9 * a)
    c.set_source(g); c.paint()
    k = back_out(seg(t, T_END + 0.15, T_END + 0.5))
    if k > 0.02:
        c.save(); c.translate(W / 2, 470); c.scale(k, k)
        text(c, "Every friend group", 0, -10, 52, (1, 1, 1, 1))
        text(c, "has this one guy", 0, 62, 52, hexc("#FF9F1C"))
        c.restore()
    k1 = back_out(seg(t, T_END + 0.5, T_END + 0.85))
    if k1 > 0.02:
        c.save(); c.translate(W / 2, 640 + 8 * math.sin(t * 4)); c.scale(k1, k1)
        draw_emoji(c, "skull", -40, -50, 96)
        c.restore()
    k3 = back_out(seg(t, T_END + 1.3, T_END + 1.7))
    if k3 > 0.02:
        c.save(); c.translate(W / 2, 800); c.scale(k3, k3); c.rotate(-0.03)
        label = "Tag him"
        w = text_width(c, label, 34) + 90
        rrect(c, -w / 2, -38, w, 76, 16); fill_stroke(c, hexc("#FFD23F"), 5)
        text(c, label, -22, 12, 34, (0, 0, 0, 1))
        draw_emoji(c, "point", w / 2 - 62, -26, 48)
        c.restore()
    k4 = seg(t, T_END + 1.9, T_END + 2.3)
    if k4 > 0:
        pulse = 1 + 0.04 * math.sin(t * 8)
        c.save(); c.translate(W / 2, 940); c.scale(pulse, pulse)
        text(c, "Follow @stickpov.daily", 0, 0, 30, (1, 1, 1, k4))
        c.restore()

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    c.set_antialias(cairo.ANTIALIAS_BEST)
    h = hero_state(t); f = fr_state(t)
    sh = 0
    if T_SHOW <= t < T_SHOW + 0.3: sh = 6
    if 17.15 <= t < 17.4: sh = 5
    c.save(); c.translate(sh * math.sin(t * 97), sh * math.cos(t * 83))
    draw_set(c, t)
    draw_bench(c)
    draw_char(c, h, t)
    if h["legs"] == "hidden":                 # legs dangling off the bench
        for side in (-1, 1): limb(c, [(HERO_X + 18 * side, 1058), (HERO_X + 30 * side, FLOOR - 4)], 7)
        rrect(c, 40, 1040, 310, 30, 8); fill_stroke(c, hexc("#A0703F"), 5)
    draw_tickets(c, *h["hl"], droop=seg(t, T_LATER0, T_LATER1))
    cobwebs(c, t)
    if f:
        draw_char(c, f, t); draw_cap(c, f, facing=-1)
    c.restore()
    if T_SHOW <= t < T_SHOW + 1.0:
        al = 0.18 * (0.5 + 0.5 * math.sin((t - T_SHOW) * 10)) * (1 - seg(t, T_SHOW + 0.5, T_SHOW + 1.0))
        c.set_source_rgba(1, 0, 0, al); c.paint()
    inset(c, t)
    notif(c, t)
    bubble(c, t, 3.5, 5.3, 330, 560, ["The show starts in", "10 minutes!"], (-110, 110), emo="ticket", size=28)
    banner(c, t, "SHOW STARTED", "popcorn", hexc("#D93A3A"), T_SHOW, 10.75)
    bubble(c, t, 9.55, 10.75, 340, 470, ["WHERE ARE YOU?!"], (-120, 110), emo="angry", size=32,
           color=hexc("#FFE9E6"), tcolor=hexc("#B3261E"))
    banner(c, t, "1 HOUR LATER", "hourglass", hexc("#3B6FD8"), T_LATER0, 15.2)
    bubble(c, t, 15.35, 17.05, 470, 470, ["Reached! Where's", "the popcorn?"], (60, 120), emo="popcorn", size=28)
    bubble(c, t, 17.1, T_END, 280, 600, ["The movie ended."], (-80, 110), size=30)
    end_card(c, t)
    caption(c)
    return surf

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for tt in map(float, sys.argv[2:]):
            frame(tt).write_to_png(f"s7_{tt:05.2f}.png")
        sys.exit()
    out = sys.argv[1]
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(bytes(frame(i / FPS).get_data()))
    p.stdin.close(); sys.exit(p.wait())
