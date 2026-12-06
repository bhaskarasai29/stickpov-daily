"""Shared kit for the weekly reels (Dec 7-13 batch onward): cast styles, arm poses, walking,
phone chat / call cards, stamps, caption + series pill, follow-worthy end card, cold open
(flash-forward + rewind), and a render/mux runner.  Old reels don't import this file."""
import cairo, math, sys, subprocess, os
from render import (W, H, FPS, FLOOR, SIT_Y, STAND_Y, clamp, lerp, seg, ease, ease_out, back_out, hexc, mixc,
                    draw_emoji, rrect, fill_stroke, text, text_width, limb, draw_char)
from render2 import bubble, banner

CO = 1.4                        # cold-open length (s)
REELS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "reels")

# ---------------- cast ----------------
STYLE = {
    "hero":  dict(),
    "kid":   dict(tie="#D62828"),
    "amma":  dict(body="#E0407B", saree="#7B2CBF", tie=None, hair="bun", bindi=True),
    "mgr":   dict(body="#4A4F5C", tie="#D93A3A", bald=True, glasses=True, mustache=True),
    "dad":   dict(body="#F3EBDD", tie=None, kurta=True, bald=True, side_hair="#555555", mustache=True, glasses=True),
    "uncle": dict(body="#F3EBDD", tie=None, kurta=True, bald=True, side_hair="#9A9A9A", mustache=True,
                  mustache_color="#6E6E6E", belly=0.3),
    "rahul": dict(body="#F28C28", tie=None, cap=True),
    "gf":    dict(body="#FF6FA5", tie=None, hair="ponytail"),
    "col":   dict(body="#2BA3A3", tie=None, hair="bun"),
    "clerk": dict(body="#7FA7D9", tie="#2B2B2B", glasses=True),
    "scam":  dict(body="#2B2B33", tie=None, cap=True, cap_color="#111111"),
    "aunty": dict(body="#2FB463", saree="#F2C14E", tie=None, hair="bun", bindi=True, belly=0.25),
    "aunty2": dict(body="#FF9F1C", saree="#D62828", tie=None, hair="bun", bindi=True),
}

def person(who, x, hy=STAND_Y, expr="smirk", look=(0, 0), legs="stand", **kw):
    s = dict(x=float(x), hy=float(hy), legs=legs, phase=0.0, bag=False, phone=False, expr=expr, look=look,
             tears=0.0, sweat=0.0, twitch=0.0, slump=0.0, steam=0.0, who=who)
    s.update(STYLE[who]); s.update(kw)
    if hy >= SIT_Y - 1 and legs == "stand": s["legs"] = "hidden"
    arms(s, "down")
    return s

def walk(s, x0, x1, t0, t1, t, speed=12, bounce=10):
    """walk from x0 to x1 during [t0,t1]; before t0 stand at x0, after t1 at x1."""
    k = seg(t, t0, t1)
    s["x"] = lerp(x0, x1, ease(k) if abs(x1 - x0) < 200 else k)
    if t0 <= t < t1:
        s["legs"] = "walk"; s["phase"] = (t - t0) * speed
        s["hy"] -= abs(math.sin(s["phase"])) * bounce
        arms(s, "swing")
    return s

def arms(s, pose, t=0.0, k=1.0):
    """set hand targets (hl, hr) for a named pose; k blends from 'down'."""
    x, hy = s["x"], s["hy"]
    down = ((x - 62, hy + 205), (x + 62, hy + 205))
    ph = s.get("phase", 0.0)
    P = {
        "down": down,
        "swing": ((x - 60 - 20 * math.sin(ph), hy + 232), (x + 60 + 20 * math.sin(ph), hy + 232)),
        "hips": ((x - 75, hy + 165), (x + 75, hy + 165)),
        "up": ((x - 110 + 10 * math.sin(t * 16), hy - 50 + 14 * math.sin(t * 16)), (x + 110 - 10 * math.sin(t * 16), hy - 50 + 14 * math.cos(t * 16))),
        "point_r": ((x - 62, hy + 205), (x + 150, hy + 40)),
        "point_l": ((x - 150, hy + 40), (x + 62, hy + 205)),
        "phone": ((x - 62, hy + 205), (x + 70, hy + 20)),
        "read": ((x - 40, hy + 130), (x + 50, hy + 110)),
        "face": ((x - 40, hy + 20), (x + 40, hy + 20)),
        "head": ((x - 70, hy - 70), (x + 70, hy - 70)),
        "shrug": ((x - 120, hy + 90), (x + 120, hy + 90)),
        "cross": ((x + 40, hy + 140), (x - 40, hy + 140)),
        "clap": ((x - 8 - abs(math.sin(t * 14)) * 30, hy + 120), (x + 8 + abs(math.sin(t * 14)) * 30, hy + 120)),
        "wave_r": ((x - 62, hy + 205), (x + 110 + 18 * math.sin(t * 14), hy - 40 + 10 * math.sin(t * 28))),
        "shake": ((x - 110 + 20 * math.sin(t * 30), hy + 30), (x + 110 + 20 * math.sin(t * 30), hy + 30)),
        "hold": ((x - 50, hy + 140), (x + 50, hy + 140)),
        "beg": ((x - 30, hy + 120), (x + 30, hy + 118)),
    }
    hl, hr = P[pose]
    if k < 1:
        hl = (lerp(down[0][0], hl[0], k), lerp(down[0][1], hl[1], k)); hr = (lerp(down[1][0], hr[0], k), lerp(down[1][1], hr[1], k))
    s["hl"], s["hr"] = hl, hr
    return s

