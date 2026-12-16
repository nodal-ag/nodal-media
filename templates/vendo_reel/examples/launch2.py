"""Vendo launch video 2 - 'A demo with your own clients'. 1080x1920, 30 fps."""
import math, os, sys
import cairo
from endcard import *
from render_v3 import headline, card, excel
from launch1 import tag, bar, lerp_col
import render_v3; render_v3.XLS_NAME = "your_prospects.xlsx"

HERE = os.path.dirname(os.path.abspath(__file__))
T0 = 17.9
DUR = 23.0
HEADS = [
    (["Want to see Vendo", "before you subscribe?"], 0.15, 3.15, 96, "Vendo"),
    (["Book a 30-minute demo", "with our team."], 3.4, 7.35, 92, "30-minute demo"),
    (["We use your", "own clients."], 7.6, 13.35, 104, "own clients."),
    (["See it work for you,", "then decide."], 13.6, 17.65, 96, "then decide."),
]
STAGES = ["Prospect", "Contacted", "Lead", "Quote sent", "Paid"]
QUARTERS = [(14.2, 14.65), (14.85, 15.3), (15.5, 15.95), (16.15, 16.6)]
POP = (16.6, 17.05)

def calendar(ctx, x, y, w, h, lt):
    text_at(ctx, "Demo with the Vendo team", x + 44, y + 74, INK, PJS_B, 36)
    tag(ctx, "30 min", x + w - 170, y + 38, MINTBG, DEEP, 26, 52)
    days = ["Mon", "Tue", "Wed", "Thu", "Fri"]; times = ["10:00", "14:00", "16:00"]
    cw = (w - 88 - 4*16) / 5
    for d, day in enumerate(days):
        dx = x + 44 + d * (cw + 16)
        text_at(ctx, day, dx + cw/2, y + 150, SOFT, PJS_S, 26, anchor="c")
        for s_, tm in enumerate(times):
            sy = y + 180 + s_ * 74
            chosen = (d, s_) == (2, 1)
            k = eo(seg(lt, 1.2, 1.6)) if chosen else 0
            rrect(ctx, dx, sy, cw, 56, 16); ctx.set_source_rgb(*lerp_col(GREYBG, MINT, k)); ctx.fill()
            text_at(ctx, tm, dx + cw/2, sy + 37, lerp_col(GREY, INK, k), PJS_B, 24, anchor="c")
    b = eo(seg(lt, 1.6, 2.0))
    if b > 0: group(ctx, b, lambda c: text_at(c, "Booked: Wednesday, 14:00", x + w/2, y + h - 30, DEEP, PJS_B, 30, anchor="c"))

def mini_client(ctx, x, y, w, h, lt=0):
    ring(ctx, x + 70, y + h/2, 38, 9, 0, track=0.1)
    bar(ctx, x + 130, y + h/2 - 22, 110, 18, hx("#CFD1CB")); bar(ctx, x + 130, y + h/2 + 8, 80, 14)

def quote(ctx, x, y, w, h, lt=0):
    text_at(ctx, "Your first quote", x + 40, y + 70, INK, PJS_B, 36)
    tag(ctx, "Ready", x + w - 150, y + 36, MINT, INK, 26, 50)
    for j in range(3):
        bar(ctx, x + 40, y + 120 + j*40, [300, 240, 270][j], 16, hx("#D9DAD5")); bar(ctx, x + w - 140, y + 120 + j*40, 90, 16)
    ctx.set_source_rgb(*hx("#E6E7E2")); ctx.rectangle(x + 40, y + 240, w - 80, 2); ctx.fill()
    text_at(ctx, "Total", x + 40, y + 282, GREY, PJS_B, 28); bar(ctx, x + w - 180, y + 264, 130, 22, INK)

