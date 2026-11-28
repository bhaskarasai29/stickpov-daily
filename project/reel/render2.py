import cairo, math, sys, subprocess
from render import (W, H, FPS, FLOOR, DESK_TOP, SIT_Y, STAND_Y, clamp, lerp, seg, ease, back_out, hexc, mixc,
                    draw_emoji, rrect, fill_stroke, text, text_width, limb, draw_char, draw_chair, draw_bag)

DUR = 18.0
T_SLAM = 3.0
T_DOWN = 5.5
T_GRAB = 12.3
T_END = 14.0

def draw_room(c, t):
    c.set_source_rgba(*hexc("#D3E9EF")); c.rectangle(0, 0, W, FLOOR); c.fill()
    c.set_source_rgba(*hexc("#C4DFE8"))
    for x in range(0, W, 80):
        c.rectangle(x, 0, 36, FLOOR); c.fill()
    c.set_source_rgba(*hexc("#9FC2CF")); c.rectangle(0, 880, W, FLOOR - 880); c.fill()
    c.set_source_rgba(*hexc("#F2EEE3")); c.rectangle(0, 868, W, 14); c.fill()
    c.set_source_rgba(*hexc("#C79A6C")); c.rectangle(0, FLOOR, W, H - FLOOR); c.fill()
    c.set_source_rgba(*hexc("#B0845A")); c.set_line_width(3)
    for y in (1210, 1245):
        c.move_to(0, y); c.line_to(W, y); c.stroke()
    c.set_source_rgba(*hexc("#7A5636")); c.rectangle(0, FLOOR - 6, W, 10); c.fill()

    wx, wy, ww, wh = 40, 330, 200, 270
    c.save(); c.rectangle(wx, wy, ww, wh); c.clip()
    g = cairo.LinearGradient(0, wy, 0, wy + wh)
    g.add_color_stop_rgba(0, *hexc("#6EC1F0")); g.add_color_stop_rgba(1, *hexc("#D2EEFB"))
    c.set_source(g); c.paint()
    c.set_source_rgba(*hexc("#FFE680")); c.arc(wx + 150, wy + 60, 26, 0, 2 * math.pi); c.fill()
    for cx0, cy0 in ((60, 90), (130, 140)):
        cx1 = wx + (cx0 + t * 6) % 240 - 20
        c.set_source_rgba(1, 1, 1, 0.95)
        for dx, dy, r in ((0, 0, 16), (18, -8, 20), (38, 0, 15)):
            c.arc(cx1 + dx, wy + cy0 + dy, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(*hexc("#7F9BB5"))
    for bx, bw, bh in [(0, 50, 80), (48, 40, 120), (86, 55, 60), (140, 35, 100), (172, 40, 75)]:
        c.rectangle(wx + bx, wy + wh - bh, bw, bh); c.fill()
    c.restore()
    c.set_source_rgba(*hexc("#F6F2E6")); c.set_line_width(14); c.rectangle(wx, wy, ww, wh); c.stroke()
    c.set_line_width(8); c.move_to(wx + ww / 2, wy); c.line_to(wx + ww / 2, wy + wh); c.stroke()
    c.move_to(wx, wy + wh / 2); c.line_to(wx + ww, wy + wh / 2); c.stroke()
    c.set_source_rgba(*hexc("#E6DFCC")); c.rectangle(wx - 16, wy + wh + 4, ww + 32, 14); c.fill()

    px, py = 280, 420
    c.save(); c.translate(px + 60, py + 70); c.rotate(-0.04)
    rrect(c, -62, -72, 124, 144, 6); fill_stroke(c, hexc("#FFF8E7"), 4, hexc("#5A4A3A"))
    c.set_source_rgba(*hexc("#E04A3F")); c.set_line_width(6)
    c.arc(0, -25, 26, 0, 2 * math.pi); c.stroke()
    c.move_to(-18, -7); c.line_to(18, -43); c.stroke()
    text(c, "</>", 0, -16, 22, hexc("#333333"), font="DejaVu Sans Mono")
    text(c, "NO DEPLOY", 0, 30, 19, hexc("#222222"))
    text(c, "ON FRIDAY", 0, 54, 19, hexc("#E04A3F"))
    c.restore()

    # prod status board
    bx, by = 450, 300
    down = t >= T_DOWN
    blink = (0.5 + 0.5 * math.sin(t * 14)) if down else 1
    rrect(c, bx, by, 240, 96, 16); fill_stroke(c, hexc("#262A33"), 6, hexc("#111111"))
    rrect(c, bx + 12, by + 12, 216, 72, 10); c.set_source_rgba(*hexc("#14161C")); c.fill()
    if down:
        g = cairo.RadialGradient(bx + 120, by + 48, 10, bx + 120, by + 48, 200)
        g.add_color_stop_rgba(0, 1, 0.2, 0.2, 0.35 * blink); g.add_color_stop_rgba(1, 1, 0.2, 0.2, 0)
        c.set_source(g); c.arc(bx + 120, by + 48, 200, 0, 2 * math.pi); c.fill()
    text(c, "PROD", bx + 28, by + 60, 30, hexc("#BFC5D2"), anchor="l", font="DejaVu Sans Mono")
    col = hexc("#FF4444", 0.4 + 0.6 * blink) if down else hexc("#3BE07A")
    c.set_source_rgba(*col); c.arc(bx + 128, by + 49, 11, 0, 2 * math.pi); c.fill()
    text(c, "DOWN" if down else "UP", bx + 148, by + 60, 30, col, anchor="l", font="DejaVu Sans Mono")

def laptop_on_desk(t): return t < T_GRAB

def draw_desk(c, t, s):
    c.set_source_rgba(*hexc("#8A5A3B")); rrect(c, 270, DESK_TOP + 20, 380, FLOOR - DESK_TOP - 20, 4); c.fill()
    c.set_source_rgba(0, 0, 0, 1); c.set_line_width(5); rrect(c, 270, DESK_TOP + 20, 380, FLOOR - DESK_TOP - 20, 4); c.stroke()
    c.set_source_rgba(*hexc("#7A4E33")); c.set_line_width(3)
    rrect(c, 300, DESK_TOP + 55, 150, 95, 6); c.stroke()
    rrect(c, 470, DESK_TOP + 55, 150, 95, 6); c.stroke()
    for hx in (375, 545):
        c.set_source_rgba(*hexc("#D9B26F")); rrect(c, hx - 18, DESK_TOP + 96, 36, 10, 5); c.fill()
    rrect(c, 255, DESK_TOP - 4, 410, 28, 8); fill_stroke(c, hexc("#B97F55"), 5)
    # coffee mug
    rrect(c, 290, DESK_TOP - 44, 40, 42, 6); fill_stroke(c, hexc("#F2F2F2"), 4)
    c.set_source_rgba(0, 0, 0, 1); c.set_line_width(4); c.arc(332, DESK_TOP - 24, 10, -math.pi / 2, math.pi / 2); c.stroke()
    text(c, "{ }", 310, DESK_TOP - 16, 16, hexc("#2F6FDB"), font="DejaVu Sans Mono")
    if laptop_on_desk(t):
        jy = 0
        if T_SLAM <= t < T_SLAM + 0.2: jy = 6 * math.sin((t - T_SLAM) * 80)
        rrect(c, 445, DESK_TOP - 12 + jy, 160, 12, 4); fill_stroke(c, hexc("#9AA1AD"), 4)
        rrect(c, 455, DESK_TOP - 95 + jy, 140, 85, 8); fill_stroke(c, hexc("#6E7684"), 5)
        c.set_source_rgba(*hexc("#F5C542")); c.arc(525, DESK_TOP - 52 + jy, 20, 0, 2 * math.pi); c.fill()
        text(c, "</>", 525, DESK_TOP - 46 + jy, 16, hexc("#222222"), font="DejaVu Sans Mono")
        if T_SLAM <= t < T_SLAM + 0.35:
            k = seg(t, T_SLAM, T_SLAM + 0.35)
            c.set_source_rgba(1, 0.85, 0.2, 1 - k); c.set_line_width(5)
            for i in range(7):
                a = -math.pi + i * math.pi / 6
                r1, r2 = 40 + 50 * k, 70 + 60 * k
                c.move_to(540 + r1 * math.cos(a), 960 + r1 * math.sin(a))
                c.line_to(540 + r2 * math.cos(a), 960 + r2 * math.sin(a)); c.stroke()

def dev_state(t):
    s = dict(x=400.0, hy=SIT_Y, legs="hidden", phase=0.0, bag=False, phone=False,
             expr="smirk", look=(6, 4), tears=0.0, sweat=0.0, twitch=0.0, slump=0.0)
    x, hy = 400, SIT_Y
    bob = math.sin(t * 22)
    hl = (488, 962 + 6 * bob); hr = (540, 962 - 6 * bob)
    if t < 2.3:
        pass
    elif 2.3 <= t < T_SLAM:
        k = ease(seg(t, 2.3, 2.8))
        hr = (lerp(540, x + 70, k), lerp(962, hy - 70, k)); hl = (488, 962)
        s["expr"] = "grin"; s["look"] = (8, 10)
    elif T_SLAM <= t < 3.3:
        hr = (540, 958); hl = (488, 962); s["expr"] = "grin"
    elif 3.3 <= t < T_DOWN + 0.15:
        k = ease(seg(t, 3.3, 3.7))
        hl = (lerp(488, x - 62, k), lerp(962, hy - 30, k)); hr = (lerp(540, x + 62, k), lerp(958, hy - 30, k))
        s["expr"] = "joy" if t < T_DOWN else "smirk"
        s["look"] = (0, 0)
    elif T_DOWN + 0.15 <= t < 6.6:
        hl = (x - 62, hy - 30); hr = (x + 62, hy - 30)
        s["expr"] = "shock"; s["look"] = (12, -10)
    elif 6.6 <= t < 8.0:
        k = ease(seg(t, 6.6, 7.0))
        hl = (lerp(x - 62, 470, k), lerp(hy - 30, 935, k)); hr = (lerp(x + 62, 540, k), lerp(hy - 30, 945, k))
        s["expr"] = "worried"; s["look"] = (-12, 2); s["sweat"] = seg(t, 7.2, 7.6)
    elif 8.0 <= t < 10.1:
        k = ease(seg(t, 8.0, 8.35))
        sh = 6 * math.sin(t * 6) * (t > 8.6)
        hl = (lerp(470, x - 100, k), lerp(935, hy + 70 + sh, k)); hr = (lerp(540, x + 100, k), lerp(945, hy + 70 + sh, k))
        s["expr"] = "innocent"; s["look"] = (-8, 0)
    elif 10.1 <= t < 11.6:
        k = ease(seg(t, 10.1, 10.4))
        hl = (lerp(x - 100, 470, k), lerp(hy + 70, 935, k)); hr = (lerp(x + 100, 540, k), lerp(hy + 70, 945, k))
        s["expr"] = "worried"; s["look"] = (-12, 2); s["sweat"] = 1; s["twitch"] = 1
    elif 11.6 <= t < 12.6:
        hl = (470, 935); hr = (540, 945)
        s["expr"] = "shock"; s["look"] = (10, 8)
    else:
        k = ease(seg(t, 12.6, 13.0))
        hl = (lerp(470, x - 160, k), lerp(935, hy + 40, k)); hr = (lerp(540, x - 60, k), lerp(945, hy + 120, k))
        s["expr"] = "shock" if t < 13.1 else "cry"; s["look"] = (-12, 0)
        s["tears"] = seg(t, 13.1, 13.8)
    s["hl"], s["hr"] = hl, hr
    return s

def mgr_state(t):
    if t < 6.3 or t > 14.2: return None
    s = dict(x=-120.0, hy=STAND_Y, legs="walk", phase=0.0, bag=False, phone=False,
             expr="angry_closed", look=(8, 0), tears=0.0, sweat=0.0, twitch=0.0, slump=0.0,
             body="#4A4F5C", tie="#D93A3A", bald=True, glasses=True, mustache=True, steam=0.0)
    if t < 7.4:
        k = seg(t, 6.3, 7.4)
        s["x"] = lerp(-120, 175, ease_lin(k)); s["phase"] = (t - 6.3) * 12
        s["hy"] = STAND_Y - abs(math.sin(s["phase"])) * 8
        x, hy = s["x"], s["hy"]
        hl = (x - 60 - 20 * math.sin(s["phase"]), hy + 235); hr = (x + 60 + 20 * math.sin(s["phase"]), hy + 235)
    elif t < 11.7:
        s["x"] = 175; s["legs"] = "stand"; x, hy = s["x"], s["hy"]
        hl = (x - 62, hy + 200); hr = (x + 62, hy + 200)
        if 7.4 <= t < 8.4:
            s["expr"] = "angry"; s["steam"] = seg(t, 7.4, 7.6)
            k = ease(seg(t, 7.4, 7.6)); hr = (lerp(x + 62, x + 175, k), lerp(hy + 200, hy + 70, k))
        elif 10.2 <= t < 11.7:
            s["expr"] = "angry"; s["steam"] = 1
            k = ease(seg(t, 10.2, 10.4)); hr = (lerp(x + 62, x + 170, k), lerp(hy + 200, hy + 150, k))
        else:
            s["expr"] = "angry_closed"; s["steam"] = 0.4
    elif t < T_GRAB:
        k = seg(t, 11.7, T_GRAB)
        s["x"] = lerp(175, 330, ease(k)); s["phase"] = (t - 11.7) * 12
        x, hy = s["x"], s["hy"]
        hl = (x - 60, hy + 235); hr = (lerp(x + 62, 500, k), lerp(hy + 200, 950, k))
        s["expr"] = "angry_closed"
    else:
        k = seg(t, T_GRAB + 0.15, 14.2)
        s["x"] = lerp(330, -160, ease_lin(k)); s["phase"] = (t - T_GRAB) * 12
        s["legs"] = "walk" if t > T_GRAB + 0.15 else "stand"
        s["hy"] = STAND_Y - abs(math.sin(s["phase"])) * 8 * (t > T_GRAB + 0.15)
        x, hy = s["x"], s["hy"]
        hl = (x - 60 - 20 * math.sin(s["phase"]), hy + 235)
        kk = ease(seg(t, T_GRAB, T_GRAB + 0.3))
        hr = (lerp(500, x + 55, kk), lerp(950, hy + 215, kk))
        s["carry_laptop"] = True; s["expr"] = "angry_smirk"; s["look"] = (-10, 0)
    s["hl"], s["hr"] = hl, hr
    return s

def ease_lin(k): return k

def bubble(c, t, t0, t1, cx, cy, lines, tail, emo=None, color=(1, 1, 1, 1), tcolor=(0, 0, 0, 1), size=28):
    if not (t0 <= t < t1): return
    k = back_out(seg(t, t0, t0 + 0.25)) * (1 - seg(t, t1 - 0.15, t1))
    if k < 0.02: return
    c.save(); c.translate(cx, cy); c.scale(k, k)
    wmax = max(text_width(c, l, size) for l in lines) + (50 if emo else 0)
    bw, bh = wmax + 50, len(lines) * (size + 10) + 34
    tx, ty = tail
    c.move_to(-25, bh / 2 - 6); c.line_to(tx, ty); c.line_to(25, bh / 2 - 6)
    c.set_source_rgba(*color); c.fill_preserve(); c.set_source_rgba(0, 0, 0, 1); c.set_line_width(5); c.stroke()
    rrect(c, -bw / 2, -bh / 2, bw, bh, 24); fill_stroke(c, color, 5)
    c.set_source_rgba(*color); c.rectangle(-22, bh / 2 - 10, 44, 8); c.fill()
    y0 = -bh / 2 + 17 + size * 0.85
    off = -25 if emo else 0
    for i, l in enumerate(lines):
        text(c, l, off, y0 + i * (size + 10), size, tcolor)
    if emo:
        draw_emoji(c, emo, wmax / 2 - 45, -22, 44)
    c.restore()

def banner(c, t, label, emo, color, t0, t1):
    if not (t0 <= t < t1): return
    k = back_out(seg(t, t0, t0 + 0.3))
    if k < 0.02: return
    c.save(); c.translate(W / 2, 250); c.scale(k, k); c.rotate(-0.03)
    tw = text_width(c, label, 34) + 60
    rrect(c, -tw / 2 - 20, -36, tw + 40, 72, 16); fill_stroke(c, color, 5)
    text(c, label, -30, 12, 34, (1, 1, 1, 1))
    draw_emoji(c, emo, tw / 2 - 40, -26, 50)
    c.restore()

def caption(c):
    label = "POV: It works on my machine"
    size = 32
    tw = text_width(c, label, size)
    bw = tw + 84
    rrect(c, W / 2 - bw / 2, 80, bw, 84, 18); c.set_source_rgba(1, 1, 1, 1); c.fill()
    text(c, label, W / 2 - 22, 134, size, (0, 0, 0, 1))
    draw_emoji(c, "skull", W / 2 + tw / 2 - 10, 102, 40)

def end_card(c, t):
    if t < T_END: return
    a = ease(seg(t, T_END, T_END + 0.4))
    c.set_source_rgba(0.04, 0.06, 0.12, 0.78 * a); c.paint()
    k = back_out(seg(t, T_END + 0.2, T_END + 0.6))
    if k < 0.02: return
    c.save(); c.translate(W / 2, 470); c.scale(k, k)
    text(c, "And that's how", 0, -40, 52, (1, 1, 1, 1))
    text(c, "Docker was born", 0, 34, 58, hexc("#2496ED"))
    c.restore()
    k2 = back_out(seg(t, T_END + 0.7, T_END + 1.1))
    if k2 > 0.02:
        c.save(); c.translate(W / 2, 640 + 8 * math.sin(t * 4)); c.scale(k2, k2)
        draw_emoji(c, "whale", -75, -60, 130)
        c.restore()

def camera(t):
    k = ease(seg(t, 8.35, 8.7)) * (1 - ease(seg(t, 9.9, 10.2)))
    z = 1 + 0.8 * k
    fx, fy = 400, SIT_Y + 10
    shake = 0
    if T_SLAM <= t < T_SLAM + 0.25: shake = 7
    if T_DOWN <= t < T_DOWN + 0.4: shake = 6
    if 10.2 <= t < 10.6: shake = 5
    return z, fx, fy, k, shake

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    c.set_antialias(cairo.ANTIALIAS_BEST)
    d = dev_state(t); m = mgr_state(t)
    z, fx, fy, k, shake = camera(t)
    c.save()
    sx = shake * math.sin(t * 97); sy = shake * math.cos(t * 83)
    tx = lerp(0, W / 2 - fx * z, k); ty = lerp(0, H / 2 + 40 - fy * z, k)
    tx = clamp(tx, W - W * z, 0); ty = clamp(ty, H - H * z, 0)
    c.translate(tx + sx, ty + sy); c.scale(z, z)
    draw_room(c, t)
    draw_chair(c)
    draw_char(c, d, t)
    draw_desk(c, t, d)
    if m: draw_char(c, m, t)
    c.restore()
    if T_DOWN <= t < 8.2:
        a = 0.2 * (0.5 + 0.5 * math.sin((t - T_DOWN) * 10)) * (1 - seg(t, 7.6, 8.2))
        c.set_source_rgba(1, 0, 0, a); c.paint()
    banner(c, t, "DEPLOYED", "check", hexc("#2FB463"), 3.05, T_DOWN)
    banner(c, t, "PROD IS DOWN", "fire", hexc("#D93A3A"), T_DOWN + 0.05, 7.4)
    bubble(c, t, 0.3, 2.3, 520, 600, ["Pushing to prod..."], (-90, 80))
    bubble(c, t, 7.45, 8.35, 260, 470, ["PRODUCTION", "IS DOWN!!"], (-50, 110), color=hexc("#FFE9E6"), tcolor=hexc("#B3261E"), size=32)
    bubble(c, t, 8.4, 10.1, 360, 400, ["But it works on", "my machine"], (20, 140), emo="shrug", size=34)
    bubble(c, t, 10.3, 11.8, 290, 470, ["Then we'll ship", "your machine!"], (-80, 110), color=hexc("#FFE9E6"), tcolor=hexc("#B3261E"), size=32)
    bubble(c, t, 12.65, 13.95, 560, 590, ["NOOO!"], (-90, 80), size=36)
    end_card(c, t)
    caption(c)
    return surf

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for tt in map(float, sys.argv[2:]):
            frame(tt).write_to_png(f"s2_{tt:05.2f}.png")
        sys.exit()
    out = sys.argv[1]
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(bytes(frame(i / FPS).get_data()))
    p.stdin.close(); sys.exit(p.wait())
