"""Family: "Dad finds the report card".  Kid hides a 35/100 report card under the sofa cushion -> dad sits on it,
finds it, explodes ("In my time I got full marks!") -> kid cries -> amma brings dad's OLD report card from 1992:
Maths 12/100 -> kid: "Twelve?! In YOUR time?!" -> dad: "Who wants ice cream?" -> amma: "Like father, like son!"
Voices: tts/lines_reportcard_ipa.txt (rc1-rc8).  Audio: audio_report_card.py."""
import cairo, math
import render6
from render import (W, H, FLOOR, SIT_Y, STAND_Y, clamp, lerp, seg, ease, ease_out, back_out, hexc, mixc,
                    draw_emoji, rrect, fill_stroke, text, text_width, limb)
from render2 import bubble, banner
import wk

render6.T_DOOR0 = render6.T_DOOR1 = 999
render6.T_FF0 = render6.T_FF1 = 999
DUR = 22.3
CO_SRC = 12.7
T_HIDE = 2.3
T_DAD0, T_DAD1 = 3.4, 4.4
T_FOUND = 4.9
T_CARD0, T_CARD1 = 6.3, 9.2
T_SORRY = 9.3
T_AMMA0, T_AMMA1 = 10.4, 11.2
T_OLD0, T_OLD1 = 12.4, 15.0
T_ICE = 15.1
T_RUN0, T_RUN1 = 16.3, 17.6
T_LIKE = 17.7
T_END = 19.3
DAD_X, KID_X, AMMA_X = 236, 465, 615

def kid_state(t):
    s = wk.person("kid", 820, STAND_Y, expr="worried", look=(-10, 0), scale=0.85)
    if t < T_HIDE:                                   # tiptoe in
        wk.walk(s, 820, 330, 0.0, T_HIDE - 0.2, t, speed=9, bounce=6)
        s["expr"] = "worried"; s["sweat"] = 1; s["look"] = (-14 if int(t * 1.5) % 2 else 14, -2)
        s["hr"] = (s["x"] + 60, s["hy"] + 120)
    elif t < 3.0:                                    # stuffs it under the cushion
        s["x"] = 330; s["expr"] = "smirk"; s["look"] = (-10, 10)
        k = ease(seg(t, T_HIDE, T_HIDE + 0.4))
        s["hy"] = STAND_Y + 40 * k; s["hl"] = (330 - 50, s["hy"] + 250 + 30 * k); s["hr"] = (330 + 20, s["hy"] + 250 + 40 * k)
    elif t < T_RUN0:
        wk.walk(s, 330, KID_X, 3.0, 3.6, t)
        s["expr"] = "innocent"; s["look"] = (-10, -4)
        if t >= 3.6: wk.arms(s, "cross")
        if T_FOUND <= t < T_CARD0: s["expr"] = "shock"; s["sweat"] = 1; s["twitch"] = 1; wk.arms(s, "face")
        elif T_CARD0 <= t < T_SORRY: s["expr"] = "worried"; s["sweat"] = 1; s["x"] = KID_X + 3 * math.sin(t * 40); wk.arms(s, "face")
        elif T_SORRY <= t < T_OLD0:
            s["expr"] = "cry"; s["tears"] = seg(t, T_SORRY, T_SORRY + 0.5); s["look"] = (-6, 8); wk.arms(s, "face")
            if t >= T_AMMA1: s["expr"] = "sad"; s["tears"] = 0.6; s["look"] = (12, 0); wk.arms(s, "down")
        elif T_OLD0 <= t < 13.3: s["expr"] = "shock"; s["look"] = (0, -10)
        elif t < T_ICE: s["expr"] = "angry_smirk" if t < 14.6 else "smirk"; s["look"] = (-14, 0); wk.arms(s, "point_l")
        else: s["expr"] = "joy"; s["look"] = (-14, -4); wk.arms(s, "up", t)
    else:
        s["x"] = KID_X; wk.walk(s, KID_X, -160, T_RUN0, T_RUN1, t, speed=16, bounce=14)
        s["expr"] = "joy"; s["look"] = (-14, 0)
    return s

