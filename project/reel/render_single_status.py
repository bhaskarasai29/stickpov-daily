"""Breakup comedy: "Changed status to SINGLE".  Rainy night, hero heartbroken: 'It's over... I'm single now.' -> updates
status -> Amma calls + bursts in: 'Single?! Very good! I found a girl!' -> aunty with biodata: 'She's a doctor! She cooks!
She sings!' -> 'Amma! I JUST became single!' -> 'Exactly! Perfect timing!' -> 1 hour later: buried in biodata
-> changes status: 'It's complicated!' -> Amma: 'Complicated?! WHO is she?!' -> hero runs.
Voices: tts/lines_single_ipa.txt (sg1-sg7).  Audio: audio_single_status.py."""
import cairo, math
from render import (W, H, FLOOR, SIT_Y, STAND_Y, clamp, lerp, seg, ease, ease_out, back_out, hexc, mixc,
                    draw_emoji, rrect, fill_stroke, text, text_width, limb)
from render2 import bubble, banner
import wk

DUR = 21.9
CO_SRC = 16.6
T_STATUS0, T_SAVE, T_STATUS1 = 2.5, 3.2, 3.7
T_CALL, T_BURST = 3.7, 4.6
T_AUNTY0, T_AUNTY1 = 6.2, 6.9
T_PANIC = 9.1
T_TIMING = 10.6
T_FF0, T_FF1 = 12.2, 14.6
T_COMP = 14.7
T_WHO = 16.6
T_RUN = 18.0
T_END = 18.9
HX, AMX, AUX = 420, 150, 640

def lights(t): return ease(seg(t, T_BURST, T_BURST + 0.15))

# ---------------- set ----------------
def room(c, t):
    L = lights(t)
    c.set_source_rgba(*mixc(hexc("#2B3A67"), hexc("#F7D9E3"), L)); c.rectangle(0, 0, W, FLOOR); c.fill()
    c.set_source_rgba(*mixc(hexc("#26345C"), hexc("#F2C9D6"), L))
    for x in range(0, W, 90): c.rectangle(x, 0, 40, FLOOR); c.fill()
    c.set_source_rgba(*mixc(hexc("#3A2E2A"), hexc("#9C7A5B"), L)); c.rectangle(0, FLOOR, W, H - FLOOR); c.fill()
    # window with rain (right)
    wx, wy, ww, wh = 470, 330, 210, 260
    c.save(); c.rectangle(wx, wy, ww, wh); c.clip()
    c.set_source_rgba(*hexc("#0E1530")); c.paint()
    c.set_source_rgba(0.7, 0.8, 1, 0.6); c.set_line_width(3)
    for i in range(22):
        x = wx + (i * 53 + t * 40) % ww; y = wy + (i * 97 + t * 900) % (wh + 60) - 30
        c.move_to(x, y); c.line_to(x - 6, y + 24); c.stroke()
    c.restore()
    c.set_source_rgba(*hexc("#F6F2E6")); c.set_line_width(12); c.rectangle(wx, wy, ww, wh); c.stroke()
    c.set_line_width(7); c.move_to(wx + ww / 2, wy); c.line_to(wx + ww / 2, wy + wh); c.stroke()
    # door (left) bursts open
    dx0, dy0, dw, dh = 14, 560, 170, FLOOR - 560
    c.set_source_rgba(*hexc("#6B4A2E")); c.rectangle(dx0 - 12, dy0 - 12, dw + 24, dh + 12); c.fill()
    c.set_source_rgba(*hexc("#FFE9A8")); c.rectangle(dx0, dy0, dw, dh); c.fill()
    op = ease(seg(t, T_BURST - 0.1, T_BURST + 0.05))
    ww2 = dw * (1 - 0.8 * op)
    rrect(c, dx0, dy0, ww2, dh, 4); fill_stroke(c, hexc("#A9743F"), 5)
    # light bulb
    c.set_source_rgba(0, 0, 0, 1); c.set_line_width(3); c.move_to(360, 0); c.line_to(360, 230); c.stroke()
    c.arc(360, 250, 24, 0, 2 * math.pi); fill_stroke(c, mixc(hexc("#55555F"), hexc("#FFF3A0"), L), 4)
    if L > 0:
        g = cairo.RadialGradient(360, 250, 10, 360, 250, 260)
        g.add_color_stop_rgba(0, 1, 0.95, 0.6, 0.4 * L); g.add_color_stop_rgba(1, 1, 0.95, 0.6, 0)
        c.set_source(g); c.arc(360, 250, 260, 0, 2 * math.pi); c.fill()

