"""Day2 v2 ("Works on my machine"), punched up: hook in the first second, no dead air.
Adds on top of render2: TODAY: FRIDAY sticker on the poster, code particles + `git push --force` popup,
confetti + seated dance + 'deal with it' sunglasses after DEPLOYED (they fall off at PROD DOWN),
and an end card with CTA + whale spout. Same timeline, voices and length as v1."""
import cairo, math, sys, subprocess, random
import render2
from render2 import (draw_room, draw_desk, dev_state, mgr_state, bubble, banner, caption, camera, T_DOWN, T_END, T_SLAM)
from render import (W, H, FPS, SIT_Y, clamp, lerp, seg, ease, back_out, hexc, draw_emoji, rrect, fill_stroke,
                    text, text_width, draw_char, draw_chair)

DUR = 18.0
MONO = "DejaVu Sans Mono"
T_SHADES0, T_SHADES1 = 3.55, 3.85

def dev2(t):
    s = dev_state(t)
    if 3.3 <= t < T_DOWN:                       # seated dance while celebrating
        b = abs(math.sin(t * 9)) * 10
        s["hy"] = SIT_Y - b
        hl, hr = s["hl"], s["hr"]
        s["hl"] = (hl[0] - 10 * math.sin(t * 9), hl[1] - b)
        s["hr"] = (hr[0] + 10 * math.sin(t * 9), hr[1] - b)
    return s

def friday_sticker(c, t):
    if t < 0.12 or t >= T_END: return
    k = back_out(seg(t, 0.12, 0.4))
    wob = 0.08 * math.sin(t * 18) * (1 - seg(t, 0.4, 1.2))
    c.save(); c.translate(345, 520); c.rotate(-0.12 + wob); c.scale(k, k)
    label = "TODAY: FRIDAY"
    w = text_width(c, label, 22) + 58
    rrect(c, -w / 2, -24, w, 48, 10); fill_stroke(c, hexc("#E04A3F"), 4)
    text(c, label, -12, 8, 22, (1, 1, 1, 1))
    draw_emoji(c, "fire", w / 2 - 40, -16, 30)
    c.restore()

CODE_TOKENS = ["{ }", "</>", ";", "=>", "git", "!!", "&&", "fix", "--force", "TODO"]
def code_particles(c, t):
    if not (0.15 <= t < 2.4): return
    rnd = random.Random(7)
    for i in range(26):
        t0 = 0.15 + i * 0.08
        life = 0.9
        if not (t0 <= t < t0 + life): rnd.random(); rnd.random(); rnd.random(); continue
        ph = (t - t0) / life
        ang = -math.pi / 2 + (rnd.random() - 0.5) * 2.2
        sp = 260 + 160 * rnd.random()
        x = 525 + math.cos(ang) * sp * ph
        y = 930 + math.sin(ang) * sp * ph + 120 * ph * ph
        col = ["#4ADE80", "#5BC0F8", "#FFD23F", "#FF7A7A"][int(rnd.random() * 4)]
        tok = CODE_TOKENS[i % len(CODE_TOKENS)]
        text(c, tok, x, y, 26 - 8 * ph, hexc(col, 1 - ph ** 2), font=MONO)

def push_popup(c, t):
    if not (0.9 <= t < 2.45): return
    k = back_out(seg(t, 0.9, 1.15)) * (1 - seg(t, 2.25, 2.45))
    c.save(); c.translate(W / 2, 268); c.scale(k, k)
    rrect(c, -270, -40, 540, 80, 16); fill_stroke(c, hexc("#1E1F29"), 5)
    line = "$ git push --force"
    n = int(len(line) * seg(t, 1.1, 1.75))
    text(c, line[:n], -240, 12, 30, hexc("#E6E6E6"), anchor="l", font=MONO)
    if n == len(line):
        kk = back_out(seg(t, 1.8, 2.0))
        c.save(); c.translate(205, 0); c.scale(kk, kk); draw_emoji(c, "skull", -24, -24, 48); c.restore()
    elif int(t * 8) % 2 == 0:
        c.set_source_rgba(*hexc("#E6E6E6")); c.rectangle(-240 + n * 18.1, -12, 12, 28); c.fill()
    c.restore()

