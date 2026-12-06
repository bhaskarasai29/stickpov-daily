"""Everyday life: Bank #1 "Token 147".  Hero: 'just one small bank work, 10 minutes!' -> token 147, display at 12
-> SERVER DOWN -> LUNCH TIME -> 'I came at 9 AM!' -> 4 hours later (beard, zzz, display racing) -> 'Token 147!'
-> 'Here are my papers!' -> 'Xerox copy?' -> runs, xerox done -> 'Sir... this is the wrong branch.' -> 'No no no no!'
Voices: tts/lines_bank_ipa.txt (bk1-bk9).  Audio: audio_bank_token.py."""
import cairo, math
from render import (W, H, FLOOR, SIT_Y, STAND_Y, clamp, lerp, seg, ease, ease_out, back_out, hexc, mixc,
                    draw_emoji, rrect, fill_stroke, text, text_width, limb)
from render2 import bubble, banner
import wk

DUR = 21.6
CO_SRC = 16.6
T_SERVER = 3.4
T_LUNCH = 4.5
T_ANGRY = 5.5
T_FF0, T_FF1 = 6.8, 9.9
T_147 = 10.0
T_SLIDE0, T_SLIDE1 = 11.2, 11.6
T_PAPERS = 11.7
T_XEROX = 13.4
T_RUN0, T_RUN1 = 14.4, 15.6
T_WRONG = 15.7
T_NO = 17.6
T_END = 18.6
CT = 960            # counter top
CLERK_X = 545
HERO_WAIT, HERO_SIT, HERO_COUNTER = 200, 175, 285

def serving(t):
    if t < T_FF0: return 12
    if t < T_147: return int(12 + (146 - 12) * ease(seg(t, T_FF0, T_FF1)))
    return 147

def clock_text(t):
    if t < T_LUNCH: m = 9 * 60 + int(t * 3)
    elif t < T_FF0: m = 13 * 60
    else: m = 13 * 60 + int(ease(seg(t, T_FF0, T_FF1)) * 4 * 60) + int(max(0, t - T_FF1) * 2)
    h, mm = divmod(m, 60)
    return f"{(h - 1) % 12 + 1}:{mm:02d}"

# ---------------- set ----------------
def bank(c, t):
    c.set_source_rgba(*hexc("#EFE6D2")); c.rectangle(0, 0, W, FLOOR); c.fill()
    c.set_source_rgba(*hexc("#E2D6BC")); c.rectangle(0, 860, W, FLOOR - 860); c.fill()
    c.set_source_rgba(*hexc("#CFC6B4")); c.rectangle(0, FLOOR, W, H - FLOOR); c.fill()
    c.set_source_rgba(*hexc("#B9AE98")); c.set_line_width(3)
    for x in range(-40, W + 120, 120): c.move_to(x, FLOOR); c.line_to(x - 60, H); c.stroke()
    c.set_source_rgba(*hexc("#8A6A4A")); c.rectangle(0, FLOOR - 6, W, 10); c.fill()
    # token display
    rrect(c, 40, 300, 300, 140, 14); fill_stroke(c, hexc("#1B1B1F"), 6)
    text(c, "NOW SERVING", 190, 340, 22, hexc("#BFC5D2"))
    n = serving(t)
    blink = t >= T_147 and int(t * 6) % 2 == 0
    col = hexc("#7DFF8A") if t >= T_147 else hexc("#FF4444")
    if not blink or t > T_147 + 1.6: text(c, f"{n:03d}", 190, 420, 70, col, font="DejaVu Sans Mono")
    # wall clock
    rrect(c, 470, 300, 210, 90, 14); fill_stroke(c, hexc("#262A33"), 6, hexc("#111111"))
    text(c, clock_text(t), 575, 362, 44, hexc("#FFD23F"), font="DejaVu Sans Mono")
    # bank name board
    rrect(c, 380, 430, 320, 70, 10); fill_stroke(c, hexc("#2F6FDB"), 5)
    text(c, "CITY BANK  •  ENQUIRY", 540, 476, 24, (1, 1, 1, 1))
    # waiting bench
    rrect(c, 30, 1010, 300, 40, 10); fill_stroke(c, hexc("#6B7A8F"), 5)
    for x in (55, 305): limb(c, [(x, 1050), (x, FLOOR - 2)], 10)