def dad_state(t):
    if t < T_DAD0: return None
    s = wk.person("dad", -150, STAND_Y, expr="content", look=(12, 0))
    if t < T_DAD1:
        wk.walk(s, -150, DAD_X, T_DAD0, T_DAD1, t)
        return s
    if t < T_ICE + 0.6:
        s["x"] = DAD_X
        k = ease(seg(t, T_DAD1, T_DAD1 + 0.25))
        s["hy"] = lerp(STAND_Y, SIT_Y, k) - 40 * math.sin(math.pi * seg(t, 4.55, 4.85))   # sits... CRUNCH, bounces
        s["legs"] = "stand" if k < 0.6 else "hidden"
        x, hy = s["x"], s["hy"]
        if t < T_FOUND: s["expr"] = "content" if t < 4.55 else "shock"; wk.arms(s, "down")
        elif t < T_CARD0:
            s["expr"] = "angry_closed"; s["look"] = (6, 6); s["hl"] = (x + 10, hy + 150); s["hr"] = (x + 80, hy + 140); s["card"] = True
        elif t < T_SORRY:
            s["expr"] = "angry"; s["steam"] = 1; s["look"] = (14, -4); wk.arms(s, "shake", t)
            s["hy"] = hy - 18 * abs(math.sin(t * 8))
        elif t < T_OLD0:
            s["expr"] = "angry_closed"; s["steam"] = 1 - seg(t, T_AMMA0, T_AMMA1); s["look"] = (14, 0); wk.arms(s, "cross")
            if t >= T_AMMA1: s["expr"] = "innocent"; s["look"] = (14, -6)
        elif t < T_ICE:
            s["expr"] = "worried"; s["sweat"] = 1; s["twitch"] = 1; s["look"] = (14, -8); wk.arms(s, "face")
        else:
            s["expr"] = "grin"; s["sweat"] = 1; s["look"] = (14, -4)
            k2 = ease(seg(t, T_ICE, T_ICE + 0.3)); s["hy"] = lerp(SIT_Y, STAND_Y, k2); s["legs"] = "stand" if k2 > 0.4 else "hidden"
            wk.arms(s, "wave_r", t); s["ice"] = True
        return s
    s["x"] = DAD_X; wk.walk(s, DAD_X, -200, T_RUN0, T_RUN1, t, speed=16, bounce=12)
    s["expr"] = "joy"; s["look"] = (-14, 0); s["ice"] = True; s["hr"] = (s["x"] + 70, s["hy"] + 30)
    return s

def amma_state(t):
    if t < T_AMMA0: return None
    s = wk.person("amma", 860, STAND_Y, expr="content", look=(-14, 0))
    if t < T_AMMA1:
        wk.walk(s, 860, AMMA_X, T_AMMA0, T_AMMA1, t); s["file"] = True; s["hl"] = (s["x"] - 60, s["hy"] + 130)
        return s
    x, hy = AMMA_X, STAND_Y
    s["x"] = x; wk.arms(s, "down")
    if t < T_OLD0:
        s["expr"] = "grin"; s["file"] = True; s["hl"] = (x - 70, hy + 120); s["look"] = (-14, -4)
    elif t < T_LIKE:
        s["expr"] = "joy"; s["look"] = (-14, 0); wk.arms(s, "hips")
        s["hy"] = hy + 6 * abs(math.sin(t * 12))                 # laughing
    else:
        s["expr"] = "content"; s["look"] = (-14, -4); wk.arms(s, "clap", t)
    return s

