"""Smart-life tech #1: "Scammer calls Amma for the OTP".  Split screen: scammer (dark room, headset) vs amma (kitchen, dosa).
Fake 'bank' call -> 'KYC expired' -> 'tell me the OTP' -> amma: 'one minute, my dosa is burning' (puts him on hold)
-> 15 min later -> 'OTP is 1...9...3...0' -> scammer: '1930?! That's the cyber crime helpline!' -> sirens, he hides.
Tip (RBI advisories): banks / RBI never ask for OTP or PIN; report fraud at 1930 or cybercrime.gov.in.
Voices: tts/lines_otp_ipa.txt (ot1-ot8).  Audio: audio_otp_amma.py."""
import cairo, math
from render import (W, H, FLOOR, SIT_Y, STAND_Y, DESK_TOP, clamp, lerp, seg, ease, ease_out, back_out, hexc, mixc,
                    draw_emoji, rrect, fill_stroke, text, text_width, limb)
from render2 import bubble, banner
import wk

DUR = 29.4
CO_SRC = 19.5
MID = 360
SC_X, AM_X = 178, 525
T_RING = 0.3
T_EXPIRED = 3.9
T_OTP = 6.6
T_EXCUSE = 8.7
T_HOLD0, T_HOLD1 = 11.8, 14.0
T_MADAM = 14.0
T_DIGITS = 15.1
DIGITS = [(16.2, "1"), (16.85, "9"), (17.55, "3"), (18.25, "0")]
T_REAL = 19.0
T_HIDE = 21.0
T_REPORT = 22.1
T_TIP = 22.9
T_END = 26.4
COUNTER = 985

def siren(t): return T_REAL + 0.4 <= t < T_END

# ---------------- sets ----------------
def scam_room(c, t):
    c.set_source_rgba(*hexc("#1E2235")); c.rectangle(0, 0, MID, H); c.fill()
    c.set_source_rgba(*hexc("#262B42"))
    for x in range(0, MID, 60): c.rectangle(x, 0, 26, FLOOR); c.fill()
    c.set_source_rgba(*hexc("#14172A")); c.rectangle(0, FLOOR, MID, H - FLOOR); c.fill()
    # wall of sticky notes with "targets"
    for i, (x, y, col) in enumerate(((40, 330, "#FFD23F"), (250, 350, "#FF8FB1"), (60, 460, "#8FE3FF"), (265, 470, "#B8F28F"))):
        c.save(); c.translate(x, y); c.rotate(0.08 * (-1) ** i)
        c.rectangle(-30, -30, 60, 60); c.set_source_rgba(*hexc(col)); c.fill()
        text(c, ["OTP?", "KYC", "PIN?", "$$$"][i], 0, 8, 18, hexc("#222222")); c.restore()
    # monitors glow
    for x in (70, 290):
        rrect(c, x - 55, 830, 110, 80, 6); fill_stroke(c, hexc("#0F1220"), 4)
        g = cairo.LinearGradient(0, 836, 0, 904); g.add_color_stop_rgba(0, 0.2, 0.9, 0.5, 0.9); g.add_color_stop_rgba(1, 0.1, 0.4, 0.3, 0.9)
        rrect(c, x - 48, 836, 96, 66, 4); c.set_source(g); c.fill()
        for j in range(4):
            c.set_source_rgba(0.6, 1, 0.7, 0.8); c.rectangle(x - 40, 846 + j * 14, 30 + 40 * ((j * 7 + int(t * 6)) % 3) / 2, 5); c.fill()

def scam_desk(c, t, s):
    c.set_source_rgba(*hexc("#3A3F55")); rrect(c, 10, DESK_TOP + 20, MID - 20, FLOOR - DESK_TOP - 20, 4); c.fill()
    c.set_source_rgba(0, 0, 0, 1); c.set_line_width(5); rrect(c, 10, DESK_TOP + 20, MID - 20, FLOOR - DESK_TOP - 20, 4); c.stroke()
    rrect(c, 0, DESK_TOP - 4, MID, 28, 6); fill_stroke(c, hexc("#4C5370"), 5)
    for i, x in enumerate((40, 80, 290, 320)):    # pile of burner phones
        c.save(); c.translate(x, DESK_TOP - 8); c.rotate(0.2 * (-1) ** i)
        rrect(c, -14, -24, 28, 24, 4); fill_stroke(c, hexc("#20222A"), 3); c.restore()