def counter(c, t):
    c.set_source_rgba(*hexc("#8A5A3B")); c.rectangle(370, CT, W - 370, FLOOR - CT); c.fill()
    c.set_source_rgba(0, 0, 0, 1); c.set_line_width(5); c.rectangle(370, CT, W, FLOOR - CT); c.stroke()
    rrect(c, 355, CT - 14, W - 340, 30, 6); fill_stroke(c, hexc("#B97F55"), 5)
    # glass partition with a talk hole
    c.set_source_rgba(0.75, 0.9, 1, 0.28); c.rectangle(380, 540, W - 380, CT - 554); c.fill()
    c.set_source_rgba(0, 0, 0, 1); c.set_line_width(5); c.rectangle(380, 540, W - 380, CT - 554); c.stroke()
    c.set_source_rgba(1, 1, 1, 0.5); c.set_line_width(8)
    c.move_to(420, 600); c.line_to(470, 560); c.stroke(); c.move_to(430, 650); c.line_to(510, 580); c.stroke()
    c.set_source_rgba(0.2, 0.2, 0.2, 1); c.arc(460, 880, 26, 0, 2 * math.pi); c.set_line_width(4); c.stroke()
    # signs on the glass
    if T_SERVER <= t < T_LUNCH: sign(c, t, T_SERVER, "SERVER DOWN", "#D93A3A")
    elif T_LUNCH <= t < T_147: sign(c, t, T_LUNCH, "LUNCH 1-2 PM", "#FF9F1C")
    # tea / tiffin
    if t < T_LUNCH:
        rrect(c, 620, CT - 40, 34, 34, 5); fill_stroke(c, hexc("#F2F2F2"), 4)
    elif t < T_147:
        c.save(); c.translate(610, CT - 6); c.scale(1, 0.4); c.arc(0, 0, 44, 0, 2 * math.pi); fill_stroke(c, hexc("#C9CED6"), 6); c.restore()
        c.save(); c.translate(610, CT - 12); c.scale(1, 0.3); c.arc(0, 0, 34, 0, 2 * math.pi); c.set_source_rgba(*hexc("#F2C14E")); c.fill(); c.restore()

def sign(c, t, t0, label, col):
    k = back_out(seg(t, t0, t0 + 0.3))
    sw = 0.06 * math.sin((t - t0) * 6) * math.exp(-(t - t0) * 1.5)
    c.save(); c.translate(545, 600); c.rotate(sw); c.scale(k, k)
    limb(c, [(-80, -60), (0, -100), (80, -60)], 3)
    w = text_width(c, label, 30) + 40
    rrect(c, -w / 2, -60, w, 64, 8); fill_stroke(c, hexc(col), 5)
    text(c, label, 0, -17, 30, (1, 1, 1, 1)); c.restore()

# ---------------- characters ----------------
def clerk_state(t):
    s = wk.person("clerk", CLERK_X, SIT_Y - 60, expr="tired", look=(-10, 0))
    x, hy = s["x"], s["hy"]
    s["hl"], s["hr"] = (x - 60, CT - 10), (x + 70, CT - 30)
    if t < T_SERVER:
        s["expr"] = "content"; s["hr"] = (x + 85, CT - 40 - 60 * abs(math.sin(t * 1.5)))   # sipping tea
    elif t < T_LUNCH:
        s["expr"] = "tired"; s["look"] = (-12, 0)
    elif t < T_147:
        s["expr"] = "chew"; s["hr"] = (x + 70, CT - 20 - 80 * abs(math.sin(t * 3))); s["look"] = (10, 8)
        if T_FF0 <= t < T_FF1: s["expr"] = "tired"; s["zzz"] = True
    elif t < T_WRONG:
        s["expr"] = "tired"; s["look"] = (-12, 0)
        if t >= T_XEROX: s["expr"] = "smirk"
    else:
        s["expr"] = "innocent"; s["look"] = (-12, 0); wk.arms(s, "shrug")
    return s

