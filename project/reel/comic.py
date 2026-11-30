"""Comic-art cast for Stick POV (original characters, drawn with cairo).
draw_bust(c, who, expr, t, look=(0, 0)) draws head + shoulders centred on the head at (0, 0).
who:  hero | manager | amma | gf
expr: neutral | happy | shock | angry | cry
Style: thick black ink outlines, flat colors + one cel-shade, big expressive eyes."""
import math
import cairo
from render import hexc, rrect, text

INK = (0.07, 0.06, 0.08, 1)
LW = 6

CAST = {
    "hero":    dict(skin="#E2A877", hair="#1E1A1A", shirt="#5B9BD5", name="Ravi (hero)"),
    "manager": dict(skin="#CF9466", hair="#6B6B6B", shirt="#3A3F4B", name="Boss"),
    "amma":    dict(skin="#C9875A", hair="#1A1414", shirt="#1F9E6E", name="Amma"),
    "gf":      dict(skin="#EDBA8C", hair="#2B1A12", shirt="#F2B632", name="Priya (gf)"),
    "saas":    dict(skin="#D9A06F", hair="#9C9C9C", shirt="#8E1B3A", name="Serial saas", style="amma"),
    "thatha":  dict(skin="#C68A5C", hair="#EDEDED", shirt="#F3EEE2", name="Thatha (grandpa)"),
    "ammamma": dict(skin="#C98A5E", hair="#D8D8D8", shirt="#7B4FA0", name="Ammamma (grandma)"),
    "groom":   dict(skin="#D49A6A", hair="#1E1A1A", shirt="#F2E2B6", name="young Thatha", style="hero", outfit="groom"),
    "bride":   dict(skin="#D29466", hair="#1A1414", shirt="#C62839", name="young Ammamma", style="amma", outfit="bride"),
}
def outfit(who): return CAST[who].get("outfit", style(who))
def style(who): return CAST[who].get("style", who)

def ink(c, w=LW):
    c.set_source_rgba(*INK); c.set_line_width(w); c.stroke()

def fill_ink(c, col, w=LW):
    c.set_source_rgba(*col); c.fill_preserve(); ink(c, w)

def ellipse(c, x, y, rx, ry):
    c.save(); c.translate(x, y); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()

def shade(c, path_fn, dx=22, a=0.16):
    """cel shade: darken the right side of a shape"""
    c.save(); path_fn(); c.clip()
    c.translate(dx, 0); path_fn(); c.restore()
    c.save(); path_fn(); c.clip()
    c.rectangle(dx * 0.6, -400, 600, 800); c.set_source_rgba(0, 0, 0, a); c.fill()
    c.restore()

def head_path(c):
    c.move_to(0, -104)
    c.curve_to(58, -104, 90, -66, 90, -12)
    c.curve_to(90, 40, 70, 84, 36, 100)
    c.curve_to(18, 108, -18, 108, -36, 100)
    c.curve_to(-70, 84, -90, 40, -90, -12)
    c.curve_to(-90, -66, -58, -104, 0, -104)
    c.close_path()