def headset(c, s):
    x, hy = s["x"], s["hy"]
    c.set_source_rgba(0.08, 0.08, 0.08, 1); c.set_line_width(9)
    c.arc(x, hy, 96, math.pi * 1.1, math.pi * 1.9); c.stroke()
    rrect(c, x - 104, hy - 10, 20, 44, 8); c.fill()
    c.set_line_width(5); c.move_to(x - 94, hy + 30); c.curve_to(x - 80, hy + 70, x - 40, hy + 70, x - 22, hy + 52); c.stroke()
    c.arc(x - 18, hy + 50, 7, 0, 2 * math.pi); c.fill()

def shades(c, s):
    x, hy = s["x"], s["hy"] - 8
    c.set_source_rgba(0.05, 0.05, 0.05, 1)
    for side in (-1, 1):
        rrect(c, x + 32 * side - 26, hy - 16, 52, 30, 10); c.fill()
    limb(c, [(x - 8, hy - 4), (x + 8, hy - 4)], 5)

def kitchen(c, t):
    c.set_source_rgba(*hexc("#FFE7A8")); c.rectangle(MID, 0, W - MID, H); c.fill()
    c.set_source_rgba(*hexc("#F2D58C")); c.set_line_width(3)
    for y in range(560, COUNTER, 60): c.move_to(MID, y); c.line_to(W, y); c.stroke()
    for x in range(MID, W, 60): c.move_to(x, 560); c.line_to(x, COUNTER); c.stroke()
    # shelf with steel dabbas
    c.set_source_rgba(*hexc("#8A5A3B")); c.rectangle(MID + 20, 500, 320, 14); c.fill()
    for i, x in enumerate((MID + 50, MID + 120, MID + 190, MID + 260)):
        rrect(c, x - 24, 440, 48, 60, 8); fill_stroke(c, hexc("#C9CED6"), 4)
        c.set_source_rgba(*hexc(["#F2C14E", "#E04A3F", "#3E9B4F", "#7B2CBF"][i])); c.rectangle(x - 24, 455, 48, 8); c.fill()
    # counter
    c.set_source_rgba(*hexc("#8A5A3B")); c.rectangle(MID, COUNTER + 24, W - MID, H - COUNTER); c.fill()
    c.set_source_rgba(0, 0, 0, 1); c.set_line_width(5); c.rectangle(MID, COUNTER + 24, W - MID + 10, H); c.stroke()
    c.set_source_rgba(*hexc("#6B4A2E")); c.set_line_width(3)
    for x in (MID + 120, MID + 240): c.move_to(x, COUNTER + 50); c.line_to(x, FLOOR + 60); c.stroke()

