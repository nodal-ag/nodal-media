"""Vendo launch video 1 - 'Vendo is here'. 1080x1920, 30 fps."""
import math, os, sys
import cairo
from endcard import *
from render_v3 import headline, card

HERE = os.path.dirname(os.path.abspath(__file__))
STEPS = [0.0, 6.0, 9.6, 13.9, 19.4]      # step starts; logo at T0
T0 = 22.8
DUR = 28.5
HEADS = [
    (["From the first call", "to the paid invoice."], 0.15, 5.75, 100, "paid invoice."),
    (["Your calls for the day", "are ready."], 6.0, 9.35, 96, None),
    (["No follow-up", "is forgotten."], 9.6, 13.65, 100, None),
    (["The quote becomes", "the invoice."], 13.9, 19.15, 100, "invoice."),
    (["You know who owes you,", "and when."], 19.4, 22.55, 92, None),
]
QUARTERS = [(6.4, 7.0), (10.0, 10.6), (14.3, 14.9), (19.8, 20.4)]
POP = (20.4, 20.85)
CARD = (540, 1230, 900, 480)

def tag(ctx, label, x, y, bg, fg, size=24, h=46):
    font(ctx, PJS_B[0], size, True); tw = ctx.text_extents(label).x_advance
    rrect(ctx, x, y, tw + 36, h, h/2); ctx.set_source_rgb(*bg); ctx.fill()
    ctx.set_source_rgb(*fg); ctx.move_to(x + 18, y + h/2 + size*0.36); ctx.show_text(label)
    return tw + 36

def bar(ctx, x, y, w, h=16, col=hx("#D9DAD5")):
    rrect(ctx, x, y, w, h, h/2); ctx.set_source_rgb(*col); ctx.fill()

# ---- card contents (lt = seconds since the step started) ----
def c_today(ctx, x, y, w, h, lt):
    text_at(ctx, "Today", x + 44, y + 76, INK, PJS_B, 42)
    tag(ctx, "3 calls", x + w - 160, y + 42, GREYBG, GREY)
    rows = [("Follow-up due", AMBERBG, AMBER), ("New prospect", MINTBG, DEEP), ("Call back", GREYBG, INK)]
    for i, (lab, bg, fg) in enumerate(rows):
        a = eo(seg(lt, 0.3 + 0.18*i, 0.8 + 0.18*i))
        if a <= 0: continue
        ry = y + 130 + i*104 + (1 - a) * 20
        def row(ctx):
            ctx.set_source_rgb(*hx("#E4E6E1")); ctx.new_path(); ctx.arc(x + 76, ry + 36, 30, 0, 2*math.pi); ctx.fill()
            bar(ctx, x + 124, ry + 18, [190, 160, 210][i], 18, hx("#CFD1CB")); bar(ctx, x + 124, ry + 46, [130, 170, 120][i], 14)
            tag(ctx, lab, x + 380, y + 130 + i*104 + 14 + (1 - a)*20, bg, fg)
            font(ctx, PJS_B[0], 26, True); bw = ctx.text_extents("Call").x_advance + 56
            rrect(ctx, x + w - 44 - bw, ry + 12, bw, 50, 25); ctx.set_source_rgb(*MINT); ctx.fill()
            ctx.set_source_rgb(*INK); ctx.move_to(x + w - 44 - bw + 28, ry + 46); ctx.show_text("Call")
        group(ctx, a, row)

def c_follow(ctx, x, y, w, h, lt):
    text_at(ctx, "Next follow-up", x + 44, y + 70, SOFT, PJS_S, 28)
    a = eo(seg(lt, 0.2, 0.6))
    if a > 0: group(ctx, a, lambda c: tag(c, "Thursday, 10:00", x + 44, y + 92, AMBERBG, AMBER, 28, 54))
    b = eo(seg(lt, 0.7, 1.3))
    if b > 0:
        def bubble(ctx):
            bx, by, bw, bh = x + 44, y + 180 + (1 - b) * 24, w - 88, 170
            rrect(ctx, bx, by, bw, bh, 28); ctx.set_source_rgb(*hx("#E3F7EC")); ctx.fill()
            text_at(ctx, "WhatsApp message, ready to send", bx + 32, by + 46, DEEP, PJS_B, 24)
            text_at(ctx, "Hello, as promised, here is the quote", bx + 32, by + 96, INK, PJS_S, 30)
            text_at(ctx, "we discussed. Talk soon.", bx + 32, by + 138, INK, PJS_S, 30)
        group(ctx, b, bubble)
    c = eo(seg(lt, 1.6, 2.0))
    if c > 0:
        group(ctx, c, lambda ct: pill(ct, "Send", x + w - 130, y + h - 92, 1, size=28, h=60, pad=80, shadow_on=False))