# ---------------- body ----------------
def torso(c, who):
    p_who = who; who = outfit(who)
    p = CAST[p_who]
    def body_path():
        c.new_path()
        c.move_to(-46, 92); c.curve_to(-120, 110, -150, 140, -158, 230)
        c.line_to(158, 230); c.curve_to(150, 140, 120, 110, 46, 92); c.close_path()
    # neck
    c.rectangle(-30, 70, 60, 50); c.set_source_rgba(*hexc(p["skin"])); c.fill_preserve(); ink(c)
    c.rectangle(-30, 70, 60, 22); c.set_source_rgba(0, 0, 0, 0.15); c.fill()
    body_path(); fill_ink(c, hexc(p["shirt"]))
    c.save(); body_path(); c.clip(); c.rectangle(40, 80, 200, 200); c.set_source_rgba(0, 0, 0, 0.14); c.fill(); c.restore()
    if who == "hero":
        for s in (-1, 1):   # collar
            c.move_to(0, 112); c.line_to(s * 40, 92); c.line_to(s * 52, 128); c.close_path(); fill_ink(c, hexc("#EAF3FB"), 4)
        c.move_to(-34, 104); c.line_to(-10, 196); c.move_to(34, 104); c.line_to(10, 196)
        c.set_source_rgba(*hexc("#D93A3A")); c.set_line_width(7); c.stroke()
        rrect(c, -26, 186, 52, 40, 6); fill_ink(c, hexc("#FFFFFF"), 4)
        c.rectangle(-18, 194, 14, 16); c.set_source_rgba(*hexc("#5B9BD5")); c.fill()
        for k in range(2): c.rectangle(0, 196 + k * 8, 18, 4); c.set_source_rgba(0.3, 0.3, 0.3, 1); c.fill()
    elif who == "manager":
        c.move_to(-40, 96); c.line_to(0, 200); c.line_to(40, 96); c.close_path(); fill_ink(c, hexc("#F4F4F4"), 4)
        c.move_to(0, 104); c.line_to(-12, 120); c.line_to(0, 205); c.line_to(12, 120); c.close_path(); fill_ink(c, hexc("#D93A3A"), 4)
        c.move_to(-12, 104); c.line_to(12, 104); c.line_to(8, 120); c.line_to(-8, 120); c.close_path(); fill_ink(c, hexc("#B52A2A"), 3)
        for s in (-1, 1):   # lapels
            c.move_to(s * 40, 96); c.line_to(s * 8, 210); c.line_to(s * 60, 150); c.line_to(s * 62, 110); c.close_path()
            fill_ink(c, hexc("#2C303A"), 4)
        c.move_to(-110, 150); c.line_to(-80, 150); c.set_source_rgba(*hexc("#FFFFFF")); c.set_line_width(5); c.stroke()
    elif who == "amma":
        c.move_to(-46, 92); c.curve_to(-20, 120, 20, 120, 46, 92); ink(c, 4)
        # pallu over her left shoulder (our right)
        c.move_to(-30, 230); c.curve_to(10, 160, 50, 110, 80, 98); c.line_to(130, 120)
        c.curve_to(110, 170, 80, 210, 60, 230); c.close_path(); fill_ink(c, hexc("#E8558E"), 5)
        c.move_to(-14, 230); c.curve_to(22, 168, 60, 120, 92, 104)
        c.set_source_rgba(*hexc("#F5C542")); c.set_line_width(8); c.stroke()
        for k in range(5):
            c.arc(40 + k * 16, 170 - k * 12, 3, 0, 2 * math.pi); c.set_source_rgba(*hexc("#F5C542")); c.fill()
    elif who == "thatha":
        c.move_to(-30, 92); c.line_to(0, 118); c.line_to(30, 92); ink(c, 4)              # kurta neckline
        c.move_to(0, 118); c.line_to(0, 210); ink(c, 3)
        for k in range(3): c.arc(0, 136 + k * 22, 4, 0, 2 * math.pi); c.set_source_rgba(*hexc("#B89A6A")); c.fill()
        c.move_to(-158, 230); c.curve_to(-140, 150, -110, 110, -60, 96); c.line_to(-20, 104)   # shawl over one shoulder
        c.curve_to(-60, 140, -80, 190, -86, 230); c.close_path(); fill_ink(c, hexc("#8A5A3C"), 5)
        c.move_to(-130, 228); c.curve_to(-112, 160, -86, 124, -50, 106); c.set_source_rgba(*hexc("#D9B36A")); c.set_line_width(5); c.stroke()
    elif who == "ammamma":
        c.move_to(-46, 92); c.curve_to(-20, 120, 20, 120, 46, 92); ink(c, 4)
        c.move_to(-30, 230); c.curve_to(10, 160, 50, 110, 80, 98); c.line_to(130, 120)
        c.curve_to(110, 170, 80, 210, 60, 230); c.close_path(); fill_ink(c, hexc("#C9A3E0"), 5)
        c.move_to(-14, 230); c.curve_to(22, 168, 60, 120, 92, 104)
        c.set_source_rgba(*hexc("#E8C15A")); c.set_line_width(7); c.stroke()
    elif who == "groom":
        rrect(c, -36, 84, 72, 26, 8); fill_ink(c, hexc("#E8D29A"), 4)                       # mandarin collar
        c.move_to(0, 110); c.line_to(0, 230); ink(c, 3)
        for k in range(4): c.arc(0, 128 + k * 26, 5, 0, 2 * math.pi); fill_ink(c, hexc("#E0B040"), 2)
        c.move_to(-120, 118); c.curve_to(-60, 210, 60, 210, 120, 118)                         # marigold garland
        c.set_source_rgba(*hexc("#F39C12")); c.set_line_width(22); c.stroke()
        for k in range(13):
            a = math.pi * (0.1 + 0.8 * k / 12); gx, gy = -120 + 240 * k / 12, 118 + 70 * math.sin(math.pi * k / 12)
            c.arc(gx, gy, 9, 0, 2 * math.pi); c.set_source_rgba(*hexc("#FFB300" if k % 2 else "#F57C00")); c.fill()
    elif who == "bride":
        c.move_to(-46, 92); c.curve_to(-20, 120, 20, 120, 46, 92); ink(c, 4)
        c.move_to(-30, 230); c.curve_to(10, 160, 50, 110, 80, 98); c.line_to(130, 120)
        c.curve_to(110, 170, 80, 210, 60, 230); c.close_path(); fill_ink(c, hexc("#A51D2D"), 5)
        c.move_to(-14, 230); c.curve_to(22, 168, 60, 120, 92, 104); c.set_source_rgba(*hexc("#F5C542")); c.set_line_width(9); c.stroke()
        c.move_to(-40, 98); c.curve_to(-20, 140, 20, 140, 40, 98); c.set_source_rgba(*hexc("#F5C542")); c.set_line_width(6); c.stroke()   # necklace
        for k in range(7): c.arc(-30 + k * 10, 120 + 10 * math.sin(math.pi * k / 6), 4, 0, 2 * math.pi); c.set_source_rgba(*hexc("#F5C542")); c.fill()
    elif who == "gf":
        c.move_to(-36, 92); c.curve_to(-20, 140, 20, 140, 36, 92); ink(c, 4)
        c.move_to(-36, 92); c.curve_to(-20, 140, 20, 140, 36, 92); c.close_path()
        c.set_source_rgba(*hexc(p["skin"])); c.fill()
        for k in range(4):
            c.arc(-60 + k * 40, 190, 6, 0, 2 * math.pi); c.set_source_rgba(*hexc("#FFFFFF", 0.9)); c.fill()
        c.arc(-40, 165, 5, 0, 2 * math.pi); c.arc(30, 160, 5, 0, 2 * math.pi); c.set_source_rgba(*hexc("#FFFFFF", 0.9)); c.fill()

