import math, numpy as np, skia
W, H, FPS = 1080, 1920, 60
FONT_B = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf")
def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def lerp(a, b, k): return a + (b - a) * k
def eo(k): k = clamp(k); return 1 - (1 - k) ** 3
def eio(k): k = clamp(k); return 4 * k ** 3 if k < 0.5 else 1 - (-2 * k + 2) ** 3 / 2
def eback(k, s=1.7):
    k = clamp(k); k -= 1; return k * k * ((s + 1) * k + s) + 1
def hexc(h, a=255):
    h = h.lstrip("#")
    if len(h) == 3: h = "".join(ch * 2 for ch in h)
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(a))
def paint(color, style="fill", width=0, blur=0, shader=None, alpha=None):
    p = skia.Paint(AntiAlias=True)
    if isinstance(color, str): color = hexc(color)
    p.setColor(color)
    if alpha is not None: p.setAlphaf(clamp(alpha))
    if style == "stroke":
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(width); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if shader is not None: p.setShader(shader)
    return p
def lin_grad(x0, y0, x1, y1, cols): return skia.GradientShader.MakeLinear([skia.Point(x0, y0), skia.Point(x1, y1)], [hexc(c) if isinstance(c, str) else c for c in cols])
def rad_grad(cx, cy, r, cols): return skia.GradientShader.MakeRadial(skia.Point(cx, cy), r, [hexc(c) if isinstance(c, str) else c for c in cols])
def rrect(c, x, y, w, h, r, p): c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r), p)
def shadow_rrect(c, x, y, w, h, r, fill, sh=0.45, dy=18, blur=26):
    rrect(c, x, y + dy, w, h, r, paint(skia.Color(0, 0, 0, int(255 * sh)), blur=blur)); rrect(c, x, y, w, h, r, fill)
def glow(c, x, y, r, col, a=0.6): c.drawCircle(x, y, r, paint("#000000", shader=rad_grad(x, y, r, [hexc(col, int(255 * a)), hexc(col, 0)])))
_fc = {}
def font(size):
    if size not in _fc:
        f = skia.Font(FONT_B, size); f.setEdging(skia.Font.Edging.kSubpixelAntiAlias); _fc[size] = f
    return _fc[size]
def text_w(s, size): return font(size).measureText(s)
def draw_text(c, s, x, y, size, col="#ffffff", align="left", alpha=1.0, stroke=0, stroke_col="#0b1020"):
    tw = text_w(s, size)
    if align == "center": x -= tw / 2
    elif align == "right": x -= tw
    if stroke: c.drawString(s, x, y, font(size), paint(stroke_col, "stroke", stroke, alpha=alpha))
    c.drawString(s, x, y, font(size), paint(col, alpha=alpha)); return tw
def wrap(words, size, maxw):
    lines, cur = [], []
    for w in words:
        if cur and text_w(" ".join(cur + [w]), size) > maxw: lines.append(cur); cur = [w]
        else: cur.append(w)
    if cur: lines.append(cur)
    return lines
def kinetic_caption(c, text, t, t0, dur, size=62, cy=360, hl="#ffd166", maxw=930):
    words = text.split(); total = sum(len(w) + 1 for w in words); starts, acc = [], 0
    for w in words: starts.append(t0 + dur * acc / total); acc += len(w) + 1
    lines = wrap(words, size, maxw); lh = size * 1.25; y0 = cy - lh * len(lines) / 2 + size * 0.8; idx = 0; sp = text_w(" ", size)
    for li, ln in enumerate(lines):
        x = W / 2 - text_w(" ".join(ln), size) / 2
        for w in ln:
            st = starts[idx]; nx = starts[idx + 1] if idx + 1 < len(starts) else t0 + dur
            k = eo((t - st + 0.08) / 0.18); ww = text_w(w, size)
            if k > 0:
                s = lerp(0.6, 1.0, eback(k)); c.save(); c.translate(x + ww / 2, y0 + li * lh - size * 0.3); c.scale(s, s)
                draw_text(c, w, -ww / 2, size * 0.3, size, hl if st <= t < nx + 0.05 else "#ffffff", alpha=k, stroke=max(6, size // 8)); c.restore()
            x += ww + sp; idx += 1
def pill(c, text, cx, cy, size=40, alpha=1.0):
    tw = text_w(text, size); rrect(c, cx - tw / 2 - 40, cy - size * 0.95, tw + 80, size * 1.9, size * 0.95, paint("#0b1020", alpha=0.82 * alpha))
    draw_text(c, text, cx, cy + size * 0.35, size, "#ffffff", align="center", alpha=alpha)
def surface():
    arr = np.zeros((H, W, 4), np.uint8); return arr, skia.Surface(arr)   # draw with: with surf as c: ...; then pipe arr.tobytes()
