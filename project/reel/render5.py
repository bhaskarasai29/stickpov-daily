import cairo, math, sys, subprocess
import render2, render4
from render import (W, H, FPS, FLOOR, DESK_TOP, SIT_Y, STAND_Y, clamp, lerp, seg, ease, back_out, hexc,
                    draw_emoji, rrect, fill_stroke, text, text_width, draw_char, draw_chair)
from render2 import bubble, banner
from render4 import draw_db, draw_s3, ctext, MONO

render2.T_DOWN = 999
render2.T_GRAB = 999
render2.T_SLAM = -99
render4.lockfile = lambda *a, **k: None   # S3 waves with an empty hand in this reel

# Voice version: the story clock below is in "old" seconds (the silent 25.5 s cut).
# WARP maps old -> new (voiced) time; only static holds are stretched so walks/pops stay 1:1.
WARP = [(0, 0), (5.2, 5.2), (7.45, 8.0), (9.75, 10.3), (9.9, 12.9), (10.1, 13.1), (11.3, 14.7),
        (16.9, 20.3), (17.65, 21.95), (17.75, 22.05), (19.5, 24.15), (19.6, 24.25), (25.5, 30.5)]
DUR = WARP[-1][1]
def to_old(tn):
    for (o0, n0), (o1, n1) in zip(WARP, WARP[1:]):
        if tn <= n1: return o0 + (tn - n0) * (o1 - o0) / (n1 - n0)
    return WARP[-1][0]
def to_new(to):
    for (o0, n0), (o1, n1) in zip(WARP, WARP[1:]):
        if to <= o1: return n0 + (to - o0) * (n1 - n0) / (o1 - o0)
    return WARP[-1][1] + to - WARP[-1][0]
RT = 0.0   # real (new) time, for idle oscillations so they don't freeze during holds
T_BILL = 0.4
T_MGR_IN, T_MGR_STOP = 4.2, 5.1
T_NEWS0, T_NEWS1 = 8.0, 11.5
T_MGR_OUT0, T_MGR_OUT1 = 11.5, 12.5
T_CODE0, T_CODE1 = 11.7, 15.9
T_LAND = 16.2
T_DB_IN0, T_DB_IN1 = 15.9, 16.9
T_WARN = 19.6
T_END = 22.5

AWS_ORANGE = "#FF9900"

# ---------------- dev ----------------
def dev_state(t):
    s = dict(x=400.0, hy=SIT_Y, legs="hidden", phase=0.0, bag=False, phone=False,
             expr="smirk", look=(6, 4), tears=0.0, sweat=0.0, twitch=0.0, slump=0.0)
    x, hy = 400, SIT_Y
    bob = math.sin(RT * 22)
    typing = ((488, 962 + 6 * bob), (540, 962 - 6 * bob))
    rest = ((470, 935), (540, 945))
    hl, hr = typing
    if t < T_BILL + 0.6:
        pass
    elif t < T_MGR_IN:
        k = ease(seg(t, 1.0, 1.25))
        hl = (lerp(488, x - 62, k), lerp(962, hy - 30, k)); hr = (lerp(540, x + 62, k), lerp(962, hy - 30, k))
        s["expr"] = "shock" if t < 2.2 else "cry"; s["look"] = (0, -12)
        s["tears"] = seg(t, 2.2, 2.8)
    elif t < T_NEWS0:
        hl, hr = rest
        s["expr"] = "worried"; s["look"] = (-14, 0); s["sweat"] = seg(t, 5.0, 5.4)
    elif t < T_CODE0:
        hl, hr = rest
        s["expr"] = "shock" if t < 8.6 else "joy"; s["look"] = (0, -12)
        if t >= 8.6:
            w = math.sin(RT * 9)
            hl = (x - 110 + 10 * w, hy - 60); hr = (x + 110 - 10 * w, hy - 60)
    elif t < T_LAND:
        hl, hr = typing if t < 14.6 else rest
        s["expr"] = "smirk"; s["look"] = (0, -10)
    elif t < T_WARN:
        hl, hr = rest
        s["expr"] = "joy"; s["look"] = (14, 0) if t < 17.7 else (-14, 0)
    elif t < T_END:
        hl, hr = rest
        s["expr"] = "shock"; s["look"] = (0, -12); s["sweat"] = seg(t, 20.0, 20.4)
    else:
        hl, hr = rest; s["expr"] = "smirk"
    s["hl"], s["hr"] = hl, hr
    return s

