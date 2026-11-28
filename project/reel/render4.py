import cairo, math, sys, subprocess
import render2
from render import (W, H, FPS, FLOOR, DESK_TOP, SIT_Y, clamp, lerp, seg, ease, back_out, hexc,
                    draw_emoji, rrect, fill_stroke, text, text_width, limb, draw_char, draw_chair,
                    draw_eye, draw_mouth, draw_brows)
from render2 import bubble, banner

render2.T_DOWN = 999
render2.T_GRAB = 999
render2.T_SLAM = -99

DUR = 26.0
T_NOTIF = 5.0
T_LAND = 9.1
T_CARD0, T_CARD1 = 11.6, 16.4
T_LEAVE = 18.5
T_END = 21.2
MONO = "DejaVu Sans Mono"

EXPR = {
    "smirk": ("normal", "happy", "smile"), "grin": ("normal", "happy", "grin"), "joy": ("happy", "happy", "grin"),
    "shock": ("shock", "up", "O"), "worried": ("dot", "worried", "wobbly"), "sad": ("normal", "worried", "frown"),
    "cry": ("squeeze", "worried", "cry"), "proud": ("happy", "happy", "smile"),
}

def face(c, x, y, expr, look, t, sc=1.0, tears=0.0, sweat=0.0):
    eyes, brows, mouth = EXPR[expr]
    c.save(); c.translate(x, y); c.scale(sc, sc)
    draw_brows(c, 0, 0, brows, t)
    for side in (-1, 1):
        draw_eye(c, 32 * side, 0, eyes, look, side, t, {})
    draw_mouth(c, look[0] * 0.3, 44, mouth, 0, t)
    if tears > 0:
        for side in (-1, 1):
            ex = 32 * side
            c.set_source_rgba(*hexc("#4FB3F6", 0.9 * tears))
            c.move_to(ex - 6, 12); c.line_to(ex - 8 + 4 * side, 12 + 60 * tears); c.line_to(ex + 8 + 4 * side, 12 + 60 * tears); c.line_to(ex + 6, 12)
            c.close_path(); c.fill()
            ph = (t * 1.6 + (0.3 if side > 0 else 0)) % 1
            c.set_source_rgba(*hexc("#4FB3F6", tears * (1 - ph)))
            c.arc(ex + side * (14 + 30 * ph), 30 - 20 * math.sin(ph * math.pi) + 50 * ph * ph, 6, 0, 2 * math.pi); c.fill()
    if sweat > 0:
        sx, sy = 64, -40 + 16 * ((t * 0.8) % 1)
        c.move_to(sx, sy - 16); c.curve_to(sx + 11, sy, sx + 9, sy + 11, sx, sy + 11)
        c.curve_to(sx - 9, sy + 11, sx - 11, sy, sx, sy - 16)
        c.set_source_rgba(*hexc("#5BC0F8", sweat)); c.fill_preserve(); c.set_source_rgba(0, 0, 0, sweat); c.set_line_width(3); c.stroke()
    c.restore()

def padlock(c, x, y, sc=1.0, rot=0.0):
    c.new_path()
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    c.set_source_rgba(0, 0, 0, 1); c.set_line_width(7)
    c.arc(0, -18, 15, math.pi, 2 * math.pi); c.line_to(15, -10); c.move_to(-15, -10); c.line_to(-15, -18); c.stroke()
    c.set_source_rgba(*hexc("#B9BDC7")); c.set_line_width(4)
    c.arc(0, -18, 15, math.pi, 2 * math.pi); c.stroke()
    rrect(c, -24, -12, 48, 38, 7); fill_stroke(c, hexc("#F2B530"), 5)
    c.set_source_rgba(0, 0, 0, 1); c.arc(0, 2, 5, 0, 2 * math.pi); c.fill(); c.rectangle(-2, 2, 4, 12); c.fill()
    c.restore()

def lockfile(c, x, y, sc=1.0):
    c.new_path()
    c.save(); c.translate(x, y); c.scale(sc, sc)
    c.move_to(-26, -34); c.line_to(12, -34); c.line_to(26, -20); c.line_to(26, 34); c.line_to(-26, 34); c.close_path()
    fill_stroke(c, (1, 1, 1, 1), 4)
    c.move_to(12, -34); c.line_to(12, -20); c.line_to(26, -20); c.set_source_rgba(0, 0, 0, 1); c.set_line_width(3); c.stroke()
    text(c, ".tflock", 0, 26, 12, hexc("#333333"), font=MONO)
    c.restore()
    padlock(c, x, y - 2, 0.42 * sc)