def draw_extras(c, s, t):
    if s is None: return
    if s.get("card"):
        x, y = s["hr"]
        c.save(); c.translate(x - 20, y - 50); c.rotate(-0.1)
        rrect(c, -34, -44, 68, 88, 6); fill_stroke(c, hexc("#FFFFFF"), 4); text(c, "35", 0, 10, 26, hexc("#D93A3A")); c.restore()
    if s.get("file"):
        x, y = s["hl"]
        c.save(); c.translate(x, y - 10); c.rotate(0.15)
        rrect(c, -40, -50, 80, 100, 6); fill_stroke(c, hexc("#C9A66B"), 4)
        c.set_source_rgba(0.5, 0.4, 0.3, 0.5)
        for i in range(5): c.arc(-20 + 12 * i, -20 + 9 * (i % 3), 3, 0, 2 * math.pi); c.fill()   # dust
        text(c, "1992", 0, 10, 20, hexc("#5A3A1A")); c.restore()
        if t < T_OLD0:
            for i in range(3):   # dust puffs
                ph = (t * 1.2 + i / 3) % 1
                c.set_source_rgba(0.6, 0.55, 0.45, 0.5 * (1 - ph)); c.arc(x - 30 + 30 * i, y - 70 - 50 * ph, 10 + 14 * ph, 0, 2 * math.pi); c.fill()
    if s.get("ice"):
        x, y = s["hr"]
        draw_emoji(c, "icecream", x - 30, y - 70, 64)

def hidden_card(c, t):
    if T_HIDE + 0.3 <= t < 4.4:
        c.save(); c.translate(318, 1046); c.rotate(-0.2)
        rrect(c, -26, -16, 52, 26, 4); fill_stroke(c, hexc("#FFFFFF"), 3); c.restore()
        if 3.0 <= t < 4.4: wk.label_tag(c, 318, 1000 - 6 * math.sin(t * 8), "hidden", "#FFD23F", 18, rot=-0.05)

def report(c, t, t0, t1, old):
    if not (t0 <= t < t1): return
    k = back_out(seg(t, t0, t0 + 0.3)) * (1 - seg(t, t1 - 0.15, t1))
    if k < 0.02: return
    c.save(); c.translate(W / 2, 445); c.scale(k, k); c.rotate(0.03 if old else -0.03)
    paper = "#E8D3A8" if old else "#FFFFFF"; head = "#8B5A2B" if old else "#2F6FDB"
    rrect(c, -270, -205, 540, 410, 14); fill_stroke(c, hexc(paper), 6)
    c.save(); rrect(c, -270, -205, 540, 410, 14); c.clip()
    c.set_source_rgba(*hexc(head)); c.rectangle(-280, -210, 560, 80); c.fill()
    if old:
        c.set_source_rgba(0.55, 0.4, 0.2, 0.18)
        for i in range(9): c.arc(-230 + 57 * i, -60 + 90 * ((i * 7) % 3), 26, 0, 2 * math.pi); c.fill()   # old stains
    c.restore()
    rrect(c, -270, -205, 540, 410, 14); c.set_source_rgba(0, 0, 0, 1); c.set_line_width(6); c.stroke()
    text(c, "REPORT CARD" + ("  •  1992" if old else ""), 0, -152, 32, (1, 1, 1, 1))
    rows = ([("Name:", "DAD", "#222222"), ("Maths:", "12 / 100", "#D93A3A"), ("Science:", "19 / 100", "#D93A3A"), ("Remarks:", "Sleeps in class", "#222222")]
            if old else [("Maths:", "35 / 100", "#D93A3A"), ("Science:", "41 / 100", "#E07A1F"), ("English:", "48 / 100", "#E07A1F"), ("Remarks:", "Talks too much", "#222222")])
    for i, (a, b, col) in enumerate(rows):
        kk = back_out(seg(t, t0 + 0.25 + i * 0.22, t0 + 0.45 + i * 0.22))
        if kk < 0.02: continue
        y = -80 + i * 70
        c.save(); c.translate(0, y); c.scale(1, kk)
        text(c, a, -230, 10, 32, hexc("#444444"), anchor="l"); text(c, b, 230, 10, 34, hexc(col), anchor="r")
        c.set_source_rgba(0, 0, 0, 0.15); c.rectangle(-240, 28, 480, 3); c.fill()
        c.restore()
    c.restore()

def camera_shake(t):
    for t0, d, a in ((4.55, 0.3, 6), (T_CARD0 + 0.3, 0.5, 9), (12.9, 0.4, 8)):
        if t0 <= t < t0 + d: return a * (1 - seg(t, t0, t0 + d))
    return 0

