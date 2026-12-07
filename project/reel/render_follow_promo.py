"""Promo: "Follow the page".  Hero laughs at every Stick POV reel but won't follow ('Follow? Nah... later.') -> the whole cast
barges in: Amma 'No follow, no dinner!', Manager rises from behind the sofa 'No follow, no leave.', Rahul 'Bro I followed in
5 minutes. Really!' (he didn't), Dad 'In MY time we followed everything!' -> all point: FOLLOW! -> 'Okay okay! Following!'
-> confetti -> Amma: 'Now share it with five friends.' -> 'Five friends?!' (faints).
Voices: tts/lines_follow_ipa.txt (fw1-fw9).  Audio: audio_follow_promo.py."""
import cairo, math
import render6
from render import (W, H, FLOOR, SIT_Y, STAND_Y, clamp, lerp, seg, ease, ease_out, back_out, hexc, mixc,
                    draw_emoji, rrect, fill_stroke, text, text_width, limb)
from render2 import bubble, banner
import wk

render6.T_DOOR0 = render6.T_DOOR1 = 999
render6.T_FF0 = render6.T_FF1 = 999
DUR = 24.0
CO_SRC = 14.0
T_CARD0, T_NAH, T_CARD1 = 3.1, 3.3, 5.0
T_AMMA = 5.0
T_MGR = 7.1
T_RAHUL = 9.1
T_DAD = 11.8
T_ALL = 14.0
T_OK = 14.3
T_TAP = 15.0
T_PARTY1 = 17.3
T_SHARE = 17.4
T_FIVE = 19.8
T_END = 21.0
HX = 236

def hero_state(t):
    s = wk.person("hero", HX, SIT_Y, expr="joy", look=(0, 8))
    x, hy = HX, SIT_Y
    s["phone"] = True; s["hr"] = (x + 60, hy + 110); s["hl"] = (x - 50, hy + 150)
    if t < T_CARD0:
        s["expr"] = "joy" if int(t * 4) % 2 else "grin"; s["tears"] = 0.5; s["hy"] = hy + 8 * abs(math.sin(t * 14))   # laughing
    elif t < T_AMMA:
        s["expr"] = "smirk" if t < 4.2 else "innocent"; s["look"] = (0, 6)
        if T_NAH + 0.8 <= t < T_CARD1: s["hl"] = (x - 140 + 120 * seg(t, 4.3, 4.8), hy + 60)    # swipes it away
    elif t < T_ALL:
        s["expr"] = "shock" if t < T_AMMA + 0.6 else "worried"; s["sweat"] = 1; s["look"] = (14, -4)
        if T_DAD <= t: s["look"] = (-14, -4)
        if T_RAHUL <= t < T_DAD: s["expr"] = "innocent"
    elif t < T_TAP:
        s["expr"] = "shock"; s["sweat"] = 1; s["twitch"] = 1; s["look"] = (0, -6)
        s["hr"] = (x + 40, hy - 60); s["hl"] = (x - 40, hy - 60)
        if t >= T_OK + 0.3: s["phone"] = True; s["hr"] = (x + 60, hy + 110); s["expr"] = "worried"
    elif t < T_SHARE:
        s["expr"] = "joy"; s["phone"] = False; wk.arms(s, "up", t); s["hy"] = hy - 20 * abs(math.sin(t * 9))
    elif t < T_FIVE:
        s["expr"] = "content"; s["phone"] = False; s["look"] = (14, -4)
    else:
        k = ease(seg(t, T_FIVE + 0.5, T_FIVE + 0.8))
        s["expr"] = "shock" if t < T_FIVE + 0.5 else "dizzy"; s["phone"] = False; s["twitch"] = 1 if t < T_FIVE + 0.5 else 0
        s["hy"] = hy + 40 * k; s["slump"] = k; wk.arms(s, "up" if k > 0.5 else "head", t)
    return s

def amma_state(t):
    if t < T_AMMA: return None
    s = wk.person("amma", 860, STAND_Y, expr="angry", look=(-14, 0))
    wk.walk(s, 860, 570, T_AMMA, T_AMMA + 0.4, t, speed=18, bounce=14)
    if t < T_AMMA + 0.4: return s
    s["x"] = 570; wk.arms(s, "hips")
    if t < T_MGR: s["expr"] = "angry"; s["steam"] = 1; wk.arms(s, "point_l")
    elif t < T_ALL: s["expr"] = "angry_closed"; wk.arms(s, "cross")
    elif t < T_TAP: s["expr"] = "angry"; wk.arms(s, "point_l"); s["x"] = 570 - 20 * ease(seg(t, T_ALL, T_ALL + 0.2))
    elif t < T_SHARE: s["expr"] = "joy"; wk.arms(s, "clap", t)
    elif t < T_FIVE: s["expr"] = "smirk"; wk.arms(s, "point_l"); s["look"] = (-14, -4)
    else: s["expr"] = "joy"; wk.arms(s, "hips"); s["hy"] = STAND_Y + 6 * abs(math.sin(t * 12))
    return s