# ---------------- hair behind / in front ----------------
def hair_back(c, who, t):
    p_who = who; who = style(who)
    col = hexc(CAST[p_who]["hair"])
    if who == "gf":
        sway = 4 * math.sin(t * 2)
        c.move_to(-86, -40); c.curve_to(-120, 40, -118, 140, -100 + sway, 190)
        c.line_to(100 + sway, 190); c.curve_to(118, 140, 120, 40, 86, -40); c.close_path(); fill_ink(c, col)
    elif who == "ammamma":
        ellipse(c, 70, -88, 40, 36); fill_ink(c, col)
        c.move_to(44, -100); c.curve_to(60, -84, 80, -84, 96, -96); c.set_source_rgba(0, 0, 0, 0.18); c.set_line_width(3); c.stroke()
    elif who == "amma":
        ellipse(c, 70, -90, 42, 38); fill_ink(c, col)          # bun
        for k in range(7):                                    # jasmine string
            a = -2.4 + k * 0.42
            ellipse(c, 70 + 46 * math.cos(a), -90 + 42 * math.sin(a), 8, 8); fill_ink(c, hexc("#FFFFFF"), 3)

def hair_front(c, who, t):
    p_who = who; who = style(who)
    col = hexc(CAST[p_who]["hair"])
    if who == "hero":
        c.move_to(-92, -10)
        c.curve_to(-100, -70, -70, -118, -20, -122)
        pts = [(-50, -150), (-10, -126), (10, -160), (34, -124), (70, -146), (66, -110), (100, -112), (88, -60)]
        for x, y in pts: c.line_to(x, y)
        c.curve_to(94, -30, 92, -10, 88, 4)
        c.curve_to(70, -50, 30, -70, -10, -62)
        c.curve_to(-40, -58, -70, -50, -92, -10); c.close_path(); fill_ink(c, col)
        c.move_to(-30, -110); c.curve_to(-10, -118, 20, -116, 40, -106)
        c.set_source_rgba(1, 1, 1, 0.25); c.set_line_width(6); c.stroke()
    elif who == "manager":
        for s in (-1, 1):
            c.move_to(s * 88, -40); c.curve_to(s * 100, -10, s * 98, 20, s * 86, 40)
            c.curve_to(s * 80, 10, s * 78, -20, s * 88, -40); c.close_path(); fill_ink(c, col, 4)
        c.move_to(-40, -86); c.curve_to(-20, -98, 10, -98, 26, -90)
        c.set_source_rgba(1, 1, 1, 0.55); c.set_line_width(8); c.stroke()   # bald shine
    elif who == "amma":
        c.move_to(-92, 0); c.curve_to(-96, -80, -50, -110, 0, -108)
        c.curve_to(50, -110, 96, -80, 92, 0)
        c.curve_to(80, -50, 40, -74, 0, -74); c.curve_to(-40, -74, -80, -50, -92, 0); c.close_path(); fill_ink(c, col)
        c.move_to(0, -106); c.line_to(0, -76); c.set_source_rgba(*hexc("#C0392B")); c.set_line_width(4); c.stroke()  # sindoor parting
    elif who == "thatha":
        for sgn in (-1, 1):   # white side hair
            c.move_to(sgn * 86, -54); c.curve_to(sgn * 104, -30, sgn * 102, 6, sgn * 88, 30)
            c.curve_to(sgn * 80, 0, sgn * 76, -30, sgn * 86, -54); c.close_path(); fill_ink(c, col, 4)
        for k in range(5):    # a few thin strands on top
            x0 = -30 + k * 15
            c.move_to(x0, -100); c.curve_to(x0 + 6, -112, x0 + 14, -112, x0 + 18, -102)
        c.set_source_rgba(*INK); c.set_line_width(3); c.stroke()
        c.move_to(-46, -84); c.curve_to(-24, -96, 6, -96, 22, -88); c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(7); c.stroke()
    elif who == "ammamma":
        c.move_to(-92, 0); c.curve_to(-96, -80, -50, -110, 0, -108)
        c.curve_to(50, -110, 96, -80, 92, 0)
        c.curve_to(80, -50, 40, -74, 0, -74); c.curve_to(-40, -74, -80, -50, -92, 0); c.close_path(); fill_ink(c, col)
        c.set_source_rgba(0, 0, 0, 0.15); c.set_line_width(3)
        for k in range(3): c.move_to(-70 + k * 22, -40 - k * 10); c.curve_to(-50 + k * 20, -80, -10, -96, 0, -100); c.stroke()
        c.move_to(0, -106); c.line_to(0, -76); c.set_source_rgba(0, 0, 0, 0.3); c.set_line_width(3); c.stroke()
    elif who == "gf":
        c.move_to(-92, 10); c.curve_to(-100, -80, -50, -116, 6, -114)
        c.curve_to(60, -112, 98, -80, 92, 10)
        c.curve_to(84, -40, 64, -64, 40, -70)
        c.curve_to(20, -40, -20, -30, -60, -36)       # side-swept fringe
        c.curve_to(-80, -30, -88, -10, -92, 10); c.close_path(); fill_ink(c, col)
        c.move_to(-20, -96); c.curve_to(10, -104, 40, -100, 60, -90)
        c.set_source_rgba(1, 1, 1, 0.2); c.set_line_width(6); c.stroke()
        rrect(c, 52, -84, 30, 14, 6); fill_ink(c, hexc("#FF6FA8"), 3)   # hair clip

