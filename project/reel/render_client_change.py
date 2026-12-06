"""Office: "Client: just ONE small change".  Dev finishes the project -> client calls -> 'small' change list
escalates (bigger AND smaller logo, change everything, launch TOMORROW) -> dev explodes -> all-night fast-forward
-> done, crying -> client calls again: "let's go with the FIRST version" -> dev faints behind the desk.
Voices: tts/lines_client_ipa.txt (cl1-cl9).  Audio: audio_client_change.py."""
import cairo, math, sys
import render2
from render import (W, H, FPS, FLOOR, SIT_Y, DESK_TOP, clamp, lerp, seg, ease, ease_out, back_out, hexc, mixc,
                    draw_emoji, rrect, fill_stroke, text, text_width, limb, draw_char, draw_chair)
from render2 import bubble, banner
import wk

render2.T_DOWN = render2.T_SLAM = render2.T_GRAB = 999
DUR = 25.6
CO_SRC = 11.2
T_RING1, T_ANS1 = 2.3, 2.9
T_LIST0, T_LIST1 = 6.4, 11.25
T_BOOM = 11.25
T_FF0, T_FF1 = 12.7, 15.4
T_RING2, T_ANS2 = 17.6, 18.1
T_PANIC = 20.4
T_FALL = 21.2
T_END = 22.6
X = 400
ITEMS = [(6.7, "Logo: BIGGER", "rocket", "#222222"), (7.9, "Logo: also SMALLER??", "think", "#222222"),
         (8.6, "Blue... but more blue", "sparkle", "#222222"), (9.6, "Change EVERYTHING", "exploding", "#222222"),
         (10.6, "Launch: TOMORROW", "fire", "#D93A3A")]

def night(t): return ease(seg(t, T_FF0, T_FF0 + 0.7))

def clock_text(t):
    if t < T_FF0: m = 18 * 60 + int(5 * t / T_FF0)
    elif t < T_FF1: m = 18 * 60 + 5 + int(ease(seg(t, T_FF0, T_FF1)) * (10 * 60 - 5))
    else: m = 4 * 60 + int((t - T_FF1) * 0.8)
    m %= 24 * 60
    h, mm = divmod(m, 60)
    return f"{(h - 1) % 12 + 1}:{mm:02d} {'PM' if 12 <= h < 24 else 'AM'}"

def draw_board(c, t):
    bx, by = 450, 300
    rrect(c, bx, by, 240, 96, 16); fill_stroke(c, hexc("#262A33"), 6, hexc("#111111"))
    rrect(c, bx + 12, by + 12, 216, 72, 10); c.set_source_rgba(*hexc("#14161C")); c.fill()
    col = hexc("#3BE07A") if t < T_FF0 else hexc("#FF5A5A")
    text(c, clock_text(t), bx + 120, by + 62, 36, col, font="DejaVu Sans Mono")

