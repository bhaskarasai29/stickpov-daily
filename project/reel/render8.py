"""Reel 8 (Office): "Quick standup, just 2 mins".  Office set; manager + dev + colleague stand;
manager pulls out a 'next quarter' chart; 45 minutes later everyone is on the floor."""
import cairo, math, sys, subprocess
import render2
from render import (W, H, FPS, FLOOR, STAND_Y, clamp, lerp, seg, ease, back_out, hexc,
                    draw_emoji, rrect, fill_stroke, text, text_width, limb, draw_char)
from render2 import bubble, banner

render2.T_DOWN = 999
DUR = 19.6
T_MGR_IN0, T_MGR_IN1 = 0.2, 1.2
T_CHART = 5.9
T_FF0, T_FF1 = 8.6, 11.4
T_COL_SIT = 9.9
T_MGR_OUT0, T_MGR_OUT1 = 13.8, 14.8
T_DEV_SIT = 14.2
T_END = 16.0
MGR_X, DEV_X, COL_X = 120, 462, 632
FLOOR_HY = FLOOR - 268

def clock_mins(t):
    return 2 * seg(t, 0, T_FF0) + 43 * ease(seg(t, T_FF0, T_FF1)) + 1 * seg(t, T_FF1, DUR)

def draw_clock_board(c, t):
    bx, by = 450, 300
    rrect(c, bx, by, 240, 96, 16); fill_stroke(c, hexc("#262A33"), 6, hexc("#111111"))
    rrect(c, bx + 12, by + 12, 216, 72, 10); c.set_source_rgba(*hexc("#14161C")); c.fill()
    m = clock_mins(t)
    late = m > 2.5
    col = hexc("#FF5A5A") if late else hexc("#3BE07A")
    text(c, f"10:{int(m):02d} AM", bx + 120, by + 62, 36, col, font="DejaVu Sans Mono")

def draw_floor_legs(c, x, hy, d=1):
    for side in (-1, 1):
        hip = (x + 18 * side, hy + 262)
        knee = (x + 18 * side + 70 * d, FLOOR - 40 - 10 * side)
        foot = (x + 18 * side + 150 * d, FLOOR - 6)
        limb(c, [hip, knee, foot], 7)
        c.set_source_rgba(0, 0, 0, 1)
        c.save(); c.translate(foot[0] + 8 * d, foot[1]); c.scale(14, 7); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()

def draw_easel(c, t):
    if t < T_CHART - 0.4 or t > T_MGR_OUT1: return
    k = ease(seg(t, T_CHART - 0.4, T_CHART)) * (1 - ease(seg(t, T_MGR_OUT0, T_MGR_OUT1)))
    x = lerp(-200, 288, k)
    for dx in (-60, 60): limb(c, [(x, 560), (x + dx, FLOOR - 4)], 8)
    rrect(c, x - 85, 560, 170, 210, 6); fill_stroke(c, hexc("#FFFFFF"), 5)
    c.set_source_rgba(*hexc("#E04A3F")); c.set_line_width(6)
    pts = [(x - 65, 740), (x - 30, 700), (x, 715), (x + 30, 660), (x + 65, 600)]
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.stroke()
    text(c, "NEXT QUARTER", x, 594, 18, hexc("#222222"))
    # extra pages flip during the fast-forward
    n = int(6 * seg(t, T_FF0, T_FF1))
    for i in range(n):
        c.save(); c.translate(x - 85, 560); c.rotate(-0.05 * (i + 1))
        rrect(c, 0, -6 - 4 * i, 170, 12, 3); fill_stroke(c, hexc("#F4F1E8"), 3); c.restore()