# ---------------- DynamoDB character ----------------
def db_state(t):
    s = dict(x=150.0, phase=0.0, walking=False, expr="proud", look=(10, 0), tears=0.0, sweat=0.0, lock="hand", box=False, bounce=0.0)
    if t < 2.2:
        s["expr"] = "proud"
    elif t < 4.8:
        s["expr"] = "grin"; s["bounce"] = abs(math.sin(t * 7)) * 6
    elif t < 5.6:
        s["expr"] = "smirk"
    elif t < 8.8:
        s["expr"] = "shock"; s["look"] = (8, -10); s["sweat"] = seg(t, 6.2, 6.6)
    elif t < T_CARD0:
        s["expr"] = "worried"; s["look"] = (14, 0); s["sweat"] = 1
    elif t < T_CARD1:
        s["expr"] = "worried"; s["look"] = (6, -10); s["sweat"] = 1
    elif t < T_LEAVE:
        s["expr"] = "cry"; s["tears"] = seg(t, 16.4, 17.0); s["look"] = (10, 0)
        s["lock"] = "drop"
    else:
        s["expr"] = "cry"; s["tears"] = 1; s["lock"] = "floor"; s["box"] = True
        k = seg(t, T_LEAVE + 0.3, T_END)
        s["x"] = lerp(150, -230, k); s["walking"] = t > T_LEAVE + 0.3; s["phase"] = (t - T_LEAVE) * 8
        s["look"] = (-10, 6)
    if T_CARD1 <= t < T_LEAVE: s["lock"] = "drop"
    return s

def draw_db(c, t, s):
    x = s["x"]; top = 760 - s["bounce"]; bot = 1010; w = 160
    if s["walking"]: top -= abs(math.sin(s["phase"])) * 6; bot -= abs(math.sin(s["phase"])) * 6
    for side in (-1, 1):
        if s["walking"]:
            sw = math.sin(s["phase"]) * side
            fx = x + 30 * side + 26 * sw; fy = FLOOR - 4 - max(0, sw) * 18
        else:
            fx, fy = x + 34 * side, FLOOR - 4
        hip = (x + 30 * side, bot)
        kx = (hip[0] + fx) / 2 + 14 * side
        limb(c, [hip, (kx, (hip[1] + fy) / 2), (fx, fy)], 7)
        c.set_source_rgba(0, 0, 0, 1)
        c.save(); c.translate(fx + 8 * side, fy); c.scale(14, 7); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    g = cairo.LinearGradient(x - w / 2, 0, x + w / 2, 0)
    g.add_color_stop_rgba(0, *hexc("#2F5FC4")); g.add_color_stop_rgba(0.45, *hexc("#5B8CF0")); g.add_color_stop_rgba(1, *hexc("#2A55B3"))
    c.move_to(x - w / 2, top)
    c.line_to(x - w / 2, bot)
    c.curve_to(x - w / 2, bot + 26, x + w / 2, bot + 26, x + w / 2, bot)
    c.line_to(x + w / 2, top)
    c.close_path()
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(0, 0, 0, 1); c.set_line_width(6); c.stroke()
    c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(4)
    for yy in (top + 120, top + 180):
        c.move_to(x - w / 2 + 4, yy); c.curve_to(x - w / 2 + 4, yy + 22, x + w / 2 - 4, yy + 22, x + w / 2 - 4, yy); c.stroke()
    c.save(); c.translate(x, top); c.scale(w / 2, 20); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    fill_stroke(c, hexc("#8DB2FF"), 6)
    text(c, "DynamoDB", x, top + 228, 22, (1, 1, 1, 1))
    face(c, x, top + 62, s["expr"], s["look"], t, 0.78, s["tears"], s["sweat"])
    shL = (x - w / 2 + 6, top + 120); shR = (x + w / 2 - 6, top + 120)
    if s["box"]:
        hl = (x - 45, top + 175); hr = (x + 45, top + 175)
    elif s["lock"] == "hand":
        lift = 8 * math.sin(t * 5) if t < 4.8 else 0
        hr = (x + 120, top + 40 - lift); hl = (x - 105, top + 200)
    else:
        hr = (x + 110, top + 200); hl = (x - 105, top + 200)
    for sh, hd in ((shL, hl), (shR, hr)):
        mid = ((sh[0] + hd[0]) / 2 + (12 if hd[0] > sh[0] else -12), (sh[1] + hd[1]) / 2 + 14)
        limb(c, [sh, mid, hd], 7)
        c.set_source_rgba(0, 0, 0, 1); c.arc(hd[0], hd[1], 9, 0, 2 * math.pi); c.fill()
    if s["lock"] == "hand":
        padlock(c, hr[0], hr[1] - 34, 1.1, 0.1 * math.sin(t * 3))
    if s["box"]:
        rrect(c, x - 70, top + 140, 140, 90, 6); fill_stroke(c, hexc("#C99A5B"), 5)
        c.set_source_rgba(0, 0, 0, 1); c.set_line_width(3); c.move_to(x - 70, top + 165); c.line_to(x + 70, top + 165); c.stroke()
        padlock(c, x - 30, top + 140, 0.55, -0.3)
        c.set_source_rgba(*hexc("#7C5C3A")); rrect(c, x + 5, top + 118, 40, 30, 3); c.fill()
        for hd in (hl, hr):
            c.set_source_rgba(0, 0, 0, 1); c.arc(hd[0], hd[1], 9, 0, 2 * math.pi); c.fill()