def hero_state(t):
    s = wk.person("hero", -120, STAND_Y, expr="joy", look=(12, 0))
    if t < 1.0:
        wk.walk(s, -120, HERO_WAIT, 0.0, 1.0, t); s["token"] = True
        return s
    if t < T_FF0:
        s["x"] = HERO_WAIT; wk.arms(s, "down"); s["token"] = True
        x, hy = s["x"], s["hy"]
        if t < T_SERVER:
            s["expr"] = "joy" if t < 2.6 else "smirk"; s["hr"] = (x + 70, hy + 130)
            s["hy"] = hy + 4 * abs(math.sin(t * 6))
        elif t < T_LUNCH: s["expr"] = "shock"; s["twitch"] = 1; s["look"] = (14, -4)
        elif t < T_ANGRY: s["expr"] = "worried"; s["sweat"] = 1; s["look"] = (14, -4)
        else:
            s["expr"] = "angry"; s["steam"] = 1; wk.arms(s, "shake", t)
        return s
    if t < T_SLIDE0:
        s["x"] = HERO_SIT; s["hy"] = SIT_Y; s["legs"] = "hidden"; wk.arms(s, "down"); s["token"] = True
        grow = seg(t, T_FF0, T_FF1)
        s["beard"] = grow
        if t < T_147: s["expr"] = "tired"; s["slump"] = grow; s["zzz"] = t > T_FF0 + 0.8; s["look"] = (0, 8)
        else: s["expr"] = "shock" if t < 10.6 else "joy"; s["look"] = (14, -6); s["beard"] = 1
        if t >= 10.6: wk.arms(s, "up", t)
        return s
    s["beard"] = 1
    if t < T_RUN0:
        s["x"] = lerp(HERO_SIT, HERO_COUNTER, ease_out(seg(t, T_SLIDE0, T_SLIDE1))); s["hy"] = STAND_Y; wk.arms(s, "down")
        x, hy = s["x"], s["hy"]
        if t < T_XEROX: s["expr"] = "joy"; s["papers"] = True; s["hr"] = (x + 120, hy + 90)
        else: s["expr"] = "shock"; s["look"] = (14, 0); s["twitch"] = 1; s["papers"] = True; s["hr"] = (x + 90, hy + 150)
        return s
    if t < T_WRONG:
        k = seg(t, T_RUN0, T_RUN1)
        s["x"] = HERO_COUNTER - 360 * math.sin(math.pi * k); s["legs"] = "walk"; s["phase"] = t * 22
        s["hy"] = STAND_Y - abs(math.sin(s["phase"])) * 14; wk.arms(s, "swing")
        s["expr"] = "angry_closed" if k < 0.5 else "joy"; s["look"] = (-14 if k < 0.5 else 14, 0)
        s["papers"] = k > 0.5; s["xerox"] = k > 0.5
        return s
    s["x"] = HERO_COUNTER; s["hy"] = STAND_Y; s["xerox"] = True; s["papers"] = True
    x, hy = s["x"], s["hy"]
    if t < 16.6: s["expr"] = "joy"; s["hr"] = (x + 120, hy + 90)
    elif t < T_NO: s["expr"] = "frozen"; s["hr"] = (x + 120, hy + 90); s["look"] = (0, 0)
    else:
        s["expr"] = "cry"; s["tears"] = seg(t, T_NO, T_NO + 0.3); s["papers"] = False
        k = ease(seg(t, T_NO, T_NO + 0.3)); s["hy"] = lerp(STAND_Y, SIT_Y + 60, k); s["legs"] = "stand" if k < 0.5 else "hidden"
        wk.arms(s, "head", t)
    return s

def extras(c, s, t):
    x, hy = s["x"], s["hy"]
    if s.get("beard", 0) > 0:   # stubble grows in the wait
        b = s["beard"]
        c.save(); c.arc(x, hy, 85, 0.15 * math.pi, 0.85 * math.pi); c.close_path(); c.clip()
        c.set_source_rgba(0.25, 0.25, 0.25, 0.85 * b)
        c.save(); c.translate(x, hy + 70); c.scale(70, 40 + 50 * b); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.restore()
        if b > 0.5:
            c.set_source_rgba(0.25, 0.25, 0.25, b)
            c.move_to(x - 40, hy + 80); c.curve_to(x - 30, hy + 80 + 90 * b, x + 30, hy + 80 + 90 * b, x + 40, hy + 80); c.fill()
        from render import draw_mouth
        draw_mouth(c, x + s["look"][0] * 0.3, hy + 36, {"tired": "flat", "joy": "grin", "shock": "O", "frozen": "grin", "cry": "cry",
                                                         "angry": "shout", "angry_closed": "frown"}.get(s["expr"], "smile"), 0, t)
    if s.get("token") and t < T_SLIDE0:
        hx, hy2 = s["hr"]
        c.save(); c.translate(hx + 6, hy2 - 30); c.rotate(-0.15)
        rrect(c, -30, -20, 60, 40, 6); fill_stroke(c, hexc("#FFD23F"), 3); text(c, "147", 0, 9, 22, hexc("#111111")); c.restore()
    if s.get("papers"):
        hx, hy2 = s["hr"]
        for i in range(3 if s.get("xerox") else 1):
            c.save(); c.translate(hx + 8 + i * 8, hy2 - 30 - i * 6); c.rotate(-0.1 + 0.08 * i)
            rrect(c, -32, -42, 64, 84, 4); fill_stroke(c, hexc("#FFFFFF"), 3)
            for j in range(4): c.set_source_rgba(0.6, 0.6, 0.6, 1); c.rectangle(-22, -28 + j * 14, 44, 4); c.fill()
            c.restore()

