"""Tech1 v2 (Terraform DynamoDB farewell), punched up: no dead air.
6.0-8.3: dramatic zoom on the shocked dev + DynamoDB panics (shakes, 😱 pops, thunder flash).
14.6-16.1: 'ONE LINE. DONE.' sticker burst + confetti + S3 victory sparkle.  Same voices/timeline."""
import cairo, math, sys, subprocess, random
import render2, render4
from render4 import (dev_state, db_state, s3_state, draw_db, draw_s3, drop_lock, terminal, notification, code_card,
                     caption, end_card, T_LAND, T_NOTIF, T_CARD0, T_CARD1, T_LEAVE, T_END)
from render import (W, H, FPS, SIT_Y, clamp, lerp, seg, ease, back_out, hexc, draw_emoji, rrect, fill_stroke,
                    text, text_width, draw_char, draw_chair)
from render2 import bubble, banner

DUR = 26.0
Z0, Z1 = 6.0, 7.6          # dramatic zoom window

def db2(t):
    s = db_state(t)
    if 5.9 <= t < 8.6:
        s["x"] = s["x"] + 6 * math.sin(t * 50) * (1 - seg(t, 8.0, 8.6))
    return s

def zoom(t):
    k = ease(seg(t, Z0, Z0 + 0.25)) * (1 - ease(seg(t, Z1 - 0.3, Z1)))
    return 1 + 0.55 * k, k

def scream_pops(c, t):
    for t0, x, y, sz in ((6.05, 120, 640, 70), (6.35, 610, 700, 60), (6.65, 330, 600, 54)):
        if not (t0 <= t < 8.4): continue
        k = back_out(seg(t, t0, t0 + 0.25)) * (1 - seg(t, 8.1, 8.4))
        c.save(); c.translate(x, y + 6 * math.sin(t * 20 + x)); c.scale(k, k); c.rotate(0.15 * math.sin(t * 14 + x))
        draw_emoji(c, "scream", -sz / 2, -sz / 2, sz); c.restore()

def thunder(c, t):
    for t0 in (6.0, 6.5):
        if t0 <= t < t0 + 0.18:
            c.set_source_rgba(1, 1, 1, 0.55 * (1 - seg(t, t0, t0 + 0.18))); c.paint()

def one_line(c, t):
    if not (14.5 <= t < T_CARD1): return
    k = back_out(seg(t, 14.5, 14.8)) * (1 - seg(t, T_CARD1 - 0.2, T_CARD1))
    c.save(); c.translate(W / 2 + 140, 820); c.rotate(-0.1 + 0.04 * math.sin(t * 9)); c.scale(k, k)
    label = "ONE LINE. DONE."
    w = text_width(c, label, 30) + 80
    rrect(c, -w / 2, -34, w, 68, 34); fill_stroke(c, hexc("#2FB463"), 5)
    text(c, label, -16, 11, 30, (1, 1, 1, 1))
    draw_emoji(c, "exploding", w / 2 - 54, -22, 44)
    c.restore()

def confetti(c, t, t0, t1):
    if not (t0 <= t < t1): return
    rnd = random.Random(11)
    cols = ["#FF5A5A", "#FFD23F", "#4ADE80", "#5BC0F8", "#C77DFF", "#FF9F1C"]
    for i in range(60):
        x0 = rnd.random() * W; vy = 300 + rnd.random() * 260; delay = rnd.random() * 0.4; rot0 = rnd.random() * 6
        tt = t - t0 - delay
        if tt < 0: continue
        y = -20 + vy * tt
        if y > 1300: continue
        a = 1 - seg(t, t1 - 0.3, t1)
        c.save(); c.translate(x0 + 25 * math.sin(tt * 5 + i), y); c.rotate(rot0 + tt * 6)
        c.set_source_rgba(*hexc(cols[i % 6], a)); c.rectangle(-7, -4, 14, 8); c.fill(); c.restore()

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    c.set_antialias(cairo.ANTIALIAS_BEST)
    d = dev_state(t); db = db2(t); s3 = s3_state(t)
    sh = render4.camera(t)
    if Z0 <= t < Z0 + 0.35 or 6.5 <= t < 6.75: sh = max(sh, 7)
    z, k = zoom(t)
    c.save(); c.translate(sh * math.sin(t * 97), sh * math.cos(t * 83))
    if z > 1.0001:
        fx, fy = 330, SIT_Y + 40
        tx = clamp(W / 2 - fx * z, W - W * z, 0); ty = clamp(H / 2 + 120 - fy * z, H - H * z, 0)
        c.translate(lerp(0, tx, k), lerp(0, ty, k)); c.scale(z, z)
    render2.draw_room(c, t)
    draw_chair(c)
    draw_char(c, d, t)
    render2.draw_desk(c, t, d)
    if db["lock"] != "hand": drop_lock(c, t)
    draw_db(c, t, db)
    draw_s3(c, t, s3)
    if T_LAND <= t < T_LAND + 0.3:
        kk = seg(t, T_LAND, T_LAND + 0.3)
        c.set_source_rgba(1, 1, 1, 1 - kk); c.set_line_width(5)
        for i in range(6):
            a = math.pi + i * math.pi / 5
            c.move_to(625 + 70 * math.cos(a), 990 + 30 * math.sin(a)); c.line_to(625 + (100 + 40 * kk) * math.cos(a), 990 + (50 + 30 * kk) * math.sin(a)); c.stroke()
    c.restore()
    thunder(c, t)
    scream_pops(c, t)
    terminal(c, t)
    notification(c, t)
    bubble(c, t, 2.3, 4.8, 250, 560, ["Relax. I've got", "the lock!"], (-60, 140), emo="lock", size=30)
    bubble(c, t, 5.8, 8.5, 420, 545, ["Wait... DynamoDB", "locking is DEPRECATED?"], (-10, 120), size=28)
    bubble(c, t, 9.4, 11.5, 470, 560, ["Hi! I can lock", "the state myself now!"], (110, 220), size=28)
    code_card(c, t)
    confetti(c, t, 14.45, 16.3)
    one_line(c, t)
    bubble(c, t, 16.6, T_LEAVE, 290, 560, ["So... you don't", "need me anymore?"], (-120, 160), size=30)
    banner(c, t, "FAREWELL DYNAMODB", "wave", hexc("#3B6FD8"), T_LEAVE, T_END)
    bubble(c, t, 19.0, T_END, 470, 560, ["Bye bye,", "extra table!"], (-40, 120), emo="wave", size=30)
    end_card(c, t)
    caption(c)
    return surf

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for tt in map(float, sys.argv[2:]):
            frame(tt).write_to_png(f"s4b_{tt:05.2f}.png")
        sys.exit()
    out = sys.argv[1]
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(bytes(frame(i / FPS).get_data()))
    p.stdin.close(); sys.exit(p.wait())