# ---------------- manager ----------------
def mgr_state(t):
    if t < T_MGR_IN or t > T_MGR_OUT1: return None
    s = dict(x=-120.0, hy=STAND_Y, legs="walk", phase=0.0, bag=False, phone=False,
             expr="angry_closed", look=(10, 0), tears=0.0, sweat=0.0, twitch=0.0, slump=0.0,
             body="#4A4F5C", tie="#D93A3A", bald=True, glasses=True, mustache=True, steam=0.0)
    X = 150
    if t < T_MGR_STOP:
        k = seg(t, T_MGR_IN, T_MGR_STOP)
        s["x"] = lerp(-120, X, k); s["phase"] = (t - T_MGR_IN) * 12
        s["hy"] = STAND_Y - abs(math.sin(s["phase"])) * 8
        x, hy = s["x"], s["hy"]
        hl = (x - 60 - 20 * math.sin(s["phase"]), hy + 235); hr = (x + 60 + 20 * math.sin(s["phase"]), hy + 235)
    elif t < T_MGR_OUT0:
        s["x"] = X; s["legs"] = "stand"; x, hy = X, s["hy"]
        hl = (x - 62, hy + 200); hr = (x + 62, hy + 200)
        if t < T_NEWS0:
            s["expr"] = "angry"; s["steam"] = seg(t, 5.2, 5.4)
            k = ease(seg(t, 5.2, 5.4)); hr = (lerp(x + 62, x + 170, k), lerp(hy + 200, hy + 150, k))
        elif t < 9.9:
            s["expr"] = "shock"; s["look"] = (0, -12)
        else:
            s["expr"] = "grin"; s["look"] = (12, 0)
            k = ease(seg(t, 9.9, 10.1)); hr = (lerp(x + 62, x + 160, k), lerp(hy + 200, hy + 60, k))
    else:
        k = seg(t, T_MGR_OUT0, T_MGR_OUT1)
        s["x"] = lerp(X, -160, k); s["phase"] = (t - T_MGR_OUT0) * 12
        s["hy"] = STAND_Y - abs(math.sin(s["phase"])) * 8
        x, hy = s["x"], s["hy"]
        hl = (x - 60 - 20 * math.sin(s["phase"]), hy + 235); hr = (x + 60 + 20 * math.sin(s["phase"]), hy + 235)
        s["expr"] = "joy"; s["look"] = (-12, 0)
    s["hl"], s["hr"] = hl, hr
    return s

# ---------------- DynamoDB (back from retirement) ----------------
def db_state(t):
    if t < T_DB_IN0: return None
    s = dict(x=150.0, phase=0.0, walking=False, expr="joy", look=(10, 0), tears=0.0, sweat=0.0,
             lock="none", box=False, bounce=0.0)
    if t < T_DB_IN1:
        k = seg(t, T_DB_IN0, T_DB_IN1)
        s["x"] = lerp(-200, 150, k); s["walking"] = True; s["phase"] = (t - T_DB_IN0) * 9
    elif t < T_WARN:
        s["expr"] = "joy" if t < 17.7 else "grin"; s["bounce"] = abs(math.sin(RT * 7)) * 6 if t > 17.7 else 0
    else:
        s["expr"] = "worried"; s["look"] = (12, -6); s["sweat"] = seg(t, 20.0, 20.4)
    return s

