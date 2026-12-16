"""Shared pieces for the launch reels: background, ring, Vendo logo ending, scene renderer."""
import math, os, subprocess, sys
import cairo
from render_v3 import (W, H, FPS, INK, MINT, DEEP, WHITE, GREY, SOFT, MINTBG, hx, S, WX, O, CY,
                       clamp, seg, eo, eio, back, lerp, font, rrect, shadow, text_at, LETTERS, draw_partial,
                       HEAD, PJS_B, PJS_S)

AMBER, AMBERBG = hx("#E0A21F"), hx("#FDF1D6")
CORAL, CORALBG = hx("#D9573F"), hx("#FBE1DB")
GREYBG = hx("#F0F1ED")
O_END = (W/2 + (O[0] - WX) * S, CY + (O[1] - 100) * S)

def background(ctx):
    g = cairo.RadialGradient(W/2, 800, 50, W/2, 1000, 1300)
    g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(1, *hx("#EEF0EA"))
    ctx.set_source(g); ctx.paint()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)

def ring(ctx, cx, cy, r, lw, fill, track=0.08, dot=0.0, glow=0.0, alpha=1.0):
    if alpha <= 0: return
    ctx.set_line_width(lw)
    if track > 0:
        ctx.set_source_rgba(*INK, track * alpha); ctx.new_path(); ctx.arc(cx, cy, r, 0, 2*math.pi); ctx.stroke()
    if glow > 0.01:
        g = cairo.RadialGradient(cx, cy, r * 0.4, cx, cy, r * 1.7)
        g.add_color_stop_rgba(0, *MINT, glow * alpha); g.add_color_stop_rgba(1, *MINT, 0)
        ctx.set_source(g); ctx.new_path(); ctx.arc(cx, cy, r * 1.7, 0, 2*math.pi); ctx.fill()
    if fill > 0.001:
        ctx.set_source_rgba(*INK, alpha); ctx.new_path()
        if fill >= 0.999: ctx.arc(cx, cy, r, 0, 2*math.pi)
        else: ctx.arc(cx, cy, r, -math.pi/2, -math.pi/2 + 2*math.pi*fill)
        ctx.stroke()
    if dot > 0:
        ctx.set_source_rgba(*MINT, alpha); ctx.new_path(); ctx.arc(cx, cy, r * 0.5 * dot, 0, 2*math.pi); ctx.fill()

def pill(ctx, label, cx, top, a, fam=PJS_B, size=42, bg=MINT, fg=INK, pad=110, h=108, shadow_on=True):
    if a <= 0: return
    font(ctx, fam[0], size, fam[1]); tw = ctx.text_extents(label).x_advance
    pw = tw + pad; px = cx - pw/2
    if shadow_on:
        s_, p = shadow(pw, h, h/2); ctx.set_source_surface(s_, px - p, top - p + 16); ctx.paint_with_alpha(a)
    rrect(ctx, px, top, pw, h, h/2); ctx.set_source_rgba(*bg, a); ctx.fill()
    ctx.set_source_rgba(*fg, a); ctx.move_to(cx - tw/2, top + h/2 + size * 0.36); ctx.show_text(label)

def logo_end(ctx, t, T0, start, r0, lw0, cta, sub=None):
    """Ring (full, mint centre) flies from `start` into the wordmark 'o', 'vend' draws in,
    then 'by Nodal' and the CTA pill. Same motion as the Vendo end card."""
    if t < T0: return
    m = eio(seg(t, T0, T0 + 1.1))
    cx, cy = lerp(start[0], O_END[0], m), lerp(start[1], O_END[1], m)
    r, lw = lerp(r0, 50 * S, m), lerp(lw0, 8 * S, m)
    ring(ctx, cx, cy, r, lw, 1.0, track=0, dot=1.0)
    ctx.save(); ctx.translate(W/2 - WX * S, CY - 100 * S); ctx.scale(S, S)
    ctx.set_line_width(8); ctx.set_source_rgb(*INK)
    for i, (key, polys) in enumerate(LETTERS.items()):
        p = eo(seg(t, T0 + 0.4 + 0.1*i, T0 + 0.85 + 0.1*i))
        if p > 0: draw_partial(ctx, polys, p)
    ctx.restore()
    a = eo(seg(t, T0 + 1.1, T0 + 1.5))
    if a > 0:
        text_at(ctx, "by Nodal", W/2 + (552 - WX) * S, CY + 92*S + 22*(1 - a), GREY, ("Outfit Thin Thin", False), 36, a, "r")
    c = eo(seg(t, T0 + 1.35, T0 + 1.85))
    pill(ctx, cta, W/2, 1180 + 24*(1 - c), c)
    if sub:
        d = eo(seg(t, T0 + 1.55, T0 + 2.05))
        if d > 0: text_at(ctx, sub, W/2, 1350 + 16*(1 - d), GREY, PJS_S, 34, d, "c")

def group(ctx, a, fn, *args):
    """Draw fn(ctx, *args) with overall opacity a."""
    if a <= 0.002: return
    ctx.push_group(); fn(ctx, *args); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def render(frame, scenes, name, here, prefix):
    for i, (a, b) in enumerate(scenes):
        final, tmp = os.path.join(here, f"{prefix}_{i}.mp4"), os.path.join(here, f"{prefix}_{i}.tmp.mp4")
        pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                               "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "16", "-preset", "veryfast",
                               "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
        for n in range(round(a*FPS), round(b*FPS)): pr.stdin.write(bytes(frame(n/FPS).get_data()))
        pr.stdin.close()
        if pr.wait() == 0: os.replace(tmp, final)
        else: sys.exit(f"scene {i} failed")
    lst = os.path.join(here, f"{prefix}_list.txt")
    with open(lst, "w") as fh:
        for i in range(len(scenes)): fh.write(f"file '{prefix}_{i}.mp4'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                    os.path.join(here, name)], check=True)

def stills(frame, ts, here, prefix):
    for t in ts: frame(t).write_to_png(os.path.join(here, f"{prefix}_{t:05.2f}.png"))