def draw_cap(c, s, facing=-1):
    hx, hy = s["x"], s["hy"]
    col = s.get("cap_color", "#D62828")
    c.save(); c.arc(hx, hy, 88, math.pi + 0.35, -0.35); c.close_path(); fill_stroke(c, hexc(col), 5); c.restore()
    rrect(c, hx - facing * 60 - 38, hy - 52, 76, 16, 8); fill_stroke(c, mixc(hexc(col), (0, 0, 0, 1), 0.25), 4)
    c.set_source_rgba(1, 1, 1, 1); c.arc(hx, hy - 86, 6, 0, 2 * math.pi); c.fill()

def put(c, s, t, facing=None):
    if s is None: return
    sc = s.get("scale", 1.0)
    if sc != 1.0:   # smaller characters (kids): scale around the feet
        c.save(); c.translate(s["x"], FLOOR); c.scale(sc, sc); c.translate(-s["x"], -FLOOR)
    draw_char(c, s, t)
    if s.get("cap"): draw_cap(c, s, facing if facing is not None else (-1 if s["look"][0] < 0 else 1))
    if s.get("zzz"): zzz(c, t, s["x"] + 60, s["hy"] - 90)
    if sc != 1.0: c.restore()

def zzz(c, t, x, y):
    for i in range(3):
        ph = (t * 0.8 + i / 3) % 1
        text(c, "Z", x + 50 * ph + 8 * i, y - 80 * ph, 26 + 16 * ph, (0.2, 0.3, 0.7, 1 - ph))

# ---------------- overlays ----------------
def caption(c, label, emo, size=30):
    tw = text_width(c, label, size)
    bw = tw + 84
    rrect(c, W / 2 - bw / 2, 80, bw, 84, 18); c.set_source_rgba(1, 1, 1, 1); c.fill()
    text(c, label, W / 2 - 22, 80 + 42 + size * 0.36, size, (0, 0, 0, 1))
    draw_emoji(c, emo, W / 2 + tw / 2 - 4, 102, 40)

def series(c, label, color="#7B2CBF"):
    """small series pill (top-left, above the caption) so people know it's a recurring show"""
    size = 20
    w = text_width(c, label, size) + 30
    c.save(); c.translate(20, 30); c.rotate(-0.02)
    rrect(c, 0, 0, w, 38, 19); fill_stroke(c, hexc(color), 3, (1, 1, 1, 1))
    text(c, label, 15, 26, size, (1, 1, 1, 1), anchor="l")
    c.restore()

def stamp(c, t, t0, t1, label, color="#D93A3A", y=640, size=64, rot=-0.08, tcol=(1, 1, 1, 1), emo=None):
    """big punch stamp that slams in"""
    if not (t0 <= t < t1): return
    k = seg(t, t0, t0 + 0.18)
    sc = lerp(2.4, 1.0, ease_out(k)) * (1 - 0.25 * seg(t, t1 - 0.12, t1))
    a = clamp(k * 3) * (1 - seg(t, t1 - 0.12, t1))
    c.save(); c.translate(W / 2, y); c.rotate(rot); c.scale(sc, sc)
    tw = text_width(c, label, size) + (70 if emo else 0)
    c.push_group()
    rrect(c, -tw / 2 - 30, -size * 0.75 - 18, tw + 60, size * 1.5 + 18, 18); fill_stroke(c, hexc(color), 7)
    text(c, label, -35 if emo else 0, size * 0.36, size, tcol)
    if emo: draw_emoji(c, emo, tw / 2 - 62, -34, 68)
    c.pop_group_to_source(); c.paint_with_alpha(a)
    c.restore()