def drop_lock(c, t):
    if t < T_CARD1: return
    k = seg(t, T_CARD1 + 0.15, T_CARD1 + 0.6)
    x = lerp(270, 250, k); y = lerp(726, FLOOR - 26, k * k)
    rot = k * 1.6
    if t > T_LEAVE + 0.3: x = 250; y = FLOOR - 26; rot = 1.6
    padlock(c, x, y, 1.0, rot)

# ---------------- S3 bucket character ----------------
def s3_state(t):
    if t < 8.7: return None
    s = dict(x=625.0, y=0.0, expr="grin", look=(-12, 0), squash=1.0, wave=0.0)
    if t < T_LAND:
        k = seg(t, 8.7, T_LAND)
        s["y"] = lerp(-900, 0, k * k); s["expr"] = "joy"
    else:
        k = seg(t, T_LAND, T_LAND + 0.35)
        s["squash"] = 1 - 0.18 * math.sin(k * math.pi) * (1 - k)
    if T_LAND <= t < 11.6:
        s["expr"] = "grin" if int(t * 4) % 2 == 0 else "joy"; s["wave"] = 1
    elif 11.6 <= t < T_CARD1:
        s["expr"] = "smirk"; s["look"] = (-6, -10)
    elif t >= T_CARD1:
        s["expr"] = "smirk"; s["look"] = (-14, 0)
        if t > T_LEAVE: s["wave"] = 1; s["expr"] = "joy"
    return s

def draw_s3(c, t, s):
    if not s: return
    x = s["x"]; base = DESK_TOP - 2 + s["y"]
    h = 112 * s["squash"]; tw, bw = 120, 86
    top = base - h
    for side in (-1, 1):
        limb(c, [(x + 22 * side, base - 6), (x + 30 * side, base + 30), (x + 22 * side + 10 * side, base + 54)], 6)
        c.set_source_rgba(0, 0, 0, 1)
        c.save(); c.translate(x + 36 * side, base + 56); c.scale(11, 6); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    g = cairo.LinearGradient(x - tw / 2, 0, x + tw / 2, 0)
    g.add_color_stop_rgba(0, *hexc("#1F8A6E")); g.add_color_stop_rgba(0.45, *hexc("#36C49B")); g.add_color_stop_rgba(1, *hexc("#1B7A61"))
    c.move_to(x - tw / 2, top); c.line_to(x - bw / 2, base); c.curve_to(x - bw / 2, base + 10, x + bw / 2, base + 10, x + bw / 2, base)
    c.line_to(x + tw / 2, top); c.close_path()
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(0, 0, 0, 1); c.set_line_width(6); c.stroke()
    c.save(); c.translate(x, top); c.scale(tw / 2, 13); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    fill_stroke(c, hexc("#7FE3C4"), 6)
    text(c, "S3", x, base - 12, 24, (1, 1, 1, 1))
    face(c, x, top + 36, s["expr"], s["look"], t, 0.52)
    shL = (x - 46, top + 50); shR = (x + 46, top + 50)
    wv = math.sin(t * 12) * s["wave"]
    hl = (x - 88, top - 30 + 10 * wv); hr = (x + 84, top + 70)
    for sh, hd in ((shL, hl), (shR, hr)):
        limb(c, [sh, ((sh[0] + hd[0]) / 2, (sh[1] + hd[1]) / 2 + 8), hd], 6)
        c.set_source_rgba(0, 0, 0, 1); c.arc(hd[0], hd[1], 8, 0, 2 * math.pi); c.fill()
    lockfile(c, hl[0] - 4, hl[1] - 40, 0.95)

