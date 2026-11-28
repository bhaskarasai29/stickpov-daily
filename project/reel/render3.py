import cairo, math, sys, subprocess, random
from render import (W, H, FPS, FLOOR, STAND_Y, clamp, lerp, seg, ease, back_out, hexc,
                    draw_emoji, rrect, fill_stroke, text, text_width, limb, draw_char)
from render2 import bubble

DUR = 19.0
T_HIT = 8.5
T_END = 16.2

def star(c, x, y, r, rot=0):
    c.move_to(x + r * math.cos(rot - math.pi / 2), y + r * math.sin(rot - math.pi / 2))
    for i in range(1, 10):
        rr = r if i % 2 == 0 else r * 0.45
        a = rot - math.pi / 2 + i * math.pi / 5
        c.line_to(x + rr * math.cos(a), y + rr * math.sin(a))
    c.close_path()

def curtain(c, x0, w, flip):
    g = cairo.LinearGradient(x0, 0, x0 + w, 0)
    folds = 4
    for i in range(folds * 2 + 1):
        k = i / (folds * 2)
        col = hexc("#C0182B") if i % 2 == 0 else hexc("#7E0D1B")
        g.add_color_stop_rgba(k, *col)
    c.set_source(g)
    c.move_to(x0, 0); c.line_to(x0 + w, 0)
    if flip:
        c.curve_to(x0 + w * 0.2, 600, x0 + w * 0.1, 900, x0 + 10, 1100)
        c.line_to(x0, 1100)
    else:
        c.line_to(x0 + w, 1100)
        c.curve_to(x0 + w * 0.9, 900, x0 + w * 0.8, 600, x0, 0)
    c.close_path(); c.fill()

def draw_stage(c, t, spot_x):
    g = cairo.LinearGradient(0, 0, 0, 1000)
    g.add_color_stop_rgba(0, *hexc("#3A0A14")); g.add_color_stop_rgba(1, *hexc("#5A0F1E"))
    c.set_source(g); c.rectangle(0, 0, W, 1000); c.fill()
    for i in range(0, W, 60):
        c.set_source_rgba(0, 0, 0, 0.18); c.rectangle(i, 0, 26, 1000); c.fill()
    # floor
    g = cairo.LinearGradient(0, 1000, 0, H)
    g.add_color_stop_rgba(0, *hexc("#6B4226")); g.add_color_stop_rgba(1, *hexc("#3E2414"))
    c.set_source(g); c.rectangle(0, 1000, W, H - 1000); c.fill()
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(2)
    for i in range(-6, 14):
        c.move_to(W / 2 + i * 40, 1000); c.line_to(W / 2 + i * 120 - 0, H); c.stroke()
    c.set_source_rgba(*hexc("#2A160B")); c.rectangle(0, 1196, W, H - 1196); c.fill()
    c.set_source_rgba(*hexc("#D9A441")); c.rectangle(0, 1192, W, 6); c.fill()
    # spotlight
    c.save()
    g = cairo.LinearGradient(0, 0, 0, 1180)
    g.add_color_stop_rgba(0, 1, 0.97, 0.8, 0.05); g.add_color_stop_rgba(1, 1, 0.97, 0.8, 0.22)
    c.move_to(spot_x - 40, 0); c.line_to(spot_x + 40, 0); c.line_to(spot_x + 190, 1180); c.line_to(spot_x - 190, 1180); c.close_path()
    c.set_source(g); c.fill()
    c.translate(spot_x, 1180); c.scale(1, 0.22)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 220)
    g.add_color_stop_rgba(0, 1, 0.95, 0.75, 0.55); g.add_color_stop_rgba(1, 1, 0.95, 0.75, 0)
    c.set_source(g); c.arc(0, 0, 220, 0, 2 * math.pi); c.fill()
    c.restore()
    curtain(c, 0, 130, False)
    curtain(c, W - 130, 130, True)
    # valance
    c.set_source_rgba(*hexc("#A8122A"))
    c.move_to(0, 0); c.line_to(W, 0); c.line_to(W, 200)
    for i in range(8, -1, -1):
        x = i * 90
        c.curve_to(x + 70, 250, x + 20, 250, x, 200)
    c.close_path(); c.fill()
    c.set_source_rgba(*hexc("#E2B13C")); c.set_line_width(6)
    c.move_to(0, 196)
    for i in range(8):
        x = i * 90
        c.curve_to(x + 20, 246, x + 70, 246, x + 90, 196)
    c.stroke()

