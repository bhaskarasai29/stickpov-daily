"""Reel 11 (Tech as people): "Kubernetes won't let your pod rest".
Datacenter set. Pod (tired container) crashes; Kubernetes captain keeps restarting it -> CrashLoopBackOff
(10s, 20s, 40s ... max 5 min); pod: "You never let me die!"; dev checks `kubectl logs --previous`
(forgot DB_PASSWORD); pod runs again; twist: traffic spike -> 9 clone pods."""
import cairo, math, sys, subprocess, random
from render import (W, H, FPS, FLOOR, STAND_Y, clamp, lerp, seg, ease, back_out, hexc, draw_emoji, rrect,
                    fill_stroke, text, text_width, limb, draw_char, draw_eye, draw_mouth, draw_brows)
from render2 import bubble, banner

DUR = 30.0
MONO = "DejaVu Sans Mono"
NODE_X, NODE_TOP = 420, 990
K8S_X, DEV_X = 150, 618
CRASHES = [1.9, 5.3, 6.65, 7.05, 7.45]          # pod falls
RESTARTS = [2.9, 6.2, 6.85, 7.25, 7.65]         # K8s zaps it back
T_LOOP0, T_LOOP1 = 7.9, 11.0
T_HERO0, T_HERO1 = 12.1, 14.3
T_DEV_IN0, T_DEV_IN1 = 14.2, 15.0
T_TERM0, T_TERM1 = 16.2, 19.4
T_FIX, T_RUN = 19.6, 20.2
T_SPIKE, T_END = 22.0, 25.9
CLONES = [(150 + 60 * i, 1180) for i in range(0)]   # placeholder
CLONE_POS = [(120, 1150), (250, 1180), (560, 1180), (690, 1150), (100, 880), (720, 880), (300, 760), (560, 760), (430, 1210)]

def restarts_by(t): return sum(1 for r in RESTARTS if t >= r)
def pod_down(t):
    for c0, r0 in zip(CRASHES, RESTARTS):
        if c0 <= t < r0: return True
    return 11.0 <= t < T_RUN and False

# ---------------- set ----------------
def draw_set(c, t):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *hexc("#0E1630")); g.add_color_stop_rgba(1, *hexc("#1A2547"))
    c.set_source(g); c.paint()
    if T_SPIKE <= t < T_SPIKE + 1.5 or any(c0 <= t < c0 + 0.5 for c0 in CRASHES):     # red alarm wash
        c.set_source_rgba(1, 0.1, 0.1, 0.12 + 0.08 * math.sin(t * 18)); c.paint()
    for rx in (-20, 590):                                              # server racks
        for ry in (300, 620):
            rrect(c, rx, ry, 150, 300, 10); fill_stroke(c, hexc("#222B44"), 5, hexc("#0A0F1F"))
            for k in range(7):
                yy = ry + 24 + k * 40
                rrect(c, rx + 14, yy, 122, 28, 4); c.set_source_rgba(*hexc("#151B2E")); c.fill()
                for j in range(4):
                    on = (int(t * 6 + k * 3 + j * 5 + rx) % 7) < 4
                    col = "#3BE07A" if (k + j) % 3 else "#5BC0F8"
                    if T_SPIKE <= t < T_END and j == 0: col = "#FF5A5A"
                    c.set_source_rgba(*hexc(col, 1 if on else 0.2)); c.arc(rx + 30 + j * 16, yy + 14, 4, 0, 2 * math.pi); c.fill()
    # floor with perspective grid
    c.set_source_rgba(*hexc("#121A33")); c.rectangle(0, FLOOR - 120, W, H); c.fill()
    c.set_source_rgba(0.35, 0.55, 1, 0.25); c.set_line_width(2)
    for i in range(-6, 8):
        c.move_to(W / 2 + i * 40, FLOOR - 120); c.line_to(W / 2 + i * 140, H); c.stroke()
    for y in (FLOOR - 120, FLOOR - 70, FLOOR - 10, FLOOR + 60):
        c.move_to(0, y); c.line_to(W, y); c.stroke()
    # node platform
    rrect(c, NODE_X - 140, NODE_TOP, 280, 110, 14); fill_stroke(c, hexc("#2C3A63"), 5, hexc("#0A0F1F"))
    text(c, "NODE-1", NODE_X, NODE_TOP + 66, 24, hexc("#8FB3FF"), font=MONO)
    for j in range(3):
        c.set_source_rgba(*hexc("#3BE07A", 0.9 if int(t * 4 + j) % 2 else 0.3)); c.arc(NODE_X + 90 + j * 14, NODE_TOP + 22, 4, 0, 2 * math.pi); c.fill()