# ---------------- dev ----------------
def dev_state(t):
    s = dict(x=400.0, hy=SIT_Y, legs="hidden", phase=0.0, bag=False, phone=False,
             expr="smirk", look=(6, 4), tears=0.0, sweat=0.0, twitch=0.0, slump=0.0)
    x, hy = 400, SIT_Y
    bob = math.sin(t * 22)
    hl = (488, 962 + 6 * bob); hr = (540, 962 - 6 * bob)
    if t < 2.3:
        pass
    elif t < T_NOTIF:
        s["look"] = (-12, 0)
    elif t < 8.8:
        hl = (470, 935); hr = (540, 945)
        s["expr"] = "shock" if t > 5.6 else "innocent"; s["look"] = (6, -12)
    elif t < T_CARD0:
        hl = (470, 935); hr = (540, 945)
        s["expr"] = "grin"; s["look"] = (14, 2)
    elif t < T_CARD1:
        s["expr"] = "smirk"; s["look"] = (0, -10)
        if 12.0 < t < 14.6: hl = (488, 962 + 6 * bob); hr = (540, 962 - 6 * bob)
        else: hl = (470, 935); hr = (540, 945)
    elif t < T_LEAVE:
        hl = (470, 935); hr = (540, 945)
        s["expr"] = "innocent"; s["look"] = (-14, 0)
    else:
        w = math.sin(t * 10)
        hl = (x - 120 + 14 * w, hy - 50); hr = (540, 945)
        s["expr"] = "joy"; s["look"] = (-14, 0)
    s["hl"], s["hr"] = hl, hr
    return s

# ---------------- overlays ----------------
def terminal(c, t):
    if not (0.3 <= t < 2.3): return
    k = back_out(seg(t, 0.3, 0.55)) * (1 - seg(t, 2.1, 2.3))
    if k < 0.02: return
    c.save(); c.translate(540, 600); c.scale(k, k)
    rrect(c, -170, -62, 340, 124, 16); fill_stroke(c, hexc("#16181F"), 5)
    c.move_to(-20, 60); c.line_to(-40, 120); c.line_to(10, 60); c.set_source_rgba(*hexc("#16181F")); c.fill()
    for i, col in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
        c.set_source_rgba(*hexc(col)); c.arc(-146 + i * 20, -44, 6, 0, 2 * math.pi); c.fill()
    text(c, "$ terraform apply", -150, -6, 22, hexc("#E6E6E6"), anchor="l", font=MONO)
    if t > 1.0:
        dots = "." * (1 + int(t * 4) % 3)
        text(c, "Acquiring state lock" + dots, -150, 34, 19, hexc("#F5C542"), anchor="l", font=MONO)
    c.restore()

def notification(c, t):
    if not (T_NOTIF <= t < 8.7): return
    k = ease(seg(t, T_NOTIF, T_NOTIF + 0.35)) * (1 - ease(seg(t, 8.4, 8.7)))
    y = lerp(-200, 290, k)
    c.save(); c.translate(W / 2, y)
    rrect(c, -315, -78, 630, 156, 24); fill_stroke(c, hexc("#FFFFFF"), 5)
    draw_emoji(c, "mega", -290, -52, 50)
    text(c, "TERRAFORM UPDATE", -225, -28, 22, hexc("#7B42BC"), anchor="l")
    text(c, "S3 native state locking is GA", -290, 22, 28, (0, 0, 0, 1), anchor="l")
    text(c, "DynamoDB locking:", -290, 60, 24, hexc("#333333"), anchor="l", weight=cairo.FONT_WEIGHT_NORMAL)
    st = back_out(seg(t, T_NOTIF + 0.7, T_NOTIF + 1.0))
    if st > 0.02:
        c.save(); c.translate(115, 52); c.rotate(-0.08); c.scale(st, st)
        rrect(c, -86, -22, 172, 40, 8); fill_stroke(c, hexc("#E5484D"), 4, hexc("#8E1B1F"))
        text(c, "DEPRECATED", 0, 9, 22, (1, 1, 1, 1))
        c.restore()
    c.restore()

