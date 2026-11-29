"""Reel 11 (no dialogue, music + SFX + labels only): "POV: Salary day".
Salary credited -> coins rain onto the desk -> dream bubble -> RENT / EMI / CREDIT CARD / SWIGGY / GYM arms
grab the pile, then a flurry of tiny bills -> one coin left -> manager's TEAM PARTY FUND box takes it ->
phone: next salary in 30 days -> dev faints. Balance counter on screen the whole time."""
import cairo, math, sys, subprocess, random
import render2
from render import (W, H, FPS, FLOOR, DESK_TOP, SIT_Y, STAND_Y, clamp, lerp, seg, ease, back_out, hexc,
                    draw_emoji, rrect, fill_stroke, text, text_width, limb, draw_char, draw_chair)

render2.T_DOWN = 999
render2.T_GRAB = -1      # no laptop on the desk: the coin pile owns it
render2.T_SLAM = -99

DUR = 18.0
T_NOTIF = 0.25
T_RAIN0, T_RAIN1 = 0.7, 2.3
T_DREAM0, T_DREAM1 = 2.3, 3.5
T_LAST = 10.0            # one coin left
T_PICK = 10.5
T_MGR_IN0, T_MGR_IN1 = 11.6, 12.4
T_DROP = 12.9
T_MGR_OUT0, T_MGR_OUT1 = 13.5, 14.3
T_NEXT = 14.3
T_FAINT = 15.2
T_END = 16.0

PILE_X, PILE_W, PILE_H = 520, 330, 150
SALARY = 50000

# (time, label, from side, color, amount)
GRABS = [
    (3.6, "RENT", "left", "#D93A3A", 18000),
    (5.0, "EMI", "right", "#8E44AD", 15000),
    (6.3, "CREDIT CARD", "top", "#2F6FDB", 12000),
    (7.4, "SWIGGY", "left", "#FC8019", 2800),
    (8.3, "GYM (never went)", "right", "#2FB463", 1500),
    (9.05, "RECHARGE", "left", "#E5484D", 299),
    (9.3, "PETROL", "right", "#555F73", 300),
    (9.55, "OTT", "top", "#111111", 91),
]
REACH, HOLD, BACK = 0.22, 0.12, 0.32

def balance(t):
    b = SALARY if t >= T_RAIN0 else 0
    if t < T_RAIN1: b = int(SALARY * ease(seg(t, T_RAIN0, T_RAIN1)) / 10) * 10
    for g0, _, _, _, amt in GRABS:
        if t >= g0 + REACH: b -= amt
    if t >= T_DROP + 0.25: b = 0
    return b

def pile_amount(t):
    return balance(t) / SALARY

rnd = random.Random(11)
PILE_COINS = []
for i in range(70):
    u = rnd.uniform(-0.95, 0.95); v = rnd.uniform(0.05, 0.98)
    PILE_COINS.append((u, v, rnd.uniform(0.7, 1.15), rnd.uniform(-0.6, 0.6)))
PILE_COINS.sort(key=lambda p: -p[1])
RAIN = [(rnd.uniform(380, 660), rnd.uniform(0, 1.2), rnd.uniform(6, 14), rnd.uniform(0, 6)) for _ in range(46)]