def flash(c, t, t0, color=(1, 1, 1), d=0.18, a=0.8):
    if t0 <= t < t0 + d:
        c.set_source_rgba(*color[:3], a * (1 - seg(t, t0, t0 + d))); c.paint()

def burst(c, t, t0, x, y, color="#FFD23F", n=12, r0=40, r1=170, d=0.45):
    """comic action lines around a point"""
    if not (t0 <= t < t0 + d): return
    k = ease_out(seg(t, t0, t0 + d))
    c.set_source_rgba(*hexc(color, 1 - k)); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        a = i * 2 * math.pi / n
        c.move_to(x + math.cos(a) * lerp(r0, r1 * 0.7, k), y + math.sin(a) * lerp(r0, r1 * 0.7, k))
        c.line_to(x + math.cos(a) * lerp(r0 + 30, r1, k), y + math.sin(a) * lerp(r0 + 30, r1, k)); c.stroke()

def hearts_rain(c, t, t0, t1, emo="heart", n=10):
    if not (t0 <= t < t1): return
    for i in range(n):
        ph = ((t - t0) * 0.5 + i / n) % 1
        x = 60 + (i * 137) % 600; y = 1250 - ph * 1100
        draw_emoji(c, emo, x + 20 * math.sin(t * 3 + i), y, 50 + 10 * (i % 3))

def emo_pop(c, t, t0, t1, emo, x, y, size=80):
    if not (t0 <= t < t1): return
    k = back_out(seg(t, t0, t0 + 0.25)) * (1 - seg(t, t1 - 0.12, t1))
    if k < 0.02: return
    c.save(); c.translate(x, y + 6 * math.sin(t * 6)); c.scale(k, k)
    draw_emoji(c, emo, -size / 2, -size / 2, size); c.restore()

def label_tag(c, x, y, label, color="#FFD23F", size=24, tcol=(0, 0, 0, 1), rot=0.0, a=1.0):
    w = text_width(c, label, size) + 28
    c.save(); c.translate(x, y); c.rotate(rot)
    c.push_group()
    rrect(c, -w / 2, -size * 0.8, w, size * 1.6, 10); fill_stroke(c, hexc(color), 4)
    text(c, label, 0, size * 0.35, size, tcol)
    c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()

# ---------------- phone UIs ----------------
def phone_frame(c, cx, cy, w, h, title, sub=None, head="#128C7E"):
    rrect(c, cx - w / 2, cy - h / 2, w, h, 36); fill_stroke(c, hexc("#15161B"), 6)
    rrect(c, cx - w / 2 + 12, cy - h / 2 + 12, w - 24, h - 24, 26); c.set_source_rgba(*hexc("#ECE5DD")); c.fill()
    c.save(); rrect(c, cx - w / 2 + 12, cy - h / 2 + 12, w - 24, h - 24, 26); c.clip()
    c.set_source_rgba(*hexc(head)); c.rectangle(cx - w / 2, cy - h / 2, w, 96); c.fill()
    c.restore()
    text(c, title, cx - w / 2 + 40, cy - h / 2 + 58, 26, (1, 1, 1, 1), anchor="l")
    if sub: text(c, sub, cx - w / 2 + 40, cy - h / 2 + 84, 17, (1, 1, 1, 0.85), anchor="l", weight=cairo.FONT_WEIGHT_NORMAL)

