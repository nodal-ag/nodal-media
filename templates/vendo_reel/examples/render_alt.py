"""Vendo reel 1 - alternative: 'This is a client.' The mint dot is the client,
the ring is the journey, the full ring is the logo. 1080x1920, 30 fps, 15 s."""
import math, os, subprocess, sys
import cairo
from render_v3 import (W, H, FPS, INK, MINT, DEEP, WHITE, GREY, SOFT, MINTBG, PAPER, hx,
                       S, WX, O, CY, clamp, seg, eo, eio, back, lerp, font, rrect, shadow, card,
                       text_at, excel, notebook, whatsapp, headline, LETTERS, draw_partial, HEAD, PJS_B, PJS_S)

HERE = os.path.dirname(os.path.abspath(__file__))
RC = (540, 1010); R0, LW0 = 180, 36
T0 = 15.9
def off(x): return T0 + (x - 1.6)
LET_T = {"v": off(2.0), "e": off(2.1), "n": off(2.2), "d": off(2.3)}

HEADS = [
    (["This dot is one", "of your clients."], 0.25, 2.75, 100, "your clients."),
    (["It's easy to lose", "track of them."], 2.95, 6.9, 100, None),
    (["Vendo draws a ring", "around each one."], 7.15, 8.9, 96, "ring"),
    (["The ring fills as", "the sale moves on."], 9.05, 13.45, 92, "ring"),
    (["A full ring means", "a paid client."], 13.7, 15.75, 96, "paid client."),
]
QUARTERS = [(9.25, 9.95), (10.45, 11.15), (11.6, 12.3), (12.8, 13.5)]
VERBS = [("You call.", 9.1, 10.3), ("You follow up.", 10.3, 11.45), ("You send the quote.", 11.45, 12.65), ("You get paid.", 12.65, 15.6)]
CHIPS = ["Contacted", "Lead", "Quote sent", "Paid"]

def fill(t): return sum(eio(seg(t, a, b)) for a, b in QUARTERS) / 4

def big_word(ctx, t, word, a, b, y=1450, size=112):
    if t < a or t > b + 0.4: return
    p = eo(seg(t, a, a + 0.45)); q = eio(seg(t, b, b + 0.35))
    ctx.save(); ctx.rectangle(0, y - size, W, size * 1.25); ctx.clip()
    font(ctx, HEAD[0], size, True); tw = ctx.text_extents(word).x_advance
    if tw > 940: size = size * 940 / tw; font(ctx, HEAD[0], size, True); tw = ctx.text_extents(word).x_advance
    ctx.set_source_rgb(*INK); ctx.move_to(W/2 - tw/2, y + (1 - p) * size * 1.1 - q * size * 1.1)
    ctx.show_text(word); ctx.restore()