def ctext(c, s, x, y, size, color, bold=False):
    c.select_font_face(MONO, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    c.new_path(); c.move_to(x, y); c.set_source_rgba(*color); c.show_text(s)
    return c.text_extents(s).x_advance

CODE = [
    ('terraform {', None),
    ('  backend "s3" {', None),
    ('    bucket = "my-tf-state"', None),
    ('    key    = "prod/terraform.tfstate"', None),
    ('    region = "ap-south-1"', None),
    ('    dynamodb_table = "tf-lock"', "old"),
    ('    use_lockfile   = true', "new"),
    ('  }', None),
    ('}', None),
]
def code_card(c, t):
    if not (T_CARD0 <= t < T_CARD1): return
    k = back_out(seg(t, T_CARD0, T_CARD0 + 0.35)) * (1 - seg(t, T_CARD1 - 0.2, T_CARD1))
    if k < 0.02: return
    c.save(); c.translate(W / 2, 545); c.scale(k, k)
    rrect(c, -330, -185, 660, 370, 22); fill_stroke(c, hexc("#1E1F29"), 6)
    for i, col in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
        c.set_source_rgba(*hexc(col)); c.arc(-300 + i * 24, -158, 8, 0, 2 * math.pi); c.fill()
    text(c, "backend.tf", 0, -150, 22, hexc("#9AA0B4"), font=MONO)
    y0 = -110; lh = 33
    for i, (line, tag) in enumerate(CODE):
        y = y0 + i * lh
        if tag == "new":
            kk = seg(t, 13.4, 14.4)
            if kk <= 0: continue
            n = int(len(line) * kk)
            glow = 0.25 * (1 - seg(t, 14.4, 15.4)) + 0.12
            rrect(c, -318, y - 25, 636, 34, 6); c.set_source_rgba(0.16, 0.8, 0.4, glow); c.fill()
            w = ctext(c, line[:n], -305, y, 24, hexc("#4ADE80"), True)
            if kk < 1 and int(t * 6) % 2 == 0:
                c.set_source_rgba(*hexc("#4ADE80")); c.rectangle(-305 + w + 2, y - 22, 12, 26); c.fill()
            if kk >= 1:
                draw_emoji(c, "check", 245, y - 26, 32)
            continue
        col = hexc("#E6E6E6")
        if tag == "old":
            sk = seg(t, 12.9, 13.25)
            col = hexc("#E6E6E6") if sk <= 0 else hexc("#8B8FA0")
        wline = ctext(c, line, -305, y, 24, col)
        if tag == "old":
            sk = seg(t, 12.9, 13.25)
            if sk > 0:
                ind = ctext(c, "    ", -1000, -1000, 24, (0, 0, 0, 0))
                c.new_path(); c.set_source_rgba(*hexc("#FF4D4F")); c.set_line_width(5)
                c.move_to(-305 + ind, y - 8); c.line_to(-305 + ind + (wline - ind) * sk, y - 8); c.stroke()
                if sk >= 1:
                    c.save(); c.translate(-305 + wline + 70, y - 8); c.rotate(-0.06)
                    rrect(c, -62, -15, 124, 28, 6); fill_stroke(c, hexc("#E5484D"), 3, hexc("#8E1B1F"))
                    text(c, "DEPRECATED", 0, 6, 15, (1, 1, 1, 1))
                    c.restore()
    c.restore()

def caption(c):
    label = "POV: Terraform locking in 2026"
    size = 31
    tw = text_width(c, label, size)
    bw = tw + 84
    rrect(c, W / 2 - bw / 2, 80, bw, 84, 18); c.set_source_rgba(1, 1, 1, 1); c.fill()
    text(c, label, W / 2 - 22, 134, size, (0, 0, 0, 1))
    draw_emoji(c, "lock", W / 2 + tw / 2 - 8, 102, 40)

def end_card(c, t):
    if t < T_END: return
    a = ease(seg(t, T_END, T_END + 0.4))
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, 0.05, 0.03, 0.15, 0.9 * a); g.add_color_stop_rgba(1, 0.02, 0.06, 0.16, 0.9 * a)
    c.set_source(g); c.paint()
    k = back_out(seg(t, T_END + 0.15, T_END + 0.5))
    if k > 0.02:
        c.save(); c.translate(W / 2, 330); c.scale(k, k)
        rrect(c, -300, -46, 600, 92, 18); fill_stroke(c, hexc("#1E1F29"), 4, hexc("#4ADE80"))
        text(c, "TIP: Terraform 1.11+", 0, -8, 22, hexc("#9AA0B4"))
        text(c, "use_lockfile = true", 0, 26, 28, hexc("#4ADE80"), font=MONO)
        c.restore()
    k2 = back_out(seg(t, T_END + 0.7, T_END + 1.1))
    if k2 > 0.02:
        c.save(); c.translate(W / 2, 560); c.scale(k2, k2); c.rotate(-0.03)
        rrect(c, -150, -34, 300, 68, 16); fill_stroke(c, hexc("#FFD23F"), 5)
        text(c, "NEXT REEL", 0, 14, 38, (0, 0, 0, 1))
        c.restore()
    k3 = back_out(seg(t, T_END + 1.2, T_END + 1.6))
    if k3 > 0.02:
        c.save(); c.translate(W / 2, 680); c.scale(k3, k3)
        text(c, "AWS on your laptop...", 0, 0, 44, (1, 1, 1, 1))
        text(c, "for FREE?", -30, 64, 56, hexc("#FFD23F"))
        draw_emoji(c, "mind", 120, 14, 60)
        c.restore()
    k4 = seg(t, T_END + 1.9, T_END + 2.3)
    if k4 > 0:
        pulse = 1 + 0.04 * math.sin(t * 8)
        c.save(); c.translate(W / 2, 880); c.scale(pulse, pulse)
        text(c, "Stay tuned  |  Follow @stickpov.daily", 0, 0, 26, (1, 1, 1, k4))
        c.restore()