def draw_mic(c, t, tap):
    mx = 450
    limb(c, [(mx - 40, 1180), (mx, 1150), (mx + 40, 1180)], 6)
    limb(c, [(mx, 1150), (mx, 800)], 6)
    limb(c, [(mx, 800), (mx - 40, 760)], 6)
    c.save(); c.translate(mx - 48, 752); c.rotate(-0.8 + 0.05 * tap)
    rrect(c, -14, -26, 28, 46, 12); fill_stroke(c, hexc("#2B2B2B"), 4)
    c.set_source_rgba(0.6, 0.6, 0.6, 1)
    for yy in (-16, -8, 0):
        c.move_to(-10, yy); c.line_to(10, yy); c.set_line_width(2); c.stroke()
    c.restore()

def chappal_pos(t):
    if t < 8.0 or t > 10.5: return None
    if t < T_HIT:
        k = seg(t, 8.0, T_HIT)
        x = lerp(780, 350, k); y = lerp(420, 600, k) - 120 * math.sin(k * math.pi)
        return x, y, k * 14
    k = seg(t, T_HIT, 10.5)
    x = 350 + 260 * k; y = 600 - 300 * k + 900 * k * k
    return x, y, 14 + k * 10

def draw_chappal(c, t):
    p = chappal_pos(t)
    if not p: return
    x, y, rot = p
    c.save(); c.translate(x, y); c.rotate(rot)
    c.save(); c.scale(1, 0.45); c.arc(0, 0, 50, 0, 2 * math.pi); c.restore()
    fill_stroke(c, hexc("#8B4A2B"), 5)
    c.set_source_rgba(*hexc("#2F6FDB")); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(-26, -14); c.line_to(-6, 0); c.line_to(-26, 14); c.stroke()
    c.restore()
    if T_HIT - 0.4 < t < T_HIT:
        for i in range(3):
            c.set_source_rgba(1, 1, 1, 0.6); c.set_line_width(4)
            c.move_to(x + 40 + i * 18, y - 20 + i * 14); c.line_to(x + 90 + i * 18, y - 40 + i * 14); c.stroke()

def follow_btn_pos(t):
    if t < 12.5 or t >= T_END: return None
    if t < 14.3: return 560, 760, back_out(seg(t, 12.5, 12.8))
    k = ease(seg(t, 14.3, 14.55))
    return lerp(560, 150, k), lerp(760, 560, k), 1

def draw_follow(c, x, y, sc, label="Follow", w=230, hgt=78, size=36):
    if sc < 0.02: return
    c.save(); c.translate(x, y); c.scale(sc, sc)
    rrect(c, -w / 2, -hgt / 2, w, hgt, 18); fill_stroke(c, hexc("#0095F6"), 5, hexc("#0A3D66"))
    text(c, label, 0, 13, size, (1, 1, 1, 1))
    c.restore()