def confetti(c, t):
    if not (T_SLAM + 0.05 <= t < T_DOWN + 0.2): return
    rnd = random.Random(3)
    cols = ["#FF5A5A", "#FFD23F", "#4ADE80", "#5BC0F8", "#C77DFF", "#FF9F1C"]
    for i in range(70):
        x0 = rnd.random() * W; vy = 260 + rnd.random() * 260; delay = rnd.random() * 0.6
        rot0 = rnd.random() * 6; col = cols[i % len(cols)]
        tt = t - (T_SLAM + 0.05) - delay
        if tt < 0: continue
        y = -30 + vy * tt
        if y > 1300: continue
        x = x0 + 30 * math.sin(tt * 5 + i)
        a = 1 - seg(t, T_DOWN - 0.1, T_DOWN + 0.2)
        c.save(); c.translate(x, y); c.rotate(rot0 + tt * 6)
        c.set_source_rgba(*hexc(col, a)); c.rectangle(-7, -4, 14, 8); c.fill(); c.restore()

def shades(c, t, d):
    if t < T_SHADES0 or t > T_DOWN + 0.9: return
    x, hy = d["x"], d["hy"]
    ey = hy - 8
    if t < T_SHADES1:
        k = ease(seg(t, T_SHADES0, T_SHADES1)); dy = lerp(-420, 0, k); rot = 0
    elif t < T_DOWN:
        dy = 0; rot = 0
    else:                                       # PROD DOWN: they slide off and fall
        k = seg(t, T_DOWN, T_DOWN + 0.8); dy = 30 * min(1, k * 4) + 900 * max(0, k - 0.15) ** 2; rot = 2.2 * max(0, k - 0.15)
    c.save(); c.translate(x, ey + dy); c.rotate(rot)
    c.set_source_rgba(0.05, 0.05, 0.08, 1)
    for side in (-1, 1):
        rrect(c, side * 32 - 30, -18, 60, 34, 10); c.fill()
    c.rectangle(-4, -14, 8, 7); c.fill()
    c.set_line_width(5); c.set_source_rgba(0.05, 0.05, 0.08, 1)
    c.move_to(-62, -10); c.line_to(-84, -16); c.stroke(); c.move_to(62, -10); c.line_to(84, -16); c.stroke()
    shine = 0.7 * (1 - seg(t, T_SHADES1, T_SHADES1 + 0.5)) + 0.25
    c.set_source_rgba(1, 1, 1, shine)
    for side in (-1, 1):
        c.move_to(side * 32 - 20, -10); c.line_to(side * 32 - 8, -10); c.line_to(side * 32 - 18, 8); c.close_path(); c.fill()
    c.restore()
    if T_SHADES1 <= t < T_SHADES1 + 0.5:       # "shing" sparkle
        kk = seg(t, T_SHADES1, T_SHADES1 + 0.5)
        c.set_source_rgba(1, 0.9, 0.3, 1 - kk); c.set_line_width(4)
        for i in range(8):
            a = i * math.pi / 4
            c.move_to(x + 130 + math.cos(a) * (10 + 30 * kk), ey - 30 + math.sin(a) * (10 + 30 * kk))
            c.line_to(x + 130 + math.cos(a) * (24 + 40 * kk), ey - 30 + math.sin(a) * (24 + 40 * kk)); c.stroke()

def ten_x(c, t):
    if not (T_SHADES1 + 0.1 <= t < T_DOWN): return
    k = back_out(seg(t, T_SHADES1 + 0.1, T_SHADES1 + 0.4))
    c.save(); c.translate(560, 640); c.rotate(0.12 + 0.03 * math.sin(t * 8)); c.scale(k, k)
    label = "10x DEV"
    w = text_width(c, label, 30) + 70
    rrect(c, -w / 2, -30, w, 60, 30); fill_stroke(c, hexc("#111111"), 4, hexc("#FFD23F"))
    text(c, label, -14, 11, 30, hexc("#FFD23F"))
    draw_emoji(c, "sparkle", w / 2 - 48, -20, 40)
    c.restore()