# ---------------- S3 (pops out of the laptop) ----------------
def s3_state(t):
    if t < T_LAND - 0.45: return None
    s = dict(x=625.0, y=0.0, expr="joy", look=(-12, 0), squash=1.0, wave=0.0)
    if t < T_LAND:
        k = seg(t, T_LAND - 0.45, T_LAND)
        s["x"] = lerp(525, 625, k); s["y"] = -40 * (1 - k) - 280 * math.sin(math.pi * k)
    else:
        k = seg(t, T_LAND, T_LAND + 0.35)
        s["squash"] = 1 - 0.18 * math.sin(k * math.pi) * (1 - k)
        s["wave"] = 1 if t < 17.7 else 0
        s["expr"] = "grin" if t < 17.7 else "smirk"
        if t >= T_WARN: s["expr"] = "shock"; s["look"] = (-10, -8); s["wave"] = 0
    return s

# ---------------- overlays ----------------
def bill_card(c, t):
    if not (T_BILL <= t < T_MGR_IN): return
    k = ease(seg(t, T_BILL, T_BILL + 0.35)) * (1 - ease(seg(t, T_MGR_IN - 0.3, T_MGR_IN)))
    y = lerp(-200, 300, k)
    c.save(); c.translate(W / 2, y)
    rrect(c, -315, -82, 630, 164, 24); fill_stroke(c, hexc("#FFFFFF"), 5)
    draw_emoji(c, "money", -290, -58, 52)
    text(c, "AWS BILLING ALERT", -225, -30, 22, hexc("#C77700"), anchor="l")
    text(c, "Test environment, this month:", -290, 16, 26, hexc("#333333"), anchor="l")
    st = back_out(seg(t, 1.0, 1.3))
    if st > 0.02:
        c.save(); c.translate(0, 54); c.scale(st, st)
        text(c, "$847.00", 0, 14, 44, hexc("#E5484D"))
        c.restore()
    c.restore()

def news_card(c, t):
    if not (T_NEWS0 <= t < T_NEWS1): return
    k = back_out(seg(t, T_NEWS0 + 0.1, T_NEWS0 + 0.45)) * (1 - seg(t, T_NEWS1 - 0.2, T_NEWS1))
    if k < 0.02: return
    c.save(); c.translate(W / 2, 452); c.scale(k, k)
    rrect(c, -320, -135, 640, 270, 24); fill_stroke(c, hexc("#232F3E"), 6)
    text(c, "NEW FROM AWS  •  NOV 2026", 0, -90, 22, hexc(AWS_ORANGE))
    text(c, "AWS Emulator", 0, -28, 54, (1, 1, 1, 1))
    text(c, "Run AWS APIs on your laptop", 0, 14, 26, hexc("#C9D1DC"))
    chips = [("FREE", "#2FB463"), ("OPEN SOURCE", "#3B6FD8"), ("RUST", "#CE422B")]
    widths = [text_width(c, l, 24) + 36 for l, _ in chips]
    gap = 16; total = sum(widths) + gap * (len(chips) - 1)
    x0 = -total / 2
    for i, ((label, col), w) in enumerate(zip(chips, widths)):
        kk = back_out(seg(t, 8.7 + i * 0.35, 9.0 + i * 0.35))
        if kk > 0.02:
            c.save(); c.translate(x0 + w / 2, 80); c.scale(kk, kk)
            rrect(c, -w / 2, -26, w, 52, 26); fill_stroke(c, hexc(col), 4)
            text(c, label, 0, 9, 24, (1, 1, 1, 1))
            c.restore()
        x0 += w + gap
    c.restore()