def coin(c, x, y, r, spin=1.0, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(max(0.12, abs(spin)), 1)
    c.arc(0, 0, r, 0, 2 * math.pi); c.set_source_rgba(*hexc("#F5C542")); c.fill_preserve()
    c.set_source_rgba(0, 0, 0, 1); c.set_line_width(max(2, r * 0.18)); c.stroke()
    c.arc(0, 0, r * 0.62, 0, 2 * math.pi); c.set_source_rgba(*hexc("#D9A520")); c.set_line_width(max(1.5, r * 0.12)); c.stroke()
    c.restore()

def draw_pile(c, t):
    a = pile_amount(t)
    if a <= 0.004 or t >= T_LAST: return
    w = PILE_W * max(0.25, a ** 0.5); h = PILE_H * max(0.18, a ** 0.65)
    base = DESK_TOP + 2
    c.save(); c.translate(PILE_X, base); c.scale(w / 2, h)
    c.arc(0, 0, 1, math.pi, 2 * math.pi); c.close_path(); c.restore()
    g = cairo.LinearGradient(0, base - h, 0, base)
    g.add_color_stop_rgba(0, *hexc("#FFE07A")); g.add_color_stop_rgba(1, *hexc("#E0A526"))
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(0, 0, 0, 1); c.set_line_width(5); c.stroke()
    shine = 0.5 + 0.5 * math.sin(t * 6)
    n = int(len(PILE_COINS) * max(0.15, a))
    for u, v, s, rot in PILE_COINS[:n]:
        yy = math.sqrt(max(0, 1 - u * u)) * v
        coin(c, PILE_X + u * w / 2 * 0.92, base - yy * h * 0.95, 13 * s, 0.9, rot)
    c.set_source_rgba(1, 1, 1, 0.5 * shine)
    for k in range(3):
        px = PILE_X - w * 0.18 + k * w * 0.18; py = base - h * 0.75 + (k % 2) * 18
        c.move_to(px, py - 10); c.line_to(px + 3, py - 3); c.line_to(px + 10, py); c.line_to(px + 3, py + 3)
        c.line_to(px, py + 10); c.line_to(px - 3, py + 3); c.line_to(px - 10, py); c.line_to(px - 3, py - 3); c.fill()

def coin_rain(c, t):
    if not (T_RAIN0 <= t < T_RAIN1 + 0.4): return
    for x, d0, r, ph in RAIN:
        t0 = T_RAIN0 + d0 * (T_RAIN1 - T_RAIN0 - 0.3)
        k = (t - t0) / 0.55
        if not (0 <= k < 1): continue
        y = lerp(-30, DESK_TOP - 40, k * k)
        coin(c, x, y, r + 4, math.cos(t * 14 + ph), 0)

# ---- grabbing arms ----
def arm_geom(side, t, g0):
    """returns (start, hand, k_out) or None"""
    dt = t - g0
    if dt < 0 or dt > REACH + HOLD + BACK: return None
    if dt < REACH: k = ease(dt / REACH)
    elif dt < REACH + HOLD: k = 1
    else: k = 1 - ease((dt - REACH - HOLD) / BACK)
    tgt = {"left": (PILE_X - 70, DESK_TOP - 50), "right": (PILE_X + 80, DESK_TOP - 46), "top": (PILE_X, DESK_TOP - 90)}[side]
    st = {"left": (-60, DESK_TOP - 150), "right": (W + 60, DESK_TOP - 160), "top": (PILE_X + 110, 160)}[side]
    hand = (lerp(st[0], tgt[0], k), lerp(st[1], tgt[1], k))
    return st, hand, k, dt > REACH

def draw_arms(c, t):
    for g0, label, side, col, amt in GRABS:
        r = arm_geom(side, t, g0)
        if not r: continue
        st, hand, k, carrying = r
        small = amt < 1000
        lw = 16 if not small else 11
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(*st); c.line_to(*hand); c.set_source_rgba(0, 0, 0, 1); c.set_line_width(lw + 10); c.stroke()
        c.move_to(*st); c.line_to(*hand); c.set_source_rgba(*hexc(col)); c.set_line_width(lw); c.stroke()
        c.set_line_cap(cairo.LINE_CAP_BUTT)
        # hand: claw
        hx, hy = hand
        c.set_source_rgba(0, 0, 0, 1); c.arc(hx, hy, lw * 0.9, 0, 2 * math.pi); c.fill()
        if carrying:
            n = 7 if not small else 3
            for i in range(n):
                coin(c, hx + (i % 4 - 1.5) * 14, hy + 10 - (i // 4) * 14, 12 if not small else 10, 0.9, i * 0.4)
        # label tag riding on the arm, close to the screen edge
        mx = lerp(st[0], hand[0], 0.42 if side != "top" else 0.5); my = lerp(st[1], hand[1], 0.42 if side != "top" else 0.5)
        size = 26 if not small else 20
        tw = text_width(c, label, size) + 28
        c.save(); c.translate(clamp(mx, tw / 2 + 8, W - tw / 2 - 8), my - (34 if side != "top" else 0))
        c.rotate(-0.04 if side == "left" else 0.04)
        rrect(c, -tw / 2, -size * 0.8, tw, size * 1.6, 10); fill_stroke(c, hexc(col), 4)
        text(c, label, 0, size * 0.36, size, (1, 1, 1, 1))
        c.restore()

def grab_hit(t):
    """0..1 punch right after each grab lands"""
    best = 0
    for g0, *_ in GRABS:
        dt = t - (g0 + REACH)
        if 0 <= dt < 0.3: best = max(best, 1 - dt / 0.3)
    return best

# ---- characters ----
def dev_state(t):
    s = dict(x=400.0, hy=SIT_Y, legs="hidden", phase=0.0, bag=False, phone=False,
             expr="tired", look=(6, 4), tears=0.0, sweat=0.0, twitch=0.0, slump=0.0)
    x, hy = 400, SIT_Y
    rest = ((330, 960), (470, 955))
    hl, hr = rest
    g = GRABS
    if t < T_RAIN0:
        s["expr"] = "tired" if t < T_NOTIF + 0.25 else "shock"; s["look"] = (0, -12)
        hr = (x + 70, hy - 20); s["phone"] = True
    elif t < T_DREAM0:
        s["expr"] = "joy"; w = math.sin(t * 10)
        hl = (x - 110 + 10 * w, hy - 70); hr = (x + 110 - 10 * w, hy - 70)
    elif t < g[0][0] + REACH:
        s["expr"] = "frozen" if t < T_DREAM1 else "joy"; s["look"] = (12, -12)
        hl = (x - 60, hy + 40); hr = (x + 60, hy + 40)
    elif t < g[1][0] + REACH:
        s["expr"] = "shock"; s["look"] = (-12, 4)
    elif t < g[2][0] + REACH:
        s["expr"] = "worried"; s["look"] = (12, 4); s["sweat"] = 1; s["twitch"] = 1
    elif t < g[3][0] + REACH:
        s["expr"] = "angry"; s["look"] = (0, -12)
        hl = (x - 62, hy - 30); hr = (x + 62, hy - 30)
    elif t < T_LAST:
        s["expr"] = "cry"; s["tears"] = seg(t, g[3][0] + REACH, g[3][0] + REACH + 0.5); s["look"] = (0, 6)
        hl = (x - 70, hy + 20); hr = (x + 70, hy + 20)
    elif t < T_MGR_IN0:
        if t < T_PICK:
            s["expr"] = "cry"; s["tears"] = 1 - seg(t, T_LAST, T_PICK); s["look"] = (14, 8)
        else:
            k = ease(seg(t, T_PICK, T_PICK + 0.35))
            hr = (lerp(470, x + 40, k), lerp(955, hy + 10, k)); hl = (lerp(330, x - 20, k), lerp(960, hy + 30, k))
            s["expr"] = "joy" if t > T_PICK + 0.4 else "smirk"; s["look"] = (6, 6)
    elif t < T_DROP + 0.3:
        hl = (x - 20, hy + 30)
        if t < T_DROP - 0.4:
            hr = (x + 40, hy + 10); s["expr"] = "worried"; s["look"] = (-14, 0); s["sweat"] = 1
        else:
            k = ease(seg(t, T_DROP - 0.4, T_DROP))
            hr = (lerp(x + 40, x - 150, k), lerp(hy + 10, hy + 60, k)); s["expr"] = "sad"; s["look"] = (-14, 4)
    elif t < T_NEXT:
        s["expr"] = "cry"; s["tears"] = 1; s["look"] = (-14, 0)
        hl = (x - 70, hy + 20); hr = (x + 70, hy + 20)
    elif t < T_FAINT:
        s["expr"] = "shock"; s["look"] = (0, -12); s["phone"] = True; hr = (x + 70, hy - 20)
    else:
        s["expr"] = "dizzy"; s["slump"] = ease(seg(t, T_FAINT, T_FAINT + 0.4)) * 3
        hl = (x - 90, hy + 120); hr = (x + 90, hy + 120)
    s["hl"], s["hr"] = hl, hr
    return s

def coin_in_hand(t, d):
    if T_PICK + 0.2 <= t < T_DROP: return d["hr"]
    return None

def mgr_state(t):
    if t < T_MGR_IN0 or t > T_MGR_OUT1: return None
    s = dict(x=-120.0, hy=STAND_Y, legs="walk", phase=0.0, bag=False, phone=False,
             expr="angry_smirk", look=(10, 0), tears=0.0, sweat=0.0, twitch=0.0, slump=0.0,
             body="#4A4F5C", tie="#D93A3A", bald=True, glasses=True, mustache=True, steam=0.0)
    X = 165
    if t < T_MGR_IN1:
        k = seg(t, T_MGR_IN0, T_MGR_IN1); s["x"] = lerp(-120, X, k); s["phase"] = (t - T_MGR_IN0) * 12
    elif t < T_MGR_OUT0:
        s["x"] = X; s["legs"] = "stand"; s["expr"] = "joy" if t > T_DROP + 0.1 else "grin"
    else:
        k = seg(t, T_MGR_OUT0, T_MGR_OUT1); s["x"] = lerp(X, -160, k); s["phase"] = (t - T_MGR_OUT0) * 12
        s["expr"] = "joy"; s["look"] = (-12, 0)
    s["hy"] = STAND_Y - abs(math.sin(s["phase"])) * 8 * (s["legs"] == "walk")
    x, hy = s["x"], s["hy"]
    s["hl"] = (x + 70, hy + 150); s["hr"] = (x + 150, hy + 150)
    return s

def draw_box(c, t, m):
    if not m: return
    x = m["x"] + 110; y = m["hy"] + 150
    shake = 4 * math.sin(t * 30) if T_DROP <= t < T_DROP + 0.25 else 0
    c.save(); c.translate(x + shake, y)
    rrect(c, -80, -10, 160, 110, 8); fill_stroke(c, hexc("#F2D16B"), 5)
    c.set_source_rgba(0, 0, 0, 1); c.rectangle(-30, -6, 60, 8); c.fill()
    text(c, "TEAM PARTY", 0, 38, 22, (0, 0, 0, 1))
    text(c, "FUND", 0, 66, 26, hexc("#D93A3A"))
    c.restore()
    for hd in (m["hl"], m["hr"]):
        c.set_source_rgba(0, 0, 0, 1); c.arc(hd[0], hd[1], 9, 0, 2 * math.pi); c.fill()

def flying_coin(c, t, d, m):
    hc = coin_in_hand(t, d)
    if hc: coin(c, hc[0] + 6, hc[1] - 22, 20, math.cos(t * 3) * 0.3 + 0.8)
    if T_LAST <= t < T_PICK + 0.2:
        coin(c, PILE_X - 40, DESK_TOP - 18, 20, 1)
        if int(t * 4) % 2 == 0:
            c.set_source_rgba(1, 0.95, 0.5, 0.9); c.arc(PILE_X - 22, DESK_TOP - 40, 6, 0, 2 * math.pi); c.fill()
    if m and T_DROP <= t < T_DROP + 0.25:
        k = seg(t, T_DROP, T_DROP + 0.25)
        sx, sy = d["hr"]; ex, ey = m["x"] + 110, m["hy"] + 140
        coin(c, lerp(sx, ex, k), lerp(sy - 20, ey, k) - 60 * math.sin(math.pi * k), 18, math.cos(t * 20))

# ---- overlays ----
def notif(c, t, t0, t1, title, line, big, big_col, emo, title_col):
    if not (t0 <= t < t1): return
    k = ease(seg(t, t0, t0 + 0.3)) * (1 - ease(seg(t, t1 - 0.3, t1)))
    y = lerp(-200, 300, k)
    c.save(); c.translate(W / 2, y)
    rrect(c, -315, -82, 630, 164, 24); fill_stroke(c, hexc("#FFFFFF"), 5)
    draw_emoji(c, emo, -290, -60, 52)
    text(c, title, -225, -30, 22, hexc(title_col), anchor="l")
    text(c, line, -290, 16, 26, hexc("#333333"), anchor="l")
    st = back_out(seg(t, t0 + 0.35, t0 + 0.6))
    if st > 0.02:
        c.save(); c.translate(0, 54); c.scale(st, st)
        text(c, big, 0, 14, 44, hexc(big_col))
        c.restore()
    c.restore()

def balance_chip(c, t):
    if t < T_RAIN0 + 0.75 or t >= T_END: return
    b = balance(t)
    hit = grab_hit(t)
    sc = 1 + 0.18 * hit
    c.save(); c.translate(W / 2, 252); c.scale(sc, sc)
    label = f"BALANCE  ₹{b:,}"
    tw = text_width(c, label, 34) + 50
    col = "#2FB463" if b >= 30000 else ("#F2A93B" if b >= 5000 else "#D93A3A")
    rrect(c, -tw / 2, -36, tw, 72, 20); fill_stroke(c, hexc("#1E1F29"), 5, hexc(col))
    text(c, label, 0, 12, 34, hexc(col))
    c.restore()
    if hit > 0:   # floating "-amount"
        for g0, label_, side, colr, amt in GRABS:
            dt = t - (g0 + REACH)
            if 0 <= dt < 0.6:
                a = 1 - dt / 0.6
                c.save(); c.translate(W / 2, 330 - 50 * dt)
                rrect(c, -95, -30, 190, 46, 14); c.set_source_rgba(1, 1, 1, 0.92 * a); c.fill()
                text(c, f"-₹{amt:,}", 0, 4, 30, hexc("#E5484D", a)); c.restore()

def dream(c, t):
    if not (T_DREAM0 <= t < T_DREAM1): return
    k = back_out(seg(t, T_DREAM0, T_DREAM0 + 0.3)) * (1 - seg(t, T_DREAM1 - 0.15, T_DREAM1))
    if k < 0.02: return
    c.save(); c.translate(250, 500); c.scale(k, k)
    for dx, dy, r in ((60, 150, 10), (40, 120, 16)):
        c.arc(dx, dy, r, 0, 2 * math.pi); fill_stroke(c, (1, 1, 1, 1), 4)
    c.new_path()
    for dx, dy, r in ((-90, 0, 55), (-30, -35, 60), (45, -30, 58), (100, 5, 50), (40, 40, 55), (-40, 40, 55)):
        c.new_sub_path(); c.arc(dx, dy, r, 0, 2 * math.pi)
    c.set_source_rgba(0, 0, 0, 1); c.set_line_width(10); c.stroke_preserve(); c.set_source_rgba(1, 1, 1, 1); c.fill()
    for i, e in enumerate(("car", "pizza", "icecream")):
        kk = back_out(seg(t, T_DREAM0 + 0.2 + i * 0.22, T_DREAM0 + 0.45 + i * 0.22))
        if kk > 0.02:
            c.save(); c.translate(-90 + i * 85, 0); c.scale(kk, kk)
            draw_emoji(c, e, -32, -34, 64); c.restore()
    c.restore()

def caption(c):
    label = "POV: Salary day"
    size = 32
    tw = text_width(c, label, size)
    bw = tw + 84
    rrect(c, W / 2 - bw / 2, 80, bw, 84, 18); c.set_source_rgba(1, 1, 1, 1); c.fill()
    text(c, label, W / 2 - 22, 134, size, (0, 0, 0, 1))
    draw_emoji(c, "money_fly", W / 2 + tw / 2 - 10, 100, 42)

def end_card(c, t):
    if t < T_END: return
    a = ease(seg(t, T_END, T_END + 0.35))
    c.set_source_rgba(0.04, 0.06, 0.12, 0.85 * a); c.paint()
    k = back_out(seg(t, T_END + 0.1, T_END + 0.45))
    if k > 0.02:
        c.save(); c.translate(W / 2, 470); c.scale(k, k)
        text(c, "Salary stays for:", 0, -40, 44, (1, 1, 1, 1))
        text(c, "6 seconds", 0, 40, 72, hexc("#FFD23F"))
        c.restore()
    k2 = back_out(seg(t, T_END + 0.6, T_END + 0.95))
    if k2 > 0.02:
        c.save(); c.translate(W / 2, 660); c.scale(k2, k2); c.rotate(-0.03)
        label = "Tag your broke friend"
        w = text_width(c, label, 30) + 90
        rrect(c, -w / 2, -36, w, 72, 16); fill_stroke(c, hexc("#FFD23F"), 5)
        text(c, label, -22, 11, 30, (0, 0, 0, 1))
        draw_emoji(c, "point", w / 2 - 62, -24, 46)
        c.restore()
    k3 = seg(t, T_END + 1.1, T_END + 1.4)
    if k3 > 0:
        pulse = 1 + 0.04 * math.sin(t * 8)
        c.save(); c.translate(W / 2, 800); c.scale(pulse, pulse)
        text(c, "Follow @stickpov.daily", 0, 0, 30, (1, 1, 1, k3))
        c.restore()

def camera(t):
    hit = grab_hit(t)
    z = 1 + 0.05 * hit
    sh = 8 * hit
    if T_RAIN0 <= t < T_RAIN1: sh = max(sh, 3)
    if T_FAINT <= t < T_FAINT + 0.3: sh = 9
    if T_DROP <= t < T_DROP + 0.2: sh = 5
    return z, sh

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    c.set_antialias(cairo.ANTIALIAS_BEST)
    d = dev_state(t); m = mgr_state(t)
    z, sh = camera(t)
    c.save()
    c.translate(W / 2 + sh * math.sin(t * 97), H * 0.62 + sh * math.cos(t * 83)); c.scale(z, z); c.translate(-W / 2, -H * 0.62)
    render2.draw_room(c, t)
    draw_chair(c)
    draw_char(c, d, t)
    render2.draw_desk(c, t, d)
    draw_pile(c, t)
    coin_rain(c, t)
    if m: draw_char(c, m, t); draw_box(c, t, m)
    flying_coin(c, t, d, m)
    draw_arms(c, t)
    c.restore()
    if T_FAINT <= t < T_END:   # stars over the fainted head
        for i in range(4):
            a = t * 4 + i * math.pi / 2
            draw_emoji(c, "sparkle", 400 + 90 * math.cos(a) - 16, SIT_Y - 120 + 26 * math.sin(a) - 16, 32)
    notif(c, t, T_NOTIF, T_RAIN0 + 0.75, "BANK ALERT", "Salary credited!", "₹50,000", "#2FB463", "money", "#2F6FDB")
    balance_chip(c, t)
    dream(c, t)
    notif(c, t, T_NEXT, T_END, "CALENDAR", "Next salary in:", "30 DAYS", "#D93A3A", "calendar", "#D93A3A")
    end_card(c, t)
    caption(c)
    return surf

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for tt in map(float, sys.argv[2:]):
            frame(tt).write_to_png(f"s11_{tt:05.2f}.png")
        sys.exit()
    out = sys.argv[1]
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(bytes(frame(i / FPS).get_data()))
    p.stdin.close(); sys.exit(p.wait())