def camera(t):
    sh = 0
    if T_LAND <= t < T_LAND + 0.3: sh = 9
    if T_NOTIF + 0.7 <= t < T_NOTIF + 0.95: sh = 5
    return sh

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    c.set_antialias(cairo.ANTIALIAS_BEST)
    d = dev_state(t); db = db_state(t); s3 = s3_state(t)
    sh = camera(t)
    c.save(); c.translate(sh * math.sin(t * 97), sh * math.cos(t * 83))
    render2.draw_room(c, t)
    draw_chair(c)
    draw_char(c, d, t)
    render2.draw_desk(c, t, d)
    if db["lock"] != "hand": drop_lock(c, t)
    draw_db(c, t, db)
    draw_s3(c, t, s3)
    if T_LAND <= t < T_LAND + 0.3:
        kk = seg(t, T_LAND, T_LAND + 0.3)
        c.set_source_rgba(1, 1, 1, 1 - kk); c.set_line_width(5)
        for i in range(6):
            a = math.pi + i * math.pi / 5
            c.move_to(625 + 70 * math.cos(a), 990 + 30 * math.sin(a)); c.line_to(625 + (100 + 40 * kk) * math.cos(a), 990 + (50 + 30 * kk) * math.sin(a)); c.stroke()
    c.restore()
    terminal(c, t)
    notification(c, t)
    bubble(c, t, 2.3, 4.8, 250, 560, ["Relax. I've got", "the lock!"], (-60, 140), emo="lock", size=30)
    bubble(c, t, 5.8, 8.5, 420, 545, ["Wait... DynamoDB", "locking is DEPRECATED?"], (-10, 120), size=28)
    bubble(c, t, 9.4, 11.5, 470, 560, ["Hi! I can lock", "the state myself now!"], (110, 220), size=28)
    code_card(c, t)
    bubble(c, t, 16.6, T_LEAVE, 290, 560, ["So... you don't", "need me anymore?"], (-120, 160), size=30)
    banner(c, t, "FAREWELL DYNAMODB", "wave", hexc("#3B6FD8"), T_LEAVE, T_END)
    bubble(c, t, 19.0, T_END, 470, 560, ["Bye bye,", "extra table!"], (-40, 120), emo="wave", size=30)
    end_card(c, t)
    caption(c)
    return surf

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for tt in map(float, sys.argv[2:]):
            frame(tt).write_to_png(f"s4_{tt:05.2f}.png")
        sys.exit()
    out = sys.argv[1]
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(bytes(frame(i / FPS).get_data()))
    p.stdin.close(); sys.exit(p.wait())