def chip(ctx, cx, cy, label, a, sc, paid=False):
    if a <= 0: return
    font(ctx, PJS_B[0], 28, True); tw = ctx.text_extents(label).x_advance
    w, h = tw + 48, 60
    ctx.save(); ctx.translate(cx, cy); ctx.scale(sc, sc)
    s, pad = shadow(w, h, h/2); ctx.set_source_surface(s, -w/2 - pad, -h/2 - pad + 12); ctx.paint_with_alpha(a * 0.7)
    rrect(ctx, -w/2, -h/2, w, h, h/2); ctx.set_source_rgba(*(MINT if paid else WHITE), a); ctx.fill()
    ctx.set_source_rgba(*(INK if paid else DEEP), a); ctx.move_to(-tw/2, 10); ctx.show_text(label)
    ctx.restore()

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    g = cairo.RadialGradient(W/2, 800, 50, W/2, 1000, 1300)
    g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(1, *hx("#EEF0EA"))
    ctx.set_source(g); ctx.paint()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for hl in HEADS: headline(ctx, t, *hl)
    if t < 7.0:   # small kicker under "Easy to lose."
        a = eo(seg(t, 3.4, 3.9)) * (1 - eio(seg(t, 6.6, 6.95)))
        if a > 0: text_at(ctx, "between a spreadsheet, a notebook and three chats", W/2, 640 + 16*(1 - a), GREY, PJS_S, 34, a, "c")

    # --- the client dot: pops, gets lost behind the tools, comes back ---
    m = eio(seg(t, T0, off(2.7)))                      # flight into the wordmark
    ox_end, oy_end = W/2 + (O[0] - WX) * S, CY + (O[1] - 100) * S
    path = [(3.0, RC), (3.8, (300, 900)), (4.8, (760, 1120)), (5.8, (380, 1290)), (7.0, RC)]
    dx, dy = RC
    for (ta, pa), (tb, pb) in zip(path, path[1:]):
        if ta <= t <= tb:
            k = eio(seg(t, ta, tb)); dx, dy = lerp(pa[0], pb[0], k), lerp(pa[1], pb[1], k)
    lost = seg(t, 3.1, 3.5) * (1 - seg(t, 6.7, 7.1))   # how hidden the dot is
    ring_k = eio(seg(t, 7.2, 7.9))                     # ring appears around the dot
    dr = lerp(64, R0 * 0.5, ring_k) * max(0, back(seg(t, 0.4, 0.9), 2.4)) if t < 1.0 else lerp(64, R0 * 0.5, ring_k)
    cx, cy = lerp(dx, ox_end, m), lerp(dy, oy_end, m)
    r = lerp(R0, 50 * S, m); lw = lerp(LW0, 8 * S, m); dr = lerp(dr, 25 * S, m)

    def draw_dot(alpha):
        if alpha <= 0 or dr <= 0: return
        pulse = 0.18 + 0.08 * math.sin(t * 4)
        gg = cairo.RadialGradient(cx, cy, 0, cx, cy, dr * 2.2)
        gg.add_color_stop_rgba(0, *MINT, pulse * alpha); gg.add_color_stop_rgba(1, *MINT, 0)
        ctx.set_source(gg); ctx.new_path(); ctx.arc(cx, cy, dr * 2.2, 0, 2*math.pi); ctx.fill()
        ctx.set_source_rgba(*MINT, alpha); ctx.new_path(); ctx.arc(cx, cy, dr, 0, 2*math.pi); ctx.fill()

    draw_dot(lerp(1, 0.55, lost))   # under the cards while lost

    # --- the tools: fly in, overlap the dot, blow away ---
    blow = eio(seg(t, 6.75, 7.35))
    specs = [(2.9, 300, 880, -8, 500, 330, excel, (-700, -300)),
             (3.05, 770, 1110, 7, 420, 350, notebook, (900, 100)),
             (3.2, 390, 1300, -4, 460, 320, whatsapp, (-500, 900))]
    for i, (ta, hx_, hy_, rot, w, h, fn, away) in enumerate(specs):
        a = eo(seg(t, ta, ta + 0.6))
        if a <= 0 or blow >= 1: continue
        fx = lerp(hx_ + (300 if i % 2 else -300) * (1 - a), hx_ + away[0], blow)
        fy = lerp(hy_ + math.sin(t * 1.4 + i * 2) * 8, hy_ + away[1], blow)
        card(ctx, fx, fy, w, h, rot + blow * (25 if i % 2 else -25), 1 + blow * 0.2, a * (1 - blow), fn,
             fill=PAPER if fn is notebook else WHITE)

    # --- the ring around the dot ---
    if ring_k > 0:
        ctx.set_line_width(lw)
        ctx.set_source_rgba(*INK, 0.08 * ring_k * (1 - m)); ctx.new_path()
        ctx.arc(cx, cy, r, -math.pi/2, -math.pi/2 + 2*math.pi*ring_k); ctx.stroke()
        f = fill(t)
        if f > 0.001:
            ctx.set_source_rgb(*INK); ctx.new_path()
            if f >= 0.999: ctx.arc(cx, cy, r, 0, 2*math.pi)
            else: ctx.arc(cx, cy, r, -math.pi/2, -math.pi/2 + 2*math.pi*f)
            ctx.stroke()
        # 'full' flash
        fl = seg(t, 13.5, 14.15)
        if 0 < fl < 1:
            gl = math.sin(math.pi * fl) * 0.35
            gg = cairo.RadialGradient(cx, cy, r * 0.6, cx, cy, r * 1.7)
            gg.add_color_stop_rgba(0, *MINT, gl); gg.add_color_stop_rgba(1, *MINT, 0)
            ctx.set_source(gg); ctx.new_path(); ctx.arc(cx, cy, r * 1.7, 0, 2*math.pi); ctx.fill()
    if t >= 7.0: draw_dot(1.0)

    # stage chips at the end of each quarter, verbs below
    fade = 1 - eio(seg(t, T0, T0 + 0.35))
    for i, (lab, (qa, qb)) in enumerate(zip(CHIPS, QUARTERS)):
        a = eo(seg(t, qb - 0.1, qb + 0.25)) * fade
        ang = -math.pi/2 + (i + 1) * math.pi/2
        d = R0 + 95
        chip(ctx, RC[0] + d*math.cos(ang) * (1.05 if i in (0, 2) else 1), RC[1] + d*math.sin(ang), lab, a,
             max(0, back(seg(t, qb - 0.1, qb + 0.3), 2)), paid=(i == 3))
    for v in VERBS: big_word(ctx, t, *v)

    # wordmark + end card (same motion as the Vendo end card)
    ctx.save(); ctx.translate(W/2 - WX * S, CY - 100 * S); ctx.scale(S, S)
    ctx.set_line_width(8); ctx.set_source_rgb(*INK)
    for key, polys in LETTERS.items():
        p = eo(seg(t, LET_T[key], LET_T[key] + 0.45))
        if p > 0: draw_partial(ctx, polys, p)
    ctx.restore()
    a = eo(seg(t, off(2.7), off(3.1)))
    if a > 0: text_at(ctx, "by Nodal", W/2 + (552 - WX) * S, CY + 92*S + 22*(1 - a), GREY, ("Outfit Thin Thin", False), 36, a, "r")
    b = eo(seg(t, off(2.85), off(3.35)))
    if b > 0: text_at(ctx, "Coming soon.", W/2, 1200 + 24*(1 - b), INK, HEAD, 72, b, "c")
    c = eo(seg(t, off(3.0), off(3.5)))
    if c > 0:
        font(ctx, PJS_B[0], 42, True); label = "Notify me · link in bio"
        tw = ctx.text_extents(label).x_advance; pw, ph = tw + 110, 108
        px, py = W/2 - pw/2, 1270 + 24*(1 - c)
        s_, pad = shadow(pw, ph, ph/2); ctx.set_source_surface(s_, px - pad, py - pad + 16); ctx.paint_with_alpha(c)
        rrect(ctx, px, py, pw, ph, ph/2); ctx.set_source_rgba(*MINT, c); ctx.fill()
        ctx.set_source_rgba(*INK, c); ctx.move_to(W/2 - tw/2, py + ph/2 + 15); ctx.show_text(label)
    return surf