def mgr_state(t):
    if t < T_MGR: return None
    s = wk.person("mgr", 390, STAND_Y, expr="angry_closed", look=(-14, 0), scale=0.88)
    s["hy"] = lerp(1250, STAND_Y, back_out(seg(t, T_MGR, T_MGR + 0.35)))      # rises from behind the sofa
    wk.arms(s, "cross")
    if t < T_RAHUL: s["expr"] = "angry_closed"; wk.arms(s, "point_l")
    elif t < T_ALL: s["expr"] = "tired"
    elif t < T_TAP: s["expr"] = "angry"; wk.arms(s, "point_l")
    else: s["expr"] = "joy" if t < T_SHARE else "content"; wk.arms(s, "up" if t < T_SHARE else "cross", t)
    return s

def rahul_state(t):
    if t < T_RAHUL: return None
    s = wk.person("rahul", 900, STAND_Y, expr="grin", look=(-14, 0), scale=0.88)
    wk.walk(s, 900, 470, T_RAHUL, T_RAHUL + 0.45, t, speed=18, bounce=12)
    if t < T_RAHUL + 0.45: return s
    s["x"] = 470
    if t < T_DAD: s["expr"] = "grin"; wk.arms(s, "wave_r", t)
    elif t < T_ALL: s["expr"] = "innocent"
    elif t < T_TAP: s["expr"] = "angry"; wk.arms(s, "point_l")
    else: s["expr"] = "joy"; wk.arms(s, "up", t)
    return s

def dad_state(t):
    if t < T_DAD: return None
    s = wk.person("dad", -150, STAND_Y, expr="angry", look=(14, 0))
    wk.walk(s, -150, 80, T_DAD, T_DAD + 0.45, t, speed=16, bounce=10)
    if t < T_DAD + 0.45: return s
    s["x"] = 80
    if t < T_ALL: s["expr"] = "angry"; s["steam"] = 1; wk.arms(s, "shake", t)
    elif t < T_TAP: s["expr"] = "angry"; wk.arms(s, "point_r")
    else: s["expr"] = "joy"; wk.arms(s, "up", t)
    return s

def profile_card(c, t, t0, t1, tap):
    if not (t0 <= t < t1): return
    k = back_out(seg(t, t0, t0 + 0.3))
    fly = ease(seg(t, t1 - 0.3, t1)) if tap is None else 0
    c.save(); c.translate(W / 2 - 700 * fly, 450); c.scale(k, k); c.rotate(-0.4 * fly)
    rrect(c, -300, -170, 600, 340, 28); fill_stroke(c, (1, 1, 1, 1), 6)
    # avatar: a stick face
    c.arc(-200, -70, 62, 0, 2 * math.pi); fill_stroke(c, hexc("#D9D9D9"), 5)
    for dx in (-22, 22): c.set_source_rgba(0, 0, 0, 1); c.arc(-200 + dx, -80, 8, 0, 2 * math.pi); c.fill()
    c.set_line_width(5); c.arc(-200, -60, 24, 0.15 * math.pi, 0.85 * math.pi); c.stroke()
    text(c, "@stickpov.daily", -115, -80, 36, hexc("#111111"), anchor="l")
    text(c, "Daily comedy + tech", -115, -38, 24, hexc("#555555"), anchor="l", weight=cairo.FONT_WEIGHT_NORMAL)
    text(c, "made simple", -115, -8, 24, hexc("#555555"), anchor="l", weight=cairo.FONT_WEIGHT_NORMAL)
    done = tap is not None and t >= tap
    pulse = 1 + (0.07 * math.sin(t * 12) if not done else 0.15 * (1 - seg(t, tap, tap + 0.3)))
    c.save(); c.translate(0, 95); c.scale(pulse, pulse)
    rrect(c, -250, -38, 500, 76, 18); fill_stroke(c, hexc("#E6E6E6" if done else "#0095F6"), 5)
    text(c, "Following" if done else "FOLLOW", -20 if done else 0, 14, 38, hexc("#111111") if done else (1, 1, 1, 1))
    if done: draw_emoji(c, "check", 95, -26, 52)
    c.restore()
    if tap is not None and tap - 0.4 <= t < tap + 0.3:
        draw_emoji(c, "point", 60, 70 + 30 * (1 - seg(t, tap - 0.4, tap)), 70)
    if tap is None and T_NAH + 0.8 <= t:
        draw_emoji(c, "point", -40 - 200 * seg(t, 4.3, 4.8), 20, 64)
    c.restore()

