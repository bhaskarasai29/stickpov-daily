"""Friends: "The Goa plan".  Group chat: GOA PLAN?! everyone IN -> hero packs -> 1 day before: mom not allowing,
exam, budget, girlfriend said no -> "Fine! Rahul and I will go!" -> station 6 AM: Rahul calls "my mom called"
-> hero alone, cries -> "Okay. Solo trip it is!" -> beach, best trip ever -> group chat: "you went WITHOUT us??" -> "Seen."
Voices: tts/lines_goa_ipa.txt (gp1-gp6).  Audio: audio_goa_plan.py."""
import cairo, math
from render import (W, H, FLOOR, SIT_Y, STAND_Y, clamp, lerp, seg, ease, ease_out, back_out, hexc, mixc,
                    draw_emoji, rrect, fill_stroke, text, text_width, limb, draw_bag)
from render2 import bubble, banner
import wk

DUR = 24.6
CO_SRC = 12.4
T_YES = 1.9
T_PACK0, T_PACK1 = 3.6, 5.0
T_BEFORE = 5.0
CANCELS = [(5.5, "Kiran", "Bro, mom not allowing", "pray"), (6.2, "Sai", "Exam bro, sorry", "sweat_smile"),
           (6.9, "Arjun", "Budget issue", "money_fly"), (7.6, "Vamsi", "Girlfriend said no", "skull")]
T_SERIOUS = 8.3
T_FINE = 9.2
T_ST0 = 10.7
T_CALL, T_MOM = 11.7, 12.3
T_CRY = 13.0
T_SOLO = 14.1
T_BEACH = 15.5
T_CHAT2 = 18.6
T_SEEN = 20.6
T_END = 21.6
HX = 360

def scene(t):
    if t < T_ST0: return "room"
    if t < T_BEACH: return "station"
    return "beach"

# ---------------- sets ----------------
def room(c, t):
    c.set_source_rgba(*hexc("#CDE7D8")); c.rectangle(0, 0, W, FLOOR); c.fill()
    c.set_source_rgba(*hexc("#BFDDCC"))
    for x in range(0, W, 90): c.rectangle(x, 0, 40, FLOOR); c.fill()
    c.set_source_rgba(*hexc("#9C7A5B")); c.rectangle(0, FLOOR, W, H - FLOOR); c.fill()
    c.set_source_rgba(*hexc("#7A5636")); c.rectangle(0, FLOOR - 6, W, 10); c.fill()
    # GOA poster
    c.save(); c.translate(600, 300); c.rotate(0.05)
    rrect(c, -80, -95, 160, 190, 6); fill_stroke(c, hexc("#FFF8E7"), 4)
    g = cairo.LinearGradient(0, -80, 0, 40); g.add_color_stop_rgba(0, *hexc("#FF9F1C")); g.add_color_stop_rgba(1, *hexc("#FFD6A5"))
    c.rectangle(-68, -82, 136, 120); c.set_source(g); c.fill()
    c.set_source_rgba(*hexc("#2D9CDB")); c.rectangle(-68, 10, 136, 28); c.fill()
    palm(c, -30, 38, 0.45)
    text(c, "GOA", 0, 75, 34, hexc("#E04A3F")); c.restore()

def bed(c):
    rrect(c, 60, 1000, 620, 100, 18); fill_stroke(c, hexc("#4C6EF5"), 6)
    rrect(c, 70, 960, 160, 60, 24); fill_stroke(c, hexc("#FFFFFF"), 5)
    for x in (80, 660): limb(c, [(x, 1100), (x, FLOOR - 2)], 12)