def story(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    h, cl = hero_state(t), clerk_state(t)
    sh = 0
    for t0, d, a in ((T_SERVER, 0.3, 5), (T_ANGRY, 0.4, 8), (T_147, 0.3, 6), (T_XEROX, 0.3, 6), (16.6, 0.5, 9), (T_NO, 0.3, 6)):
        if t0 <= t < t0 + d: sh = a * (1 - seg(t, t0, t0 + d))
    z = 1.0
    if T_FF0 <= t < T_147: z += 0.15 * ease(seg(t, T_FF0, T_FF1))
    if 16.6 <= t < T_END: z += 0.18 * ease(seg(t, 16.6, 16.9))
    fx = HERO_SIT if t < T_SLIDE0 else HERO_COUNTER
    c.save(); c.translate(fx + sh * math.sin(t * 97), 820 + sh * math.cos(t * 83)); c.scale(z, z); c.translate(-fx, -820)
    bank(c, t)
    c.save(); c.rectangle(370, 0, W, CT); c.clip(); wk.put(c, cl, t); c.restore()
    counter(c, t)
    wk.put(c, h, t); extras(c, h, t)
    if T_RUN0 <= t < T_WRONG:   # speed lines
        for i in range(8):
            y = 700 + i * 50; c.set_source_rgba(0, 0, 0, 0.3); c.set_line_width(4)
            c.move_to(h["x"] + 90, y); c.line_to(h["x"] + 200 + 40 * (i % 3), y); c.stroke()
    c.restore()
    bubble(c, t, 0.3, 2.55, 330, 520, ["Just one small bank", "work. 10 minutes!"], (-120, 120), emo="smile", size=28)
    bubble(c, t, T_SERVER + 0.1, T_LUNCH, 560, 470, ["Server down."], (0, 110), size=30)
    bubble(c, t, T_LUNCH + 0.1, T_ANGRY, 560, 470, ["Lunch time."], (0, 110), emo="curry", size=30)
    bubble(c, t, T_ANGRY, T_FF0, 260, 500, ["I came at", "9 AM!!"], (-50, 120), emo="angry", size=32, color=hexc("#FFE1E1"))
    bubble(c, t, T_147, T_SLIDE1, 560, 470, ["TOKEN 147!"], (0, 110), emo="mega", size=32)
    bubble(c, t, T_PAPERS, T_XEROX, 300, 500, ["Finally! Here are", "my papers!"], (-20, 120), emo="tada", size=28)
    bubble(c, t, T_XEROX, T_RUN0, 560, 470, ["Xerox copy?"], (0, 110), emo="think", size=30)
    bubble(c, t, T_WRONG, T_NO, 545, 470, ["Sir... this is the", "WRONG BRANCH."], (0, 120), emo="slight_smile", size=28)
    wk.stamp(c, t, 16.6, T_END, "WRONG BRANCH", "#D93A3A", 1040, 56, -0.06, emo="skull")
    wk.burst(c, t, 16.6, W / 2, 1040, "#FF5A3D", 14, 100, 340, 0.5)
    bubble(c, t, T_NO, T_END, 300, 470, ["No no no no!"], (-20, 130), emo="sob" if False else "crying", size=30)
    banner(c, t, "4 HOURS LATER", "hourglass", hexc("#3B6FD8"), T_FF0, T_147)
    banner(c, t, "XEROX DONE", "check", hexc("#2FB463"), T_RUN0 + 0.6, T_WRONG + 0.4)
    wk.series(c, "Everyday life: Bank #1", "#2F6FDB")
    wk.end_card(c, t, T_END, "Every Indian", "bank visit ever", "#5BC0F8", "skull", "Tag someone in the queue")
    wk.caption(c, "POV: “Just 10 mins” bank work", "hourglass", 30)
    return surf

if __name__ == "__main__":
    wk.run(story, DUR, CO_SRC, "8 HOURS EARLIER", "bk", "20261211-life1-bank-token-147.mp4", "audio_bank_token.wav")