def c_invoice(ctx, x, y, w, h, lt):
    a = eo(seg(lt, 0.15, 0.5))
    if a > 0: group(ctx, a, lambda c: tag(c, "Lead won", x + 44, y + 44, MINTBG, DEEP, 28, 54))
    labels = ["Quote", "Order", "Delivery", "Invoice"]
    tw, th, gap = 170, 210, 40
    x0 = x + (w - (4*tw + 3*gap)) / 2; ty = y + 150
    for i, lab in enumerate(labels):
        on = eo(seg(lt, 0.7 + 0.75*i, 1.1 + 0.75*i))
        rrect(ctx, x0 + i*(tw + gap), ty, tw, th, 20)
        ctx.set_source_rgb(*lerp_col(GREYBG, WHITE, on)); ctx.fill_preserve()
        ctx.set_line_width(lerp(2, 4, on)); ctx.set_source_rgb(*lerp_col(hx("#DADBD6"), INK, on)); ctx.stroke()
        tx = x0 + i*(tw + gap)
        rrect(ctx, tx + 24, ty + 26, tw - 48, 14, 7); ctx.set_source_rgb(*lerp_col(hx("#D9DAD5"), MINT, on)); ctx.fill()
        for j in range(3): bar(ctx, tx + 24, ty + 62 + j*28, [tw - 60, tw - 80, tw - 100][j], 12)
        text_at(ctx, lab, tx + tw/2, ty + th - 30, lerp_col(SOFT, INK, on), PJS_B, 26, anchor="c")
        if i < 3:
            ar = eo(seg(lt, 1.1 + 0.75*i, 1.4 + 0.75*i))
            ctx.set_source_rgba(*INK, 0.25 + 0.75*ar); ctx.set_line_width(4)
            ax = tx + tw + 8; ay = ty + th/2
            ctx.new_path(); ctx.move_to(ax, ay); ctx.line_to(ax + gap - 16, ay); ctx.stroke()
            ctx.new_path(); ctx.move_to(ax + gap - 26, ay - 9); ctx.line_to(ax + gap - 16, ay); ctx.line_to(ax + gap - 26, ay + 9); ctx.stroke()
    d = eo(seg(lt, 3.4, 3.8))
    if d > 0: group(ctx, d, lambda c: text_at(c, "Nothing retyped.", x + w/2, y + h - 36, DEEP, PJS_B, 30, anchor="c"))

def c_collect(ctx, x, y, w, h, lt):
    text_at(ctx, "Payments", x + 44, y + 76, INK, PJS_B, 42)
    rows = [("Cheque", "Due today", AMBERBG, AMBER), ("Invoice", "Late", CORALBG, CORAL), ("Cheque", "To cash", GREYBG, GREY)]
    cashed = eo(seg(lt, 1.0, 1.4))
    for i, (kind, st, bg, fg) in enumerate(rows):
        a = eo(seg(lt, 0.15 + 0.15*i, 0.6 + 0.15*i))
        if a <= 0: continue
        ry = y + 130 + i*104
        def row(ctx):
            text_at(ctx, kind, x + 44, ry + 44, INK, PJS_B, 30)
            bar(ctx, x + 200, ry + 28, [170, 140, 190][i], 18, hx("#CFD1CB"))
            if i == 2:
                font(ctx, PJS_B[0], 24, True)
                w1 = ctx.text_extents("Cashed").x_advance + 36
                group(ctx, 1 - cashed, lambda c: tag(c, st, x + w - 44 - w1, ry + 14, bg, fg))
                group(ctx, cashed, lambda c: tag(c, "Cashed", x + w - 44 - w1, ry + 14, MINT, INK))
            else:
                font(ctx, PJS_B[0], 24, True); tw = ctx.text_extents(st).x_advance + 36
                tag(ctx, st, x + w - 44 - tw, ry + 14, bg, fg)
        group(ctx, a, row)

def lerp_col(a, b, k): return tuple(lerp(a[i], b[i], k) for i in range(3))

CONTENTS = [(STEPS[1], STEPS[2], c_today), (STEPS[2], STEPS[3], c_follow),
            (STEPS[3], STEPS[4], c_invoice), (STEPS[4], T0 + 0.5, c_collect)]

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    background(ctx)
    for hl in HEADS: headline(ctx, t, *hl)

    # the main card, content changes per step
    ca = back(seg(t, STEPS[1], STEPS[1] + 0.6)) if t >= STEPS[1] else 0
    out = eio(seg(t, T0, T0 + 0.45))
    cx, cy, cw, ch = CARD
    if ca > 0 and out < 1:
        def draw(ctx, x, y, w, h):
            for a0, b0, fn in CONTENTS:
                if a0 - 0.01 <= t <= b0 + 0.3:
                    al = eo(seg(t, a0, a0 + 0.35)) * (1 - eio(seg(t, b0 - 0.1, b0 + 0.2)))
                    group(ctx, al, fn, x, y, w, h, t - a0)
        card(ctx, cx, cy + (1 - min(ca, 1)) * 60 - out * 30, cw, ch, 0, lerp(0.9, 1, min(ca, 1)), min(1, ca) * (1 - out), draw, r=44)

    # the ring: big alone at first, then above the card; fills a quarter per step
    k = eio(seg(t, 5.5, 6.2))
    rx, ry = 540, lerp(940, 770, k); r, lw = lerp(170, 110, k), lerp(34, 22, k)
    f = sum(eio(seg(t, a, b)) for a, b in QUARTERS) / 4
    pop = seg(t, *POP)
    if t < T0:
        ring(ctx, rx, ry, r, lw, f, track=0.08 * seg(t, 0.1, 0.7), dot=max(0, back(pop, 2.2)),
             glow=math.sin(math.pi * pop) * 0.3)
    logo_end(ctx, t, T0, (rx, ry), r, lw, "Book your 30-minute demo", "link in bio")
    return surf

SCENES = [(0, 6.0), (6.0, 9.6), (9.6, 13.9), (13.9, 19.4), (19.4, 22.8), (22.8, DUR)]
if __name__ == "__main__":
    if sys.argv[1:2] == ["stills"]: stills(frame, map(float, sys.argv[2:]), HERE, "l1")
    else: render(frame, SCENES, "launch1_silent.mp4", HERE, "l1")