def palm(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgba(*hexc("#8A5A3B")); c.set_line_width(22)
    c.move_to(0, 0); c.curve_to(10, -120, 30, -220, 60, -300); c.stroke()
    c.set_source_rgba(*hexc("#2E8B57"))
    for a in (-2.6, -2.0, -1.3, -0.6, 0.1):
        c.save(); c.translate(60, -300); c.rotate(a)
        c.move_to(0, 0); c.curve_to(60, -40, 120, -20, 160, 30); c.curve_to(110, 0, 60, 0, 0, 0); c.fill(); c.restore()
    c.restore()

def station(c, t):
    c.set_source_rgba(*hexc("#F4E3C1")); c.rectangle(0, 0, W, H); c.fill()
    # train at the back (leaves when Rahul cancels)
    tx = 0 if t < T_CRY else -1400 * ease(seg(t, T_CRY, T_CRY + 2.4)) ** 1.6
    for i in range(3):
        x = tx + i * 340 - 40
        rrect(c, x, 520, 330, 330, 16); fill_stroke(c, hexc("#2D6CDF"), 6)
        c.set_source_rgba(*hexc("#F2C14E")); c.rectangle(x, 760, 330, 18); c.fill()
        for j in range(3):
            rrect(c, x + 25 + j * 100, 560, 80, 80, 8); fill_stroke(c, hexc("#BFE3F2"), 4)
        text(c, "GOA EXPRESS", x + 165, 720, 28, (1, 1, 1, 1))
    # platform
    c.set_source_rgba(*hexc("#B9B2A6")); c.rectangle(0, 860, W, H - 860); c.fill()
    c.set_source_rgba(*hexc("#F2C14E")); c.rectangle(0, 880, W, 16); c.fill()
    c.set_source_rgba(0, 0, 0, 1); c.set_line_width(4); c.move_to(0, 860); c.line_to(W, 860); c.stroke()
    # board
    rrect(c, 120, 300, 480, 110, 10); fill_stroke(c, hexc("#1F2A44"), 6)
    text(c, "PLATFORM 1  •  6:00 AM", 360, 345, 28, hexc("#FFD23F"), font="DejaVu Sans Mono")
    text(c, "GOA EXPRESS", 360, 390, 30, hexc("#7DFF8A"), font="DejaVu Sans Mono")

def beach(c, t):
    g = cairo.LinearGradient(0, 0, 0, 820)
    g.add_color_stop_rgba(0, *hexc("#FF7E5F")); g.add_color_stop_rgba(1, *hexc("#FEB47B"))
    c.rectangle(0, 0, W, 820); c.set_source(g); c.fill()
    c.set_source_rgba(*hexc("#FFE680")); c.arc(520, 640, 90, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(*hexc("#2D9CDB")); c.rectangle(0, 700, W, 170); c.fill()
    for i in range(6):
        y = 730 + i * 24; c.set_source_rgba(1, 1, 1, 0.5); c.set_line_width(4)
        c.move_to(0, y);
        for x in range(0, W + 40, 40): c.line_to(x, y + 6 * math.sin(x / 30 + t * 3 + i))
        c.stroke()
    c.set_source_rgba(*hexc("#F6D7A7")); c.rectangle(0, 860, W, H - 860); c.fill()
    palm(c, 70, 1100, 1.0)
    # beach chair
    c.set_source_rgba(*hexc("#E04A3F")); c.move_to(300, 1010); c.line_to(560, 1010); c.line_to(600, 1150); c.line_to(340, 1150); c.close_path(); c.fill()
    limb(c, [(320, 1150), (340, FLOOR)], 8); limb(c, [(580, 1150), (560, FLOOR)], 8)

def shades(c, s):
    x, hy = s["x"], s["hy"] - 8
    c.set_source_rgba(0.05, 0.05, 0.05, 1)
    for side in (-1, 1): rrect(c, x + 32 * side - 26, hy - 16, 52, 30, 10); c.fill()
    limb(c, [(x - 8, hy - 4), (x + 8, hy - 4)], 5); limb(c, [(x - 58, hy - 4), (x - 84, hy - 10)], 5); limb(c, [(x + 58, hy - 4), (x + 84, hy - 10)], 5)

def coconut(c, x, y):
    c.arc(x, y, 30, 0, 2 * math.pi); fill_stroke(c, hexc("#6BA539"), 4)
    limb(c, [(x + 6, y - 20), (x + 26, y - 64)], 5)
    c.set_source_rgba(*hexc("#FF4F8B")); c.set_line_width(4); c.move_to(x + 6, y - 20); c.line_to(x + 26, y - 64); c.stroke()

# ---------------- hero ----------------
def hero_state(t):
    sc = scene(t)
    if sc == "room":
        s = wk.person("hero", HX, SIT_Y, expr="smirk", look=(0, -8))
        s["phone"] = True; s["hr"] = (HX + 60, SIT_Y + 110); s["hl"] = (HX - 50, SIT_Y + 150)
        if t < T_YES: s["expr"] = "grin" if t > 0.8 else "smirk"
        elif t < T_BEFORE:
            s["hy"] = STAND_Y - 60 * abs(math.sin(t * 7)); s["legs"] = "walk"; s["phase"] = t * 10
            s["expr"] = "joy"; wk.arms(s, "up", t); s["phone"] = False; s["shades"] = t > T_PACK0
        elif t < T_SERIOUS:
            i = sum(1 for c0 in CANCELS if t >= c0[0])
            s["expr"] = ["grin", "smirk", "innocent", "worried", "sad"][i]; s["sweat"] = 1 if i >= 3 else 0
            s["slump"] = i / 4
        elif t < T_FINE:
            s["expr"] = "cry"; s["tears"] = seg(t, T_SERIOUS, T_SERIOUS + 0.4); s["slump"] = 1
        else:
            s["hy"] = STAND_Y; s["legs"] = "stand"; s["expr"] = "angry"; s["steam"] = 1; s["phone"] = False
            wk.arms(s, "shake", t)
        return s
    if sc == "station":
        s = wk.person("hero", HX + 80, STAND_Y, expr="joy", look=(-8, 0), bag=True)
        x, hy = s["x"], s["hy"]
        s["hl"] = (x - 60, hy + 210)
        if t < T_CALL:
            s["expr"] = "joy"; s["hr"] = (x + 60, hy + 140 + 10 * math.sin(t * 8))      # looking at his watch
            s["look"] = (-14 if int(t * 1.5) % 2 else 14, 0)
        elif t < T_MOM:
            s["expr"] = "grin"; s["phone"] = True; s["hr"] = (x + 78, hy + 15)
        elif t < T_CRY:
            s["expr"] = "shock"; s["phone"] = True; s["hr"] = (x + 78, hy + 15); s["twitch"] = 1
        elif t < T_SOLO:
            s["expr"] = "cry"; s["tears"] = seg(t, T_CRY, T_CRY + 0.4); s["slump"] = 1; s["look"] = (-14, 6)
            s["hy"] = hy + 5 * abs(math.sin(t * 9))
        else:
            s["expr"] = "joy"; s["shades"] = t > T_SOLO + 0.5
            if t < T_SOLO + 0.6: wk.arms(s, "up", t)
            else: wk.walk(s, x, 900, T_SOLO + 0.6, T_BEACH, t, speed=16, bounce=14); s["bag"] = True
        return s
    s = wk.person("hero", 450, SIT_Y - 30, expr="joy", look=(10, -4), shades=True)
    x, hy = s["x"], s["hy"]
    s["hl"] = (x - 110, hy + 20 + 10 * math.sin(t * 3)); s["hr"] = (x + 70, hy + 150)
    s["coconut"] = True
    if t >= T_CHAT2:
        s["phone"] = True; s["hl"] = (x - 70, hy + 140); s["expr"] = "smirk" if t < T_SEEN else "angry_smirk"; s["look"] = (0, 8)
    return s

def put_hero(c, s, t):
    wk.put(c, s, t)
    if s.get("shades"): shades(c, s)
    if s.get("coconut"): coconut(c, s["hr"][0] + 10, s["hr"][1] - 20)

def packing(c, t):
    if not (T_PACK0 <= t < T_PACK1): return
    items = [("tada", 3.7), ("sparkle", 3.95), ("party", 4.2), ("heart_eyes", 4.45)]
    for emo, t0 in items:
        if t < t0: continue
        k = ease_out(seg(t, t0, t0 + 0.4))
        x = lerp(80, 560, k); y = 900 - 300 * math.sin(math.pi * k)
        draw_emoji(c, emo, x - 30, y - 30, 60)
    draw_bag(c, 600, 1000)

def story(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    sc = scene(t); s = hero_state(t)
    sh = 8 * (1 - seg(t, T_FINE, T_FINE + 0.4)) if T_FINE <= t < T_FINE + 0.4 else (6 if T_MOM + 0.3 <= t < T_MOM + 0.6 else 0)
    z = 1.0
    if sc == "station" and t >= T_CRY: z = 1 + 0.18 * ease(seg(t, T_CRY, T_SOLO)) * (1 - ease(seg(t, T_SOLO, T_SOLO + 0.3)))
    c.save(); c.translate(W / 2 + sh * math.sin(t * 97), 760 + sh * math.cos(t * 83)); c.scale(z, z); c.translate(-W / 2, -760)
    {"room": room, "station": station, "beach": beach}[sc](c, t)
    put_hero(c, s, t)
    if sc == "room": bed(c); packing(c, t)
    c.restore()
    if sc == "station":
        wk.call_card(c, t, T_CALL, T_MOM + 0.2, "RAHUL", "calling...", "run", cx=170, cy=560, color=("#F28C28", "#7A3A0A"))
        if T_MOM <= t < T_CRY + 0.9: wk.label_tag(c, 170, 610, "ON CALL: RAHUL", "#F28C28", 22, (1, 1, 1, 1), -0.04)
        bubble(c, t, T_MOM, T_CRY + 0.9, 250, 460, ["Bro...", "my mom called."], (40, 130), emo="sweat_smile", size=30, color=hexc("#FFE8D1"))
        bubble(c, t, T_SOLO, T_SOLO + 1.2, 440, 520, ["Okay.", "SOLO trip it is!"], (0, 110), emo="muscle", size=30)
        wk.stamp(c, t, T_CRY, T_SOLO, "ALONE", "#3B6FD8", 380, 60, -0.06, emo="crying")
    # group chat (room scene)
    msgs1 = [(0.2, "Rahul", "GOA PLAN?!", "fire"), (0.6, "Kiran", "YESSS", "party"), (0.9, "Sai", "I'm IN", "fire"),
             (1.3, "Arjun", "Booking tickets!", "ticket")]
    wk.chat(c, t, 0.0, T_YES + 0.1, "BOYS GOA TRIP", [(a, b, d, "l", e) for a, b, d, e in msgs1], "8 members", cy=450, w=540, h=500)
    wk.chat(c, t, T_BEFORE + 0.3, T_SERIOUS, "BOYS GOA TRIP", [(a, b, d, "l", e) for a, b, d, e in CANCELS], "1 day before...", cy=450, w=540, h=500, head="#7A2E2E")
    bubble(c, t, T_YES, T_PACK0, 380, 470, ["GOA TRIP", "is ON!"], (0, 120), emo="party", size=34)
    bubble(c, t, T_SERIOUS, T_FINE, 380, 560, ["Seriously?!"], (0, 110), emo="crying", size=34)
    bubble(c, t, T_FINE, T_ST0, 380, 470, ["FINE! Rahul and I", "will go!"], (0, 120), emo="angry", size=30, color=hexc("#FFE1E1"))
    for t0, *_ in CANCELS: wk.flash(c, t, t0, (0.2, 0.2, 0.4), 0.15, 0.25)
    # beach
    if sc == "beach":
        wk.stamp(c, t, T_BEACH + 0.4, T_CHAT2, "BEST. TRIP. EVER.", "#2FB463", 330, 52, -0.05, emo="heart_eyes")
        wk.hearts_rain(c, t, T_BEACH + 0.3, T_CHAT2, "sparkle", 7)
        msgs2 = [(T_CHAT2 + 0.2, "Rahul", "Bro you went WITHOUT us??", "angry"), (T_CHAT2 + 0.8, "Kiran", "Not fair", "crying"),
                 (T_CHAT2 + 1.3, "Sai", "Next time we'll come 100%", "pray")]
        wk.chat(c, t, T_CHAT2, T_END, "BOYS GOA TRIP", [(a, b, d, "l", e) for a, b, d, e in msgs2], "after his Goa photos...", cy=440, w=560, h=400)
        wk.stamp(c, t, T_SEEN, T_END, "SEEN", "#111111", 700, 56, 0.06, hexc("#5BC0F8"), emo="check")
    banner(c, t, "TRIP CONFIRMED", "party", hexc("#2FB463"), T_PACK0, T_BEFORE)
    banner(c, t, "1 DAY BEFORE...", "hourglass", hexc("#D93A3A"), T_BEFORE, T_BEFORE + 0.6)
    banner(c, t, "STATION, 6 AM", "clock", hexc("#3B6FD8"), T_ST0, T_CALL)
    banner(c, t, "GOA, 2 DAYS LATER", "sparkle", hexc("#FF9F1C"), T_BEACH, T_BEACH + 0.5)
    wk.series(c, "Friends #2", "#F28C28")
    wk.end_card(c, t, T_END, "Every friend group's", "GOA PLAN", "#FF9F1C", "skull", "Tag your Goa gang")
    wk.caption(c, "POV: The friends Goa plan", "fire", 30)
    return surf

if __name__ == "__main__":
    wk.run(story, DUR, CO_SRC, "1 WEEK EARLIER", "gp", "20261210-fr2-goa-plan.mp4", "audio_goa_plan.wav")