def client_big(ctx, x, y, w, h, lt, k):
    text_at(ctx, "One of your clients", x + 290, y + 104, INK, PJS_B, 40)
    text_at(ctx, "Status", x + 290, y + 156, SOFT, PJS_S, 26)
    for i in range(5):
        a = clamp(1 - abs(k - i) * 2.2)
        if a > 0: text_at(ctx, STAGES[i], x + 290, y + 206 + (i - k) * 30, DEEP, PJS_B, 38, a)

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    background(ctx)
    for hl in HEADS: headline(ctx, t, *hl)

    # hook: an empty ring, softly breathing
    hk = 1 - eio(seg(t, 3.2, 3.7))
    if hk > 0:
        br = 1 + 0.03 * math.sin(t * 3)
        ring(ctx, 540, 1000, 170 * br, 34, 0, track=0.1 * seg(t, 0.1, 0.6), alpha=hk)

    # booking card
    a = back(seg(t, 3.45, 4.05)) if t >= 3.45 else 0
    o = eio(seg(t, 7.3, 7.7))
    if a > 0 and o < 1:
        card(ctx, 540, 1150 + (1 - min(a, 1)) * 60 - o * 40, 900, 560, 0, lerp(0.9, 1, min(a, 1)), min(1, a) * (1 - o),
             lambda c, x, y, w, h: calendar(c, x, y, w, h, t - 3.45), r=44)

    # their prospect file -> client cards -> first quote
    fa = eo(seg(t, 7.65, 8.2)); fo = eio(seg(t, 9.0, 9.4))
    if fa > 0 and fo < 1:
        card(ctx, 540, 1100 + (1 - fa) * 80, 520, 330, -4 * (1 - fo), 1 - 0.3 * fo, fa * (1 - fo), excel)
    mo = eio(seg(t, 13.3, 13.7))
    for i in range(3):
        ma = back(seg(t, 9.1 + 0.15*i, 9.6 + 0.15*i)) if t >= 9.1 + 0.15*i else 0
        if ma > 0 and mo < 1:
            card(ctx, 225 + i*315, 1010 + (1 - min(ma, 1)) * 40, 290, 150, 0, lerp(0.8, 1, min(ma, 1)),
                 min(1, ma) * (1 - mo), mini_client, r=28)
    qa = back(seg(t, 10.9, 11.5)) if t >= 10.9 else 0
    if qa > 0 and mo < 1:
        card(ctx, 540, 1330 + (1 - min(qa, 1)) * 60, 640, 320, 0, lerp(0.9, 1, min(qa, 1)), min(1, qa) * (1 - mo),
             quote, r=36)

    # one client card; its ring fills to paid
    k = sum(eio(seg(t, a_, b_)) for a_, b_ in QUARTERS)
    ca = back(seg(t, 13.55, 14.15)) if t >= 13.55 else 0
    out = eio(seg(t, T0, T0 + 0.45))
    rx, ry = 540 - 450 + 150, 1060 - 40
    if ca > 0 and out < 1:
        card(ctx, 540, 1060 + (1 - min(ca, 1)) * 60 - out * 30, 900, 330, 0, lerp(0.9, 1, min(ca, 1)), min(1, ca) * (1 - out),
             lambda c, x, y, w, h: client_big(c, x, y, w, h, t, k), r=44)
        if t < T0:
            pop = seg(t, *POP)
            ring(ctx, rx, ry + (1 - min(ca, 1)) * 60, 92, 18, k / 4, track=0.08, dot=max(0, back(pop, 2.2)),
                 glow=math.sin(math.pi * pop) * 0.3, alpha=min(1, ca))
    logo_end(ctx, t, T0, (rx, ry), 92, 18, "Book your demo", "link in bio")
    return surf

SCENES = [(0, 3.4), (3.4, 7.6), (7.6, 13.5), (13.5, 17.9), (17.9, DUR)]
if __name__ == "__main__":
    if sys.argv[1:2] == ["stills"]: stills(frame, map(float, sys.argv[2:]), HERE, "l2")
    else: render(frame, SCENES, "launch2_silent.mp4", HERE, "l2")