# ---------------- face ----------------
def brows(c, expr, who):
    w = 9 if who != "gf" else 7
    for s in (-1, 1):
        x = 36 * s
        c.new_path()
        if expr == "angry":      # inner ends pulled down
            c.move_to(x + 20 * s, -54); c.line_to(x - 16 * s, -34)
        elif expr == "cry":      # inner ends pushed up
            c.move_to(x + 20 * s, -44); c.line_to(x - 16 * s, -60)
        elif expr == "shock":
            c.move_to(x - 18, -66); c.curve_to(x - 6, -78, x + 6, -78, x + 18, -66)
        elif expr in ("happy", "shy"):
            c.move_to(x - 18, -50); c.curve_to(x - 6, -60, x + 6, -60, x + 18, -50)
        elif expr == "teary":
            c.move_to(x + 20 * s, -46); c.curve_to(x + 4 * s, -52, x - 8 * s, -56, x - 16 * s, -58)
        elif expr == "confused":
            if s < 0: c.move_to(x - 18, -62); c.curve_to(x - 6, -76, x + 6, -76, x + 18, -64)
            else: c.move_to(x - 18, -44); c.line_to(x + 18, -48)
        else:
            c.move_to(x - 18, -46); c.curve_to(x - 6, -52, x + 6, -52, x + 18, -46)
        c.set_source_rgba(*INK); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.set_line_cap(cairo.LINE_CAP_BUTT)