def bed(c):
    rrect(c, 230, 1000, 480, 100, 18); fill_stroke(c, hexc("#7B5CC2"), 6)
    rrect(c, 560, 960, 140, 60, 24); fill_stroke(c, hexc("#FFFFFF"), 5)
    for x in (250, 690): limb(c, [(x, 1100), (x, FLOOR - 2)], 12)

def folder(c, x, y, rot=0.0, col="#F2C14E"):
    c.save(); c.translate(x, y); c.rotate(rot)
    rrect(c, -46, -30, 92, 60, 6); fill_stroke(c, hexc(col), 4)
    text(c, "BIODATA", 0, 6, 15, hexc("#5A3A1A")); c.restore()

def pile(c, t):
    if t < T_FF0: return
    n = int(21 * seg(t, T_FF0, T_FF1 - 0.4))
    for i in range(n):
        row, col = divmod(i, 4)
        x = HX - 150 + col * 100 + (row % 2) * 30; y = FLOOR - 40 - row * 46
        folder(c, x, y, 0.12 * math.sin(i * 1.7), ["#F2C14E", "#FF8FB1", "#8FE3FF", "#B8F28F"][i % 4])

def raining_folders(c, t):
    if not (T_FF0 <= t < T_FF1): return
    for i in range(9):
        ph = ((t - T_FF0) * 1.3 + i / 9) % 1
        folder(c, 60 + (i * 83) % 620, -60 + ph * 1100, ph * 6 + i, ["#F2C14E", "#FF8FB1", "#8FE3FF"][i % 3])

# ---------------- characters ----------------
def hero_state(t):
    s = wk.person("hero", HX, SIT_Y, expr="sad", look=(0, 6))
    x, hy = HX, SIT_Y
    s["phone"] = True; s["hr"] = (x + 60, hy + 110); s["hl"] = (x - 50, hy + 150)
    if t < T_CALL:
        s["expr"] = "cry" if t < 2.5 else "sad"; s["tears"] = 1 if t < 2.5 else 0.6; s["slump"] = 1
    elif t < T_BURST:
        s["expr"] = "shock"; s["look"] = (0, -6); s["hr"] = (x + 78, hy + 15)
    elif t < T_PANIC:
        s["expr"] = "shock" if t < 6.4 else "worried"; s["sweat"] = 1 if t > 6.4 else 0
        s["look"] = (-14, 0) if t < T_AUNTY1 else (14, 0); s["phone"] = False; wk.arms(s, "down")
    elif t < T_FF0:
        s["hy"] = STAND_Y; s["legs"] = "stand"; s["phone"] = False
        s["expr"] = "angry" if t < T_TIMING else "worried"; s["sweat"] = 1; wk.arms(s, "shake" if t < T_TIMING else "face", t)
        s["look"] = (-14, 0)
    elif t < T_COMP:
        s["expr"] = "dizzy" if t > 13.4 else "worried"; s["sweat"] = 1; s["look"] = (0, -8)
        s["hr"] = (x + 40, hy - 70 + 10 * math.sin(t * 10)); s["hl"] = (x - 60, hy + 150); s["phone"] = False
    elif t < T_WHO:
        s["expr"] = "grin"; s["look"] = (0, -8); s["phone"] = True; s["hr"] = (x + 40, hy - 70)
    elif t < T_RUN:
        s["expr"] = "shock"; s["twitch"] = 1; s["sweat"] = 1; s["look"] = (-14, 0); s["phone"] = False
        s["hr"] = (x + 40, hy - 60); s["hl"] = (x - 40, hy - 60)
    else:
        s = wk.person("hero", HX, STAND_Y, expr="scream" if False else "shock", look=(14, 0))
        wk.walk(s, HX, 950, T_RUN, T_END, t, speed=20, bounce=16); s["sweat"] = 1
    return s

