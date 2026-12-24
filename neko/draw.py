"""描画の共通部品 (skia)"""
import math, skia

def C(h, a=1.0):
    h = h.lstrip('#')
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(255 * max(0, min(1, a))))

def fill(h, a=1.0):
    return skia.Paint(Color=C(h, a), AntiAlias=True)

def line(h, w, a=1.0):
    return skia.Paint(Color=C(h, a), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w,
                      StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)

def grad(y0, y1, *cols):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [skia.Point(0, y0), skia.Point(0, y1)], [C(c) for c in cols]))

def path(*seg, close=True):
    """('M',x,y) ('L',..) ('Q',cx,cy,x,y) ('C',...)"""
    p = skia.Path()
    for s in seg:
        k, a = s[0], s[1:]
        {'M': p.moveTo, 'L': p.lineTo, 'Q': p.quadTo, 'C': p.cubicTo}[k](*a)
    if close:
        p.close()
    return p

def oval(cx, cy, rx, ry):
    p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry)); return p

def rrect(x, y, w, h, r):
    p = skia.Path(); p.addRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r); return p

def heart(cx, cy, s):
    return path(('M', cx, cy + s * .9), ('C', cx - s * 1.5, cy - s * .1, cx - s * .8, cy - s * 1.1, cx, cy - s * .35),
                ('C', cx + s * .8, cy - s * 1.1, cx + s * 1.5, cy - s * .1, cx, cy + s * .9))

def star(cx, cy, r, n=4, inner=.38, rot=-math.pi / 2):
    p = skia.Path()
    for i in range(n * 2):
        q = r if i % 2 == 0 else r * inner
        a = rot + math.pi * i / n
        (p.moveTo if i == 0 else p.lineTo)(cx + q * math.cos(a), cy + q * math.sin(a))
    p.close(); return p

def smooth(x):
    x = max(0, min(1, x)); return x * x * (3 - 2 * x)

def back(x):
    """少し行き過ぎて戻る動き"""
    x = max(0, min(1, x)); s = 1.9
    return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2

def lerp(a, b, k):
    return a + (b - a) * k
