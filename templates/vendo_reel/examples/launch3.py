"""Vendo trend reel - 'Where did all your cash go?'. 1080x1920, 30 fps."""
import math, os, sys
import cairo
from endcard import *
from render_v3 import headline, card
from launch1 import tag, bar, lerp_col

HERE = os.path.dirname(os.path.abspath(__file__))
T0, DUR = 13.3, 18.5
HEADS = [
    (["Where did all", "your cash go?"], 0.15, 9.25, 104, "cash"),
    (["Vendo follows each one", "until it's paid."], 9.55, 13.1, 92, "until it's paid."),
]
LEAK = [1.0 + 0, 3.0, 4.6, 6.2, 7.8]          # index 1..4 = tap times, phase 1
TAP1 = [3.0, 4.6, 6.2, 7.8]
TAP2 = [10.1, 10.75, 11.4, 12.05]
POP = (12.5, 12.95)
ITEMS = [  # word, sentence, leak tag (bg, fg), fixed tag
    ("Cheque", "Still in the drawer", "Not cashed", CORALBG, CORAL, "Cashed"),
    ("Invoice", "Paid late", "Late", AMBERBG, AMBER, "Paid"),
    ("Quote", "Nobody followed up", "No follow-up", CORALBG, CORAL, "Followed up"),
    ("Delivery", "Never invoiced", "Not invoiced", AMBERBG, AMBER, "Invoiced"),
]
FIXED_LINES = ["Followed until cashed", "Due date followed", "Follow-up scheduled", "Invoiced from the delivery"]
CW, CH = 820, 150
YS = [745, 930, 1115, 1300]
CX = 470
TAPX = 900   # where the Vendo card hovers (right side)

def item_front(i, fixed):
    word, sent, leak, bg, fg, ok = ITEMS[i]
    def draw(ctx, x, y, w, h):
        # small icon
        ix, iy = x + 40, y + 35
        rrect(ctx, ix, iy, 80, 80, 20); ctx.set_source_rgb(*lerp_col(bg, MINTBG, fixed)); ctx.fill()
        ctx.set_source_rgb(*lerp_col(fg, DEEP, fixed)); ctx.set_line_width(5)
        if i == 0:   # cheque
            rrect(ctx, ix + 14, iy + 24, 52, 32, 6); ctx.stroke(); ctx.move_to(ix + 24, iy + 46); ctx.line_to(ix + 46, iy + 46); ctx.stroke()
        elif i == 3:  # box
            ctx.rectangle(ix + 18, iy + 26, 44, 34); ctx.stroke(); ctx.move_to(ix + 18, iy + 38); ctx.line_to(ix + 62, iy + 38); ctx.stroke()
        else:        # document
            rrect(ctx, ix + 22, iy + 16, 36, 48, 6); ctx.stroke()
            for k in range(2): ctx.move_to(ix + 30, iy + 32 + k*12); ctx.line_to(ix + 50, iy + 32 + k*12); ctx.stroke()
        text_at(ctx, word, x + 150, y + 68, INK, PJS_B, 38)
        group(ctx, 1 - fixed, lambda c: text_at(c, sent, x + 150, y + 112, GREY, PJS_S, 28))
        group(ctx, fixed, lambda c: text_at(c, FIXED_LINES[i], x + 150, y + 112, DEEP, PJS_S, 28))
        font(ctx, PJS_B[0], 26, True)
        w1 = max(ctx.text_extents(leak).x_advance, ctx.text_extents(ok).x_advance) + 40
        tx = x + w - 44 - w1
        group(ctx, 1 - fixed, lambda c: tag(c, leak, tx, y + 50, bg, fg, 26, 50))
        group(ctx, fixed, lambda c: tag(c, ok, tx, y + 50, MINT, INK, 26, 50))
    return draw

def item_back(ctx, x, y, w, h):
    rrect(ctx, x, y, w, h, 30); ctx.set_source_rgb(*hx("#E9EAE5")); ctx.fill()
    text_at(ctx, "?", x + w/2, y + h/2 + 22, hx("#B9BAB3"), HEAD, 64, anchor="c")