# ---------------- pod ----------------
def pod_face(c, x, y, expr, t, look=(0, 0), sc=0.7):
    eyes, brows, mouth = {
        "tired": ("tired", "tired", "flat"), "dead": ("x", "none", "wobbly"), "angry": ("normal", "angry", "shout"),
        "joy": ("happy", "happy", "grin"), "shock": ("shock", "up", "O"), "sad": ("normal", "worried", "frown"),
        "cry": ("squeeze", "worried", "cry"), "beg": ("dot", "worried", "wobbly"),
    }[expr]
    c.save(); c.translate(x, y); c.scale(sc, sc)
    draw_brows(c, 0, 0, brows, t)
    for side in (-1, 1): draw_eye(c, 32 * side, 0, eyes, look, side, t, {})
    draw_mouth(c, look[0] * 0.3, 44, mouth, 0, t)
    c.restore()

def draw_pod(c, x, base_y, t, expr="tired", rot=0.0, squash=1.0, sc=1.0, sweat=0.0, smoke=0.0, tears=0.0):
    c.save(); c.translate(x, base_y); c.rotate(rot); c.scale(sc / squash ** 0.5, sc * squash)
    w, h = 130, 140
    for side in (-1, 1):                                   # little legs
        limb(c, [(side * 26, -6), (side * 30, 0)], 6)
    rrect(c, -w / 2, -h - 4, w, h, 22); fill_stroke(c, hexc("#2BB3A3"), 6)
    rrect(c, -w / 2 - 6, -h - 14, w + 12, 26, 10); fill_stroke(c, hexc("#1E8C80"), 5)   # lid
    text(c, "pod", 0, -20, 22, hexc("#E6FFF9"), font=MONO)
    pod_face(c, 0, -h + 50, expr, t)
    if tears > 0:
        for side in (-1, 1):
            c.set_source_rgba(*hexc("#4FB3F6", 0.9 * tears)); c.rectangle(side * 22 - 4, -h + 58, 8, 40 * tears); c.fill()
    if sweat > 0:
        c.set_source_rgba(*hexc("#5BC0F8", sweat)); c.arc(w / 2 - 4, -h + 26 + 10 * ((t * 1.2) % 1), 8, 0, 2 * math.pi); c.fill()
    c.restore()
    if smoke > 0:
        for i in range(4):
            p = (t * 0.9 + i / 4) % 1
            c.set_source_rgba(0.55, 0.55, 0.6, 0.6 * smoke * (1 - p))
            c.arc(x - 20 + i * 14 + 20 * math.sin(p * 5 + i), base_y - 160 - 120 * p, 12 + 18 * p, 0, 2 * math.pi); c.fill()