def dev_state(t):
    s = wk.person("hero", X, SIT_Y, expr="joy", look=(4, 2))
    hy = SIT_Y
    bob = math.sin(t * 22)
    type_l, type_r = (488, 962 + 6 * bob), (540, 962 - 6 * bob)
    s["hl"], s["hr"] = type_l, type_r
    if t < T_RING1:
        s["expr"] = "joy"
        if t < 1.8: wk.arms(s, "up", t)
    elif t < T_ANS1:
        s["expr"] = "shock"; s["look"] = (-12, 0)
    elif t < T_LIST0 + 1.4:
        s["phone"] = True; s["hr"] = (X + 78, hy + 15); s["hl"] = (490, 962)
        s["expr"] = "smirk" if t < 5.0 else "innocent"; s["look"] = (-10, -4)
        if 3.0 <= t < 5.0: s["hy"] = hy + 5 * math.sin(t * 10); s["expr"] = "smirk" if int(t * 2.5) % 2 else "content"
        if 5.0 <= t < 6.3: s["expr"] = "grin"
    elif t < T_BOOM:
        s["phone"] = True; s["hr"] = (X + 78, hy + 15); s["hl"] = (490, 962); s["look"] = (0, -12)
        s["expr"] = "shock" if t < 8.9 else "worried"
        s["sweat"] = seg(t, 8.9, 9.3); s["twitch"] = 1 if t > 9.6 else 0
    elif t < T_FF0:
        s["expr"] = "angry"; s["steam"] = 1; s["look"] = (0, -6)
        s["hy"] = hy - 30 * ease(seg(t, T_BOOM, T_BOOM + 0.15)); wk.arms(s, "shake", t)
    elif t < T_FF1:
        s["expr"] = "angry_closed" if int(t * 3) % 2 else "tired"; s["sweat"] = 1
        fb = math.sin(t * 45)
        s["hl"], s["hr"] = (488, 960 + 9 * fb), (540, 960 - 9 * fb)
        s["x"] = X + 3 * math.sin(t * 50)
    elif t < T_RING2:
        s["expr"] = "cry"; s["tears"] = seg(t, T_FF1, T_FF1 + 0.6); s["slump"] = 1; s["look"] = (0, 6)
        s["hy"] = hy + 6 * abs(math.sin(t * 9))
        sb = math.sin(t * 6)
        s["hl"], s["hr"] = (490, 962 + 3 * sb), (538, 962 - 3 * sb)
    elif t < T_ANS2:
        s["expr"] = "shock"; s["look"] = (-12, 0); s["tears"] = 0.4
    elif t < T_PANIC:
        s["phone"] = True; s["hr"] = (X + 78, hy + 15); s["hl"] = (490, 962)
        s["expr"] = "innocent" if t < 19.2 else "worried"; s["look"] = (-10, -4)
        s["sweat"] = seg(t, 19.4, 19.8)
    elif t < T_FALL:
        s["expr"] = "shock"; s["twitch"] = 1; s["look"] = (0, 0)
        wk.arms(s, "head", t)
    else:
        k = ease(seg(t, T_FALL, T_FALL + 0.35))
        s["expr"] = "dizzy"; s["hy"] = lerp(hy, 1100, k)
        wk.arms(s, "up", t)
    return s

def draw_cups(c, t):
    n = int(5 * seg(t, T_FF0 + 0.3, T_FF1 - 0.2)) + (5 if t >= T_FF1 else 0)
    n = min(n, 5)
    for i in range(n):
        x = 632 + (6 if i % 2 else -4); y = DESK_TOP - 2 - i * 40
        rrect(c, x - 18, y - 38, 36, 38, 5); fill_stroke(c, hexc("#F2F2F2"), 4)
        c.set_source_rgba(*hexc("#6B3E26")); c.rectangle(x - 13, y - 34, 26, 5); c.fill()

def fallen_legs(c, t):
    if t < T_FALL + 0.3: return
    k = back_out(seg(t, T_FALL + 0.3, T_FALL + 0.55))
    for side in (-1, 1):
        kick = 16 * math.sin(t * 16 + side * 1.3)
        hip = (X + 22 * side, 1000)
        knee = (X + 55 * side + kick * 0.4, lerp(1000, 880, k))
        foot = (X + 85 * side + kick, lerp(1000, 760, k))
        limb(c, [hip, knee, foot], 8)
        c.save(); c.translate(foot[0] + 10 * side, foot[1] - 4); c.rotate(-0.5 * side)
        c.scale(22, 11); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(0.1, 0.1, 0.1, 1); c.fill()
    for i in range(4):   # dizzy stars
        a = t * 4 + i * math.pi / 2
        draw_emoji(c, "dizzy" if i % 2 else "sparkle", X - 22 + 90 * math.cos(a), 930 + 26 * math.sin(a), 40)