def tap_card(ctx, cx, cy, sc, ringf, pop, alpha, ripple):
    if alpha <= 0: return
    w, h = 250, 158
    ctx.save(); ctx.translate(cx, cy); ctx.scale(sc, sc)
    s, pad = shadow(w, h, 26); ctx.set_source_surface(s, -w/2 - pad, -h/2 - pad + 20); ctx.paint_with_alpha(alpha)
    rrect(ctx, -w/2, -h/2, w, h, 26); ctx.set_source_rgba(*INK, alpha); ctx.fill()
    # ring (light on ink) + mint dot
    rx, ry, r = -w/2 + 62, 0, 30
    ctx.set_line_width(9)
    ctx.set_source_rgba(*LIGHT_C, 0.18 * alpha); ctx.new_path(); ctx.arc(rx, ry, r, 0, 2*math.pi); ctx.stroke()
    if ringf > 0.001:
        ctx.set_source_rgba(*LIGHT_C, alpha); ctx.new_path()
        if ringf >= 0.999: ctx.arc(rx, ry, r, 0, 2*math.pi)
        else: ctx.arc(rx, ry, r, -math.pi/2, -math.pi/2 + 2*math.pi*ringf)
        ctx.stroke()
    if pop > 0:
        ctx.set_source_rgba(*MINT, alpha); ctx.new_path(); ctx.arc(rx, ry, r*0.5*max(0, back(pop, 2.2)), 0, 2*math.pi); ctx.fill()
    text_at(ctx, "Vendo", -w/2 + 112, 12, LIGHT_C, ("Outfit Thin", True), 40, alpha)
    ctx.restore()
    if ripple > 0:
        ctx.set_source_rgba(*MINT, 0.5 * (1 - ripple)); ctx.set_line_width(6)
        ctx.new_path(); ctx.arc(cx - 50, cy + 40, 40 + 120 * ripple, 0, 2*math.pi); ctx.stroke()

LIGHT_C = hx("#F7F8F5")

def tap_pos(t):
    """Card position: hovers above item i before tapping it at time T."""
    seq = [(0.0, (TAPX, 520 + 400))]  # start (off, below headline)
    for T, y in zip(TAP1, YS): seq.append((T, (TAPX, y)))
    seq.append((8.9, (TAPX, 1500)))
    for T, y in zip(TAP2, YS): seq.append((T, (TAPX, y)))
    seq.append((12.6, (TAPX, 1500)))
    pos = seq[0][1]
    for (ta, pa), (tb, pb) in zip(seq, seq[1:]):
        if t >= tb: pos = pb; continue
        if t >= ta:
            k = eio(seg(t, ta + 0.15, tb - 0.05)); pos = (lerp(pa[0], pb[0], k), lerp(pa[1], pb[1], k)); break
    return pos

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    background(ctx)
    for hl in HEADS: headline(ctx, t, *hl)
    out = eio(seg(t, T0, T0 + 0.45))

    # item cards: appear face down, flip on tap 1, turn mint on tap 2
    for i, y in enumerate(YS):
        a = eo(seg(t, 1.1 + 0.12*i, 1.6 + 0.12*i)) * (1 - out)
        if a <= 0: continue
        T = TAP1[i]
        fl = seg(t, T + 0.05, T + 0.4)           # flip progress
        sx = abs(math.cos(math.pi * fl))
        fixed = eo(seg(t, TAP2[i] + 0.05, TAP2[i] + 0.35))
        draw = item_back if fl < 0.5 else item_front(i, fixed)
        bump = 1 - 0.04 * math.sin(math.pi * seg(t, T, T + 0.2)) - 0.03 * math.sin(math.pi * seg(t, TAP2[i], TAP2[i] + 0.2))
        ctx.save(); ctx.translate(CX, y + (1 - a) * 40); ctx.scale(max(sx, 0.02) * bump, bump); ctx.translate(-CX, -y)
        card(ctx, CX, y, CW, CH, 0, 1, a, draw, r=30, fill=WHITE)
        ctx.restore()

    # the Vendo payment card
    if t < T0 + 0.5:
        x, y = tap_pos(t)
        a = eo(seg(t, 1.8, 2.4)) * (1 - out)
        taps = TAP1 + TAP2
        press = max([math.sin(math.pi * seg(t, T - 0.05, T + 0.2)) for T in taps] + [0])
        rip = max([seg(t, T, T + 0.5) if T <= t <= T + 0.5 else 0 for T in TAP2] + [0])
        rf = sum(eio(seg(t, T, T + 0.35)) for T in TAP2) / 4
        pop = seg(t, *POP)
        tap_card(ctx, x + 40, y - 30 + press * 30, 1 - 0.08 * press, rf, pop, a, rip)

    # ring flies from the card into the logo
    cx_, cy_ = tap_pos(T0)
    logo_end(ctx, t, T0, (cx_ + 40 - 125 + 62, cy_ - 30), 30, 9, "Book your demo", "link in bio")
    return surf

SCENES = [(0, 2.9), (2.9, 6.1), (6.1, 9.4), (9.4, 13.3), (13.3, DUR)]
if __name__ == "__main__":
    if sys.argv[1:2] == ["stills"]: stills(frame, map(float, sys.argv[2:]), HERE, "l3")
    else: render(frame, SCENES, "launch3_silent.mp4", HERE, "l3")