def pod_state(t):
    s = dict(expr="tired", rot=0.0, squash=1.0, sweat=1.0, smoke=0.0, tears=0.0, x=NODE_X, y=NODE_TOP, hop=0.0)
    down = any(c0 <= t < r0 for c0, r0 in zip(CRASHES, RESTARTS))
    if t < CRASHES[0]:
        s["expr"] = "tired"; s["smoke"] = seg(t, 0.0, 0.8); s["squash"] = 1 - 0.04 * math.sin(t * 10)
    if down:
        c0 = max(c for c in CRASHES if c <= t)
        k = ease(seg(t, c0, c0 + 0.25))
        s["rot"] = -1.45 * k; s["expr"] = "dead"; s["smoke"] = 1; s["x"] = NODE_X - 50 * k; s["sweat"] = 0
    else:
        r0 = max([r for r in RESTARTS if r <= t], default=None)
        if r0 is not None and t < r0 + 0.35:          # revived: pop with squash/stretch
            k = seg(t, r0, r0 + 0.35)
            s["squash"] = 1 + 0.35 * math.sin(k * math.pi) * (1 - k); s["hop"] = 60 * math.sin(k * math.pi)
            s["expr"] = "shock"
        elif CRASHES[0] <= t < T_LOOP0:
            s["expr"] = "beg" if t < 5.3 else "tired"
        elif T_LOOP0 <= t < 11.0:
            s["expr"] = "cry"; s["tears"] = 1; s["sweat"] = 0
        elif 11.0 <= t < T_HERO0:
            s["expr"] = "angry"; s["squash"] = 1 + 0.05 * math.sin(t * 30); s["sweat"] = 0
        elif T_HERO0 <= t < T_DEV_IN0:
            s["expr"] = "shock"; s["sweat"] = 0
        elif T_DEV_IN0 <= t < 18.4:
            s["expr"] = "sad"; s["sweat"] = 0
        elif 18.4 <= t < T_RUN:
            s["expr"] = "angry"; s["sweat"] = 0
        elif T_RUN <= t < T_SPIKE + 1.4:
            s["expr"] = "joy"; s["sweat"] = 0; s["hop"] = abs(math.sin(t * 7)) * 18 if t < T_SPIKE else 0
        else:
            s["expr"] = "shock"; s["sweat"] = 1
    return s

def zap(c, t):
    for r0 in RESTARTS:
        if r0 - 0.25 <= t < r0 + 0.1:
            k = seg(t, r0 - 0.25, r0 + 0.1)
            x0, y0 = K8S_X + 140, STAND_Y + 60; x1, y1 = NODE_X - 30, NODE_TOP - 80
            c.set_source_rgba(1, 0.92, 0.3, 1 - k * 0.5); c.set_line_width(8)
            c.move_to(x0, y0)
            for i in range(1, 7):
                f = i / 6; c.line_to(lerp(x0, x1, f) + (18 if i % 2 else -18), lerp(y0, y1, f) + (14 if i % 2 else -10))
            c.stroke()
            c.set_source_rgba(1, 1, 1, 0.3 * (1 - k)); c.paint()

# ---------------- K8s captain + dev ----------------
def k8s_state(t):
    s = dict(x=K8S_X, hy=STAND_Y, legs="stand", phase=0.0, bag=False, phone=False, expr="smirk", look=(14, 0),
             tears=0.0, sweat=0.0, twitch=0.0, slump=0.0, body="#326CE5", tie=None, steam=0.0, bald=True, side_hair="#2A2A2A")
    x, hy = K8S_X, STAND_Y
    hl, hr = (x - 62, hy + 200), (x + 100, hy + 120)            # right hand holds the RESTART remote
    near = min((abs(t - r) for r in RESTARTS), default=9)
    if near < 0.35: hr = (x + 140, hy + 60); s["expr"] = "grin"
    if T_LOOP0 <= t < 11.0:
        s["expr"] = "smirk"; s["look"] = (14, -6); hl = (x - 40, hy + 120)
    elif 11.0 <= t < T_HERO0:
        s["expr"] = "shock"
    elif T_HERO0 <= t < T_DEV_IN0:                              # heroic pose
        s["expr"] = "joy"; hl = (x - 110, hy - 40); hr = (x + 110, hy - 40); s["hy"] = STAND_Y - 6 * abs(math.sin(t * 4))
    elif T_DEV_IN0 <= t < 18.4:
        s["expr"] = "smirk"; s["look"] = (14, 0)
    elif 18.4 <= t < T_RUN:
        s["expr"] = "angry"; s["steam"] = 1; s["look"] = (14, 0)
    elif T_RUN <= t < T_SPIKE:
        s["expr"] = "joy"; s["tears"] = 0.7
    elif t >= T_SPIKE + 1.4:
        s["expr"] = "joy"; hl = (x - 110, hy + 20); hr = (x + 110, hy + 20)
    s["hl"], s["hr"] = hl, hr
    return s