def chat(c, t, t0, t1, title, msgs, sub=None, cx=W / 2, cy=700, w=560, h=720, head="#128C7E", scale_in=True):
    """WhatsApp-style chat card. msgs: list of (time, sender or None, text, side 'l'/'r', emo or None)."""
    if not (t0 <= t < t1): return
    k = back_out(seg(t, t0, t0 + 0.3)) if scale_in else 1.0
    k *= 1 - seg(t, t1 - 0.15, t1)
    if k < 0.02: return
    c.save(); c.translate(cx, cy); c.scale(k, k); c.translate(-cx, -cy)
    phone_frame(c, cx, cy, w, h, title, sub, head)
    shown = [m for m in msgs if t >= m[0]]
    y_bottom = cy + h / 2 - 40
    # layout from the bottom up (newest at the bottom)
    rows = []
    for m in shown:
        tm, sender, body, side, emo = m
        size = 24
        bw = min(w - 120, text_width(c, body, size) + 40 + (44 if emo else 0))
        bh = 52 + (26 if sender else 0)
        rows.append((tm, sender, body, side, emo, bw, bh))
    y = y_bottom
    c.save(); rrect(c, cx - w / 2 + 12, cy - h / 2 + 108, w - 24, h - 120, 10); c.clip()
    for tm, sender, body, side, emo, bw, bh in reversed(rows):
        kk = back_out(seg(t, tm, tm + 0.22))
        y -= bh + 12
        x = cx - w / 2 + 34 if side == "l" else cx + w / 2 - 34 - bw
        c.save(); c.translate(x + bw / 2, y + bh / 2); c.scale(kk, kk)
        rrect(c, -bw / 2, -bh / 2, bw, bh, 14); fill_stroke(c, hexc("#FFFFFF" if side == "l" else "#DCF8C6"), 3, hexc("#B7B7B7"))
        ty = -bh / 2 + 36
        if sender:
            text(c, sender, -bw / 2 + 18, ty - 6, 18, hexc("#E04A3F" if hash(sender) % 2 else "#3B6FD8"), anchor="l"); ty += 26
        text(c, body, -bw / 2 + 18, ty, 24, (0, 0, 0, 1), anchor="l")
        if emo: draw_emoji(c, emo, bw / 2 - 50, ty - 28, 36)
        c.restore()
    c.restore()
    c.restore()

def call_card(c, t, t0, t1, name, sub="calling...", avatar=None, cx=W / 2, cy=640, color=("#3A2D5C", "#1E2747"), shake=True):
    if not (t0 <= t < t1): return
    k = back_out(seg(t, t0, t0 + 0.3)) * (1 - seg(t, t1 - 0.15, t1))
    if k < 0.02: return
    c.save(); c.translate(cx, cy)
    if shake: c.rotate(0.04 * math.sin(t * 40))
    c.scale(k, k)
    rrect(c, -130, -200, 260, 400, 32); fill_stroke(c, hexc("#15161B"), 6)
    g = cairo.LinearGradient(0, -185, 0, 185)
    g.add_color_stop_rgba(0, *hexc(color[0])); g.add_color_stop_rgba(1, *hexc(color[1]))
    rrect(c, -118, -186, 236, 372, 24); c.set_source(g); c.fill()
    c.arc(0, -95, 50, 0, 2 * math.pi); fill_stroke(c, hexc("#CFCFCF"), 4)
    if avatar: draw_emoji(c, avatar, -36, -131, 72)
    text(c, name, 0, 2, 30, (1, 1, 1, 1))
    text(c, sub, 0, 36, 19, hexc("#B9C0D8"), weight=cairo.FONT_WEIGHT_NORMAL)
    for bx, colr, rot in ((-55, "#E5484D", 2.36), (55, "#30C46B", 0)):
        pulse = 1 + (0.08 * math.sin(t * 12) if bx > 0 else 0)
        c.save(); c.translate(bx, 130); c.scale(pulse, pulse)
        c.arc(0, 0, 30, 0, 2 * math.pi); c.set_source_rgba(*hexc(colr)); c.fill()
        c.rotate(rot); c.set_source_rgba(1, 1, 1, 1); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.arc(0, 0, 12, math.pi * 0.75, math.pi * 1.75); c.stroke(); c.restore()
    c.restore()

# ---------------- end card ----------------
def end_card(c, t, T_END, l1, l2, col2, emo, cta, cta_emo="point", bg=((0.06, 0.04, 0.16), (0.03, 0.06, 0.14))):
    if t < T_END: return
    a = ease(seg(t, T_END, T_END + 0.35))
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *bg[0], 0.9 * a); g.add_color_stop_rgba(1, *bg[1], 0.9 * a)
    c.set_source(g); c.paint()
    k = back_out(seg(t, T_END + 0.1, T_END + 0.45))
    if k > 0.02:
        c.save(); c.translate(W / 2, 440); c.scale(k, k)
        s1 = 52 if text_width(c, l1, 52) < 640 else 44
        s2 = 56 if text_width(c, l2, 56) < 640 else 46
        text(c, l1, 0, -10, s1, (1, 1, 1, 1))
        text(c, l2, 0, 64, s2, hexc(col2))
        c.restore()
    k1 = back_out(seg(t, T_END + 0.4, T_END + 0.75))
    if k1 > 0.02:
        c.save(); c.translate(W / 2, 630 + 8 * math.sin(t * 4)); c.scale(k1, k1)
        draw_emoji(c, emo, -48, -50, 96); c.restore()
    k3 = back_out(seg(t, T_END + 0.9, T_END + 1.25))
    if k3 > 0.02:
        c.save(); c.translate(W / 2, 790); c.scale(k3, k3); c.rotate(-0.03)
        w = text_width(c, cta, 32) + 90
        rrect(c, -w / 2, -38, w, 76, 16); fill_stroke(c, hexc("#FFD23F"), 5)
        text(c, cta, -22, 12, 32, (0, 0, 0, 1))
        draw_emoji(c, cta_emo, w / 2 - 62, -26, 48); c.restore()
    k4 = seg(t, T_END + 1.4, T_END + 1.8)
    if k4 > 0:
        pulse = 1 + 0.04 * math.sin(t * 8)
        c.save(); c.translate(W / 2, 925); c.scale(pulse, pulse)
        text(c, "Follow @stickpov.daily", 0, 0, 32, (1, 1, 1, k4)); c.restore()
        text(c, "New reel every day: comedy + tech made simple", W / 2, 975, 20, (1, 1, 1, 0.8 * k4), weight=cairo.FONT_WEIGHT_NORMAL)