CODE = [
    ("$ aws-emulator", "cmd", 12.1),
    ("listening on https://127.0.0.1:9297", "out", 12.7),
    ("$ export AWS_ENDPOINT_URL=\\", "cmd", 13.1),
    ("    https://127.0.0.1:9297", "cmd", 13.5),
    ("$ aws s3 mb s3://my-test", "cmd", 14.0),
    ("make_bucket: my-test", "ok", 14.7),
]
def code_card(c, t):
    if not (T_CODE0 <= t < T_CODE1): return
    k = back_out(seg(t, T_CODE0, T_CODE0 + 0.35)) * (1 - seg(t, T_CODE1 - 0.2, T_CODE1))
    if k < 0.02: return
    c.save(); c.translate(W / 2, 545); c.scale(k, k)
    rrect(c, -330, -170, 660, 340, 22); fill_stroke(c, hexc("#1E1F29"), 6)
    for i, col in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
        c.set_source_rgba(*hexc(col)); c.arc(-300 + i * 24, -143, 8, 0, 2 * math.pi); c.fill()
    text(c, "terminal  (no AWS account)", 30, -135, 20, hexc("#9AA0B4"), font=MONO)
    y0 = -82; lh = 44
    for i, (line, tag, t0) in enumerate(CODE):
        if t < t0: continue
        y = y0 + i * lh
        if tag == "cmd":
            kk = seg(t, t0, t0 + 0.04 * len(line))
            n = int(len(line) * kk)
            w = ctext(c, line[:n], -305, y, 23, hexc("#E6E6E6"), True)
            if kk < 1 and int(t * 6) % 2 == 0:
                c.set_source_rgba(*hexc("#E6E6E6")); c.rectangle(-305 + w + 2, y - 21, 11, 25); c.fill()
        elif tag == "out":
            ctext(c, line, -305, y, 21, hexc("#9AA0B4"))
        else:
            glow = 0.25 * (1 - seg(t, t0 + 0.3, t0 + 1.2)) + 0.12
            rrect(c, -318, y - 26, 636, 36, 6); c.set_source_rgba(0.16, 0.8, 0.4, glow); c.fill()
            ctext(c, line, -305, y, 23, hexc("#4ADE80"), True)
            draw_emoji(c, "check", 245, y - 27, 32)
    c.restore()

def warn_pill(c, t):
    if not (T_WARN + 0.5 <= t < T_END): return
    k = back_out(seg(t, T_WARN + 0.5, T_WARN + 0.8))
    c.save(); c.translate(W / 2, 340); c.scale(k, k)
    label = "Not for security testing!"
    w = text_width(c, label, 26) + 50
    rrect(c, -w / 2, -26, w, 52, 26); fill_stroke(c, hexc("#FFFFFF"), 4, hexc("#B3261E"))
    text(c, label, 0, 9, 26, hexc("#B3261E"))
    c.restore()

def caption(c):
    label = "POV: AWS on your laptop"
    size = 32
    tw = text_width(c, label, size)
    bw = tw + 84
    rrect(c, W / 2 - bw / 2, 80, bw, 84, 18); c.set_source_rgba(1, 1, 1, 1); c.fill()
    text(c, label, W / 2 - 22, 134, size, (0, 0, 0, 1))
    draw_emoji(c, "laptop", W / 2 + tw / 2 - 10, 104, 36)

def end_card(c, t):
    if t < T_END: return
    a = ease(seg(t, T_END, T_END + 0.4))
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, 0.05, 0.03, 0.15, 0.9 * a); g.add_color_stop_rgba(1, 0.02, 0.06, 0.16, 0.9 * a)
    c.set_source(g); c.paint()
    k = back_out(seg(t, T_END + 0.15, T_END + 0.5))
    if k > 0.02:
        c.save(); c.translate(W / 2, 330); c.scale(k, k)
        rrect(c, -310, -46, 620, 92, 18); fill_stroke(c, hexc("#1E1F29"), 4, hexc("#4ADE80"))
        text(c, "TIP: point your CLI/SDK here", 0, -8, 22, hexc("#9AA0B4"))
        text(c, "https://127.0.0.1:9297", 0, 26, 28, hexc("#4ADE80"), font=MONO)
        c.restore()
    k2 = back_out(seg(t, T_END + 0.6, T_END + 1.0))
    if k2 > 0.02:
        c.save(); c.translate(W / 2, 560); c.scale(k2, k2)
        text(c, "Test local.", 0, -10, 60, (1, 1, 1, 1))
        text(c, "Deploy real.", 0, 66, 60, hexc(AWS_ORANGE))
        c.restore()
    k3 = back_out(seg(t, T_END + 1.3, T_END + 1.7))
    if k3 > 0.02:
        c.save(); c.translate(W / 2, 760); c.scale(k3, k3); c.rotate(-0.03)
        label = "Tag your DevOps friend"
        w = text_width(c, label, 30) + 90
        rrect(c, -w / 2, -36, w, 72, 16); fill_stroke(c, hexc("#FFD23F"), 5)
        text(c, label, -22, 11, 30, (0, 0, 0, 1))
        draw_emoji(c, "point", w / 2 - 62, -24, 46)
        c.restore()
    k4 = seg(t, T_END + 1.9, T_END + 2.3)
    if k4 > 0:
        pulse = 1 + 0.04 * math.sin(t * 8)
        c.save(); c.translate(W / 2, 900); c.scale(pulse, pulse)
        text(c, "Follow @stickpov.daily", 0, 0, 30, (1, 1, 1, k4))
        c.restore()

