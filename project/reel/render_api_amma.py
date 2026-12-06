"""Explaining tech to Amma #1: "API = hotel waiter".  Living room + whiteboard.  Amma: 'What is this API?' -> dev: 'like a
hotel waiter!' -> diagram YOU -> WAITER (API) -> KITCHEN (server), order = request, food = response -> 'why not go to the
kitchen myself?' -> 'customers can't enter the kitchen, the waiter keeps it safe' -> 'and if the kitchen is closed?'
-> 'Error 503, Service Unavailable' (MDN: server not ready to handle the request) -> 'So you're a waiter with a laptop?'
-> 'Yes, Amma.'   Voices: tts/lines_api_amma_ipa.txt (ap1-ap9).  Audio: audio_api_amma.py."""
import cairo, math
import render6
from render import (W, H, FLOOR, SIT_Y, STAND_Y, clamp, lerp, seg, ease, ease_out, back_out, hexc, mixc,
                    draw_emoji, rrect, fill_stroke, text, text_width, limb)
from render2 import bubble, banner
import wk

render6.T_DOOR0 = render6.T_DOOR1 = 999
render6.T_FF0 = render6.T_FF1 = 999
DUR = 23.0
CO_SRC = 16.9
T_WAITER = 2.1
T_DIAG = 4.3
T_WHY = 7.9
T_SAFE = 9.6
T_CLOSED_Q = 12.5
T_503 = 13.9
T_TWIST = 16.1
T_YES = 17.9
T_HUG = 19.1
T_END = 20.0
AM_X, DEV_X = 236, 600
BX, BY, BW, BH = 20, 240, 530, 480      # whiteboard

def board(c, t):
    # easel legs
    for dx in (60, BW - 60): limb(c, [(BX + dx, BY + BH), (BX + dx + (-30 if dx < 100 else 30), FLOOR - 4)], 8)
    rrect(c, BX, BY, BW, BH, 10); fill_stroke(c, hexc("#FFFFFF"), 7, hexc("#5A5F6B"))
    cx = BX + BW / 2
    if t >= T_WAITER + 0.6:
        k = back_out(seg(t, T_WAITER + 0.6, T_WAITER + 0.9))
        c.save(); c.translate(cx, BY + 52); c.scale(k, k)
        text(c, "API = HOTEL WAITER", 0, 0, 34, hexc("#2F6FDB")); c.restore()
    rows = [(T_DIAG + 0.1, "YOU (the app)", "phone", "#FFD23F", BY + 125),
            (T_DIAG + 0.9, "WAITER (the API)", "plate", "#8FE3FF", BY + 255),
            (T_DIAG + 1.7, "KITCHEN (server)", "curry", "#FF8FB1", BY + 385)]
    for t0, label, emo, col, y in rows:
        if t < t0: continue
        k = back_out(seg(t, t0, t0 + 0.25))
        c.save(); c.translate(cx, y); c.scale(k, k)
        rrect(c, -160, -36, 320, 72, 14); fill_stroke(c, hexc(col), 5)
        draw_emoji(c, emo, -150, -25, 50); text(c, label, 28, 10, 26, hexc("#111111")); c.restore()
    # arrows: order (request) down, food (response) up
    def arrow(t0, x, y0, y1, label, col):
        if t < t0: return
        k = ease(seg(t, t0, t0 + 0.35))
        y = lerp(y0, y1, k)
        c.set_source_rgba(*hexc(col)); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(x, y0); c.line_to(x, y); c.stroke()
        d = 1 if y1 > y0 else -1
        c.move_to(x - 14, y - 14 * d); c.line_to(x, y); c.line_to(x + 14, y - 14 * d); c.stroke()
        if k > 0.6: text(c, label, x + (16 if x > cx else -16), (y0 + y1) / 2 + 7, 18, hexc(col), anchor="l" if x > cx else "r")
    arrow(T_DIAG + 0.6, cx + 195, BY + 165, BY + 215, "order", "#2FB463")
    arrow(T_DIAG + 1.4, cx + 195, BY + 295, BY + 345, "order", "#2FB463")
    arrow(T_DIAG + 2.4, cx - 195, BY + 345, BY + 295, "food", "#D93A3A")
    arrow(T_DIAG + 2.8, cx - 195, BY + 215, BY + 165, "food", "#D93A3A")
    if t >= T_DIAG + 3.0:
        a = seg(t, T_DIAG + 3.0, T_DIAG + 3.3)
        text(c, "order = request   •   food = response", cx, BY + 452, 20, hexc("#444444", a))
    if t >= T_SAFE + 0.5:   # kitchen: staff only
        k = back_out(seg(t, T_SAFE + 0.5, T_SAFE + 0.8))
        c.save(); c.translate(cx + 130, BY + 385); c.scale(k, k); c.rotate(0.12)
        draw_emoji(c, "lock", -30, -36, 60); c.restore()
    if t >= T_503 + 0.3:    # kitchen closed: 503
        k = back_out(seg(t, T_503 + 0.3, T_503 + 0.6))
        c.save(); c.translate(cx, BY + 385); c.scale(k, k); c.rotate(-0.06)
        rrect(c, -190, -46, 380, 92, 10); fill_stroke(c, hexc("#D93A3A"), 5)
        text(c, "503", -120, 18, 50, (1, 1, 1, 1), font="DejaVu Sans Mono")
        text(c, "Service", 40, -6, 24, (1, 1, 1, 1)); text(c, "Unavailable", 40, 26, 24, (1, 1, 1, 1)); c.restore()