def story(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    kid, dad, amma = kid_state(t), dad_state(t), amma_state(t)
    sh = camera_shake(t)
    z = 1.0
    if T_SORRY <= t < T_AMMA0: z += 0.15 * ease(seg(t, T_SORRY, T_AMMA0))               # push-in on the crying kid
    c.save(); c.translate(W / 2 + sh * math.sin(t * 97), 900 + sh * math.cos(t * 83)); c.scale(z, z); c.translate(-W / 2, -900)
    render6.draw_room(c, t)
    render6.draw_sofa_back(c)
    seated = dad if dad and dad["legs"] == "hidden" else None
    if seated: wk.put(c, seated, t); draw_extras(c, seated, t)
    render6.draw_sofa_front(c)
    hidden_card(c, t)
    for s in (amma, kid, dad if dad is not seated else None):
        wk.put(c, s, t); draw_extras(c, s, t)
    c.restore()
    if T_CARD0 + 0.3 <= t < T_CARD0 + 0.55: wk.flash(c, t, T_CARD0 + 0.3, (1, 0.15, 0.1), 0.25, 0.45)
    wk.flash(c, t, 12.9, (1, 1, 1), 0.2, 0.6)
    if 4.55 <= t < 4.9: wk.stamp(c, t, 4.55, 4.9, "CRUNCH!", "#FFD23F", 880, 50, -0.1, (0, 0, 0, 1))
    bubble(c, t, 0.15, T_HIDE, 400, 560, ["Just hide it...", "Nobody will know"], (90, 110), emo="see_no", size=28)
    bubble(c, t, T_FOUND, T_CARD0, 380, 560, ["What...", "is this?"], (-110, 110), emo="think", size=32)
    report(c, t, T_CARD0, T_SORRY, False)
    bubble(c, t, T_CARD0 + 0.9, T_SORRY, 380, 735, ["In MY time I got", "FULL marks!"], (-120, 100), size=28, color=hexc("#FFE1E1"))
    wk.stamp(c, t, T_CARD0 + 0.3, T_CARD0 + 1.0, "35 / 100", "#D93A3A", 650, 60, -0.06, emo="angry")
    bubble(c, t, T_SORRY, T_AMMA0 + 0.2, 470, 560, ["Sorry Dad..."], (0, 110), emo="crying", size=32)
    bubble(c, t, T_AMMA1 - 0.2, T_OLD0, 470, 560, ["Look what I found", "while cleaning!"], (130, 110), emo="see_no", size=28)
    report(c, t, T_OLD0, T_OLD1, True)
    wk.stamp(c, t, 12.9, 13.6, "12 / 100", "#8B5A2B", 650, 64, 0.06, emo="skull")
    bubble(c, t, 13.4, T_OLD1, 470, 735, ["Twelve?!", "In YOUR time?!"], (0, 100), emo="exploding", size=30)
    bubble(c, t, T_ICE, T_RUN0 + 0.4, 360, 470, ["Who wants", "ice cream?!"], (-80, 120), emo="sweat_smile", size=30)
    bubble(c, t, T_LIKE, T_END, 460, 520, ["Like father,", "like son!"], (130, 110), emo="heart_eyes", size=32)
    wk.hearts_rain(c, t, T_LIKE, T_END, "heart", 8)
    banner(c, t, "RESULT DAY", "warning", hexc("#D93A3A"), 2.3, T_FOUND)
    banner(c, t, "PLOT TWIST", "exploding", hexc("#7B2CBF"), T_AMMA1, T_OLD0)
    wk.series(c, "Family #2", "#E0407B")
    wk.end_card(c, t, T_END, "Every dad:", "“In MY time...”", "#FFD23F", "sweat_smile", "Send this to your dad")
    wk.caption(c, "POV: Dad finds your report card", "scream", 28)
    return surf

if __name__ == "__main__":
    wk.run(story, DUR, CO_SRC, "THAT AFTERNOON", "rc", "20261208-fam2-report-card.mp4", "audio_report_card.wav")