# ---------------- characters ----------------
def mgr_state(t):
    if t < T_MGR_IN0 or t > T_MGR_OUT1: return None
    s = dict(x=MGR_X, hy=STAND_Y, legs="stand", phase=0.0, bag=False, phone=False,
             expr="grin", look=(10, 0), tears=0.0, sweat=0.0, twitch=0.0, slump=0.0,
             body="#4A4F5C", tie="#D93A3A", bald=True, glasses=True, mustache=True, steam=0.0)
    if t < T_MGR_IN1:
        k = seg(t, T_MGR_IN0, T_MGR_IN1)
        s["x"] = lerp(-140, MGR_X, k); s["legs"] = "walk"; s["phase"] = (t - T_MGR_IN0) * 12
        s["hy"] = STAND_Y - abs(math.sin(s["phase"])) * 8
    elif t >= T_MGR_OUT0:
        k = seg(t, T_MGR_OUT0, T_MGR_OUT1)
        s["x"] = lerp(MGR_X, -160, k); s["legs"] = "walk"; s["phase"] = (t - T_MGR_OUT0) * 12
        s["hy"] = STAND_Y - abs(math.sin(s["phase"])) * 8; s["look"] = (-12, 0); s["expr"] = "smirk"
    x, hy = s["x"], s["hy"]
    hl = (x - 62, hy + 200); hr = (x + 62, hy + 200)
    if s["legs"] == "walk":
        hl = (x - 60 - 20 * math.sin(s["phase"]), hy + 235); hr = (x + 60 + 20 * math.sin(s["phase"]), hy + 235)
    elif t < 4.0:                                   # claps, then two fingers up: "2 mins"
        if t < 1.8:
            cl = abs(math.sin(t * 14)) * 30
            hl = (x + 20 - cl, hy + 120); hr = (x + 40 + cl, hy + 120)
        else:                                       # excited: wags his "2 minutes" fingers and bounces
            s["hy"] = STAND_Y - abs(math.sin(t * 8)) * 10; hy = s["hy"]
            hr = (x + 120 + 16 * math.sin(t * 11), hy + 10 + 10 * math.sin(t * 22))
            hl = (x - 62, hy + 200)
    elif t < T_CHART - 0.4:
        s["expr"] = "smirk"; s["look"] = (14, 0)
    elif t < T_FF0:                                 # points at the chart
        s["expr"] = "grin"; s["look"] = (14, -6)
        k = ease(seg(t, T_CHART - 0.2, T_CHART + 0.1)); hr = (lerp(x + 62, x + 160, k), lerp(hy + 200, hy + 20, k))
    elif t < T_FF1:                                 # rambles, pointing faster
        s["expr"] = "angry" if int(t * 3) % 2 else "grin"; s["look"] = (14, -4)
        hr = (x + 150, hy + 20 + 40 * math.sin(t * 12))
    elif t < T_MGR_OUT0:
        s["expr"] = "smirk"; s["look"] = (14, 0)
        hr = (x + 110, hy + 40) if t > 11.7 else hr
    s["hl"], s["hr"] = hl, hr
    return s

def dev_state(t):
    s = dict(x=DEV_X, hy=STAND_Y, legs="stand", phase=0.0, bag=False, phone=False,
             expr="smirk", look=(-10, 0), tears=0.0, sweat=0.0, twitch=0.0, slump=0.0)
    x, hy = DEV_X, STAND_Y
    hl = (x - 62, hy + 210); hr = (x + 62, hy + 210)
    if t < 1.3:
        s["expr"] = "innocent"; s["look"] = (-14, 0)
    elif t < 4.0:
        s["expr"] = "smirk"; s["look"] = (-14, 0); s["hy"] = STAND_Y + 6 * max(0, math.sin(t * 7)); hy = s["hy"]
        hl = (x - 62, hy + 210); hr = (x + 62, hy + 210)
    elif t < 5.6:                                   # "yesterday I fixed the bug"
        s["expr"] = "grin"; s["look"] = (-12, 0)
        hr = (x + 110, hy + 30 + 10 * math.sin(t * 8))
    elif t < T_FF0:
        s["expr"] = "shock" if t < 7.0 else "worried"; s["look"] = (-14, -4)
    elif t < T_DEV_SIT:                             # legs trembling, sweating
        s["expr"] = "tired" if t > 10.4 else "worried"; s["look"] = (-14, 0)
        s["sweat"] = 1; s["twitch"] = 1 if t < 11.4 else 0
        s["x"] = x + 3 * math.sin(t * 40)
        hl = (x - 50, hy + 230); hr = (x + 50, hy + 230)
    else:                                           # collapses onto the floor
        k = ease(seg(t, T_DEV_SIT, T_DEV_SIT + 0.35))
        s["hy"] = lerp(STAND_Y, FLOOR_HY, k); s["legs"] = "stand" if k < 0.5 else "hidden"
        s["expr"] = "tired"; s["look"] = (-10, 4); s["slump"] = 1
        hy = s["hy"]; hl = (x - 90, hy + 240); hr = (x + 90, hy + 240)
        s["floor"] = k >= 0.5
    s["hl"], s["hr"] = hl, hr
    return s