def eyes(c, expr, look, who):
    lx, ly = look
    for s in (-1, 1):
        x, y = 36 * s, -12
        c.new_path()
        if expr == "happy":      # ^ ^
            c.move_to(x - 16, y + 4); c.curve_to(x - 8, y - 14, x + 8, y - 14, x + 16, y + 4)
            c.set_source_rgba(*INK); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
            continue
        if expr == "shy":        # relaxed, looking down
            c.move_to(x - 15, y - 2); c.curve_to(x - 8, y + 10, x + 8, y + 10, x + 15, y - 2)
            c.set_source_rgba(*INK); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
            continue
        if expr == "cry":        # > <
            c.move_to(x - 14 * s, y - 10); c.line_to(x + 10 * s, y); c.line_to(x - 14 * s, y + 10)
            c.set_source_rgba(*INK); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
            continue
        rx, ry = (20, 27) if expr == "shock" else (17, 22)
        ellipse(c, x, y, rx, ry); fill_ink(c, (1, 1, 1, 1), 4)
        pr = 5 if expr == "shock" else (8 if expr == "confused" else 10)
        px, py = x + lx * 0.5, y + ly * 0.5 + 2
        c.arc(px, py, pr, 0, 2 * math.pi); c.set_source_rgba(*INK); c.fill()
        if expr != "shock":
            c.arc(px - 3, py - 4, 3.2, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 1); c.fill()
        if expr == "teary":      # glossy eyes + a line of water on the lower lid
            c.arc(px + 3, py + 4, 2.2, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 1); c.fill()
            c.save(); ellipse(c, x, y, rx, ry); c.clip()
            ellipse(c, x, y + ry - 3, rx, 6); c.set_source_rgba(*hexc("#7CC8F5", 0.8)); c.fill(); c.restore()
        if expr == "angry":      # heavy, slanted upper lid
            c.save(); ellipse(c, x, y, rx + 3, ry + 3); c.clip()
            inner, outer = (y - 2, y - 14)
            c.move_to(x - 26, y - 32); c.line_to(x + 26, y - 32)
            c.line_to(x + 26, inner if s < 0 else outer); c.line_to(x - 26, outer if s < 0 else inner); c.close_path()
            c.set_source_rgba(*hexc(CAST[who]["skin"])); c.fill_preserve(); c.set_source_rgba(*INK); c.set_line_width(5); c.stroke()
            c.restore()
        if style(who) in ("gf", "amma"):  # lashes on the outer corner
            for k in range(3):
                a = (-2.5 + k * 0.32) if s < 0 else (-0.64 - k * 0.32)
                c.move_to(x + rx * math.cos(a), y + ry * math.sin(a)); c.line_to(x + (rx + 9) * math.cos(a), y + (ry + 9) * math.sin(a))
            c.set_source_rgba(*INK); c.set_line_width(3.5); c.stroke()
    c.set_line_cap(cairo.LINE_CAP_BUTT)

def nose(c):
    c.move_to(-2, 8); c.curve_to(6, 22, 8, 28, -4, 32)
    c.set_source_rgba(*INK); c.set_line_width(4); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke(); c.set_line_cap(cairo.LINE_CAP_BUTT)

