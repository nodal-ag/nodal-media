"""Vendo reel 1 v3 - light, premium. 1080x1920, 30 fps, 15 s."""
import math, os, subprocess, sys
import cairo
import numpy as np
from PIL import Image, ImageFilter

W, H, FPS, DUR = 1080, 1920, 30, 15.0
HERE = os.path.dirname(os.path.abspath(__file__))
def hx(s): return tuple(int(s[i:i+2], 16) / 255 for i in (1, 3, 5))
INK, MINT, DEEP = hx("#0D0B1F"), hx("#2BC48A"), hx("#0E7A52")
LIGHT, WHITE, GREY = hx("#F7F8F5"), (1, 1, 1), hx("#6B6880")
LINE, SOFT, MINTBG = hx("#E6E7E2"), hx("#9C9AAD"), hx("#DDF5EA")
XLS, PAPER, WAG = hx("#1D7A45"), hx("#FFFDF6"), hx("#25A55F")

XLS_NAME = "clients_final_v3.xlsx"
S = 760 / 548; WX = 278; O = (498, 100); CY = 860

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def seg(t, a, b): return clamp((t - a) / (b - a))
def eo(x): return 1 - (1 - x) ** 4                       # ease out quart
def eio(x): return 4*x**3 if x < .5 else 1 - (-2*x + 2)**3 / 2
def back(x, s=1.7): x -= 1; return 1 + (s + 1) * x**3 + s * x**2
def lerp(a, b, k): return a + (b - a) * k