def amma_state(t):
    if t < T_BURST: return None
    s = wk.person("amma", -100, STAND_Y, expr="joy", look=(14, 0))
    wk.walk(s, -100, AMX, T_BURST, T_BURST + 0.6, t, speed=16, bounce=12)
    x, hy = s["x"], s["hy"]
    if t >= T_BURST + 0.6:
        wk.arms(s, "up", t) if t < 6.3 else wk.arms(s, "hips")
        if T_TIMING <= t < T_FF0: s["expr"] = "angry_smirk"; wk.arms(s, "point_r")
        if T_FF0 <= t < T_COMP: s["expr"] = "joy"; s["phone"] = True; s["hr"] = (x + 78, hy + 15)
        if T_COMP <= t < T_WHO: s["expr"] = "shock"
        if T_WHO <= t: s["expr"] = "angry"; s["steam"] = 1; wk.arms(s, "point_r"); s["x"] = x + 40 * ease(seg(t, T_WHO, T_WHO + 0.2)); s["look"] = (14, -4)
    return s

def aunty_state(t):
    if t < T_AUNTY0: return None
    s = wk.person("aunty", 860, STAND_Y, expr="joy", look=(-14, 0))
    wk.walk(s, 860, AUX, T_AUNTY0, T_AUNTY1, t, speed=14)
    x, hy = s["x"], s["hy"]
    if t >= T_AUNTY1:
        s["expr"] = "joy"; s["folder"] = True; s["hr"] = (x + 100, hy + 40 + 10 * math.sin(t * 6))
        if T_COMP <= t < T_WHO: s["expr"] = "shock"
        if T_WHO <= t: s["expr"] = "angry"; s["steam"] = 1; s["x"] = x - 40 * ease(seg(t, T_WHO, T_WHO + 0.2)); wk.arms(s, "point_l")
    return s

# ---------------- overlays ----------------
def status_card(c, t, t0, t1, old, new, new_col, tap):
    if not (t0 <= t < t1): return
    k = back_out(seg(t, t0, t0 + 0.25)) * (1 - seg(t, t1 - 0.12, t1))
    c.save(); c.translate(W / 2, 470); c.scale(k, k)
    rrect(c, -280, -150, 560, 300, 26); fill_stroke(c, (1, 1, 1, 1), 6)
    c.arc(-200, -80, 40, 0, 2 * math.pi); fill_stroke(c, hexc("#CFCFCF"), 4)
    text(c, "Edit profile", -140, -68, 30, hexc("#222222"), anchor="l")
    text(c, "Relationship status", -240, 0, 22, hexc("#777777"), anchor="l")
    switched = t >= tap
    label = new if switched else old
    rrect(c, -240, 18, 480, 60, 12); fill_stroke(c, hexc("#F3F3F3"), 3, hexc("#BBBBBB"))
    text(c, label, -220, 58, 30, hexc(new_col if switched else "#222222"), anchor="l")
    pulse = 1 + 0.06 * math.sin(t * 14) if not switched else 1
    c.save(); c.translate(150, 115); c.scale(pulse, pulse)
    rrect(c, -80, -26, 160, 52, 26); fill_stroke(c, hexc("#2F6FDB" if not switched else "#2FB463"), 4)
    text(c, "SAVE" if not switched else "SAVED", 0, 11, 26, (1, 1, 1, 1)); c.restore()
    if tap - 0.3 <= t < tap + 0.3:   # finger tap
        draw_emoji(c, "point", 170, 100 + 20 * (1 - seg(t, tap - 0.3, tap)), 56)
    c.restore()

def notifications(c, t):
    if not (T_FF0 + 0.2 <= t < T_COMP): return
    items = [(12.4, "Sharma aunty: 5 new photos", "heart_eyes"), (12.9, "Rishta group: 47 messages", "mega"),
             (13.4, "Amma: Engagement on SUNDAY?", "ring" if False else "party"), (13.9, "Astrologer: “Stars aligned”", "sparkle")]
    for i, (t0, label, emo) in enumerate(items):
        if t < t0: continue
        k = back_out(seg(t, t0, t0 + 0.2))
        y = 330 + i * 78
        c.save(); c.translate(W / 2 + (1 - k) * 500, y)
        rrect(c, -300, -32, 600, 64, 16); fill_stroke(c, (1, 1, 1, 0.97), 4)
        draw_emoji(c, emo, -285, -24, 48); text(c, label, -225, 10, 26, hexc("#222222"), anchor="l"); c.restore()