def mouth(c, expr, t):
    y = 60
    if expr == "happy":
        c.move_to(-36, y - 8); c.curve_to(-30, y + 36, 30, y + 36, 36, y - 8); c.close_path(); fill_ink(c, hexc("#7A1F2B"), 5)
        c.save(); c.move_to(-36, y - 8); c.curve_to(-30, y + 36, 30, y + 36, 36, y - 8); c.close_path(); c.clip()
        ellipse(c, 0, y + 26, 18, 10); c.set_source_rgba(*hexc("#FF7E8A")); c.fill()
        c.rectangle(-36, y - 10, 72, 10); c.set_source_rgba(1, 1, 1, 1); c.fill(); c.restore()
    elif expr == "shock":
        ellipse(c, 0, y + 10, 16, 24 + 2 * math.sin(t * 9)); fill_ink(c, hexc("#7A1F2B"), 5)
    elif expr in ("smile", "teary"):
        q = 1.2 * math.sin(t * 13) if expr == "teary" else 0
        c.move_to(-28, y - 4); c.curve_to(-12, y + 16 + q, 12, y + 16 - q, 28, y - 4)
        c.set_source_rgba(*INK); c.set_line_width(5.5); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke(); c.set_line_cap(cairo.LINE_CAP_BUTT)
    elif expr == "shy":
        c.move_to(-16, y + 2); c.curve_to(-6, y + 12, 6, y + 12, 16, y + 2)
        c.set_source_rgba(*INK); c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke(); c.set_line_cap(cairo.LINE_CAP_BUTT)
    elif expr == "confused":
        c.move_to(-16, y + 6); c.curve_to(-8, y, -2, y + 10, 6, y + 4); c.curve_to(10, y + 1, 14, y + 4, 16, y + 6)
        c.set_source_rgba(*INK); c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke(); c.set_line_cap(cairo.LINE_CAP_BUTT)
    elif expr == "angry":
        rrect(c, -34, y - 6, 68, 28, 8); fill_ink(c, (1, 1, 1, 1), 5)
        c.move_to(-34, y + 8); c.line_to(34, y + 8)
        for k in range(1, 5): c.move_to(-34 + k * 13.6, y - 6); c.line_to(-34 + k * 13.6, y + 22)
        c.set_source_rgba(*INK); c.set_line_width(3); c.stroke()
    elif expr == "cry":
        c.move_to(-30, y + 20); c.curve_to(-26, y - 10, 26, y - 10, 30, y + 20)
        c.curve_to(10, y + 12 + 3 * math.sin(t * 14), -10, y + 12, -30, y + 20); c.close_path(); fill_ink(c, hexc("#7A1F2B"), 5)
    else:
        c.move_to(-20, y); c.curve_to(-8, y + 12, 8, y + 12, 20, y)
        c.set_source_rgba(*INK); c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke(); c.set_line_cap(cairo.LINE_CAP_BUTT)