def col_state(t):
    s = dict(x=COL_X, hy=STAND_Y, legs="stand", phase=0.0, bag=False, phone=False,
             expr="smirk", look=(-12, 0), tears=0.0, sweat=0.0, twitch=0.0, slump=0.0,
             body="#2BA3A3", tie=None, hair="bun")
    x, hy = COL_X, STAND_Y
    hl = (x - 62, hy + 210); hr = (x + 62, hy + 210)
    if t < 4.0:
        s["expr"] = "smirk"
        if 1.8 <= t: s["hy"] = STAND_Y + 6 * max(0, math.sin(t * 7 + 1.2)); hy = s["hy"]
        hl = (x - 40, hy + 150); hr = (x + 40, hy + 150)            # holding a coffee mug
    elif t < T_FF0:
        s["expr"] = "innocent" if t < 7.0 else "worried"; s["look"] = (-14, 0)
        hl = (x - 40, hy + 150); hr = (x + 40, hy + 150)
    elif t < T_COL_SIT:
        s["expr"] = "tired"; s["look"] = (-6, 6); s["slump"] = seg(t, T_FF0, T_COL_SIT)
    else:                                           # asleep on the floor
        k = ease(seg(t, T_COL_SIT, T_COL_SIT + 0.35))
        s["hy"] = lerp(STAND_Y, FLOOR_HY, k); s["legs"] = "stand" if k < 0.5 else "hidden"
        s["expr"] = "tired"; s["look"] = (0, 8); s["slump"] = 1
        hy = s["hy"]; hl = (x - 80, hy + 240); hr = (x + 80, hy + 240)
        s["floor"] = k >= 0.5
        if t > 14.2: s["expr"] = "tired"
    s["hl"], s["hr"] = hl, hr
    return s

def draw_mug(c, x, y):
    rrect(c, x - 16, y - 34, 32, 34, 5); fill_stroke(c, hexc("#F2F2F2"), 4)
    c.set_source_rgba(0, 0, 0, 1); c.set_line_width(4); c.arc(x + 18, y - 18, 8, -math.pi / 2, math.pi / 2); c.stroke()

def zzz(c, t, x, y):
    for i in range(3):
        ph = (t * 0.8 + i / 3) % 1
        text(c, "Z", x + 50 * ph + 8 * i, y - 80 * ph, 26 + 16 * ph, (0.2, 0.3, 0.7, 1 - ph))

def caption(c):
    label = "POV: “Quick standup, just 2 mins”"
    size = 29
    tw = text_width(c, label, size)
    bw = tw + 84
    rrect(c, W / 2 - bw / 2, 80, bw, 84, 18); c.set_source_rgba(1, 1, 1, 1); c.fill()
    text(c, label, W / 2 - 22, 133, size, (0, 0, 0, 1))
    draw_emoji(c, "stopwatch", W / 2 + tw / 2 - 4, 102, 40)

def blah(c, t):
    if not (T_FF0 + 0.3 <= t < T_FF1): return
    words = ["Q4 roadmap...", "Synergy...", "Circle back...", "Alignment...", "Deep dive..."]
    i = int((t - T_FF0 - 0.3) / 0.55) % len(words)
    bubble(c, t, T_FF0 + 0.3, T_FF1, 250, 480, [words[i]], (-90, 110), size=28)