def changes_list(c, t):
    if not (T_LIST0 <= t < T_LIST1): return
    k = back_out(seg(t, T_LIST0, T_LIST0 + 0.3)) * (1 - seg(t, T_LIST1 - 0.15, T_LIST1))
    if k < 0.02: return
    cx, cy = W / 2, 455
    c.save(); c.translate(cx, cy); c.scale(k, k); c.rotate(-0.015)
    rrect(c, -290, -215, 580, 430, 22); fill_stroke(c, hexc("#FFFBEA"), 6)
    c.save(); rrect(c, -290, -215, 580, 430, 22); c.clip()
    c.set_source_rgba(*hexc("#D93A3A")); c.rectangle(-300, -220, 600, 76); c.fill(); c.restore()
    rrect(c, -290, -215, 580, 430, 22); c.set_source_rgba(0, 0, 0, 1); c.set_line_width(6); c.stroke()
    text(c, "CLIENT'S “SMALL” CHANGES", 0, -166, 28, (1, 1, 1, 1))
    for i, (t0, label, emo, col) in enumerate(ITEMS):
        if t < t0: continue
        kk = back_out(seg(t, t0, t0 + 0.2))
        y = -100 + i * 64
        c.save(); c.translate(-250, y); c.scale(kk, kk)
        rrect(c, 0, -22, 36, 36, 6); fill_stroke(c, (1, 1, 1, 1), 4)
        limb(c, [(6, -4), (16, 8), (32, -16)], 5)
        text(c, label, 54, 6, 30, hexc(col), anchor="l")
        draw_emoji(c, emo, 470, -24, 42)
        c.restore()
    c.restore()

def typing_lines(c, t):
    if not (T_FF0 <= t < T_FF1): return
    for i in range(6):
        ph = (t * 3 + i / 6) % 1
        a = 1 - ph
        c.set_source_rgba(0.2, 0.2, 0.2, 0.8 * a); c.set_line_width(5)
        x = 470 + i * 18; y = 930 - ph * 60
        c.move_to(x, y); c.line_to(x + (8 if i % 2 else -8), y - 26); c.stroke()
    text(c, "{ }", 600 + 30 * math.sin(t * 5), 880 - 40 * ((t * 1.5) % 1), 28, hexc("#2F6FDB", 0.9))
    text(c, "</>", 430 + 30 * math.cos(t * 4), 860 - 40 * ((t * 1.3 + 0.5) % 1), 26, hexc("#E04A3F", 0.9))

def camera_shake(t):
    for t0, d, a in ((T_BOOM, 0.5, 10), (T_PANIC, 0.4, 8), (T_FALL + 0.3, 0.3, 9), (T_RING1, 0.25, 3), (T_RING2, 0.25, 3)):
        if t0 <= t < t0 + d: return a * (1 - seg(t, t0, t0 + d))
    return 0