def extras(c, who, expr, t):
    p_who = who; who = style(who)
    if who == "manager":
        for s in (-1, 1):
            rrect(c, 36 * s - 27, -36, 54, 44, 12); c.set_source_rgba(0.8, 0.9, 1, 0.18); c.fill_preserve(); ink(c, 6)
        c.move_to(-9, -16); c.line_to(9, -16); ink(c, 6)
        c.move_to(0, 40); c.curve_to(-14, 30, -40, 34, -46, 50); c.curve_to(-30, 46, -14, 48, 0, 46)
        c.curve_to(14, 48, 30, 46, 46, 50); c.curve_to(40, 34, 14, 30, 0, 40); c.close_path()
        fill_ink(c, hexc("#4A4A4A"), 3)
    if who == "amma":
        ellipse(c, 0, -50, 6, 6); c.set_source_rgba(*hexc("#D62828")); c.fill()      # bindi
        for s in (-1, 1):
            ellipse(c, 90 * s, 34, 7, 7); fill_ink(c, hexc("#F5C542"), 3)            # earrings
    if who == "gf":
        for s in (-1, 1):
            ellipse(c, 88 * s, 30, 5, 5); fill_ink(c, hexc("#FFFFFF"), 2)
    if who in ("thatha", "ammamma"):   # age lines
        c.set_source_rgba(*INK); c.set_line_width(3); c.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in range(3):
            c.move_to(-34 + k * 4, -70 - k * 9); c.curve_to(-10, -76 - k * 9, 10, -76 - k * 9, 34 - k * 4, -70 - k * 9)
        for sgn in (-1, 1):
            for k in range(2): c.move_to(sgn * 60, -18 + k * 10); c.line_to(sgn * 72, -22 + k * 14)
            c.move_to(sgn * 22, 34); c.curve_to(sgn * 34, 46, sgn * 36, 56, sgn * 32, 66)
        c.stroke(); c.set_line_cap(cairo.LINE_CAP_BUTT)
    if who == "thatha":
        for sgn in (-1, 1):   # round glasses
            c.arc(36 * sgn, -12, 27, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.12); c.fill_preserve()
            c.set_source_rgba(*hexc("#5A4030")); c.set_line_width(4.5); c.stroke()
        c.move_to(-9, -14); c.curve_to(-4, -20, 4, -20, 9, -14); c.set_source_rgba(*hexc("#5A4030")); c.set_line_width(4); c.stroke()
        c.move_to(0, 40); c.curve_to(-14, 30, -40, 34, -46, 52); c.curve_to(-30, 46, -14, 48, 0, 46)   # white mustache
        c.curve_to(14, 48, 30, 46, 46, 52); c.curve_to(40, 34, 14, 30, 0, 40); c.close_path(); fill_ink(c, hexc("#F2F2F2"), 3)
    if who == "ammamma":
        ellipse(c, 0, -50, 6, 6); c.set_source_rgba(*hexc("#B3261E")); c.fill()
        for sgn in (-1, 1):
            ellipse(c, 90 * sgn, 34, 6, 6); fill_ink(c, hexc("#E8C15A"), 3)
    if expr in ("shy", "teary"):
        for sgn in (-1, 1):
            ellipse(c, 54 * sgn, 30, 17, 9); c.set_source_rgba(1, 0.35, 0.4, 0.4); c.fill()
    if expr == "teary":
        for sgn in (-1, 1):
            x = 36 * sgn + 10 * sgn
            p = (t * 0.45 + (0.5 if sgn > 0 else 0)) % 1
            c.move_to(x, 8); c.curve_to(x + 2, 30, x - 2, 50, x + 1, 8 + 70 * p)
            c.set_source_rgba(*hexc("#7CC8F5", 0.7)); c.set_line_width(5); c.stroke()
            ellipse(c, x + 1, 10 + 70 * p, 5, 7); c.set_source_rgba(*hexc("#7CC8F5", 0.9 * (1 - p * 0.5))); c.fill()
    if expr in ("happy",) or who == "gf":
        for s in (-1, 1):
            ellipse(c, 54 * s, 28, 16, 9); c.set_source_rgba(1, 0.35, 0.4, 0.35); c.fill()
    if expr == "shock":
        c.move_to(78, -70); c.curve_to(92, -50, 92, -36, 80, -32); c.curve_to(68, -36, 68, -50, 78, -70); c.close_path()
        fill_ink(c, hexc("#7CC8F5"), 4)
    if expr == "angry":
        c.save(); c.translate(58, -78); c.rotate(0.2 * math.sin(t * 10))
        for a in range(4):
            c.save(); c.rotate(a * math.pi / 2)
            c.move_to(4, 4); c.curve_to(10, 2, 14, 8, 16, 16); c.set_source_rgba(*hexc("#E02424")); c.set_line_width(6); c.stroke()
            c.restore()
        c.restore()
        c.save(); head_path(c); c.clip(); c.rectangle(-100, -110, 200, 80); c.set_source_rgba(0.9, 0.1, 0.1, 0.16); c.fill(); c.restore()
    if expr == "cry":
        for s in (-1, 1):
            x = 36 * s
            c.move_to(x - 8, -2); c.curve_to(x - 12, 40, x - 6, 80, x - 10 + 4 * s, 108)
            c.line_to(x + 10 + 4 * s, 108); c.curve_to(x + 6, 80, x + 12, 40, x + 8, -2); c.close_path()
            c.set_source_rgba(*hexc("#5BB8F5", 0.85)); c.fill()
            p = (t * 1.5 + (0.5 if s > 0 else 0)) % 1
            ellipse(c, x + s * (20 + 40 * p), -6 - 30 * math.sin(p * math.pi) + 60 * p * p, 6, 8)
            c.set_source_rgba(*hexc("#5BB8F5", 1 - p)); c.fill()