def counter_top(c, t):
    rrect(c, MID - 4, COUNTER, W - MID + 10, 28, 6); fill_stroke(c, hexc("#9AA1AD"), 5)
    # stove + tava
    rrect(c, 560, COUNTER - 20, 150, 22, 6); fill_stroke(c, hexc("#2B2B2B"), 4)
    c.set_source_rgba(0.3, 0.6, 1, 0.8 + 0.2 * math.sin(t * 30))
    for i in range(4): c.move_to(590 + 26 * i, COUNTER - 20); c.line_to(596 + 26 * i, COUNTER - 34 - 6 * math.sin(t * 25 + i)); c.line_to(602 + 26 * i, COUNTER - 20); c.fill()
    flip = dosa_flip(t)
    c.save(); c.translate(636, COUNTER - 40); c.scale(1, 0.32)
    c.arc(0, 0, 80, 0, 2 * math.pi); fill_stroke(c, hexc("#1A1A1A"), 10); c.restore()
    if flip is None:
        c.save(); c.translate(636, COUNTER - 46); c.scale(1, 0.28); c.arc(0, 0, 66, 0, 2 * math.pi)
        c.set_source_rgba(*hexc("#E8B04A")); c.fill(); c.restore()
    else:
        fx, fy, rot = flip
        c.save(); c.translate(fx, fy); c.rotate(rot); c.scale(1, 0.35 + 0.65 * abs(math.sin(rot)))
        c.arc(0, 0, 66, 0, 2 * math.pi); fill_stroke(c, hexc("#E8B04A"), 3, hexc("#B07A20")); c.restore()
    if T_EXCUSE + 1.2 <= t < T_HOLD0 + 0.6:      # a bit of drama smoke
        for i in range(4):
            ph = (t * 1.4 + i / 4) % 1
            c.set_source_rgba(0.5, 0.5, 0.5, 0.45 * (1 - ph)); c.arc(620 + 20 * math.sin(i * 2 + t), COUNTER - 70 - 120 * ph, 16 + 24 * ph, 0, 2 * math.pi); c.fill()
    # dosa plate stack (grows during the hold)
    n = int(6 * seg(t, T_HOLD0, T_HOLD1)) + (1 if t > 0.5 else 0)
    n = min(n, 6)
    c.save(); c.translate(420, COUNTER - 4); c.scale(1, 0.3)
    c.arc(0, 0, 58, 0, 2 * math.pi); fill_stroke(c, hexc("#E6E6E6"), 8); c.restore()
    for i in range(n):
        c.save(); c.translate(420, COUNTER - 10 - i * 10); c.scale(1, 0.25)
        c.arc(0, 0, 48, 0, 2 * math.pi); fill_stroke(c, hexc("#E8B04A"), 6, hexc("#B07A20")); c.restore()
    if t < T_EXCUSE + 2.6 or t >= T_DIGITS - 0.3: pass
    else:   # phone lying on the counter, ON HOLD
        rrect(c, 470, COUNTER - 12, 60, 14, 4); fill_stroke(c, hexc("#20222A"), 3)

def dosa_flip(t):
    for t0 in (1.0, 12.3, 13.2, T_REPORT + 1.6):
        if t0 <= t < t0 + 0.7:
            k = seg(t, t0, t0 + 0.7)
            h = 260 if t0 > 20 else 150
            return 636, COUNTER - 46 - h * math.sin(math.pi * k), k * 2 * math.pi
    return None

# ---------------- characters ----------------
def scam_state(t):
    s = wk.person("scam", SC_X, SIT_Y, expr="smirk", look=(10, 0))
    x, hy = SC_X, SIT_Y
    bob = math.sin(t * 20)
    s["hl"], s["hr"] = (x - 40, DESK_TOP - 8 + 4 * bob), (x + 40, DESK_TOP - 8 - 4 * bob)
    if t < T_OTP:
        s["expr"] = "grin" if t > 1.0 else "smirk"
        if 0.9 <= t < 5.1: s["hy"] = hy + 6 * math.sin(t * 9); s["expr"] = "grin" if int(t * 3) % 2 else "angry_smirk"
    elif t < T_EXCUSE:
        s["expr"] = "angry_smirk"; rub = abs(math.sin(t * 16)) * 20
        s["hl"], s["hr"] = (x - 10 - rub, hy + 130), (x + 10 + rub, hy + 130)
    elif t < T_HOLD0:
        s["expr"] = "innocent" if t < 10.4 else "shock"; s["look"] = (14, 0)
    elif t < T_MADAM:
        s["expr"] = "tired"; s["look"] = (0, 8); s["slump"] = 1
        tap = math.sin(t * 18)
        s["hl"], s["hr"] = (x - 40, DESK_TOP - 6), (x + 40, DESK_TOP - 6 - 10 * max(0, tap))
    elif t < T_DIGITS:
        s["expr"] = "angry"; s["steam"] = 1; wk.arms(s, "shake", t)
    elif t < T_REAL:
        s["expr"] = "joy" if t > 16.0 else "grin"; s["look"] = (0, 8)
        w = math.sin(t * 30)
        s["hl"], s["hr"] = (x - 40, DESK_TOP - 8), (x + 30 + 8 * w, DESK_TOP - 20 + 6 * w)       # writing
    elif t < T_HIDE:
        s["expr"] = "shock"; s["twitch"] = 1; s["sweat"] = 1; s["look"] = (0, -6); wk.arms(s, "head", t)
        s["hy"] = hy - 20 * ease(seg(t, T_REAL, T_REAL + 0.15))
    else:
        k = ease(seg(t, T_HIDE, T_HIDE + 0.3))
        s["hy"] = lerp(hy - 20, 962, k); s["expr"] = "worried"; s["sweat"] = 1
        s["x"] = x + 4 * math.sin(t * 50); wk.arms(s, "head", t)
    return s