def draw_cap_and_remote(c, s, t):
    hx, hy = s["x"], s["hy"]
    c.save(); c.arc(hx, hy - 6, 90, math.pi + 0.3, -0.3); c.close_path(); fill_stroke(c, hexc("#F5F5F5"), 5); c.restore()
    rrect(c, hx - 96, hy - 60, 192, 22, 10); fill_stroke(c, hexc("#1B2A55"), 4)
    c.arc(hx, hy - 80, 16, 0, 2 * math.pi); fill_stroke(c, hexc("#F2C14E"), 3)
    text(c, "K8s", hx, hy - 74, 12, hexc("#1B2A55"))
    rx, ry = s["hr"]
    c.save(); c.translate(rx, ry); c.rotate(-0.3)
    rrect(c, -16, -40, 32, 58, 6); fill_stroke(c, hexc("#2A2A2A"), 3)
    c.arc(0, -20, 10, 0, 2 * math.pi); c.set_source_rgba(*hexc("#FF3B3B")); c.fill()
    c.restore()
    c.set_source_rgba(0, 0, 0, 1); c.arc(rx, ry, 9, 0, 2 * math.pi); c.fill()

def dev_state(t):
    if t < T_DEV_IN0: return None
    s = dict(x=DEV_X, hy=STAND_Y, legs="stand", phase=0.0, bag=False, phone=False, expr="worried", look=(-14, 0),
             tears=0.0, sweat=0.0, twitch=0.0, slump=0.0, carry_laptop=True)
    if t < T_DEV_IN1:
        k = seg(t, T_DEV_IN0, T_DEV_IN1)
        s["x"] = lerp(840, DEV_X, ease(k)); s["legs"] = "walk"; s["phase"] = (t - T_DEV_IN0) * 14
        s["hy"] = STAND_Y - abs(math.sin(s["phase"])) * 8
    x, hy = s["x"], s["hy"]
    hl, hr = (x - 62, hy + 200), (x + 62, hy + 200)
    if T_TERM0 <= t < 18.0: s["expr"] = "innocent"; s["look"] = (-6, 10); hl = (x - 30, hy + 190)
    elif 18.0 <= t < T_RUN: s["expr"] = "worried"; s["sweat"] = 1; s["look"] = (-14, 0)
    elif T_RUN <= t < T_SPIKE: s["expr"] = "joy"
    elif t >= T_SPIKE: s["expr"] = "shock"; s["look"] = (-14, -6)
    s["hl"], s["hr"] = hl, hr
    return s

# ---------------- overlays ----------------
def restart_counter(c, t):
    if not (CRASHES[0] <= t < T_RUN): return
    n = restarts_by(t)
    k = back_out(seg(t, CRASHES[0], CRASHES[0] + 0.3))
    bump = 1 + 0.15 * max(0.0, 1 - min(abs(t - r) for r in RESTARTS) / 0.2)
    c.save(); c.translate(590, 470); c.scale(k * bump, k * bump)
    rrect(c, -110, -32, 220, 64, 16); fill_stroke(c, hexc("#111827"), 4, hexc("#FF7A7A") if n >= 3 else hexc("#8FB3FF"))
    draw_emoji(c, "repeat", -100, -20, 40)
    text(c, f"RESTARTS: {n}", 22, 10, 24, hexc("#FFFFFF"), font=MONO)
    c.restore()