# ---------- helpers ----------
def font(ctx, fam, size, bold=False):
    ctx.select_font_face(fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
HEAD = ("Outfit Thin", True); PJS_B = ("Plus Jakarta Sans", True); PJS_S = ("Plus Jakarta Sans SemiBold", False)

def rrect(ctx, x, y, w, h, r):
    ctx.new_path()
    ctx.arc(x + w - r, y + r, r, -math.pi/2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi/2)
    ctx.arc(x + r, y + h - r, r, math.pi/2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 3*math.pi/2)
    ctx.close_path()

_shadows = {}
def shadow(w, h, r):
    key = (int(w), int(h), int(r))
    if key not in _shadows:
        pad = 90
        a = Image.new("L", (int(w) + 2*pad, int(h) + 2*pad), 0)
        from PIL import ImageDraw
        ImageDraw.Draw(a).rounded_rectangle([pad, pad, pad + w, pad + h], r, fill=255)
        wide = np.asarray(a.filter(ImageFilter.GaussianBlur(34))) * 0.13
        tight = np.asarray(a.filter(ImageFilter.GaussianBlur(8))) * 0.07
        al = np.clip(wide + tight, 0, 255).astype(np.uint8)
        arr = np.zeros((al.shape[0], al.shape[1], 4), np.uint8); arr[..., 3] = al
        arr[..., 0:3] = (al[..., None] * np.array([0x1F, 0x0B, 0x0D]) / 255).astype(np.uint8)
        surf = cairo.ImageSurface.create_for_data(bytearray(arr.tobytes()), cairo.FORMAT_ARGB32,
                                                  arr.shape[1], arr.shape[0], arr.shape[1]*4)
        _shadows[key] = (surf, pad)
    return _shadows[key]

def card(ctx, cx, cy, w, h, rot, sc, alpha, draw, r=36, fill=WHITE):
    if alpha <= 0.002 or sc <= 0.01: return
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(math.radians(rot)); ctx.scale(sc, sc)
    ctx.push_group()
    s, pad = shadow(w, h, r)
    ctx.set_source_surface(s, -w/2 - pad, -h/2 - pad + 22); ctx.paint()
    rrect(ctx, -w/2, -h/2, w, h, r); ctx.set_source_rgb(*fill); ctx.fill()
    draw(ctx, -w/2, -h/2, w, h)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()

def text_at(ctx, s, x, y, col, fam, size, a=1.0, anchor="l"):
    font(ctx, fam[0], size, fam[1]); tw = ctx.text_extents(s).x_advance
    if anchor == "c": x -= tw/2
    elif anchor == "r": x -= tw
    ctx.set_source_rgba(*col, a); ctx.move_to(x, y); ctx.show_text(s); return tw

# ---------- card contents ----------
def excel(ctx, x, y, w, h):
    ctx.save(); rrect(ctx, x, y, w, h, 30); ctx.clip()
    ctx.set_source_rgb(*XLS); ctx.rectangle(x, y, w, 64); ctx.fill()
    text_at(ctx, XLS_NAME, x + 28, y + 42, WHITE, PJS_B, 24)
    cols = [x + 28, x + 128, x + 288, x + 418]; rows = [y + 96 + i*50 for i in range(5)]
    ctx.set_line_width(2); ctx.set_source_rgb(*LINE)
    for ry in rows[1:]: ctx.move_to(x + 20, ry - 14); ctx.line_to(x + w - 20, ry - 14); ctx.stroke()
    for cx_ in cols[1:]: ctx.move_to(cx_ - 14, y + 80); ctx.line_to(cx_ - 14, y + h - 20); ctx.stroke()
    widths = [[54, 120, 80, 60], [40, 96, 70, 74], [60, 132, 54, 40], [48, 84, 90, 66], [56, 110, 60, 0]]
    for ri, ry in enumerate(rows):
        for ci, cx_ in enumerate(cols):
            ww = widths[ri][ci]
            if ww:
                col = hx("#F2B441") if (ri, ci) == (2, 3) else hx("#D9DAD5")
                rrect(ctx, cx_, ry, ww, 14, 7); ctx.set_source_rgb(*col); ctx.fill()
    ctx.restore()

def notebook(ctx, x, y, w, h):
    ctx.save(); rrect(ctx, x, y, w, h, 30); ctx.clip()
    ctx.set_source_rgb(*hx("#E9785F")); ctx.rectangle(x + 70, y, 3, h); ctx.fill()
    ctx.set_line_width(2); ctx.set_source_rgb(*hx("#D7E3EE"))
    for i in range(7):
        ly = y + 70 + i*44; ctx.move_to(x, ly); ctx.line_to(x + w, ly); ctx.stroke()
    ctx.set_line_width(4); ctx.set_source_rgba(*INK, 0.55)
    lens = [0.78, 0.6, 0.7, 0.45, 0.66, 0.5]
    for i, L in enumerate(lens):
        ly = y + 60 + i*44; x0 = x + 92; x1 = x0 + (w - 120) * L
        ctx.move_to(x0, ly); n = 18
        for k in range(1, n + 1):
            px = x0 + (x1 - x0) * k / n
            ctx.line_to(px, ly + math.sin(k * 1.9 + i) * 5 - (k % 3 == 0) * 4)
        ctx.stroke()
    ctx.set_source_rgba(*INK, 0.5); ctx.set_line_width(4)
    ctx.arc(x + w - 70, y + 60 + 3*44 - 6, 26, 0, 2*math.pi); ctx.stroke()   # circled note
    ctx.restore()

def whatsapp(ctx, x, y, w, h):
    text_at(ctx, "3 chats", x + 32, y + 56, INK, PJS_B, 28)
    for i in range(3):
        ry = y + 92 + i*78
        ctx.set_source_rgb(*hx("#E4E6E1")); ctx.new_path(); ctx.arc(x + 62, ry + 24, 26, 0, 2*math.pi); ctx.fill()
        rrect(ctx, x + 108, ry + 6, [170, 140, 190][i], 14, 7); ctx.set_source_rgb(*hx("#CFD1CB")); ctx.fill()
        rrect(ctx, x + 108, ry + 32, [230, 200, 160][i], 12, 6); ctx.set_source_rgb(*hx("#E4E6E1")); ctx.fill()
        ctx.set_source_rgb(*WAG); ctx.new_path(); ctx.arc(x + w - 52, ry + 26, 17, 0, 2*math.pi); ctx.fill()
        text_at(ctx, str([4, 2, 7][i]), x + w - 52, ry + 34, WHITE, PJS_B, 20, anchor="c")

# ---------- headlines: lines rise in from a mask, leave upwards ----------
HEADS = [
    (["Where does each", "client stand today?"], 0.15, 2.95, 100, None),
    (["Right now, they're", "spread everywhere."], 3.15, 7.45, 96, "spread everywhere."),
    (["Vendo brings them", "into one place."], 7.7, 9.75, 100, "one place."),
    (["Each client gets a ring", "that fills at every step."], 9.95, 13.3, 84, "ring"),
    (["When the ring is full,", "the client has paid."], 13.55, 15.65, 88, "paid."),
]
def headline(ctx, t, lines, t_in, t_out, size, accent, top=330):
    if t < t_in or t > t_out + 0.6: return
    font(ctx, *HEAD[:1], size, True)
    mw = max(ctx.text_extents(l).x_advance for l in lines)
    if mw > 960: size = size * 960 / mw
    lh = size * 1.12
    for i, ln in enumerate(lines):
        p = eo(seg(t, t_in + 0.09*i, t_in + 0.09*i + 0.7))
        q = eio(seg(t, t_out + 0.05*i, t_out + 0.05*i + 0.45))
        base = top + (i + 1) * lh
        ctx.save(); ctx.rectangle(0, base - size * 1.02, W, lh + 4 + size * 0.17); ctx.clip()
        y = base + (1 - p) * lh * 1.2 - q * lh * 1.25
        font(ctx, *HEAD[:1], size, True)
        tw = ctx.text_extents(ln).x_advance; x = W/2 - tw/2
        if accent and accent in ln:
            pre, post = ln.split(accent, 1)
            for part, col in ((pre, INK), (accent, DEEP), (post, INK)):
                ctx.set_source_rgb(*col); ctx.move_to(x, y); ctx.show_text(part)
                x += ctx.text_extents(part).x_advance
        else:
            ctx.set_source_rgb(*INK); ctx.move_to(x, y); ctx.show_text(ln)
        ctx.restore()

# ---------- timeline ----------
T0 = 15.9
def off(x): return T0 + (x - 1.6)
STAGES = ["Prospect", "Contacted", "Lead", "Quote sent", "Paid"]
FILLS = [(10.6, 11.1), (11.3, 11.8), (12.0, 12.5), (12.7, 13.2)]
def stage_k(t): return sum(eio(seg(t, a, b)) for a, b in FILLS)   # 0..4
LETTERS_T = {"v": off(2.0), "e": off(2.1), "n": off(2.2), "d": off(2.3)}

def arc_pts(cx, cy, r, a0, a1, n=64):
    return [(cx + r*math.cos(math.radians(a0 + (a1-a0)*i/n)), cy + r*math.sin(math.radians(a0 + (a1-a0)*i/n))) for i in range(n+1)]
def quad_pts(p, c, q, n=12):
    return [((1-u)**2*p[0]+2*(1-u)*u*c[0]+u*u*q[0], (1-u)**2*p[1]+2*(1-u)*u*c[1]+u*u*q[1]) for u in (i/n for i in range(n+1))]
LETTERS = {
    "v": [[(8, 54), (40, 144)] + quad_pts((40, 144), (44, 153), (48, 144))[1:] + [(80, 54)]],
    "e": [[(110, 100), (210, 100)] + arc_pts(160, 100, 50, 0, -320)[1:]],
    "n": [[(226, 50), (226, 150)], [(226, 95)] + arc_pts(271, 95, 45, 180, 360)[1:] + [(316, 150)]],
    "d": [arc_pts(382, 100, 50, -90, 270), [(432, 13), (432, 150)]],
}
def plen(p): return sum(math.dist(p[i], p[i+1]) for i in range(len(p)-1))
def draw_partial(ctx, polys, f):
    left = sum(plen(p) for p in polys) * f
    for pts in polys:
        if left <= 0: break
        ctx.new_path(); ctx.move_to(*pts[0])
        for i in range(len(pts)-1):
            d = math.dist(pts[i], pts[i+1])
            if d >= left:
                k = left/d if d else 0
                ctx.line_to(pts[i][0]+(pts[i+1][0]-pts[i][0])*k, pts[i][1]+(pts[i+1][1]-pts[i][1])*k); left = 0; break
            ctx.line_to(*pts[i+1]); left -= d
        ctx.stroke()

CARD_W, CARD_H, CARD_CX, CARD_CY = 900, 470, 540, 990
RING_LOCAL = (-CARD_W/2 + 150, -55)       # ring centre inside the client card

def client_card_content(t):
    k = stage_k(t)
    def draw(ctx, x, y, w, h):
        text_at(ctx, "Your client", x + 290, y + 118, INK, PJS_B, 44)
        text_at(ctx, "Status", x + 290, y + 172, SOFT, PJS_S, 26)
        idx = min(4, int(k + 0.5))
        for i in range(5):
            a = clamp(1 - abs(k - i) * 2.2)
            if a > 0:
                text_at(ctx, STAGES[i], x + 290, y + 222 + (i - k) * 30, DEEP, PJS_B, 38, a)
        # chips row
        font(ctx, PJS_S[0], 24)
        ws = [ctx.text_extents(s).x_advance + 40 for s in STAGES]
        gap = 12; total = sum(ws) + gap*4; cx_ = x + (w - total) / 2; cy_ = y + h - 96
        for i, s in enumerate(STAGES):
            done = clamp(k - i + 1) if i > 0 else 1.0
            cur = clamp(1 - abs(k - i) * 1.6)
            if i == 4: cur = clamp(k - 3)
            bg = tuple(lerp(hx("#F0F1ED")[j], MINTBG[j], done) for j in range(3))
            if cur > 0: bg = tuple(lerp(bg[j], (MINT if i == 4 else INK)[j], cur) for j in range(3))
            rrect(ctx, cx_, cy_, ws[i], 52, 26); ctx.set_source_rgb(*bg); ctx.fill()
            col = tuple(lerp(lerp(SOFT[j], DEEP[j], done), (INK if i == 4 else WHITE)[j], cur) for j in range(3))
            text_at(ctx, s, cx_ + 20, cy_ + 35, col, PJS_S, 24)
            cx_ += ws[i] + gap
    return draw

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    g = cairo.RadialGradient(W/2, 700, 50, W/2, 900, 1300)
    g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(1, *hx("#EEF0EA"))
    ctx.set_source(g); ctx.paint()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)

    for hl in HEADS: headline(ctx, t, *hl)

    # three "mess" cards
    merge = eio(seg(t, 7.35, 8.15))
    specs = [  # appear, home cx, cy, rot, w, h, draw
        (0.9, 330, 930, -7, 520, 330, excel),
        (1.1, 760, 1100, 6, 430, 360, notebook),
        (1.3, 400, 1330, -3, 470, 330, whatsapp),
    ]
    for i, (ta, hx_, hy_, rot, w, h, fn) in enumerate(specs):
        a = eo(seg(t, ta, ta + 0.8))
        drift = math.sin(t * 1.3 + i * 2) * 8
        cx = lerp(hx_, CARD_CX, merge); cy = lerp(hy_ + (1 - a) * 160 + drift, CARD_CY, merge)
        card(ctx, cx, cy, w, h, lerp(rot, 0, merge), lerp(1, 0.55, merge), a * (1 - merge), fn,
             fill=PAPER if fn is notebook else WHITE)

    # the client card
    ca = back(seg(t, 7.85, 8.5)) if t >= 7.85 else 0
    out = eio(seg(t, T0, T0 + 0.45))
    if ca > 0 and out < 1:
        card(ctx, CARD_CX, CARD_CY + (1 - min(ca, 1)) * 60 - out * 30, CARD_W, CARD_H, 0,
             lerp(0.9, 1, min(ca, 1)), min(1, ca) * (1 - out), client_card_content(t), r=44)

    # ring: lives on the card, then flies into the wordmark 'o'
    if t >= 7.85:
        m = eio(seg(t, T0, off(2.7)))
        sc = lerp(0.9, 1, min(ca, 1)) if t < 8.5 else 1
        rx0, ry0 = CARD_CX + RING_LOCAL[0]*sc, CARD_CY + RING_LOCAL[1]*sc + (1 - min(ca, 1)) * 60
        ox_end, oy_end = W/2 + (O[0] - WX) * S, CY + (O[1] - 100) * S
        ox, oy = lerp(rx0, ox_end, m), lerp(ry0, oy_end, m)
        r = lerp(92 * sc, 50 * S, m); lw = lerp(18 * sc, 8 * S, m)
        ra = min(1, ca)
        ctx.set_line_width(lw)
        ctx.set_source_rgba(*INK, 0.08 * ra * (1 - m)); ctx.new_path(); ctx.arc(ox, oy, r, 0, 2*math.pi); ctx.stroke()
        f = stage_k(t) / 4
        if f > 0.001:
            ctx.set_source_rgba(*INK, ra); ctx.new_path()
            if f >= 0.999: ctx.arc(ox, oy, r, 0, 2*math.pi)
            else: ctx.arc(ox, oy, r, -math.pi/2, -math.pi/2 + 2*math.pi*f)
            ctx.stroke()
        pop = seg(t, 13.2, 13.65)
        if pop > 0:
            gl = math.sin(math.pi * pop) * 0.3
            if gl > 0.01:
                gg = cairo.RadialGradient(ox, oy, 0, ox, oy, r * 1.6)
                gg.add_color_stop_rgba(0, *MINT, gl); gg.add_color_stop_rgba(1, *MINT, 0)
                ctx.set_source(gg); ctx.new_path(); ctx.arc(ox, oy, r * 1.6, 0, 2*math.pi); ctx.fill()
            ctx.set_source_rgb(*MINT); ctx.new_path(); ctx.arc(ox, oy, r * 0.5 * max(0, back(pop, 2.2)), 0, 2*math.pi); ctx.fill()

    # wordmark 'vend' + by Nodal + CTA
    ctx.save(); ctx.translate(W/2 - WX * S, CY - 100 * S); ctx.scale(S, S)
    ctx.set_line_width(8); ctx.set_source_rgb(*INK)
    for key, polys in LETTERS.items():
        p = eo(seg(t, LETTERS_T[key], LETTERS_T[key] + 0.45))
        if p > 0: draw_partial(ctx, polys, p)
    ctx.restore()
    a = eo(seg(t, off(2.7), off(3.1)))
    if a > 0:
        text_at(ctx, "by Nodal", W/2 + (552 - WX) * S, CY + 92*S + 22*(1 - a), GREY, ("Outfit Thin Thin", False), 36, a, "r")
    b = eo(seg(t, off(2.85), off(3.35)))
    if b > 0:
        text_at(ctx, "Coming soon.", W/2, 1200 + 24*(1 - b), INK, HEAD, 72, b, "c")
    c = eo(seg(t, off(3.0), off(3.5)))
    if c > 0:
        font(ctx, PJS_B[0], 42, True); label = "Notify me · link in bio"
        tw = ctx.text_extents(label).x_advance; pw, ph = tw + 110, 108
        px, py = W/2 - pw/2, 1270 + 24*(1 - c)
        s_, pad = shadow(pw, ph, ph/2)
        ctx.set_source_surface(s_, px - pad, py - pad + 16); ctx.paint_with_alpha(c)
        rrect(ctx, px, py, pw, ph, ph/2); ctx.set_source_rgba(*MINT, c); ctx.fill()
        ctx.set_source_rgba(*INK, c); ctx.move_to(W/2 - tw/2, py + ph/2 + 15); ctx.show_text(label)
    return surf