def end_card(c, t):
    if t < T_END: return
    a = ease(seg(t, T_END, T_END + 0.4))
    c.set_source_rgba(0.04, 0.06, 0.12, 0.85 * a); c.paint()
    k = back_out(seg(t, T_END + 0.15, T_END + 0.5))
    if k > 0.02:
        c.save(); c.translate(W / 2, 470); c.scale(k, k)
        text(c, "Every “2 min”", 0, -10, 58, (1, 1, 1, 1))
        text(c, "standup ever", 0, 64, 58, hexc("#5BC0F8"))
        c.restore()
    k1 = back_out(seg(t, T_END + 0.5, T_END + 0.85))
    if k1 > 0.02:
        c.save(); c.translate(W / 2, 640 + 8 * math.sin(t * 4)); c.scale(k1, k1)
        draw_emoji(c, "skull", -40, -50, 96)
        c.restore()
    k3 = back_out(seg(t, T_END + 1.2, T_END + 1.6))
    if k3 > 0.02:
        c.save(); c.translate(W / 2, 800); c.scale(k3, k3); c.rotate(-0.03)
        label = "Tag your team"
        w = text_width(c, label, 32) + 90
        rrect(c, -w / 2, -38, w, 76, 16); fill_stroke(c, hexc("#FFD23F"), 5)
        text(c, label, -22, 12, 32, (0, 0, 0, 1))
        draw_emoji(c, "point", w / 2 - 62, -26, 48)
        c.restore()
    k4 = seg(t, T_END + 1.8, T_END + 2.2)
    if k4 > 0:
        pulse = 1 + 0.04 * math.sin(t * 8)
        c.save(); c.translate(W / 2, 940); c.scale(pulse, pulse)
        text(c, "Follow @stickpov.daily", 0, 0, 30, (1, 1, 1, k4))
        c.restore()

def put(c, s, t):
    draw_char(c, s, t)
    if s.get("floor"): draw_floor_legs(c, s["x"], s["hy"], d=-1 if s["x"] > 500 else 1)

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    c.set_antialias(cairo.ANTIALIAS_BEST)
    m = mgr_state(t); d = dev_state(t); co = col_state(t)
    sh = 0
    if T_DEV_SIT <= t < T_DEV_SIT + 0.3: sh = 7
    if T_COL_SIT <= t < T_COL_SIT + 0.25: sh = 4
    c.save(); c.translate(sh * math.sin(t * 97), sh * math.cos(t * 83))
    render2.draw_room(c, t)
    draw_clock_board(c, t)
    draw_easel(c, t)
    put(c, co, t)
    if t < T_FF0: draw_mug(c, COL_X, co["hy"] + 150)
    elif not co.get("floor"): draw_mug(c, COL_X - 120, FLOOR - 4)
    else: draw_mug(c, COL_X - 150, FLOOR - 4)
    put(c, d, t)
    if m: draw_char(c, m, t)
    if co.get("floor"): zzz(c, t, COL_X + 40, co["hy"] - 90)
    c.restore()
    banner(c, t, "STANDUP: 2 MINS", "stopwatch", hexc("#2FB463"), 1.3, 4.0)
    bubble(c, t, 1.3, 4.0, 300, 470, ["Quick standup, guys!", "Just 2 minutes!"], (-150, 110), size=28)
    bubble(c, t, 4.05, 5.6, 470, 500, ["Yesterday, I", "fixed the bug."], (-20, 110), emo="check", size=28)
    bubble(c, t, 5.65, 8.5, 330, 470, ["Great! Now let's talk", "about next quarter..."], (-170, 110), emo="chart", size=28)
    banner(c, t, "45 MINUTES LATER", "hourglass", hexc("#3B6FD8"), T_FF0, T_FF1)
    blah(c, t)
    bubble(c, t, 11.6, 13.75, 330, 470, ["Okay, let's take", "the rest offline!"], (-170, 110), size=28)
    bubble(c, t, 14.05, T_END, 420, 640, ["We stood for", "45 minutes..."], (20, 110), emo="tired", size=28)
    end_card(c, t)
    caption(c)
    return surf

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for tt in map(float, sys.argv[2:]):
            frame(tt).write_to_png(f"s8_{tt:05.2f}.png")
        sys.exit()
    out = sys.argv[1]
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(bytes(frame(i / FPS).get_data()))
    p.stdin.close(); sys.exit(p.wait())