def amma_state(t):
    s = wk.person("amma", AM_X, STAND_Y, expr="content", look=(14, 6))
    x, hy = AM_X, STAND_Y
    on_phone = (T_RING + 0.5 <= t < T_EXCUSE + 2.6) or (T_DIGITS - 0.3 <= t < T_END)
    spat = (x + 110, COUNTER - 60 + 8 * math.sin(t * 6))
    if t < T_RING + 0.5:
        s["expr"] = "content"; s["hr"] = spat; s["hl"] = (x - 60, hy + 200)
    if on_phone:
        s["phone"] = True; s["hr"] = (x + 78, hy + 15); s["hl"] = spat if t >= T_REPORT else (x - 60, hy + 200)
        s["look"] = (-14, 0)
        if t < T_EXPIRED: s["expr"] = "innocent"
        elif t < T_OTP: s["expr"] = "shock" if t < 5.0 else "worried"; s["sweat"] = 1 if t < T_OTP else 0
        elif t < T_EXCUSE: s["expr"] = "angry_closed"; s["look"] = (14, 0)
        elif t < T_HOLD0: s["expr"] = "angry_smirk"; s["look"] = (-14, -4)
        elif t < T_REAL: s["expr"] = "innocent" if int(t * 2) % 2 else "content"
        elif t < T_REPORT: s["expr"] = "angry_smirk"
        else: s["expr"] = "joy"
    elif t >= T_RING + 0.5:   # on hold: happily cooking, humming
        s["expr"] = "content"; s["look"] = (14, 8); s["hr"] = spat; s["hl"] = (x - 60, hy + 200)
        s["hy"] = hy + 4 * math.sin(t * 8)
        if T_MADAM <= t < T_DIGITS: s["expr"] = "smirk"; s["look"] = (-14, 0)
    if T_REPORT + 1.5 <= t < T_END: s["hr"] = (x + 120, hy - 30); s["phone"] = False; s["expr"] = "joy"
    return s

def spatula(c, s):
    x, y = s["hr"]
    if s.get("phone"): x, y = s["hl"]
    if x < AM_X + 80: return
    c.save(); c.translate(x, y); c.rotate(0.5)
    limb(c, [(0, 0), (0, 60)], 6)
    rrect(c, -18, 58, 36, 22, 4); fill_stroke(c, hexc("#B0B6C0"), 3); c.restore()

# ---------------- overlays ----------------
def notepad(c, t):
    if not (T_DIGITS + 0.9 <= t < T_REAL + 0.15): return
    k = back_out(seg(t, T_DIGITS + 0.9, T_DIGITS + 1.2)) * (1 - seg(t, T_REAL, T_REAL + 0.15))
    c.save(); c.translate(SC_X, 520); c.scale(k, k); c.rotate(-0.04)
    rrect(c, -150, -90, 300, 180, 10); fill_stroke(c, hexc("#FFF8C4"), 5)
    text(c, "OTP:", -120, -40, 28, hexc("#555555"), anchor="l")
    for i, (t0, d) in enumerate(DIGITS):
        if t < t0: continue
        kk = back_out(seg(t, t0, t0 + 0.2))
        c.save(); c.translate(-90 + i * 62, 50); c.scale(kk, kk)
        text(c, d, 0, 0, 72, hexc("#D93A3A" if t >= T_REAL else "#2F6FDB")); c.restore()
    c.restore()