# ---------------- cold open + runner ----------------
def rewind_overlay(c, t, label):
    """story time t (0..): VHS rewind flash for the first 0.25 s, then an 'EARLIER' tag."""
    if t < 0.25:
        a = 1 - t / 0.25
        c.set_source_rgba(1, 1, 1, 0.55 * a); c.paint()
        for i in range(14):
            y = (i * 97 + t * 4000) % H
            c.set_source_rgba(0, 0, 0, 0.25 * a); c.rectangle(0, y, W, 6); c.fill()
    if t < 1.3:
        k = back_out(seg(t, 0.05, 0.3)) * (1 - seg(t, 1.15, 1.3))
        if k > 0.02:
            c.save(); c.translate(W / 2, 250); c.scale(k, k); c.rotate(-0.03)
            tw = text_width(c, label, 32) + 70
            rrect(c, -tw / 2, -34, tw, 68, 14); fill_stroke(c, hexc("#111111"), 4, hexc("#FFD23F"))
            text(c, "<< " + label, 0, 11, 32, hexc("#FFD23F"))
            c.restore()

def cold_tag(c, t):
    """during the cold open: pulsing 'WAIT FOR IT' sticker at the bottom"""
    k = back_out(seg(t, 0.05, 0.3))
    c.save(); c.translate(W / 2, 1150); c.scale(k * (1 + 0.05 * math.sin(t * 14)), k); c.rotate(0.03)
    w = text_width(c, "HOW DID WE GET HERE?", 30) + 60
    rrect(c, -w / 2, -32, w, 64, 14); fill_stroke(c, hexc("#D93A3A"), 4, (1, 1, 1, 1))
    text(c, "HOW DID WE GET HERE?", 0, 11, 30, (1, 1, 1, 1))
    c.restore()

def make_frame(story_frame, co_src, earlier):
    def frame(t):
        if t < CO:
            surf = story_frame(co_src + t)
            c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
            cold_tag(c, t)
            if t > CO - 0.12:
                c.set_source_rgba(1, 1, 1, seg(t, CO - 0.12, CO) * 0.6); c.paint()
            return surf
        ts = t - CO
        surf = story_frame(ts)
        c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
        rewind_overlay(c, ts, earlier)
        return surf
    return frame

def run(story_frame, story_dur, co_src, earlier, tag, out_name, audio_wav, wm=(267, 166)):
    frame = make_frame(story_frame, co_src, earlier)
    total = CO + story_dur
    if len(sys.argv) > 1 and sys.argv[1] == "stills":       # times on the FINAL timeline
        for tt in map(float, sys.argv[2:]):
            frame(tt).write_to_png(f"{tag}_{tt:05.2f}.png")
        return
    if len(sys.argv) > 1 and sys.argv[1] == "sstills":      # times on the STORY timeline
        for tt in map(float, sys.argv[2:]):
            story_frame(tt).write_to_png(f"{tag}_s{tt:05.2f}.png")
        return
    tmp = f"{tag}_tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(int(round(total * FPS))):
        p.stdin.write(bytes(frame(i / FPS).get_data()))
    p.stdin.close(); assert p.wait() == 0
    out = os.path.join(REELS, out_name)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", tmp, "-i", audio_wav, "-i", "watermark.png", "-filter_complex",
                    f"[0:v][2:v]overlay={wm[0]}:{wm[1]}", "-map", "1:a", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    os.remove(tmp)
    print("wrote", out, f"{total:.1f}s")