def backoff_chips(c, t):
    if not (T_LOOP0 + 0.5 <= t < 11.2): return
    items = [("10s", 8.6), ("20s", 9.0), ("40s", 9.4), ("...", 9.7), ("max 5m", 10.0)]
    x = 70
    for label, t0 in items:
        w = text_width(c, label, 22) + 54
        if t >= t0:
            k = back_out(seg(t, t0, t0 + 0.25)) * (1 - seg(t, 10.9, 11.2))
            c.save(); c.translate(x + w / 2, 380); c.scale(k, k)
            rrect(c, -w / 2, -24, w, 48, 24); fill_stroke(c, hexc("#FFF4D6"), 3, hexc("#C77700"))
            draw_emoji(c, "hourglass", -w / 2 + 8, -15, 28)
            text(c, label, 14, 8, 22, hexc("#8A4B00"), font=MONO)
            c.restore()
        x += w + 10

def hero_rays(c, t):
    if not (T_HERO0 <= t < T_HERO1): return
    a = ease(seg(t, T_HERO0, T_HERO0 + 0.3)) * (1 - seg(t, T_HERO1 - 0.3, T_HERO1))
    c.save(); c.translate(K8S_X, STAND_Y + 40)
    for i in range(12):
        ang = i * math.pi / 6 + t * 0.6
        c.set_source_rgba(1, 0.85, 0.3, 0.18 * a)
        c.move_to(0, 0); c.line_to(700 * math.cos(ang - 0.08), 700 * math.sin(ang - 0.08)); c.line_to(700 * math.cos(ang + 0.08), 700 * math.sin(ang + 0.08)); c.close_path(); c.fill()
    c.restore()

def terminal(c, t):
    if not (T_TERM0 <= t < T_TERM1): return
    k = back_out(seg(t, T_TERM0, T_TERM0 + 0.3)) * (1 - seg(t, T_TERM1 - 0.2, T_TERM1))
    c.save(); c.translate(W / 2, 470); c.scale(k, k)
    rrect(c, -320, -110, 640, 220, 20); fill_stroke(c, hexc("#1E1F29"), 6)
    for i, col in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
        c.set_source_rgba(*hexc(col)); c.arc(-290 + i * 24, -84, 8, 0, 2 * math.pi); c.fill()
    cmd = "$ kubectl logs app --previous"
    n = int(len(cmd) * seg(t, T_TERM0 + 0.3, T_TERM0 + 1.0))
    text(c, cmd[:n], -295, -30, 24, hexc("#E6E6E6"), anchor="l", font=MONO)
    if t > T_TERM0 + 1.2:
        kk = back_out(seg(t, T_TERM0 + 1.2, T_TERM0 + 1.45))
        c.save(); c.translate(0, 34); c.scale(kk, kk)
        rrect(c, -306, -26, 612, 44, 8); c.set_source_rgba(0.9, 0.2, 0.2, 0.25); c.fill()
        text(c, "Error: DB_PASSWORD not set", -290, 6, 24, hexc("#FF7A7A"), anchor="l", font=MONO)
        c.restore()
    c.restore()

def clones(c, t):
    if t < T_SPIKE + 0.3: return
    for i, (x, y) in enumerate(CLONE_POS):
        t0 = T_SPIKE + 0.3 + i * 0.11
        if t < t0: continue
        k = back_out(seg(t, t0, t0 + 0.25))
        expr = ["joy", "shock", "grin" if False else "joy", "tired", "joy", "shock", "joy", "joy", "shock"][i]
        draw_pod(c, x, y, t, expr=expr, sc=0.5 * k, sweat=0)

def caption(c):
    label = "POV: Kubernetes won't let your pod rest"
    size = 27
    tw = text_width(c, label, size)
    bw = tw + 84
    rrect(c, W / 2 - bw / 2, 80, bw, 84, 18); c.set_source_rgba(1, 1, 1, 1); c.fill()
    text(c, label, W / 2 - 22, 132, size, (0, 0, 0, 1))
    draw_emoji(c, "dizzy", W / 2 + tw / 2 - 6, 102, 40)