SCENES = [(0.0, 3.1), (3.1, 7.6), (7.6, 9.9), (9.9, 13.5), (13.5, 15.9), (15.9, 19.5)]
NAME = "reelA_silent.mp4"

def render_scene(i, a, b):
    final, tmp = os.path.join(HERE, f"v3_{i}.mp4"), os.path.join(HERE, f"v3_{i}.tmp.mp4")
    pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "16", "-preset", "veryfast",
                           "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    for n in range(round(a*FPS), round(b*FPS)): pr.stdin.write(bytes(frame(n/FPS).get_data()))
    pr.stdin.close()
    if pr.wait() == 0: os.replace(tmp, final)
    else: sys.exit(f"scene {i} failed")

if __name__ == "__main__":
    if sys.argv[1:2] == ["stills"]:
        for t in map(float, sys.argv[2:]): frame(t).write_to_png(os.path.join(HERE, f"v3_{t:05.2f}.png"))
    else:
        for i, (a, b) in enumerate(SCENES): render_scene(i, a, b)
        with open(os.path.join(HERE, "v3list.txt"), "w") as fh:
            for i in range(len(SCENES)): fh.write(f"file 'v3_{i}.mp4'\n")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i",
                        os.path.join(HERE, "v3list.txt"), "-c", "copy", os.path.join(HERE, NAME)], check=True)