def end_card2(c, t):
    if t < T_END: return
    a = ease(seg(t, T_END, T_END + 0.4))
    c.set_source_rgba(0.04, 0.06, 0.12, 0.8 * a); c.paint()
    k = back_out(seg(t, T_END + 0.2, T_END + 0.6))
    if k > 0.02:
        c.save(); c.translate(W / 2, 420); c.scale(k, k)
        text(c, "And that's how", 0, -40, 52, (1, 1, 1, 1))
        text(c, "Docker was born", 0, 34, 58, hexc("#2496ED"))
        c.restore()
    k2 = back_out(seg(t, T_END + 0.7, T_END + 1.1))
    if k2 > 0.02:
        wy = 668 + 10 * math.sin(t * 4)
        for i in range(10):                    # spout
            ph = (t * 1.6 + i / 10) % 1
            c.set_source_rgba(0.45, 0.78, 1, (1 - ph) * k2)
            c.arc(W / 2 + 20 + 70 * math.sin(i * 2.4) * ph, wy - 62 - 70 * math.sin(ph * math.pi), 6 + 4 * (1 - ph), 0, 2 * math.pi); c.fill()
        c.save(); c.translate(W / 2, wy); c.scale(k2, k2)
        draw_emoji(c, "whale", -75, -60, 130)
        c.restore()
    k3 = back_out(seg(t, T_END + 1.4, T_END + 1.8))
    if k3 > 0.02:
        c.save(); c.translate(W / 2, 800); c.scale(k3, k3); c.rotate(-0.03)
        label = "Tag the dev who says this"
        w = text_width(c, label, 28) + 90
        rrect(c, -w / 2, -36, w, 72, 16); fill_stroke(c, hexc("#FFD23F"), 5)
        text(c, label, -22, 10, 28, (0, 0, 0, 1))
        draw_emoji(c, "point", w / 2 - 60, -24, 46)
        c.restore()
    k4 = seg(t, T_END + 2.1, T_END + 2.5)
    if k4 > 0:
        pulse = 1 + 0.04 * math.sin(t * 8)
        c.save(); c.translate(W / 2, 930); c.scale(pulse, pulse)
        text(c, "Follow @stickpov.daily", 0, 0, 30, (1, 1, 1, k4))
        c.restore()

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    c.set_antialias(cairo.ANTIALIAS_BEST)
    d = dev2(t); m = mgr_state(t)
    z, fx, fy, k, shake = camera(t)
    if 0.0 <= t < 0.45:                         # opening zoom punch
        zp = 1 + 0.12 * (1 - ease(seg(t, 0.0, 0.45)))
        z *= zp; k = max(k, 0.0001)
        fx, fy = 470, 880
    if T_SHADES1 <= t < T_SHADES1 + 0.25: shake = max(shake, 5)
    c.save()
    sx = shake * math.sin(t * 97); sy = shake * math.cos(t * 83)
    if z != 1:
        tx = W / 2 - fx * z if k < 0.01 else lerp(0, W / 2 - fx * z, k)
        ty = H / 2 + 40 - fy * z if k < 0.01 else lerp(0, H / 2 + 40 - fy * z, k)
        tx = clamp(tx, W - W * z, 0); ty = clamp(ty, H - H * z, 0)
    else:
        tx = ty = 0
    c.translate(tx + sx, ty + sy); c.scale(z, z)
    draw_room(c, t)
    friday_sticker(c, t)
    draw_chair(c)
    draw_char(c, d, t)
    shades(c, t, d)
    draw_desk(c, t, d)
    if m: draw_char(c, m, t)
    code_particles(c, t)
    c.restore()
    if T_DOWN <= t < 8.2:
        a = 0.2 * (0.5 + 0.5 * math.sin((t - T_DOWN) * 10)) * (1 - seg(t, 7.6, 8.2))
        c.set_source_rgba(1, 0, 0, a); c.paint()
    confetti(c, t)
    push_popup(c, t)
    banner(c, t, "DEPLOYED", "check", hexc("#2FB463"), 3.05, T_DOWN)
    banner(c, t, "PROD IS DOWN", "fire", hexc("#D93A3A"), T_DOWN + 0.05, 7.4)
    ten_x(c, t)
    bubble(c, t, 0.3, 2.3, 520, 600, ["Pushing to prod..."], (-90, 80))
    bubble(c, t, 7.45, 8.35, 260, 470, ["PRODUCTION", "IS DOWN!!"], (-50, 110), color=hexc("#FFE9E6"), tcolor=hexc("#B3261E"), size=32)
    bubble(c, t, 8.4, 10.1, 360, 400, ["But it works on", "my machine"], (20, 140), emo="shrug", size=34)
    bubble(c, t, 10.3, 11.8, 290, 470, ["Then we'll ship", "your machine!"], (-80, 110), color=hexc("#FFE9E6"), tcolor=hexc("#B3261E"), size=32)
    bubble(c, t, 12.65, 13.95, 560, 590, ["NOOO!"], (-90, 80), size=36)
    end_card2(c, t)
    caption(c)
    return surf

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for tt in map(float, sys.argv[2:]):
            frame(tt).write_to_png(f"s2b_{tt:05.2f}.png")
        sys.exit()
    out = sys.argv[1]
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(bytes(frame(i / FPS).get_data()))
    p.stdin.close(); sys.exit(p.wait())