def state(t):
    s = dict(x=-120.0, hy=STAND_Y, legs="walk", phase=0.0, bag=False, phone=False,
             expr="smirk", look=(4, 0), tears=0.0, sweat=0.0, twitch=0.0, slump=0.0)
    if t < 1.5:
        k = seg(t, 0.0, 1.5)
        s["x"] = lerp(-120, 330, k); s["phase"] = t * 11
        s["hy"] = STAND_Y - abs(math.sin(s["phase"])) * 10
        x, hy = s["x"], s["hy"]
        hl = (x - 60 - 18 * math.sin(s["phase"]), hy + 235); hr = (x + 60 + 18 * math.sin(s["phase"]), hy + 235)
        s["expr"] = "smirk"; s["look"] = (6, 0)
        s["hl"], s["hr"] = hl, hr
        return s
    x = 330; s["x"] = x; s["legs"] = "stand"; hy = STAND_Y
    hl = (x - 60, hy + 235); hr = (x + 60, hy + 235)
    if t < 2.4:
        k = ease(seg(t, 1.5, 1.8)); tap = math.sin(t * 30) * (t > 1.8)
        hr = (lerp(x + 60, 395, k), lerp(hy + 235, 752 + 8 * tap, k))
        s["expr"] = "innocent"; s["look"] = (10, 2)
    elif t < 3.1:
        s["expr"] = "flinch"
        hl = (x - 70, hy - 20); hr = (x + 70, hy - 20)
    elif t < 5.7:
        k = ease(seg(t, 3.1, 3.4))
        hl = (lerp(x - 70, x - 170, k), lerp(hy - 20, hy - 60, k)); hr = (lerp(x + 70, x + 170, k), lerp(hy - 20, hy - 60, k))
        s["expr"] = "grin" if t < 4.2 else "joy"; s["look"] = (0, 0)
    elif t < T_HIT:
        hr = (x + 120, hy + 40 + 6 * math.sin(t * 8)); hl = (x - 60, hy + 200)
        s["expr"] = "grin"; s["look"] = (-6, -8) if t < 7.6 else (14, -4)
        if t > 8.15: s["expr"] = "shock"
    elif t < 10.1:
        sw = math.sin(t * 6)
        s["x"] = x + 14 * sw; x = s["x"]
        hl = (x - 75, hy + 180 + 20 * sw); hr = (x + 75, hy + 180 - 20 * sw)
        s["expr"] = "dizzy"
    elif t < 12.4:
        hl = (x - 60, hy + 200); hr = (x + 70, hy + 30)
        s["expr"] = "smirk"; s["look"] = (10, -6)
        if t > 11.3: s["expr"] = "grin"
    elif t < 13.0:
        hr = (x + 130, hy + 20); hl = (x - 60, hy + 200)
        s["expr"] = "grin"; s["look"] = (14, 4)
    elif t < 14.3:
        k = seg(t, 13.0, 13.8)
        s["x"] = lerp(330, 420, ease(k)); x = s["x"]
        if t < 13.8:
            s["legs"] = "walk"; s["phase"] = (t - 13.0) * 11
            s["hy"] = STAND_Y - abs(math.sin(s["phase"])) * 8
        hy = s["hy"]
        kk = ease(seg(t, 13.7, 14.15))
        hr = (lerp(x + 60, 520, kk), lerp(hy + 235, 765, kk)); hl = (x - 60, hy + 220)
        s["expr"] = "smirk"; s["look"] = (14, 4)
    else:
        s["x"] = 420; x = 420; hy = STAND_Y
        if t < 15.1:
            hr = (520, 765); hl = (x - 60, hy + 220)
            s["expr"] = "shock"; s["look"] = (-14, -6)
        else:
            k = ease(seg(t, 15.1, 15.4))
            hr = (lerp(520, x + 60, k), lerp(765, hy + 230, k))
            hl = (lerp(x - 60, x - 150, k), lerp(hy + 220, hy + 40, k))
            s["expr"] = "innocent"; s["look"] = (0, 2)
    s["hl"], s["hr"] = hl, hr
    return s

def draw_stars(c, t, x, hy):
    if not (T_HIT <= t < 10.1): return
    for i in range(4):
        a = t * 6 + i * math.pi / 2
        sx = x + 95 * math.cos(a); sy = hy - 95 + 22 * math.sin(a)
        star(c, sx, sy, 16, a)
        fill_stroke(c, hexc("#FFD23F"), 3)

def draw_cards(c, t):
    cards = [("OFFICE", "briefcase", 5.9, 175, 330), ("FAMILY", "house", 7.65, 545, 330), ("FRIENDS", "pizza", 10.3, 175, 450)]
    for label, emo, t0, cx, cy in cards:
        if t < t0 or t >= 12.4: continue
        k = back_out(seg(t, t0, t0 + 0.3)) * (1 - seg(t, 12.2, 12.4))
        if k < 0.02: continue
        c.save(); c.translate(cx, cy); c.scale(k, k); c.rotate(-0.05 if cx < 360 else 0.05)
        rrect(c, -115, -42, 230, 84, 18); fill_stroke(c, (1, 1, 1, 1), 5)
        draw_emoji(c, emo, -100, -26, 52)
        text(c, label, 28, 13, 32, (0, 0, 0, 1))
        c.restore()

random.seed(4)
CONF = [(random.uniform(-1, 1), random.uniform(0.5, 1.2), random.choice(["#FF5A5F", "#FFD23F", "#3BE07A", "#2F9BFF", "#C77DFF"]), random.uniform(0, 6)) for _ in range(70)]
def confetti(c, t):
    if not (3.3 <= t < 6.0): return
    dt = t - 3.3
    for dx, sp, col, r0 in CONF:
        x = 330 + dx * 420 * min(1, dt * 2.5) + 20 * math.sin(dt * 4 + r0)
        y = 620 - sp * 700 * dt + 600 * dt * dt
        if y > H: continue
        c.save(); c.translate(x, y); c.rotate(r0 + dt * 8)
        c.set_source_rgba(*hexc(col, clamp(2.5 - dt))); c.rectangle(-7, -4, 14, 8); c.fill()
        c.restore()