SCENES = [(0.0, 2.9), (2.9, 7.1), (7.1, 9.1), (9.1, 13.6), (13.6, 15.9), (15.9, 19.5)]
NAME = "reelB_silent.mp4"

def render_scene(i, a, b):
    final, tmp = os.path.join(HERE, f"alt_{i}.mp4"), os.path.join(HERE, f"alt_{i}.tmp.mp4")
    pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "16", "-preset", "veryfast",
                           "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    for n in range(round(a*FPS), round(b*FPS)): pr.stdin.write(bytes(frame(n/FPS).get_data()))
    pr.stdin.close()
    if pr.wait() == 0: os.replace(tmp, final)
    else: sys.exit(f"scene {i} failed")

if __name__ == "__main__":
    if sys.argv[1:2] == ["stills"]:
        for t in map(float, sys.argv[2:]): frame(t).write_to_png(os.path.join(HERE, f"alt_{t:05.2f}.png"))
    else:
        for i, (a, b) in enumerate(SCENES): render_scene(i, a, b)
        with open(os.path.join(HERE, "altlist.txt"), "w") as fh:
            for i in range(len(SCENES)): fh.write(f"file 'alt_{i}.mp4'\n")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i",
                        os.path.join(HERE, "altlist.txt"), "-c", "copy", os.path.join(HERE, NAME)], check=True)