def amma_state(t):
    s = wk.person("amma", AM_X, SIT_Y, expr="innocent", look=(14, -6))
    x, hy = AM_X, SIT_Y
    s["hl"], s["hr"] = (x - 60, hy + 180), (x + 60, hy + 140)
    s["tea"] = True
    if t < T_WAITER: s["expr"] = "innocent"; s["hr"] = (x + 70, hy + 110 - 40 * abs(math.sin(t * 2)))
    elif t < T_WHY: s["expr"] = "content" if int(t * 1.2) % 2 else "smirk"; s["look"] = (14, -10)
    elif t < T_SAFE: s["expr"] = "innocent"; s["look"] = (14, 0); wk.arms(s, "shrug"); s["tea"] = False
    elif t < T_CLOSED_Q: s["expr"] = "content"; s["look"] = (14, -8)
    elif t < T_503: s["expr"] = "angry_smirk"; s["look"] = (14, 0)
    elif t < T_TWIST: s["expr"] = "content"; s["look"] = (14, -8)
    elif t < T_YES: s["expr"] = "angry_smirk"; s["look"] = (14, 0); wk.arms(s, "point_r"); s["tea"] = False
    elif t < T_HUG: s["expr"] = "joy"; s["look"] = (14, 0); s["hy"] = hy + 6 * abs(math.sin(t * 12)); wk.arms(s, "hips"); s["tea"] = False
    else:
        s["hy"] = STAND_Y; s["legs"] = "stand"; s["x"] = lerp(x, DEV_X - 170, ease(seg(t, T_HUG, T_HUG + 0.4)))
        s["expr"] = "content"; s["look"] = (14, 0); s["tea"] = False; wk.arms(s, "down")
        s["hr"] = (s["x"] + 150, s["hy"] - 60 + 8 * math.sin(t * 10))      # pats his head
    return s

def dev_state(t):
    s = wk.person("hero", DEV_X, STAND_Y, expr="joy", look=(-14, 0))
    x, hy = DEV_X, STAND_Y
    if t < T_WAITER: s["expr"] = "smirk"; s["look"] = (-14, 0)
    elif t < T_WHY:
        s["expr"] = "joy" if t < T_DIAG else "grin"; s["look"] = (-14, -4)
        s["hl"] = (x - 140, hy + 20 + 30 * math.sin(t * 5))      # pointing / drawing on the board
        s["marker"] = True
    elif t < T_SAFE: s["expr"] = "smirk"; s["look"] = (-14, 0)
    elif t < T_CLOSED_Q:
        s["expr"] = "innocent" if t < 10.6 else ("grin" if int(t * 3) % 2 else "smirk"); s["sweat"] = 1 if t < 10.6 else 0
        s["hy"] = hy + 6 * math.sin(t * 9); wk.arms(s, "point_l"); s["marker"] = True
        s["hl"] = (s["hl"][0], s["hl"][1] + 25 * math.sin(t * 7))
    elif t < T_503: s["expr"] = "smirk"; s["look"] = (-14, 0); wk.arms(s, "cross")
    elif t < T_TWIST:
        s["expr"] = "grin" if int(t * 3) % 2 else "joy"; s["look"] = (-14, -4); s["hy"] = hy + 6 * math.sin(t * 9)
        wk.arms(s, "point_l"); s["marker"] = True; s["hl"] = (s["hl"][0], s["hl"][1] + 25 * math.sin(t * 7))
    elif t < T_YES: s["expr"] = "shock" if t > 16.7 else "smirk"; s["twitch"] = 1 if t > 16.7 else 0; s["look"] = (-14, 0)
    else:
        s["expr"] = "sad" if t < T_HUG else "content"; s["slump"] = 1; s["look"] = (-10, 8); wk.arms(s, "down")
        if t >= T_HUG + 0.3: s["blush"] = 1
    return s

