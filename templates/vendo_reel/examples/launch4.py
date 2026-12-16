"""Vendo trend reel - hidden-message reveal: '5 signs your sales are leaking'. 1080x1920, 30 fps."""
import math, os, sys
import cairo
from endcard import *
from render_v3 import headline

HERE = os.path.dirname(os.path.abspath(__file__))
T0, DUR = 17.8, 22.5
HEADS = [
    (["5 signs your sales", "are leaking."], 0.15, 11.75, 100, "leaking."),
    (["Vendo closes them", "one by one."], 12.0, 17.6, 100, "one by one."),
]
SIGNS = ["Your quotes live in Excel.",
         "Nobody knows who called whom.",
         "Follow-ups depend on memory.",
         "Cheques sit in a drawer.",
         "You see your numbers at month end."]
FIXES = ["Quotes from the client card", "Every call outcome saved", "Every follow-up has a date",
         "Cheques followed until cashed", "One live dashboard"]
REVEAL = [2.6, 4.4, 6.2, 8.0, 9.8]       # decode starts
CLOSE = [13.8, 14.35, 14.9, 15.45, 16.0]  # ring closes
POP = (16.0, 16.5)
X0, Y0, DY = 210, 760, 156
FS = 46
GLYPHS = "#%&@$*?!/<>=+"

def glyph(i, n):
    return GLYPHS[(i * 7 + n * 13) % len(GLYPHS)]

def sign_line(ctx, t, k):
    y = Y0 + k * DY
    T = REVEAL[k]; s = SIGNS[k]
    appear = eo(seg(t, 1.0 + 0.1*k, 1.5 + 0.1*k))
    if appear <= 0: return
    close = eo(seg(t, CLOSE[k], CLOSE[k] + 0.35))
    # number / ring column
    if close < 1:
        text_at(ctx, f"0{k+1}", 92, y, DEEP, HEAD, 40, appear * (1 - close))
    rf = eio(seg(t, CLOSE[k] - 0.05, CLOSE[k] + 0.35))
    if rf > 0 and not (k == 4 and t >= T0):
            ring(ctx, 122, y - 15, 22, 7, rf, track=0.1 * close, dot=max(0, back(seg(t, CLOSE[k] + 0.3, CLOSE[k] + 0.6), 2.2)))
    # decoded text: per-char reveal + redaction bar ahead of it
    font(ctx, HEAD[0], FS, True)
    full = sum(ctx.text_extents(c).x_advance for c in s)
    n = int(t * 15)
    chars = len(s); per = 0.032
    shown = clamp((t - T) / (per * chars + 0.001))
    upto = int(shown * chars + 0.0001)
    x = X0
    col = lerp_c(INK, SOFT, close)
    for i, ch in enumerate(s):
        w = ctx.text_extents(ch).x_advance if ch != " " else ctx.text_extents(" ").x_advance
        if i < upto:
            ctx.set_source_rgba(*col, appear); ctx.move_to(x, y); ctx.show_text(ch)
        elif i < upto + 3 and t >= T and ch != " ":
            ctx.set_source_rgba(*DEEP, appear); ctx.move_to(x, y); ctx.show_text(glyph(i, n))
        x += ctx.text_extents(ch).x_advance
    # redaction bar covering what is not revealed yet
    covered_from = X0 + sum(ctx.text_extents(c).x_advance for c in s[:min(chars, upto + 3)]) if t >= T else X0
    if covered_from < X0 + full - 1:
        rrect(ctx, covered_from - 4, y - FS * 0.82, X0 + full - covered_from + 8, FS * 1.08, 10)
        ctx.set_source_rgba(*INK, appear); ctx.fill()
    # strike + fix line
    if close > 0:
        font(ctx, HEAD[0], FS, True)
        ctx.set_source_rgba(*SOFT, 0.9); ctx.set_line_width(4)
        ctx.new_path(); ctx.move_to(X0, y - FS * 0.32); ctx.line_to(X0 + full * close, y - FS * 0.32); ctx.stroke()
        text_at(ctx, FIXES[k], X0, y + 50 + (1 - close) * 14, DEEP, PJS_S, 32, close)

def lerp_c(a, b, k): return tuple(lerp(a[i], b[i], k) for i in range(3))

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    background(ctx)
    for hl in HEADS: headline(ctx, t, *hl)
    out = eio(seg(t, T0, T0 + 0.45))
    if out < 1:
        ctx.push_group()
        for k in range(5): sign_line(ctx, t, k)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(1 - out)
    logo_end(ctx, t, T0, (122, Y0 + 4 * DY - 15), 22, 7, "Book your demo", "link in bio")
    return surf

SCENES = [(0, 2.6), (2.6, 6.2), (6.2, 9.8), (9.8, 13.8), (13.8, T0), (T0, DUR)]
if __name__ == "__main__":
    if sys.argv[1:2] == ["stills"]: stills(frame, map(float, sys.argv[2:]), HERE, "l4")
    else: render(frame, SCENES, "launch4_silent.mp4", HERE, "l4")