def siren_fx(c, t):
    if not siren(t): return
    ph = int(t * 6) % 2
    c.save(); c.rectangle(0, 0, MID, H); c.clip()
    c.set_source_rgba(*((1, 0.1, 0.1) if ph else (0.1, 0.3, 1)), 0.28); c.paint()
    c.restore()
    # police light on top of the left panel
    c.save(); c.translate(SC_X, 300)
    rrect(c, -50, -20, 100, 40, 12); fill_stroke(c, hexc("#2B2B2B"), 4)
    c.set_source_rgba(*((1, 0.15, 0.15, 1) if ph else (0.4, 0.1, 0.1, 1))); c.arc(-22, 0, 14, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(*((0.15, 0.35, 0.6, 1) if ph else (0.2, 0.5, 1, 1))); c.arc(22, 0, 14, 0, 2 * math.pi); c.fill()
    c.restore()

def tip_card(c, t):
    if not (T_TIP <= t < T_END): return
    k = back_out(seg(t, T_TIP, T_TIP + 0.3))
    c.save(); c.translate(W / 2, 395); c.scale(k, k); c.rotate(-0.015)
    rrect(c, -330, -140, 660, 280, 20); fill_stroke(c, hexc("#FFFFFF"), 6)
    c.save(); rrect(c, -330, -140, 660, 280, 20); c.clip()
    c.set_source_rgba(*hexc("#2FB463")); c.rectangle(-340, -150, 680, 70); c.fill(); c.restore()
    rrect(c, -330, -140, 660, 280, 20); c.set_source_rgba(0, 0, 0, 1); c.set_line_width(6); c.stroke()
    text(c, "SAVE THIS TIP", -20, -97, 32, (1, 1, 1, 1)); draw_emoji(c, "lock", 130, -132, 44)
    text(c, "Banks & RBI NEVER ask for", 0, -28, 32, hexc("#222222"))
    text(c, "your OTP or PIN on a call.", 0, 14, 32, hexc("#D93A3A"))
    text(c, "Fraud? Call 1930 or report at", 0, 68, 26, hexc("#333333"))
    text(c, "cybercrime.gov.in", 0, 106, 30, hexc("#2F6FDB"))
    c.restore()

def story(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    sc, am = scam_state(t), amma_state(t)
    # left panel
    c.save(); c.rectangle(0, 0, MID, H); c.clip()
    shk = 7 * (1 - seg(t, T_REAL, T_REAL + 0.5)) if T_REAL <= t < T_REAL + 0.5 else (5 if T_MADAM <= t < T_MADAM + 0.3 else 0)
    c.translate(shk * math.sin(t * 97), shk * math.cos(t * 83))
    scam_room(c, t)
    c.save(); c.rectangle(0, 0, MID, DESK_TOP + 20); c.clip()
    wk.put(c, sc, t, facing=1)
    if True:
        shades(c, sc); headset(c, sc)
    c.restore()
    scam_desk(c, t, sc)
    if T_HOLD0 <= t < T_MADAM:
        wk.label_tag(c, SC_X, 640, "ON HOLD...", "#FFD23F", 30, rot=-0.06)
        for i in range(3):   # elevator-music notes
            ph = (t * 0.7 + i / 3) % 1
            text(c, "♪", 60 + 110 * i, 760 - 120 * ph, 40, (1, 1, 1, 1 - ph), font="DejaVu Sans")
    c.restore()
    # right panel
    c.save(); c.rectangle(MID, 0, W - MID, H); c.clip()
    z = 1 + (0.18 * ease(seg(t, T_EXCUSE, T_EXCUSE + 0.4)) * (1 - ease(seg(t, T_HOLD0 - 0.3, T_HOLD0))))
    c.translate(AM_X, 760); c.scale(z, z); c.translate(-AM_X, -760)
    kitchen(c, t)
    c.save(); c.rectangle(MID, 0, W - MID, COUNTER + 10); c.clip()
    wk.put(c, am, t); spatula(c, am)
    c.restore()
    counter_top(c, t)
    if T_HOLD0 <= t < T_MADAM:
        for i in range(3):
            ph = (t * 0.8 + i / 3) % 1
            text(c, "♪", AM_X - 120 + 70 * i, 640 - 100 * ph, 36, (0.4, 0.2, 0.6, 1 - ph), font="DejaVu Sans")
    c.restore()
    siren_fx(c, t)
    # divider
    c.set_source_rgba(1, 1, 1, 1); c.rectangle(MID - 4, 0, 8, H); c.fill()
    c.set_source_rgba(0, 0, 0, 1); c.set_line_width(3); c.move_to(MID - 5, 0); c.line_to(MID - 5, H); c.move_to(MID + 5, 0); c.line_to(MID + 5, H); c.stroke()
    wk.label_tag(c, SC_X, 1235, "“BANK OFFICER”", "#D93A3A", 24, (1, 1, 1, 1), -0.03)
    wk.label_tag(c, AM_X + 10, 1235, "AMMA", "#7B2CBF", 24, (1, 1, 1, 1), 0.03)
    if T_RING <= t < T_RING + 0.9:
        wk.label_tag(c, AM_X, 560 - 8 * math.sin(t * 30), "Unknown number", "#20222A", 24, (1, 1, 1, 1), 0.05 * math.sin(t * 40))
    # bubbles
    bubble(c, t, 0.9, 5.1, SC_X, 500, ["Hello madam!", "Calling from your BANK.", "Your KYC is EXPIRED!"], (0, 140), size=24)
    bubble(c, t, 5.2, 6.55, AM_X + 10, 500, ["Ayyo!", "What to do?"], (0, 120), emo="scream", size=28)
    bubble(c, t, T_OTP, T_EXCUSE, SC_X, 520, ["Just tell me", "the OTP. Quickly!"], (0, 130), emo="money", size=24)
    bubble(c, t, T_EXCUSE, T_HOLD0, AM_X + 5, 470, ["OTP? Okay...", "one minute, my", "dosa is burning!"], (0, 150), size=26)
    bubble(c, t, T_MADAM, T_DIGITS, SC_X, 560, ["Madam?!", "Hello?!"], (0, 120), emo="angry", size=28)
    bubble(c, t, T_DIGITS, T_REAL, AM_X + 10, 500, ["Sorry! OTP is...", "1... 9... 3... 0"], (0, 120), emo="innocent" if False else "smile", size=26)
    notepad(c, t)
    if 1.8 <= t < 5.1:
        wk.label_tag(c, SC_X, 760 - 10 * abs(math.sin(t * 6)), "100% REAL BANK", "#FFD23F", 22, rot=0.06 * math.sin(t * 5))
    wk.stamp(c, t, T_EXPIRED, 5.15, "KYC EXPIRED?!", "#D93A3A", 820, 40, 0.06)
    bubble(c, t, T_REAL + 0.2, T_HIDE + 0.9, SC_X, 560, ["1930?! That's the", "CYBER CRIME", "helpline!"], (0, 140), emo="scream", size=24, color=hexc("#FFE1E1"))
    bubble(c, t, T_REPORT, T_TIP + 0.1, AM_X, 600, ["Banks never ask", "for OTP. I already", "REPORTED you!"], (0, 130), emo="muscle", size=24)
    wk.stamp(c, t, T_REAL, T_REAL + 1.3, "1930?!", "#D93A3A", 360, 80, -0.07, emo="sos")
    wk.burst(c, t, T_REAL, SC_X, 560, "#FF5A3D", 12, 90, 300, 0.5)
    wk.stamp(c, t, T_HIDE, T_TIP, "REPORTED", "#2FB463", 790, 56, 0.05, emo="check")
    tip_card(c, t)
    wk.emo_pop(c, t, T_OTP + 0.4, T_EXCUSE, "money_fly", SC_X + 110, 760, 70)
    wk.emo_pop(c, t, 9.6, T_HOLD0, "smile", AM_X + 120, 590, 60)
    banner(c, t, "15 MINUTES LATER", "hourglass", hexc("#3B6FD8"), T_HOLD0, T_MADAM)
    wk.series(c, "Smart life #1", "#2FB463")
    wk.end_card(c, t, T_END, "Never share your OTP.", "Not even with “the bank”", "#5BC0F8", "lock", "Send this to your amma")
    wk.caption(c, "POV: Scammer calls Amma for OTP", "phone", 28)
    return surf

if __name__ == "__main__":
    wk.run(story, DUR, CO_SRC, "20 MINUTES EARLIER", "ot", "20261209-smart1-otp-scam-amma.mp4", "audio_otp_amma.wav")