def story(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    h, am, au = hero_state(t), amma_state(t), aunty_state(t)
    sh = 0
    for t0, d, a in ((T_BURST, 0.4, 10), (T_PANIC, 0.3, 6), (T_WHO, 0.5, 10)):
        if t0 <= t < t0 + d: sh = a * (1 - seg(t, t0, t0 + d))
    z = 1.0
    if t < T_STATUS0: z += 0.12 * ease(seg(t, 0, T_STATUS0))
    if T_WHO <= t < T_RUN: z += 0.15 * ease(seg(t, T_WHO, T_WHO + 0.2))
    c.save(); c.translate(W / 2 + sh * math.sin(t * 97), 820 + sh * math.cos(t * 83)); c.scale(z, z); c.translate(-W / 2, -820)
    room(c, t)
    sitting = h["legs"] == "hidden"
    if sitting: wk.put(c, h, t)
    bed(c)
    if not sitting: wk.put(c, h, t)
    pile(c, t)
    for s in (am, au):
        wk.put(c, s, t)
        if s and s.get("folder"): folder(c, s["hr"][0] + 10, s["hr"][1] - 20, 0.2)
    raining_folders(c, t)
    c.restore()
    if t < T_BURST:   # sad night: vignette + blue tint
        g = cairo.RadialGradient(W / 2, 800, 200, W / 2, 800, 800)
        g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0.1, 0.6)
        c.set_source(g); c.paint()
    wk.flash(c, t, T_BURST, (1, 1, 0.85), 0.25, 0.8)
    bubble(c, t, 0.3, T_STATUS0, HX, 560, ["It's over...", "I'm single now."], (0, 110), emo="broken_heart", size=30)
    status_card(c, t, T_STATUS0, T_STATUS1, "In a relationship", "Single", "#D93A3A", T_SAVE)
    wk.call_card(c, t, T_CALL, T_BURST, "AMMA", "calling...", "heart_eyes", cx=W / 2, cy=520, color=("#E0407B", "#7B2CBF"))
    bubble(c, t, T_BURST + 0.1, 6.35, 260, 470, ["SINGLE?! Very good!", "I found a girl!"], (-80, 130), emo="heart_eyes", size=28)
    bubble(c, t, T_AUNTY1, T_PANIC, 460, 470, ["She's a doctor!", "She cooks! She sings!"], (120, 130), emo="sparkle", size=28)
    bubble(c, t, T_PANIC, T_TIMING, HX, 470, ["Amma! I JUST", "became single!"], (0, 130), emo="scream", size=30, color=hexc("#FFE1E1"))
    bubble(c, t, T_TIMING, T_FF0, 250, 470, ["Exactly!", "Perfect timing!"], (-80, 130), emo="sweat_smile" if False else "smile", size=30)
    notifications(c, t)
    status_card(c, t, T_COMP - 0.1, T_COMP + 1.0, "Single", "It's complicated", "#7B2CBF", T_COMP + 0.35)
    bubble(c, t, T_COMP + 1.0, T_WHO, HX, 560, ["Status changed!", "It's complicated!"], (0, 110), emo="sweat_smile", size=30)
    wk.stamp(c, t, T_WHO, T_END, "WHO IS SHE?!", "#D93A3A", 420, 66, -0.06, emo="angry")
    wk.burst(c, t, T_WHO, W / 2, 420, "#FF5A3D", 14, 120, 360, 0.5)
    banner(c, t, "1 HOUR LATER", "hourglass", hexc("#3B6FD8"), T_FF0, T_FF0 + 0.8)
    wk.series(c, "Love & breakup #2", "#FF4F8B")
    wk.end_card(c, t, T_END, "Never change your status", "in an Indian family", "#FF8FB1", "skull", "Send this to a single friend")
    wk.caption(c, "POV: You changed status to single", "broken_heart", 27)
    return surf

if __name__ == "__main__":
    wk.run(story, DUR, CO_SRC, "1 HOUR EARLIER", "sg", "20261212-love2-status-single.mp4", "audio_single_status.wav")