def story(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    s = dev_state(t)
    sh = camera_shake(t)
    z = 1 + 0.12 * ease(seg(t, T_BOOM, T_BOOM + 0.2)) * (1 - ease(seg(t, T_FF0 - 0.3, T_FF0)))
    if 3.0 <= t < 5.0: z += 0.14 * ease(seg(t, 3.0, 4.95))                # slow push-in on the "small change"
    if T_FF1 <= t < T_RING2: z += 0.16 * ease(seg(t, T_FF1, T_RING2))       # push-in on the crying dev
    c.save(); c.translate(W / 2 + sh * math.sin(t * 97), 820 + sh * math.cos(t * 83)); c.scale(z, z); c.translate(-W / 2, -820)
    render2.draw_room(c, t)
    n = night(t)
    if n > 0:   # night outside the window
        c.save(); c.rectangle(40, 330, 200, 270); c.clip()
        c.set_source_rgba(0.04, 0.06, 0.18, 0.92 * n); c.paint()
        c.set_source_rgba(0.95, 0.95, 0.85, n); c.arc(150, 400, 22, 0, 2 * math.pi); c.fill()
        c.restore()
    draw_board(c, t)
    draw_chair(c)
    if t < T_FALL + 0.35:
        c.save(); c.rectangle(0, 0, W, 1178); c.clip(); draw_char(c, s, t); c.restore()
    render2.draw_desk(c, t, s)
    if n > 0:
        g = cairo.RadialGradient(525, DESK_TOP - 60, 10, 525, DESK_TOP - 60, 260)
        g.add_color_stop_rgba(0, 0.6, 0.8, 1, 0.35 * n); g.add_color_stop_rgba(1, 0.6, 0.8, 1, 0)
        c.set_source(g); c.arc(525, DESK_TOP - 60, 260, 0, 2 * math.pi); c.fill()
    draw_cups(c, t)
    fallen_legs(c, t)
    typing_lines(c, t)
    c.restore()
    if n > 0:
        c.set_source_rgba(0.05, 0.08, 0.22, 0.3 * n); c.paint()
    if T_BOOM <= t < T_BOOM + 0.25: wk.flash(c, t, T_BOOM, (1, 0.15, 0.1), 0.25, 0.5)
    wk.flash(c, t, T_PANIC, (1, 1, 1), 0.2, 0.7)
    # phone calls
    wk.call_card(c, t, T_RING1, T_ANS1 + 0.2, "CLIENT", "calling...", "pray", cx=170, cy=560)
    wk.call_card(c, t, T_RING2, T_ANS2 + 0.2, "CLIENT", "calling... AGAIN", "pray", cx=170, cy=560, color=("#5C2D2D", "#2A1E47"))
    if T_ANS1 <= t < T_LIST0 or T_ANS2 <= t < T_PANIC:
        wk.label_tag(c, 150, 600, "ON CALL: CLIENT", "#30C46B", 22, (1, 1, 1, 1), -0.04)
    # bubbles
    bubble(c, t, 0.0, 1.9, 540, 560, ["Finally!", "Project DONE!"], (-80, 110), emo="party", size=30)
    bubble(c, t, 3.0, 4.9, 400, 470, ["Hi! Just ONE", "small change"], (-150, 110), emo="pray", size=30)
    bubble(c, t, 5.0, 6.35, 540, 560, ["Sure!", "No problem!"], (-80, 110), emo="smile", size=30)
    bubble(c, t, T_FF1 + 0.1, T_RING2, 520, 560, ["Done...", "everything is done"], (-70, 110), emo="crying", size=28)
    bubble(c, t, T_ANS2 + 0.1, T_PANIC, 410, 460, ["Actually... let's go with", "the FIRST version"], (-170, 120), emo="pray", size=28)
    changes_list(c, t)
    wk.emo_pop(c, t, 3.6, 4.95, "money", 600, 640, 70)
    wk.emo_pop(c, t, 4.1, 4.95, "sparkle", 120, 380, 60)
    wk.emo_pop(c, t, 16.2, T_RING2, "broken_heart", 610, 700, 70)
    wk.emo_pop(c, t, 16.7, T_RING2, "zzz", 150, 640, 60)
    wk.stamp(c, t, T_BOOM, T_FF0, "TOMORROW?!", "#D93A3A", 470, 72, -0.07, emo="angry")
    wk.burst(c, t, T_BOOM, W / 2, 470, "#FF5A3D", 14, 120, 360, 0.5)
    wk.stamp(c, t, T_PANIC, T_END, "FIRST VERSION?!", "#111111", 470, 56, 0.06, hexc("#FFD23F"), emo="skull")
    banner(c, t, "PROJECT DONE", "check", hexc("#2FB463"), 0.15, T_RING1)
    banner(c, t, "ALL NIGHT LATER", "hourglass", hexc("#3B6FD8"), T_FF0 + 0.1, T_FF1)
    banner(c, t, "ALL CHANGES DONE", "check", hexc("#2FB463"), T_FF1 + 0.1, T_RING2)
    wk.end_card(c, t, T_END, "Every client ever:", "“just ONE small change”", "#FFD23F", "skull", "Send this to a dev")
    wk.caption(c, "POV: Client says “one small change”", "pray", 26)
    return surf

if __name__ == "__main__":
    wk.run(story, DUR, CO_SRC, "THAT EVENING", "cl", "20261207-off5-client-small-change.mp4", "audio_client_change.wav")