def end_card(c, t):
    if t < T_END: return
    a = ease(seg(t, T_END, T_END + 0.4))
    c.set_source_rgba(0.03, 0.05, 0.12, 0.88 * a); c.paint()
    k = back_out(seg(t, T_END + 0.15, T_END + 0.5))
    if k > 0.02:
        c.save(); c.translate(W / 2, 360); c.scale(k, k)
        text(c, "Kubernetes:", 0, -10, 50, (1, 1, 1, 1))
        text(c, "never lets you rest", 0, 56, 46, hexc("#5B9BFF"))
        c.restore()
    k2 = back_out(seg(t, T_END + 0.6, T_END + 1.0))
    if k2 > 0.02:
        c.save(); c.translate(W / 2, 600); c.scale(k2, k2)
        rrect(c, -320, -100, 640, 200, 18); fill_stroke(c, hexc("#1E1F29"), 4, hexc("#4ADE80"))
        text(c, "CrashLoopBackOff = restart delay", 0, -52, 24, hexc("#9AA0B4"))
        text(c, "10s → 20s → 40s ... max 5 min", 0, -12, 26, hexc("#FFD23F"), font=MONO)
        text(c, "Debug it:", 0, 34, 22, hexc("#9AA0B4"))
        text(c, "kubectl logs <pod> --previous", 0, 72, 25, hexc("#4ADE80"), font=MONO)
        c.restore()
    k3 = back_out(seg(t, T_END + 1.3, T_END + 1.7))
    if k3 > 0.02:
        c.save(); c.translate(W / 2, 810); c.scale(k3, k3); c.rotate(-0.03)
        label = "Tag your DevOps friend"
        w = text_width(c, label, 30) + 90
        rrect(c, -w / 2, -36, w, 72, 16); fill_stroke(c, hexc("#FFD23F"), 5)
        text(c, label, -22, 11, 30, (0, 0, 0, 1))
        draw_emoji(c, "point", w / 2 - 62, -24, 46)
        c.restore()
    k4 = seg(t, T_END + 1.9, T_END + 2.3)
    if k4 > 0:
        pulse = 1 + 0.04 * math.sin(t * 8)
        c.save(); c.translate(W / 2, 940); c.scale(pulse, pulse)
        text(c, "Follow @stickpov.daily", 0, 0, 30, (1, 1, 1, k4))
        c.restore()
    k5 = back_out(seg(t, T_END + 1.0, T_END + 1.4))
    if k5 > 0.02:                                   # bouncing pods keep the end card alive
        for i, x in enumerate((180, 300, 420, 540)):
            hop = abs(math.sin(t * 6 + i * 0.9)) * 40
            draw_pod(c, x, 1150 - hop, t, expr=("joy", "tired", "joy", "shock")[i], sc=0.45 * k5, sweat=0,
                     squash=1 + 0.12 * math.cos(t * 12 + i * 1.8))

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    c.set_antialias(cairo.ANTIALIAS_BEST)
    sh = 0
    if any(c0 <= t < c0 + 0.25 for c0 in CRASHES): sh = 7
    if T_SPIKE <= t < T_SPIKE + 0.4: sh = 8
    z = 1.0
    if 11.0 <= t < T_HERO0:                                   # zoom punch on "You never let me die!"
        z = 1 + 0.3 * ease(seg(t, 11.0, 11.2)) * (1 - ease(seg(t, T_HERO0 - 0.2, T_HERO0)))
    c.save(); c.translate(sh * math.sin(t * 97), sh * math.cos(t * 83))
    if z > 1.0001:
        fx, fy = NODE_X, NODE_TOP - 80
        c.translate(clamp(W / 2 - fx * z, W - W * z, 0), clamp(H / 2 + 120 - fy * z, H - H * z, 0)); c.scale(z, z)
    draw_set(c, t)
    hero_rays(c, t)
    k = k8s_state(t); draw_char(c, k, t); draw_cap_and_remote(c, k, t)
    p = pod_state(t)
    draw_pod(c, p["x"], p["y"] - p["hop"], t, expr=p["expr"], rot=p["rot"], squash=p["squash"], sweat=p["sweat"], smoke=p["smoke"], tears=p["tears"])
    d = dev_state(t)
    if d: draw_char(c, d, t)
    zap(c, t)
    clones(c, t)
    c.restore()
    restart_counter(c, t)
    backoff_chips(c, t)
    terminal(c, t)
    bubble(c, t, 0.25, 1.95, 420, 560, ["I can't...", "I'm crashing."], (0, 140), emo="tired", size=30, color=hexc("#E6FFF9"), tcolor=hexc("#11695F"))
    bubble(c, t, 2.25, 3.3, 230, 470, ["Restarting you."], (-60, 120), emo="repeat", size=30, color=hexc("#E6EEFF"), tcolor=hexc("#1B3A8A"))
    bubble(c, t, 3.45, 5.3, 420, 560, ["No! Please...", "let me rest."], (0, 140), emo="crying", size=30, color=hexc("#E6FFF9"), tcolor=hexc("#11695F"))
    bubble(c, t, 5.45, 6.4, 230, 470, ["Restarting."], (-60, 120), size=32, color=hexc("#E6EEFF"), tcolor=hexc("#1B3A8A"))
    banner(c, t, "CrashLoopBackOff", "skull", hexc("#D93A3A"), T_LOOP0, 11.0)
    bubble(c, t, 8.15, 10.9, 270, 560, ["Fine. I'll just wait a", "little longer each time."], (-100, 120), size=27, color=hexc("#E6EEFF"), tcolor=hexc("#1B3A8A"))
    bubble(c, t, 11.0, T_HERO0, 430, 640, ["YOU NEVER", "LET ME DIE!"], (0, 140), emo="angry", size=34, color=hexc("#FFE9E6"), tcolor=hexc("#B3261E"))
    banner(c, t, "NEVER GIVES UP", "muscle", hexc("#C77700"), T_HERO0, T_HERO1)
    bubble(c, t, T_HERO0, T_HERO1, 280, 470, ["I'm Kubernetes.", "I never give up."], (-120, 120), emo="muscle", size=29, color=hexc("#E6EEFF"), tcolor=hexc("#1B3A8A"))
    bubble(c, t, 15.0, 16.2, 520, 470, ["Why does it keep", "crashing?"], (60, 120), emo="think", size=28)
    bubble(c, t, 17.9, 19.5, 520, 650, ["Oh... I forgot", "the password."], (60, 110), emo="sweat_smile", size=28)
    banner(c, t, "RUNNING", "check", hexc("#2FB463"), T_RUN, T_SPIKE)
    bubble(c, t, 20.3, 21.9, 420, 600, ["I feel... ALIVE!"], (0, 140), emo="sparkle", size=32, color=hexc("#E6FFF9"), tcolor=hexc("#11695F"))
    banner(c, t, "TRAFFIC SPIKE: SCALING UP", "chart", hexc("#FF7A00"), T_SPIKE, T_END)
    bubble(c, t, 23.3, 24.6, 420, 560, ["Who are all", "these guys?!"], (0, 140), emo="scream", size=30, color=hexc("#E6FFF9"), tcolor=hexc("#11695F"))
    bubble(c, t, 24.6, T_END, 250, 470, ["Your brothers."], (-80, 120), emo="heart", size=30, color=hexc("#E6EEFF"), tcolor=hexc("#1B3A8A"))
    end_card(c, t)
    caption(c)
    return surf

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for tt in map(float, sys.argv[2:]):
            frame(tt).write_to_png(f"sk8s_{tt:05.2f}.png")
        sys.exit()
    out = sys.argv[1]
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(bytes(frame(i / FPS).get_data()))
    p.stdin.close(); sys.exit(p.wait())