def draw_bust(c, who, expr="neutral", t=0.0, look=(0, 0)):
    p = CAST[who]
    hair_back(c, who, t)
    torso(c, who)
    for s in (-1, 1):  # ears
        ellipse(c, 88 * s, 4, 16, 22); fill_ink(c, hexc(p["skin"]), 5)
    head_path(c); fill_ink(c, hexc(p["skin"]))
    c.save(); head_path(c); c.clip()
    c.move_to(40, -120); c.curve_to(80, -60, 80, 60, 30, 120); c.line_to(200, 120); c.line_to(200, -120); c.close_path()
    c.set_source_rgba(0, 0, 0, 0.12); c.fill(); c.restore()
    head_path(c); ink(c)
    hair_front(c, who, t)
    brows(c, expr, who)
    eyes(c, expr, look, who)
    nose(c)
    mouth(c, expr, t)
    extras(c, who, expr, t)


# ---------------- hands + props ----------------
def hand(c, x, y, rot, who, pose="fist", holding=None, t=0.0, sc=1.0):
    """forearm coming in from below/side, rotated by rot (0 = pointing up)."""
    p = CAST[who]
    sleeve = hexc(p["shirt"])
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    rrect(c, -30, 40, 60, 160, 16); fill_ink(c, sleeve)
    c.rectangle(-26, 30, 52, 30); c.set_source_rgba(*hexc(p["skin"])); c.fill_preserve(); ink(c, 5)
    if holding == "remote":
        rrect(c, -18, -86, 36, 120, 10); fill_ink(c, hexc("#26262C"), 5)
        c.arc(0, -66, 7, 0, 2 * math.pi); c.set_source_rgba(*hexc("#E5484D")); c.fill()
        for r in range(3):
            for k in (-1, 1):
                c.arc(k * 7, -44 + r * 13, 3.5, 0, 2 * math.pi); c.set_source_rgba(0.75, 0.75, 0.8, 1); c.fill()
    if holding == "chappal":
        c.save(); c.translate(0, -70); c.rotate(-0.2)
        c.move_to(0, -70); c.curve_to(40, -70, 40, 70, 0, 74); c.curve_to(-40, 70, -40, -70, 0, -70); c.close_path()
        fill_ink(c, hexc("#3D7BE0"), 5)
        c.move_to(-26, 0); c.curve_to(-10, -40, 10, -40, 26, 0); c.set_source_rgba(*hexc("#FFFFFF")); c.set_line_width(9); c.stroke()
        c.restore()
    if holding == "phone":
        rrect(c, -40, -120, 80, 140, 12); fill_ink(c, hexc("#16171C"), 5)
    if pose == "open":
        c.move_to(-34, 40); c.curve_to(-46, -10, -40, -70, -20, -78); c.curve_to(-6, -84, 10, -84, 22, -76)
        c.curve_to(40, -66, 44, -20, 36, 6); c.line_to(54, -14); c.curve_to(66, -20, 72, -8, 62, 4)
        c.curve_to(52, 20, 42, 36, 34, 40); c.close_path(); fill_ink(c, hexc(p["skin"]), 5)
        for k in (-14, 2, 18):
            c.move_to(k, -70); c.line_to(k, -40); c.set_source_rgba(*INK); c.set_line_width(3); c.stroke()
    else:
        ellipse(c, 0, 0, 40, 44); fill_ink(c, hexc(p["skin"]), 5)
        for k in (-18, 0, 18):
            c.move_to(k, -40); c.curve_to(k - 4, -30, k - 4, -20, k, -12); c.set_source_rgba(*INK); c.set_line_width(3); c.stroke()
        ellipse(c, -34, 4, 14, 20); fill_ink(c, hexc(p["skin"]), 4)
    c.restore()