def title_banner(c, t):
    if not (3.3 <= t < 5.7): return
    k = back_out(seg(t, 3.3, 3.6)) * (1 - seg(t, 5.5, 5.7))
    if k < 0.02: return
    c.save(); c.translate(W / 2, 360); c.scale(k, k); c.rotate(-0.04)
    rrect(c, -230, -58, 460, 116, 24); fill_stroke(c, hexc("#FFD23F"), 6)
    text(c, "STICK POV", -30, 22, 62, (0, 0, 0, 1))
    draw_emoji(c, "clapper", 158, -34, 66)
    c.restore()

def caption(c):
    label = "POV: Our first reel"
    tw = text_width(c, label, 36)
    bw = tw + 90
    rrect(c, W / 2 - bw / 2, 80, bw, 86, 18); c.set_source_rgba(1, 1, 1, 1); c.fill()
    text(c, label, W / 2 - 25, 136, 36, (0, 0, 0, 1))
    draw_emoji(c, "clapper", W / 2 + tw / 2 - 10, 101, 42)

def end_card(c, t):
    if t < T_END: return
    a = ease(seg(t, T_END, T_END + 0.4))
    c.set_source_rgba(0.04, 0.05, 0.1, 0.82 * a); c.paint()
    k = back_out(seg(t, T_END + 0.2, T_END + 0.55))
    if k < 0.02: return
    c.save(); c.translate(W / 2, 560); c.scale(k, k)
    text(c, "Follow", 0, -90, 46, (1, 1, 1, 1))
    text(c, "@stickpov.daily", 0, -10, 60, hexc("#FFD23F"))
    text(c, "New reel every day", -26, 70, 36, (1, 1, 1, 1))
    draw_emoji(c, "clapper", 160, 38, 44)
    c.restore()
    k2 = back_out(seg(t, T_END + 0.6, T_END + 0.9))
    draw_follow(c, W / 2, 760, k2 * (1 + 0.05 * math.sin(t * 8)))

def camera(t):
    shake = 0
    if 2.4 <= t < 2.9: shake = 5
    if T_HIT <= t < T_HIT + 0.3: shake = 9
    return shake

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    c.set_antialias(cairo.ANTIALIAS_BEST)
    s = state(t)
    sh = camera(t)
    c.save(); c.translate(sh * math.sin(t * 97), sh * math.cos(t * 83))
    draw_stage(c, t, s["x"])
    draw_mic(c, t, 0)
    draw_char(c, s, t)
    draw_stars(c, t, s["x"], s["hy"])
    if T_HIT <= t < T_HIT + 0.25:
        k = seg(t, T_HIT, T_HIT + 0.25)
        c.set_source_rgba(1, 1, 1, 1 - k); c.set_line_width(6)
        for i in range(8):
            a = i * math.pi / 4
            c.move_to(350 + 50 * math.cos(a), 590 + 50 * math.sin(a)); c.line_to(350 + (80 + 60 * k) * math.cos(a), 590 + (80 + 60 * k) * math.sin(a)); c.stroke()
    draw_chappal(c, t)
    if 2.4 <= t < 3.1:
        for i in range(3):
            ph = ((t - 2.4) * 3 + i / 3) % 1
            c.set_source_rgba(1, 1, 1, 1 - ph); c.set_line_width(5)
            c.arc(402, 752, 30 + 70 * ph, -0.9, 0.9); c.stroke()
            c.arc(402, 752, 30 + 70 * ph, math.pi - 0.9, math.pi + 0.9); c.stroke()
    c.restore()
    confetti(c, t)
    title_banner(c, t)
    draw_cards(c, t)
    fb = follow_btn_pos(t)
    if fb: draw_follow(c, *fb)
    bubble(c, t, 1.5, 2.4, 520, 560, ["Hello? Is this on?"], (-90, 90), size=30)
    bubble(c, t, 9.0, 10.1, 560, 460, ["OW!"], (-110, 120), size=40)
    bubble(c, t, 14.6, 15.1, 560, 560, ["Hey!"], (-80, 90), size=40)
    bubble(c, t, 15.2, T_END, 520, 520, ["Okay...", "YOU press it"], (-60, 110), emo="point", size=34)
    end_card(c, t)
    caption(c)
    return surf

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for tt in map(float, sys.argv[2:]):
            frame(tt).write_to_png(f"s3_{tt:05.2f}.png")
        sys.exit()
    out = sys.argv[1]
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(bytes(frame(i / FPS).get_data()))
    p.stdin.close(); sys.exit(p.wait())