def camera(t):
    sh = 0
    if 1.0 <= t < 1.3: sh = 6
    if T_LAND <= t < T_LAND + 0.3: sh = 9
    if T_WARN <= t < T_WARN + 0.3: sh = 6
    return sh

def frame(tn):
    global RT
    RT = tn; t = to_old(tn)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    c.set_antialias(cairo.ANTIALIAS_BEST)
    d = dev_state(t); m = mgr_state(t); db = db_state(t); s3 = s3_state(t)
    sh = camera(t)
    c.save(); c.translate(sh * math.sin(tn * 97), sh * math.cos(tn * 83))
    render2.draw_room(c, tn)
    draw_chair(c)
    draw_char(c, d, tn)
    render2.draw_desk(c, tn, d)
    if m: draw_char(c, m, tn)
    if db: draw_db(c, tn, db)
    if s3: draw_s3(c, tn, s3)
    if T_LAND - 0.45 <= t < T_LAND - 0.1:   # sparkle burst out of the laptop
        kk = seg(t, T_LAND - 0.45, T_LAND - 0.1)
        c.set_source_rgba(1, 0.85, 0.2, 1 - kk); c.set_line_width(5)
        for i in range(7):
            a = -math.pi + i * math.pi / 6
            r1, r2 = 30 + 50 * kk, 60 + 70 * kk
            c.move_to(525 + r1 * math.cos(a), 940 + r1 * math.sin(a)); c.line_to(525 + r2 * math.cos(a), 940 + r2 * math.sin(a)); c.stroke()
    c.restore()
    if T_WARN <= t < T_WARN + 1.2:
        a = 0.18 * (0.5 + 0.5 * math.sin((t - T_WARN) * 10)) * (1 - seg(t, T_WARN + 0.6, T_WARN + 1.2))
        c.set_source_rgba(1, 0, 0, a); c.paint()
    bill_card(c, t)
    bubble(c, t, 1.4, 4.1, 440, 560, ["My test env costs", "more than my rent!"], (-20, 120), emo="crying", size=28)
    bubble(c, t, 5.4, 7.95, 300, 470, ["Testing on AWS again?", "Finance is crying!"], (-110, 110),
           color=hexc("#FFE9E6"), tcolor=hexc("#B3261E"), size=28)
    banner(c, t, "NEW: AWS EMULATOR", "rocket", hexc("#2FB463"), T_NEWS0, T_NEWS1)
    news_card(c, t)
    bubble(c, t, 9.9, 11.45, 440, 668, ["FREE?! Use it. NOW."], (-170, 40), size=28)
    code_card(c, t)
    bubble(c, t, 16.45, 17.65, 500, 640, ["Same CLI.", "Zero cloud bill!"], (110, 200), emo="money", size=28)
    bubble(c, t, 17.75, T_WARN, 330, 560, ["Out of retirement...", "running locally!"], (-160, 170), emo="party", size=28)
    banner(c, t, "HEADS UP", "warning", hexc("#D93A3A"), T_WARN, T_END)
    warn_pill(c, t)
    bubble(c, t, 20.1, T_END, 450, 560, ["Wait... it doesn't", "check IAM policies?"], (-40, 120), size=28)
    end_card(c, t)
    caption(c)
    return surf

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for tt in map(float, sys.argv[2:]):
            frame(tt).write_to_png(f"s5_{tt:05.2f}.png")
        sys.exit()
    out = sys.argv[1]
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(bytes(frame(i / FPS).get_data()))
    p.stdin.close(); sys.exit(p.wait())