def extras(c, s, t):
    if s.get("tea"):
        x, y = s["hr"]; draw_emoji(c, "tea", x - 28, y - 46, 56)
    if s.get("marker"):
        x, y = s["hl"]
        c.save(); c.translate(x, y); c.rotate(-0.6); rrect(c, -8, -34, 16, 40, 4); fill_stroke(c, hexc("#2F6FDB"), 3); c.restore()

def story(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    am, dv = amma_state(t), dev_state(t)
    sh = 0
    for t0, d, a in ((16.9, 0.5, 10), (T_503 + 0.3, 0.25, 5)):
        if t0 <= t < t0 + d: sh = a * (1 - seg(t, t0, t0 + d))
    z = 1.0
    if T_DIAG <= t < T_WHY: z += 0.08 * ease(seg(t, T_DIAG, T_WHY))
    if T_YES <= t < T_END: z += 0.14 * ease(seg(t, T_YES, T_YES + 0.6))
    if T_SAFE <= t < T_CLOSED_Q: z += 0.12 * ease(seg(t, T_SAFE, T_CLOSED_Q))
    if T_503 <= t < T_TWIST: z += 0.12 * ease(seg(t, T_503, T_TWIST))
    c.save(); c.translate(W / 2 + sh * math.sin(t * 97), 760 + sh * math.cos(t * 83)); c.scale(z, z); c.translate(-W / 2, -760)
    render6.draw_room(c, t)
    board(c, t)
    render6.draw_sofa_back(c)
    if am["legs"] == "hidden": wk.put(c, am, t); extras(c, am, t)
    render6.draw_sofa_front(c)
    if am["legs"] != "hidden": wk.put(c, am, t); extras(c, am, t)
    wk.put(c, dv, t); extras(c, dv, t)
    c.restore()
    bubble(c, t, 0.2, T_WAITER, 300, 560, ["What is this API you", "talk about all day?"], (-60, 130), emo="think", size=26)
    bubble(c, t, T_WAITER, T_DIAG, 560, 470, ["API is like a", "hotel WAITER!"], (40, 120), emo="bulb" if False else "sparkle", size=28)
    bubble(c, t, T_WHY, T_SAFE, 300, 560, ["Why not go to the", "kitchen myself?"], (-60, 130), emo="think", size=26)
    bubble(c, t, T_SAFE, T_CLOSED_Q, 470, 820, ["Customers can't enter!", "The waiter keeps it safe."], (120, 100), emo="lock", size=24)
    bubble(c, t, T_CLOSED_Q, T_503, 300, 560, ["And if the kitchen", "is closed?"], (-60, 130), emo="smile", size=26)
    bubble(c, t, T_TWIST, T_YES, 300, 560, ["So... you're a waiter", "with a laptop?"], (-60, 130), emo="tea", size=26)
    wk.stamp(c, t, 16.9, T_END, "WAITER WITH A LAPTOP", "#111111", 420, 40, -0.05, hexc("#FFD23F"), emo="skull")
    wk.burst(c, t, 16.9, W / 2, 420, "#FFD23F", 14, 120, 380, 0.5)
    bubble(c, t, T_YES, T_HUG, 540, 820, ["...Yes, Amma."], (60, 100), emo="tired", size=28)
    wk.hearts_rain(c, t, T_HUG, T_END, "heart", 6)
    wk.emo_pop(c, t, 10.9, T_CLOSED_Q, "muscle", 640, 520, 64)
    wk.emo_pop(c, t, 11.5, T_CLOSED_Q, "lock", 120, 1080, 64)
    wk.emo_pop(c, t, 14.8, T_TWIST, "warning", 640, 520, 64)
    wk.emo_pop(c, t, 15.3, T_TWIST, "sleepy", 120, 1080, 64)
    wk.series(c, "Explaining tech to Amma #1", "#7B2CBF")
    wk.end_card(c, t, T_END, "API = the waiter between", "your app & the server", "#8FE3FF", "plate", "Send this to a non-IT friend")
    wk.caption(c, "POV: Explaining API to Amma", "laptop", 30)
    return surf

if __name__ == "__main__":
    wk.run(story, DUR, CO_SRC, "10 MINUTES EARLIER", "ap", "20261213-tech3-api-explained-to-amma.mp4", "audio_api_amma.wav")