def confetti(c, t, t0, t1):
    if not (t0 <= t < t1): return
    cols = ["#FF4F8B", "#FFD23F", "#2FB463", "#3B6FD8", "#FF9F1C", "#7B2CBF"]
    for i in range(40):
        ph = ((t - t0) * 0.6 + (i * 0.37) % 1) % 1
        x = (i * 97) % W + 30 * math.sin(t * 3 + i); y = -40 + ph * (H + 80)
        c.save(); c.translate(x, y); c.rotate(t * 5 + i)
        c.set_source_rgba(*hexc(cols[i % len(cols)])); c.rectangle(-8, -4, 16, 8); c.fill(); c.restore()

def story(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    h, am, mg, ra, da = hero_state(t), amma_state(t), mgr_state(t), rahul_state(t), dad_state(t)
    sh = 0
    for t0, d, a in ((T_AMMA + 0.4, 0.4, 9), (T_MGR + 0.2, 0.3, 6), (T_DAD + 0.45, 0.3, 6), (T_ALL, 0.5, 10), (T_FIVE + 0.5, 0.3, 7)):
        if t0 <= t < t0 + d: sh = a * (1 - seg(t, t0, t0 + d))
    z = 1.0
    if t < T_CARD0: z += 0.1 * ease(seg(t, 0, T_CARD0))
    if T_ALL <= t < T_TAP: z += 0.16 * ease(seg(t, T_ALL, T_ALL + 0.25))
    c.save(); c.translate(HX + 80 + sh * math.sin(t * 97), 820 + sh * math.cos(t * 83)); c.scale(z, z); c.translate(-HX - 80, -820)
    render6.draw_room(c, t)
    wk.put(c, mg, t)
    render6.draw_sofa_back(c)
    wk.put(c, h, t)
    render6.draw_sofa_front(c)
    wk.put(c, ra, t)
    for s in (am, da): wk.put(c, s, t)
    if am and T_AMMA + 0.4 <= t < T_MGR:   # ladle
        x, y = am["hr"]; c.save(); c.translate(x, y); c.rotate(-0.6); limb(c, [(0, 0), (0, -70)], 6)
        c.arc(0, -84, 16, 0, 2 * math.pi); fill_stroke(c, hexc("#B0B6C0"), 4); c.restore()
    c.restore()
    confetti(c, t, T_TAP, T_SHARE + 0.6)
    bubble(c, t, 0.1, T_CARD0, 330, 560, ["Ha ha ha! This page", "is SO funny!"], (-90, 120), emo="party", size=28)
    profile_card(c, t, T_CARD0, T_CARD1, None)
    bubble(c, t, T_NAH, T_CARD1, 330, 740, ["Follow? Nah...", "later."], (-90, 70), emo="sleepy", size=28)
    bubble(c, t, T_AMMA + 0.4, T_MGR, 520, 470, ["LATER?! No follow,", "no dinner!"], (40, 120), emo="angry", size=28, color=hexc("#FFE1E1"))
    bubble(c, t, T_MGR + 0.3, T_RAHUL, 420, 430, ["No follow,", "no leave."], (-20, 110), emo="cross", size=28)
    bubble(c, t, T_RAHUL + 0.45, T_DAD, 440, 440, ["Bro, I followed in", "5 minutes. Really!"], (20, 120), emo="run", size=26)
    if T_RAHUL + 1.4 <= t < T_DAD: wk.label_tag(c, 560, 380, "(he didn't)", "#F28C28", 24, (1, 1, 1, 1), 0.06)
    bubble(c, t, T_DAD + 0.4, T_ALL, 250, 440, ["In MY time, we followed", "EVERYTHING!"], (-150, 130), emo="angry", size=26)
    wk.stamp(c, t, T_ALL, T_OK + 0.5, "FOLLOW!!", "#0095F6", 470, 84, -0.06, emo="point")
    wk.burst(c, t, T_ALL, HX, 760, "#FFD23F", 14, 120, 360, 0.5)
    profile_card(c, t, T_OK + 0.4, T_SHARE, T_TAP)
    bubble(c, t, T_OK, T_OK + 0.75, 330, 560, ["Okay okay!", "Following!"], (-90, 120), emo="scream", size=30) if t < T_OK + 0.45 else None
    bubble(c, t, T_SHARE, T_FIVE + 0.3, 480, 470, ["Good boy. Now share it", "with 5 friends."], (90, 120), emo="smile", size=26)
    wk.stamp(c, t, T_FIVE, T_END, "5 FRIENDS?!", "#D93A3A", 470, 66, -0.06, emo="skull")
    banner(c, t, "THE WHOLE FAMILY", "exploding", hexc("#7B2CBF"), T_ALL, T_ALL + 0.01) if False else None
    wk.series(c, "Stick POV cast", "#0095F6")
    wk.end_card(c, t, T_END, "Daily comedy + tech", "made simple", "#5BC0F8", "party", "FOLLOW for more", cta_emo="point")
    wk.caption(c, "POV: You laugh but don't follow", "see_no", 30)
    return surf

if __name__ == "__main__":
    wk.run(story, DUR, CO_SRC, "2 MINUTES EARLIER", "fw", "20261207-promo1-follow-the-page.mp4", "audio_follow_promo.wav")
