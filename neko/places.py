"""場所の背景。o=横に流れた距離(px)。走る場面では世界のほうを流して、駆け抜けているように見せる。"""
import math, random, skia
from .draw import *

W, H = 1080, 1920
OUT = '#4b342c'


def box(x0, y0, x1, y1): return skia.Rect.MakeLTRB(x0, y0, x1, y1)
def band(c, y0, y1, *cols): c.drawRect(box(-300, y0, W + 300, y1), grad(y0, y1, *cols) if len(cols) > 1 else fill(cols[0]))
def loop(n, step, off, margin=300):
    """横に流れて端で反対側に戻る並び: (番号, x)"""
    span = n * step
    for i in range(n): yield i, (i * step - off) % span - margin
def out(c, p, col, w=8): c.drawPath(p, fill(col)); c.drawPath(p, line(OUT, w))
def glow(c, x, y, r, col, a=.2):
    c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(skia.Point(x, y), r, [C(col, a), C(col, 0)])))
def puff(c, x, y, s=1., col='#ffffff', a=.95):
    for dx, dy, r in ((-70, 10, 44), (-20, -18, 60), (48, -4, 50), (90, 14, 34)): c.drawPath(oval(x + dx * s, y + dy * s, r * s, r * s * .85), fill(col, a))
def flower(c, x, y, r, col):
    for a in range(5): c.drawPath(oval(x + r * 1.3 * math.cos(a * 1.257), y + r * 1.3 * math.sin(a * 1.257), r, r), fill(col))
    c.drawPath(oval(x, y, r * .8, r * .8), fill('#f7b93e'))
def tree(c, x, y, s, leaf, dark, trunk='#9a6b46'):
    c.drawPath(rrect(x - 22 * s, y - 190 * s, 44 * s, 200 * s, 12), fill(trunk))
    for dx, dy, r in ((-90, -230, 100), (90, -240, 96), (0, -330, 126)): c.drawPath(oval(x + dx * s, y + dy * s, r * s, r * s * .92), fill(leaf))
    for dx, dy, r in ((-60, -200, 50), (70, -290, 44)): c.drawPath(oval(x + dx * s, y + dy * s, r * s, r * s * .7), fill(dark, .5))
def pine(c, x, y, s, col, snow=None, trunk='#7a5236'):
    c.drawRect(box(x - 16 * s, y - 50 * s, x + 16 * s, y), fill(trunk))
    for i, w in enumerate((150, 118, 82)):
        yy = y - (40 + i * 105) * s
        c.drawPath(path(('M', x - w * s, yy), ('Q', x, yy + 34 * s, x + w * s, yy), ('L', x, yy - 180 * s)), fill(col))
        if snow: c.drawPath(path(('M', x - w * .42 * s, yy - 104 * s), ('Q', x - w * .1 * s, yy - 70 * s, x + w * .42 * s, yy - 104 * s), ('L', x, yy - 180 * s)), fill(snow))
def tuft(c, x, y, h, col, k):
    for d in (-1, 0, 1): c.drawLine(x + d * 12, y, x + d * 24 + k, y - h * (1 - .2 * abs(d)), line(col, 9))


# ---------------- 床と壁の模様(部屋の模様替え用) ----------------
def wall(c, y, a, b, pat):
    band(c, -300, y, a, b); w = lambda al: fill('#ffffff', al)
    if pat == 'stripe':
        for x in range(-240, W + 300, 120): c.drawRect(box(x, -300, x + 60, y), w(.12))
    elif pat == 'dot':
        for j in range(-3, 14):
            for i in range(-3, 13): c.drawCircle(i * 110 + (j % 2) * 55, j * 96, 15, w(.32))
    elif pat == 'plaid':
        for x in range(-240, W + 300, 170): c.drawRect(box(x, -300, x + 52, y), w(.16)); c.drawRect(box(x + 84, -300, x + 92, y), w(.3))
        for q in range(-240, int(y), 170): c.drawRect(box(-300, q, W + 300, min(y, q + 52)), w(.16)); c.drawRect(box(-300, q + 84, W + 300, min(y, q + 92)), w(.3))
    elif pat == 'flower':
        for j in range(-2, 9):
            for i in range(-2, 8):
                x, q = i * 180 + (j % 2) * 90, j * 150 + 40
                if q < y - 40:
                    for k in range(5): c.drawCircle(x + 17 * math.cos(k * 1.257), q + 17 * math.sin(k * 1.257), 12, w(.38))
    elif pat == 'panel':
        c.drawRect(box(-300, y - 330, W + 300, y), w(.5)); c.drawRect(box(-300, y - 346, W + 300, y - 326), w(.9))
        for x in range(-260, W + 300, 200): c.drawPath(rrect(x, y - 290, 160, 230, 10), line('#a08a78', 5, .28))
    elif pat == 'brick':
        for j in range(-4, int(y / 62) + 1):
            for i in range(-3, 9): c.drawPath(rrect(i * 170 + (j % 2) * 85, y - 62 * (j + 5), 160, 52, 6), w(.15 + .07 * ((i * 7 + j * 3) % 3)))
    elif pat == 'wave':
        for q in range(-240, int(y), 92):
            p = skia.Path(); p.moveTo(-300, q)
            for x in range(-300, W + 300, 120): p.quadTo(x + 30, q - 36, x + 60, q); p.quadTo(x + 90, q + 36, x + 120, q)
            c.save(); c.clipRect(box(-300, -300, W + 300, y)); c.drawPath(p, line('#ffffff', 9, .28)); c.restore()

def floor(c, y, a, b, pat, o=0):
    band(c, y, H + 300, a, b)
    vp = y - 420; X = lambda k, q: 540 + k * (q - vp) / (1400 - vp)       # 奥へすぼまる
    ys = [y + i * i * 11 + i * 14 for i in range(0, 9)] + [H + 300]
    if pat == 'plank':
        for q in ys[1:]: c.drawLine(-300, q, W + 300, q, line('#6b3f22', 3, .16))
        for i, q in enumerate(ys[:-1]):
            for k in range(-2, 4): x = X(k * 420 + (i % 2) * 210 - 200, q); c.drawLine(x, q, X(k * 420 + (i % 2) * 210 - 200, ys[i + 1]), ys[i + 1], line('#6b3f22', 3, .16))
    elif pat == 'long':
        for k in range(-16, 17): c.drawLine(X(k * 115, y), y, X(k * 115, H + 300), H + 300, line('#6b3f22', 4, .18))
    elif pat in ('check', 'tile'):
        s = 170
        for i, q in enumerate(ys[:-1]):
            for k in range(-9, 9):
                if pat == 'check' and (i + k) % 2: continue
                p = path(('M', X(k * s, q), q), ('L', X(k * s + s, q), q), ('L', X(k * s + s, ys[i + 1]), ys[i + 1]), ('L', X(k * s, ys[i + 1]), ys[i + 1]))
                c.drawPath(p, fill('#ffffff', .42) if pat == 'check' else line('#ffffff', 5, .5))
    elif pat == 'carpet':
        r = random.Random(5)
        for i in range(120): x, q = r.random() * 1300 - 110, y + 14 + r.random() ** 1.3 * 660; c.drawLine(x, q, x + 12, q - 5, line('#ffffff', 5, .3))
    elif pat == 'zig':
        for i, q in enumerate(ys[:-1]):
            q2 = ys[i + 1]
            for k in range(-9, 10): c.drawLine(X(k * 150, q), q, X(k * 150 + (75 if i % 2 else -75), q2), q2, line('#6b3f22', 5, .2))
            c.drawLine(-300, q2, W + 300, q2, line('#ffffff', 3, .16))

# 家の模様替え: 壁2色, 床2色, 幅木, カーテン, ラグ2色, 壁の柄, 床の柄
DAY = [
    ('#ffe9c9', '#ffdcb0', '#e2b07c', '#c98f5c', '#fff7ec', '#f7a99a', '#fff3df', '#f9c9b0', 'stripe', 'plank'),
    ('#d3ecdf', '#b9dfcd', '#d9b48a', '#b98b5e', '#ffffff', '#f6d27a', '#fff6d8', '#f3cf73', 'panel', 'zig'),
    ('#d9e6fa', '#bfd4f3', '#f0ece4', '#d8d0c4', '#ffffff', '#ffffff', '#8fb1e3', '#dbe7fb', 'flower', 'tile'),
    ('#fbdbe2', '#f6c3d0', '#c98f74', '#a56c55', '#fff7f5', '#b795d6', '#efe2fb', '#cdb2ea', 'dot', 'long'),
    ('#fdf0b8', '#f9e190', '#8fc7bd', '#6da9a0', '#fffbea', '#ef8b72', '#ffffff', '#f4a48e', 'plaid', 'check'),
    ('#c97f66', '#b3694f', '#8d7565', '#6b574b', '#4f403a', '#efe2c8', '#f0e4cd', '#d9b98c', 'brick', 'long'),
    ('#dcd4f3', '#c5b9e8', '#efe4d2', '#d6c4a8', '#ffffff', '#8bcbd0', '#d8f2f0', '#8fd0c4', 'wave', 'carpet'),
    ('#e9e4da', '#d8d0c1', '#7d5a45', '#5e4232', '#ffffff', '#6f9a7b', '#e7efdc', '#9dbf96', 'panel', 'plank'),
]
NIGHT = [
    ('#5b5a8c', '#7a719f', '#7d6078', '#5e4860', '#a297b8', '#8e6fa8', '#a88fb5', '#bda4c6', 'stripe', 'plank'),
    ('#2f5560', '#477580', '#5d4a48', '#43342f', '#7fa3a5', '#d39a62', '#d8b98a', '#b9854f', 'panel', 'zig'),
    ('#6b4358', '#8c5a6c', '#4d3a50', '#39293d', '#b48796', '#e0a86a', '#cf9aa8', '#a86c80', 'flower', 'long'),
    ('#37426f', '#52609a', '#6e7296', '#4e5174', '#8a93c4', '#6f86c9', '#e2d6a6', '#c7b06e', 'dot', 'check'),
    ('#4a5c46', '#66795c', '#5f4a3a', '#463527', '#98a887', '#c98a72', '#b8c49b', '#8fa36f', 'plaid', 'carpet'),
    ('#4b3a35', '#6b5048', '#3f3230', '#2d2321', '#8c6f62', '#a9b7c9', '#c9b9a5', '#9c8268', 'brick', 'plank'),
]
def room(c, st, night=False, y=1240):
    p = (NIGHT if night else DAY)[st % len(NIGHT if night else DAY)]
    wall(c, y, p[0], p[1], p[8]); floor(c, y, p[2], p[3], p[9]); c.drawRect(box(-300, y - 26, W + 300, y), fill(p[4]))
    return p
def rug(c, st, a, b):
    k = st % 4
    if k == 0: c.drawPath(oval(540, 1430, 500, 95), fill(a)); c.drawPath(oval(540, 1430, 440, 78), fill(b))
    elif k == 1:
        q = path(('M', 170, 1350), ('L', 910, 1350), ('L', 1040, 1530), ('L', 40, 1530)); c.drawPath(q, fill(b)); c.save(); c.clipPath(q, skia.ClipOp.kIntersect, True)
        for i in range(4): c.drawRect(box(0, 1362 + i * 46, W, 1378 + i * 46), fill(a))
        c.restore()
    elif k == 2:
        for i, r in enumerate((500, 400, 290, 180)): c.drawPath(oval(540, 1435, r, r * .19), fill(a if i % 2 else b))
    # 3: ラグなし

# ---------------- 家具 ----------------
def sofa(c, x, y, w, col, cus):
    out(c, rrect(x, y - 330, w, 260, 60), col); out(c, rrect(x - 40, y - 210, 110, 210, 46), col); out(c, rrect(x + w - 70, y - 210, 110, 210, 46), col)
    out(c, rrect(x + 50, y - 140, w - 100, 120, 26), cus); c.drawLine(x + w / 2, y - 136, x + w / 2, y - 26, line(OUT, 6, .5))
def lamp(c, x, y, on='#ffe9a8'):
    glow(c, x, y - 560, 300, on, .4); c.drawLine(x, y, x, y - 480, line('#6b4c3a', 14)); out(c, oval(x, y, 70, 16), '#6b4c3a', 6)
    out(c, path(('M', x - 100, y - 460), ('L', x + 100, y - 460), ('L', x + 62, y - 620), ('L', x - 62, y - 620)), '#fff1c4', 7)
def pot(c, x, y, s, t, leaf='#6fbd76', col='#f1a37a'):
    for i, a in enumerate((-52, -24, 4, 32, 58)):
        c.save(); c.translate(x, y - 110 * s); c.rotate(a + math.sin(t * 1.3 + i) * 3); out(c, oval(0, -110 * s, 28 * s, 100 * s), leaf, 6); c.restore()
    out(c, path(('M', x - 70 * s, y - 130 * s), ('L', x + 70 * s, y - 130 * s), ('L', x + 50 * s, y), ('L', x - 50 * s, y)), col, 7)
BOOK = ['#ef8d7b', '#74b8b0', '#f3c765', '#8c9fd6', '#b58ac4', '#7fb27a', '#e6a45c']
def shelf(c, x, y0, w, rows, rh, wood='#a9744c', seed=1):
    r = random.Random(seed); c.drawPath(rrect(x, y0, w, rows * rh + 22, 8), fill('#6e4830'))
    for j in range(rows):
        q = x + 18; b = y0 + (j + 1) * rh
        while q < x + w - 50:
            bw, bh = r.randint(24, 46), r.randint(int(rh * .5), int(rh * .82))
            if r.random() < .12: q += bw; continue
            c.drawPath(rrect(q, b - bh, bw - 4, bh, 4), fill(BOOK[r.randrange(7)])); c.drawRect(box(q + 5, b - bh + 16, q + bw - 9, b - bh + 24), fill('#ffffff', .5)); q += bw
        c.drawRect(box(x, b, x + w, b + 20), fill(wood))
    c.drawPath(rrect(x, y0, w, rows * rh + 22, 8), line(wood, 20))


# ---------------- 外 ----------------
def meadow(c, t, o, st):
    band(c, -300, 1300, '#69c3f2', '#e6f8ff'); glow(c, 860, 600, 260, '#fff2a8', .8); c.drawCircle(860, 600, 84, fill('#ffe27a'))
    for i, x in loop(5, 380, o * .05 + t * 20): puff(c, x, 640 + (i % 3) * 110, 1 + .3 * (i % 2))
    for i, x in loop(5, 520, o * .15, 600): c.drawPath(oval(x, 1330, 420, 230), fill('#b4e196' if i % 2 else '#a2d784'))
    for i, x in loop(6, 330, o * .35): tree(c, x, 1240 + (i % 2) * 14, .72 + .16 * (i % 3), ['#7cc46a', '#8fd07a', '#6ab864'][i % 3], '#4f9a52')
    band(c, 1235, H + 300, '#97d676', '#5fae50')
    for i, x in loop(11, 150, o * .6): c.drawPath(rrect(x, 1170, 26, 110, 8), fill('#ffffff'))
    for q in (1192, 1232): c.drawRect(box(-300, q, W + 300, q + 16), fill('#ffffff'))
    for i, x in loop(26, 97, o): tuft(c, x, 1330 + (i * 83) % 420, 34, '#4f9c45' if i % 2 else '#7cc862', math.sin(t * 3 + i) * 7)
    for i, x in loop(14, 180, o): flower(c, x, 1320 + (i * 127) % 460, 11, ['#ffffff', '#ffb7cb', '#fff0a0', '#c9b4f5'][i % 4])
def meadow_front(c, t, o):
    for i, x in loop(17, 95, o * 1.5): tuft(c, x, 1960, 150 + (i * 37) % 90, ['#3f8d3d', '#55a34a', '#6fb85a'][i % 3], math.sin(t * 2.4 + i) * 16)

def autumn(c, t, o, st):
    band(c, -300, 1300, '#ffd9a0', '#fff1d6'); c.drawCircle(230, 640, 80, fill('#fff6d0', .9))
    for i, x in loop(7, 270, o * .3): tree(c, x, 1250, .95 + .25 * (i % 3), ['#f08a3c', '#e8663a', '#f5b942', '#d9503c'][i % 4], '#c9532c', '#7a5038')
    band(c, 1240, H + 300, '#d9a05c', '#a8683a'); c.drawPath(path(('M', 300, 1240), ('L', 780, 1240), ('L', 1300, 2200), ('L', -220, 2200)), fill('#f0d3a0', .7))
    for i, x in loop(46, 61, o):
        c.save(); c.translate(x, 1265 + (i * 89) % 560); c.rotate(i * 47); c.drawPath(path(('M', -20, 0), ('Q', 0, -20, 20, 0), ('Q', 0, 20, -20, 0)), fill(['#e8663a', '#f5b942', '#c9432f', '#f08a3c'][i % 4])); c.restore()
def autumn_front(c, t, o):
    for i, x in loop(20, 86, o * 1.3): c.drawPath(oval(x, 1935, 74, 60 + (i * 31) % 50), fill(['#e8663a', '#f5b942', '#c9432f', '#f08a3c'][i % 4]))

def snow(c, t, o, st):
    band(c, -300, 1300, '#a9cdec', '#eef7ff')
    for i, x in loop(4, 560, o * .1, 600): c.drawPath(path(('M', x - 380, 1260), ('L', x, 760 + (i % 2) * 90), ('L', x + 380, 1260)), fill('#cfe1f3')); c.drawPath(path(('M', x - 92, 880 + (i % 2) * 70), ('L', x, 760 + (i % 2) * 90), ('L', x + 92, 880 + (i % 2) * 70), ('L', x + 30, 860 + (i % 2) * 80), ('L', x - 20, 900 + (i % 2) * 70)), fill('#ffffff'))
    for i, x in loop(7, 260, o * .35): pine(c, x, 1262, .8 + .3 * (i % 3), '#4f8f7c' if i % 2 else '#5fa18a', '#ffffff')
    band(c, 1240, H + 300, '#ffffff', '#cfe2f4')
    for i, x in loop(9, 250, o): c.drawPath(oval(x, 1330 + (i * 101) % 430, 150, 22), fill('#bcd5ec', .5))
def beach(c, t, o, st):
    band(c, -300, 1100, '#58bdf0', '#d6f4ff'); glow(c, 250, 620, 240, '#fff6c0', .9); c.drawCircle(250, 620, 80, fill('#fff0a0'))
    for i, x in loop(4, 460, o * .05 + t * 15): puff(c, x, 720 + (i % 2) * 90, .9)
    band(c, 1000, 1340, '#2f9fd0', '#8fe0e6')
    for j in range(4):
        for i, x in loop(9, 190, o * .2 + t * (30 + j * 14) + j * 70): c.drawLine(x, 1030 + j * 50, x + 80, 1030 + j * 50, line('#ffffff', 7, .6))
    k = math.sin(t * 1.2) * 16; p = skia.Path(); p.moveTo(-300, 1500); p.lineTo(-300, 1250 + k)
    for i in range(9): p.quadTo(-300 + i * 200 + 50, 1222 + k, -300 + i * 200 + 100, 1250 + k); p.quadTo(-300 + i * 200 + 150, 1278 + k, -300 + i * 200 + 200, 1250 + k)
    p.lineTo(1500, 1500); p.close(); c.drawPath(p, fill('#ffffff')); c.save(); c.translate(0, 20); c.drawPath(p, fill('#ffe9bd')); c.restore()
    band(c, 1330, H + 300, '#ffe9bd', '#f3cd8c')
    for i, x in loop(3, 760, o * .8, 200):
        c.drawPath(path(('M', x - 16, 1330), ('Q', x + 40, 1000, x + 110, 800), ('L', x + 140, 810), ('Q', x + 80, 1010, x + 30, 1330)), fill('#b98555'))
        for a in (-170, -130, -80, -30, 10, 40): c.save(); c.translate(x + 124, 806); c.rotate(a + math.sin(t * 1.4 + a) * 4); c.drawPath(path(('M', 0, 0), ('Q', 120, -70, 230, 30), ('Q', 110, -10, 0, 0)), fill('#4fa860')); c.restore()
    for i, x in loop(12, 190, o):
        q = 1390 + (i * 113) % 400
        if i % 3 == 0: c.drawPath(star(x, q, 30, 5, .5), fill('#ff9d7a'))
        elif i % 3 == 1: c.drawPath(oval(x, q, 24, 18), fill('#ffd1dc'))
        else: c.drawPath(oval(x, q, 60, 9), fill('#e3b878', .6))
def forest(c, t, o, st):
    band(c, -300, 1300, '#bfe6b8', '#eef8d0')
    for i, x in loop(8, 210, o * .15): c.drawRect(box(x, -300, x + 46, 1260), fill('#8fbf8c', .6))
    for i, x in loop(6, 300, o * .4): c.drawRect(box(x, -300, x + 84, 1270), fill('#8b6547')); [c.drawLine(x + 20 + d * 22, 300 + d * 180, x + 20 + d * 22, 480 + d * 180, line('#6b4a33', 6, .6)) for d in range(3)]
    for i, x in loop(9, 200, o * .4): c.drawPath(oval(x, 360 + (i % 3) * 60, 190, 130), fill(['#5fa85a', '#75bb68', '#4f984f'][i % 3]))
    for i in range(3): c.drawPath(path(('M', 260 + i * 260, 300), ('L', 370 + i * 260, 300), ('L', 250 + i * 260, 1500), ('L', 30 + i * 260, 1500)), fill('#fffbd0', .16 + .05 * math.sin(t + i)))
    band(c, 1245, H + 300, '#7db765', '#4c8548')
    for i, x in loop(22, 118, o): tuft(c, x, 1300 + (i * 71) % 480, 44, '#3f7d3e' if i % 2 else '#66a854', math.sin(t * 2 + i) * 5)
    for i, x in loop(6, 330, o):
        q = 1330 + (i * 143) % 380; c.drawPath(rrect(x - 15, q - 46, 30, 50, 10), fill('#fff4e0')); c.drawPath(path(('M', x - 52, q - 40), ('Q', x, q - 120, x + 52, q - 40)), fill('#e8565a')); [c.drawCircle(x + d, q - 60 - (d == 0) * 14, 7, fill('#ffffff')) for d in (-24, 0, 24)]
def rooftop(c, t, o, st):
    band(c, -300, 1300, '#1f2a5c', '#6f6bb0'); r = random.Random(3)
    for i in range(50): c.drawPath(star(r.random() * 1200 - 60, 300 + r.random() * 640, 5 + 4 * math.sin(t * 2 + i * 1.3)), fill('#fff6c8', .9))
    glow(c, 790, 700, 330, '#fff3b8', .5); c.drawCircle(790, 700, 130, fill('#fff3c0')); [c.drawCircle(790 + a, 700 + b, q, fill('#f0dc98')) for a, b, q in ((-40, -30, 24), (36, 26, 32), (30, -60, 14))]
    for i, x in loop(9, 170, o * .2):
        h = 190 + (i * 97) % 260; c.drawRect(box(x, 1240 - h, x + 150, 1260), fill('#39407c' if i % 2 else '#2f3569'))
        for a in range(3):
            for b in range(h // 60): c.drawRect(box(x + 20 + a * 42, 1262 - h + b * 58, x + 44 + a * 42, 1290 - h + b * 58), fill('#ffdf8a', .95 if (i + a * 3 + b * 5) % 3 else .12))
    band(c, 1250, H + 300, '#b05a50', '#7c3b40')
    for j in range(9):
        for i in range(-2, 11): x = i * 130 + (j % 2) * 65; q = 1262 + j * 76; c.drawPath(path(('M', x, q), ('L', x + 130, q), ('Q', x + 126, q + 74, x + 65, q + 78), ('Q', x + 4, q + 74, x, q)), fill('#c56a5a' if (i + j) % 3 else '#b85f54')); c.drawPath(path(('M', x, q), ('Q', x + 4, q + 74, x + 65, q + 78), ('Q', x + 126, q + 74, x + 130, q), close=False), line('#7c3b40', 5, .6))
    c.drawRect(box(-300, 1240, W + 300, 1268), fill('#8a4448'))
def alley(c, t, o, st):
    wall(c, 1240, '#c9785e', '#a65d4b', 'brick'); floor(c, 1240, '#a8a4ae', '#7f7b8a', 'tile')
    for i, x in enumerate((90, 640)):
        out(c, rrect(x, 640, 300, 330, 14), '#fff1cf'); c.drawPath(rrect(x + 22, 662, 256, 286, 8), fill('#8fd0ea' if i else '#ffe08a')); c.drawLine(x + 150, 650, x + 150, 960, line('#fff1cf', 16))
        out(c, rrect(x - 20, 960, 340, 44, 10), '#7c5640'); [flower(c, x + 20 + j * 62, 942, 13, ['#ff8fa8', '#ffd35e', '#ffffff'][j % 3]) for j in range(5)]
    c.drawPath(path(('M', -100, 590), ('Q', 540, 700, 1180, 580), close=False), line('#4b342c', 6))
    for i, col in enumerate(('#7cb8ea', '#ffffff', '#f79a8c', '#ffe08a')):
        x = 130 + i * 230; c.save(); c.translate(x, 635 + 22 * math.sin(i * 1.2)); c.rotate(math.sin(t * 2 + i) * 6); out(c, path(('M', -46, 0), ('L', 46, 0), ('L', 76, 44), ('L', 48, 62), ('L', 46, 130), ('L', -46, 130), ('L', -48, 62), ('L', -76, 44)), col, 6); c.restore()
    out(c, rrect(-60, 1080, 190, 210, 14), '#7f98a3'); out(c, rrect(-76, 1050, 222, 44, 14), '#9db4bd'); out(c, rrect(900, 1110, 220, 180, 8), '#c9955c'); [c.drawLine(904, 1160 + j * 50, 1116, 1160 + j * 50, line(OUT, 5)) for j in range(2)]
def camp(c, t, o, st):
    band(c, -300, 1300, '#17224d', '#4a5a94'); r = random.Random(8)
    for i in range(70): c.drawPath(star(r.random() * 1200 - 60, 280 + r.random() * 760, 5 + 4 * math.sin(t * 1.8 + i)), fill('#ffffff', .85))
    q = (t * .4) % 3
    if q < .5: c.drawLine(300 + q * 900, 420 + q * 420, 180 + q * 900, 364 + q * 420, line('#ffffff', 6, 1 - q * 2))
    for i, x in loop(8, 200, 60): pine(c, x, 1262, .9 + .3 * (i % 3), '#1f3f48' if i % 2 else '#28505a')
    band(c, 1245, H + 300, '#4a6a4c', '#2f4a3a')
    out(c, path(('M', 40, 1330), ('L', 250, 960), ('L', 470, 1330)), '#f09a4a'); out(c, path(('M', 180, 1330), ('L', 250, 960), ('L', 330, 1330)), '#ffd98a', 6)
    f = 1 + .1 * math.sin(t * 13); glow(c, 900, 1290, 420 * f, '#ffb14a', .5)
    for a in (-18, 18): c.save(); c.translate(900, 1330); c.rotate(a); out(c, rrect(-90, -16, 180, 32, 14), '#8b5a3a', 6); c.restore()
    for w, h, col in ((62, 170, '#ff7a3c'), (42, 120, '#ffb43c'), (22, 70, '#fff0a0')): k = math.sin(t * 11 + w) * 12; c.drawPath(path(('M', 900 - w, 1312), ('Q', 900 - w * 1.2, 1312 - h * .6, 900 + k, 1312 - h * f), ('Q', 900 + w * 1.2, 1312 - h * .5, 900 + w, 1312)), fill(col))
def space(c, t, o, st):
    band(c, -300, H + 300, '#1a1446', '#4b2f86', '#2b1f63'); r = random.Random(6)
    for i, x in loop(60, 25, 0): c.drawPath(star((r.random() * 1500 - o * .1 - t * 12) % 1500 - 200, r.random() * 1300, 5 + 5 * abs(math.sin(t + i))), fill('#ffffff', .9))
    c.drawCircle(220, 740, 110, fill('#ffb36b')); c.drawPath(oval(220, 740, 190, 34), line('#ffe2b0', 16)); c.save(); c.clipRect(box(0, 560, 500, 738)); c.drawCircle(220, 740, 110, fill('#ffb36b')); c.drawPath(oval(200, 690, 70, 16), fill('#ffd19a')); c.restore()
    c.drawCircle(880, 860, 74, fill('#6fc7e8')); c.drawPath(oval(860, 840, 34, 22), fill('#7fd07a')); c.drawPath(oval(905, 885, 26, 18), fill('#7fd07a'))
    c.drawPath(oval(540, 2060, 1250, 790), fill('#cfc8dc')); [c.drawPath(oval(x, y, a, a * .3), fill('#aaa2bd')) for x, y, a in ((160, 1420, 90), (880, 1470, 120), (520, 1600, 80), (250, 1700, 130), (800, 1740, 90))]

# ---------------- 家の中・建物の中 ----------------
def attic(c, t, o, st):
    band(c, -300, 1260, '#7b553b', '#a2754f')
    for i in range(-3, 13): c.drawLine(i * 105, -300, i * 105, 1240, line('#5b3c28', 5, .5))
    glow(c, 540, 700, 420, '#ffe9a8', .55); c.drawCircle(540, 700, 150, fill('#bfe6f8')); puff(c, 520 + 30 * math.sin(t * .4), 730, .6); c.drawCircle(540, 700, 150, line('#5b3c28', 26)); c.drawLine(540, 550, 540, 850, line('#5b3c28', 14)); c.drawLine(390, 700, 690, 700, line('#5b3c28', 14))
    floor(c, 1240, '#9a6a45', '#6b452d', 'long')
    for s in (-1, 1): c.drawPath(path(('M', 540 + s * 130, -300), ('L', 540 + s * 900, 1020), ('L', 540 + s * 900, -300)), fill('#5a3b28')); c.drawLine(540 + s * 120, -300, 540 + s * 760, 800, line('#3f2819', 40)); c.drawLine(540 + s * 520, 420, 540 + s * 520, 1260, line('#4b3020', 44))
    c.drawPath(path(('M', 440, 850), ('L', 640, 850), ('L', 930, 1700), ('L', 330, 1700)), fill('#fff1b8', .16))
    for x, y, w, h, col in ((-40, 1270, 210, 190, '#c9955c'), (0, 1090, 150, 130, '#d9a566'), (890, 1280, 260, 150, '#8c5a4a')): out(c, rrect(x, y - h + 20, w, h, 10), col); c.drawRect(box(x + w / 2 - 16, y - h + 24, x + w / 2 + 16, y + 16), fill('#f0d9a6', .8))
    c.drawPath(path(('M', 890, 1190), ('Q', 1020, 1080, 1150, 1190)), fill('#a56c58')); c.drawPath(path(('M', 890, 1190), ('Q', 1020, 1080, 1150, 1190), close=False), line(OUT, 8))
    for a in range(5): c.drawLine(40, 560, 40 + 170 * math.cos(a * .39), 560 + 170 * math.sin(a * .39), line('#ffffff', 3, .5))
    for q in (60, 110, 155): p = skia.Path(); p.moveTo(40 + q, 560); [p.quadTo(40 + q * .86 * math.cos(a * .39 + .2), 560 + q * .86 * math.sin(a * .39 + .2), 40 + q * math.cos(a * .39 + .39), 560 + q * math.sin(a * .39 + .39)) for a in range(4)]; c.drawPath(p, line('#ffffff', 3, .5))
    r = random.Random(4)
    for i in range(26): c.drawCircle(330 + r.random() * 460 + 20 * math.sin(t + i), 860 + (r.random() * 800 + t * 18) % 800, 3 + r.random() * 4, fill('#fff6d0', .7))
def bathroom(c, t, o, st):
    a, b, m = [('#c9ecf2', '#a9dbe6', '#ffffff'), ('#ffdfe6', '#f7c3d0', '#ffffff'), ('#d7f0d8', '#b5dfba', '#ffffff')][st % 3]
    band(c, -300, 1240, a, b)
    for j in range(-1, 11):
        for i in range(-2, 10): c.drawPath(rrect(i * 132, j * 118 + 60, 122, 108, 8), fill(m, .5 if (i * 5 + j * 3) % 7 else .85))
    floor(c, 1240, '#f4f7f8', '#c9d6dc', 'check'); [c.drawRect(box(-300, 1214, W + 300, 1240), fill('#ffffff'))]
    out(c, rrect(100, 640, 300, 300, 150), '#fff7e0'); c.drawPath(rrect(124, 664, 252, 252, 126), fill('#d6f1fb')); c.drawLine(190, 850, 300, 700, line('#ffffff', 16, .8))
    c.drawLine(560, 560, 1300, 560, line('#8fa3ad', 16))
    for i in range(6): k = math.sin(t * 1.3 + i) * 12; c.drawPath(path(('M', 780 + i * 66, 562), ('Q', 760 + i * 66 + k, 900, 776 + i * 66 + k, 1230), ('L', 846 + i * 66 + k, 1230), ('Q', 850 + i * 66 + k, 900, 850 + i * 66, 562)), fill('#ffd76e' if i % 2 else '#ffe9a8'))
    out(c, rrect(470, 900, 260, 26, 8), '#ffffff', 6)
    for i, (h, col) in enumerate(((110, '#8fd0c4'), (84, '#f79ab0'), (130, '#ffd35e'))): out(c, rrect(494 + i * 78, 900 - h, 54, h, 12), col, 6); c.drawRect(box(512 + i * 78, 882 - h, 530 + i * 78, 902 - h), fill(OUT))
    for i in range(9): q = (t * 50 + i * 137) % 900; c.drawCircle(100 + (i * 211) % 900 + 20 * math.sin(t + i), 1300 - q, 14 + (i * 7) % 18, line('#ffffff', 5, .8))
def laundry(c, t, o, st):
    wall(c, 1240, '#e4edf7', '#cbdcec', 'plaid'); floor(c, 1240, '#9fc3d8', '#7aa3bd', 'check')
    for i in range(3):
        x = 40 + i * 345; out(c, rrect(x, 850, 310, 400, 22), '#ffffff'); c.drawCircle(x + 155, 1070, 118, fill('#aebfca')); c.drawCircle(x + 155, 1070, 92, fill('#5fb3dc'))
        c.save(); c.clipPath(oval(x + 155, 1070, 92, 92), skia.ClipOp.kIntersect, True); c.translate(x + 155, 1070); c.rotate(t * (200 + i * 60)); [c.drawPath(oval(44 * math.cos(a * 2.1), 44 * math.sin(a * 2.1), 40, 24), fill(col)) for a, col in enumerate(('#ff9db0', '#ffe08a', '#ffffff'))]; c.restore()
        c.drawCircle(x + 155, 1070, 100, line('#7f929e', 12)); c.drawRect(box(x + 24, 886, x + 150, 922), fill('#cfe0ea')); c.drawCircle(x + 256, 904, 22, fill('#f79a8c'))
    out(c, rrect(60, 740, 960, 26, 8), '#c9955c', 6); [out(c, rrect(100 + i * 150, 740 - h, 90, h, 14), col, 6) for i, (h, col) in enumerate(((100, '#8fd0c4'), (76, '#ffd35e'), (110, '#f79ab0'), (80, '#9db4e8'), (104, '#ffffff'), (70, '#b795d6')))]
def library(c, t, o, st):
    band(c, -300, 1260, '#5f3f2c', '#7a5238')
    for i, x in enumerate((-90, 330, 750)): shelf(c, x, 360, 400, 5, 172, seed=i + 1)
    floor(c, 1240, '#8a4a44', '#643230', 'carpet'); c.drawRect(box(-300, 1222, W + 300, 1246), fill('#4b2f20'))
    for x in (640, 770): c.drawLine(x + 60, 420, x, 1280, line('#d9a566', 22))
    for i in range(8): q = 500 + i * 100; k = (q - 420) / 860; c.drawLine(700 - 60 * k, q, 830 - 60 * k, q, line('#d9a566', 16))
    glow(c, 200, 760, 420, '#ffdf9a', .4)
def office(c, t, o, st):
    band(c, -300, 1240, '#e8edf2', '#d3dde6'); floor(c, 1240, '#8894a8', '#697489', 'carpet')
    c.save(); c.clipRect(box(60, 480, 1020, 1000)); band(c, 480, 1000, '#8ccbf0', '#e3f4fd'); [puff(c, (x0 * 400 + t * 14) % 1400 - 150, 620 + x0 * 40, .7) for x0 in range(3)]
    for i in range(9): h = 130 + (i * 83) % 230; c.drawRect(box(60 + i * 110, 1000 - h, 156 + i * 110, 1000), fill(['#9fb6cc', '#b6c8d9', '#8aa4bd'][i % 3])); [c.drawRect(box(74 + i * 110 + a * 38, 1016 - h + b * 44, 96 + i * 110 + a * 38, 1040 - h + b * 44), fill('#ffffff', .6)) for a in range(2) for b in range(h // 48)]
    c.restore(); [c.drawLine(x, 480, x, 1000, line('#ffffff', 18)) for x in (60, 380, 700, 1020)]; c.drawRect(box(40, 996, 1040, 1020), fill('#ffffff'))
    out(c, rrect(-60, 1090, 420, 34, 8), '#d9b48a'); c.drawRect(box(-10, 1124, 20, 1300), fill('#8c6f58')); c.drawRect(box(310, 1124, 336, 1300), fill('#8c6f58')); out(c, rrect(60, 930, 210, 140, 14), '#4f5a6b'); c.drawRect(box(78, 948, 252, 1050), fill('#bfe6fb')); c.drawRect(box(150, 1068, 180, 1092), fill('#4f5a6b')); pot(c, 960, 1290, 1.0, t)
def cafe(c, t, o, st):
    wall(c, 1240, '#3f6f68', '#2f5650', 'panel'); floor(c, 1240, '#f3e4cc', '#d4b896', 'check')
    out(c, rrect(70, 560, 420, 330, 16), '#3b3a3a'); c.drawPath(rrect(70, 560, 420, 330, 16), line('#c9955c', 18)); c.drawPath(oval(200, 700, 56, 40), line('#ffffff', 7)); c.drawPath(oval(262, 696, 20, 18), line('#ffffff', 6)); c.drawPath(heart(380, 700, 34), line('#ffb7cb', 7)); [c.drawLine(130, 790 + j * 36, 430 - j * 60, 790 + j * 36, line('#ffffff', 6, .7)) for j in range(2)]
    out(c, rrect(560, 1000, 620, 260, 12), '#b9805a'); out(c, rrect(530, 960, 680, 50, 14), '#f0d3a8'); out(c, rrect(640, 780, 280, 180, 20), '#dff3f7'); [out(c, oval(700 + j * 80, 926, 32, 24), ['#f0b26a', '#f79ab0', '#8a5a40'][j], 5) for j in range(3)]
    for i, x in enumerate((220, 560, 900)): c.drawLine(x, -300, x, 400 + (i % 2) * 40, line('#2b2523', 6)); glow(c, x, 470 + (i % 2) * 40, 240, '#ffe3a0', .5); out(c, path(('M', x - 76, 460 + (i % 2) * 40), ('Q', x, 330 + (i % 2) * 40, x + 76, 460 + (i % 2) * 40)), '#f5b942', 6)
def barn(c, t, o, st):
    band(c, -300, 1260, '#b5593f', '#96452f'); [c.drawLine(i * 96, -300, i * 96, 1240, line('#6f2f20', 6, .5)) for i in range(-3, 14)]
    c.drawRect(box(300, 560, 780, 1240), fill('#a9dcf5')); c.drawPath(oval(540, 1270, 420, 150), fill('#9ad07c')); puff(c, 520 + 40 * math.sin(t * .3), 730, .8); c.drawRect(box(300, 560, 780, 1240), line('#fff4e0', 30))
    for a, b in ((-60, 260), (820, 1140)): c.drawRect(box(a, 640, b, 1240), fill('#a04a35')); c.drawRect(box(a, 640, b, 1240), line('#fff4e0', 20)); c.drawLine(a, 640, b, 1240, line('#fff4e0', 18)); c.drawLine(b, 640, a, 1240, line('#fff4e0', 18))
    band(c, 1240, H + 300, '#e6c27a', '#c4994f'); r = random.Random(2)
    for i in range(90): x, q, k = r.random() * 1300 - 110, 1255 + r.random() * 600, r.random() * 3; c.drawLine(x, q, x + 44 * math.cos(k), q + 16 * math.sin(k), line('#fbe3a0' if i % 2 else '#b0843e', 6))
    for x, y in ((-90, 1330), (-50, 1180), (900, 1350)): out(c, rrect(x, y - 150, 290, 160, 24), '#f0cd78'); [c.drawLine(x + 70 + j * 140, y - 146, x + 70 + j * 140, y + 6, line('#c98f3e', 10)) for j in range(2)]; [c.drawLine(x + 24, y - 118 + j * 34, x + 266, y - 122 + j * 34, line('#d9ad54', 5)) for j in range(4)]
def hallway(c, t, o, st):
    p = DAY[st % 8]; band(c, -300, 1240, p[0], p[1]); 
    for i, x in loop(16, 110, o): c.drawRect(box(x, -300, x + 50, 1240), fill('#ffffff', .16))
    for i, x in loop(3, 860, o, 560):
        out(c, rrect(x, 640, 330, 602, 10), ['#a9744c', '#6f9a7b', '#7f93c4'][i]); [c.drawPath(rrect(x + 40, 690 + j * 270, 250, 220, 8), line(OUT, 6, .4)) for j in range(2)]; c.drawCircle(x + 292, 960, 16, fill('#ffd35e'))
        out(c, rrect(x + 470, 690, 220, 180, 8), '#fff7e0'); c.drawPath([oval(x + 580, 790, 56, 44), heart(x + 580, 780, 46), star(x + 580, 780, 66, 5, .5)][i], fill(['#f7a6a0', '#f58a93', '#ffd35e'][i]))
        out(c, rrect(x + 470, 1080, 220, 24, 8), '#8b5a3a', 6); c.drawLine(x + 500, 1104, x + 500, 1250, line('#8b5a3a', 16)); c.drawLine(x + 660, 1104, x + 660, 1250, line('#8b5a3a', 16)); pot(c, x + 580, 1080, .8, t)
    c.drawRect(box(-300, 1212, W + 300, 1240), fill(p[4])); band(c, 1240, H + 300, p[2], p[3])
    for i, x in loop(12, 190, o): c.drawPath(path(('M', x, 1240), ('L', x + 8, 1240), ('L', x - 180, H + 300), ('L', x - 194, H + 300)), fill('#6b3f22', .18))
    c.drawRect(box(-300, 1340, W + 300, 1520), fill(p[5])); [c.drawRect(box(-300, q, W + 300, q + 12), fill('#ffffff', .8)) for q in (1356, 1492)]
    for i, x in loop(13, 150, o): c.drawPath(star(x, 1430, 30, 4, .5), fill('#ffffff', .5))
def sunroom(c, t, o, st):
    band(c, -300, 1240, '#a9dff5', '#e9f9ee'); [puff(c, (i * 420 + t * 16) % 1500 - 200, 560 + i * 90, .9) for i in range(3)]; [c.drawPath(oval(x, 1250, 260, 170), fill('#a5d98a')) for x in (100, 560, 1000)]
    for x in range(-100, 1300, 270): c.drawLine(x, -300, x, 1240, line('#ffffff', 20))
    for q in (420, 830): c.drawRect(box(-300, q, W + 300, q + 16), fill('#ffffff'))
    floor(c, 1240, '#e8b48c', '#c98a62', 'tile'); c.drawRect(box(-300, 1170, W + 300, 1246), fill('#ffffff'))
    for i, (x, y, s) in enumerate(((60, 1290, 1.35), (1010, 1300, 1.5), (250, 1262, .8), (850, 1262, .7))): pot(c, x, y, s, t + i, ['#5fae6a', '#7cc46a', '#8fcf8a', '#6fbd76'][i], ['#e88f6a', '#8fb1e3', '#ffd35e', '#ffffff'][i])
    for x in (200, 540, 880):
        c.drawLine(x, -300, x, 440, line('#8c6f58', 5)); [c.drawPath(path(('M', x + d, 440), ('Q', x + d * 2.4, 500, x + d * 2 + 8 * math.sin(t + d), 620 - abs(d)), close=False), line('#6fbd76', 12)) for d in (-44, -16, 16, 44)]; out(c, path(('M', x - 66, 420), ('L', x + 66, 420), ('L', x + 40, 490), ('L', x - 40, 490)), '#f1a37a', 6)
def playroom(c, t, o, st):
    wall(c, 1240, '#bfe3f7', '#a5d3ee', 'dot'); floor(c, 1240, '#ffd98f', '#f3bd62', 'tile')
    p = path(('M', -100, 520), ('Q', 540, 680, 1180, 510), close=False); c.drawPath(p, line('#ffffff', 8))
    for i in range(9): x = 10 + i * 130; q = 530 + 74 * (1 - ((x - 540) / 600) ** 2); c.drawPath(path(('M', x - 46, q), ('L', x + 46, q), ('L', x, q + 92)), fill(['#ff8fa8', '#ffd35e', '#7cc9a0', '#8c9fd6'][i % 4]))
    out(c, path(('M', 20, 1310), ('L', 250, 780), ('L', 480, 1310)), '#fff3df'); out(c, path(('M', 170, 1310), ('L', 250, 860), ('L', 340, 1310)), '#e0a07c', 6); [c.drawPath(star(x, y, 22, 5, .5), fill('#f79ab0')) for x, y in ((130, 1220), (380, 1200), (170, 1060))]
    for x, y, col in ((800, 1300, '#ff8f7a'), (920, 1300, '#7cb8ea'), (860, 1185, '#ffd35e'), (1010, 1330, '#8fd08a')): out(c, rrect(x, y - 110, 112, 110, 14), col); c.drawPath(star(x + 56, y - 55, 32, 5, .5), fill('#ffffff', .8))
def underbed(c, t, o, st):
    band(c, -300, 1260, '#2f2a44', '#453d61'); band(c, 700, 1250, '#ffe3a8'); c.drawRect(box(-300, 1000, W + 300, 1250), fill('#f7c98a', .5))
    for x in (120, 800): out(c, rrect(x, 1080, 90, 170, 30), '#6fa9d6', 6); out(c, rrect(x + 96, 1090, 90, 170, 30), '#6fa9d6', 6)
    floor(c, 1240, '#6b4f4a', '#3a2b33', 'plank'); c.drawPath(path(('M', 0, 1250), ('L', 1080, 1250), ('L', 1300, 1500), ('L', -220, 1500)), fill('#ffdf9a', .16))
    band(c, -300, 700, '#1f1a30', '#3a304c'); [c.drawRect(box(-300, 660 + i * 0, W + 300, 700), fill('#8b5e44')) for i in range(1)]
    for i in range(10): x = i * 130 - 60; p = path(('M', x, 690), ('L', x + 130, 690), ('L', x + 130, 1010), ('Q', x + 98, 1050, x + 65, 1010), ('Q', x + 32, 970, x, 1010)); c.drawPath(p, fill('#9db4e8' if i % 2 else '#8aa3dc'))
    for x, y, s in ((170, 1480, 40), (900, 1530, 54), (720, 1330, 26)): [c.drawCircle(x + s * .7 * math.cos(a), y + s * .5 * math.sin(a), s * .6, fill('#a39bb0', .7)) for a in range(6)]


PLACES = dict(meadow=meadow, autumn=autumn, snow=snow, beach=beach, forest=forest, rooftop=rooftop, alley=alley, camp=camp, space=space, attic=attic,
              bathroom=bathroom, laundry=laundry, library=library, office=office, cafe=cafe, barn=barn, hallway=hallway, sunroom=sunroom, playroom=playroom, underbed=underbed)
FRONT = dict(meadow=meadow_front, autumn=autumn_front)
SCROLL = ['meadow', 'autumn', 'snow', 'beach', 'forest', 'hallway']     # 横に流せる場所


# ---------------- 空気(画面全体に舞うもの) ----------------
AIR = ['leaves', 'snow', 'petals', 'fireflies', 'bubbles', 'speed', 'rain']
def air(c, kind, t, o=0):
    r = random.Random(9)
    if kind == 'speed':
        for i in range(16): v = 2600 + r.random() * 1600; x = 1500 - (r.random() * 3000 + t * v) % 3000; y = 640 + r.random() * 760; c.drawLine(x, y, x + 240 + r.random() * 260, y, line('#ffffff', 5 + r.random() * 7, .65))
        return
    n = dict(leaves=22, snow=60, petals=26, fireflies=20, bubbles=22, rain=70)[kind]
    for i in range(n):
        a, b, s = r.random(), r.random(), .6 + r.random() * .8
        if kind == 'fireflies': glow(c, 60 + a * 960 + 50 * math.sin(t * .7 + i), 760 + b * 700 + 40 * math.cos(t * .9 + i * 2), 34 * s, '#f6ff8a', .9 * abs(math.sin(t * 1.6 + i))); continue
        if kind == 'bubbles': x, y = 60 + a * 960 + 24 * math.sin(t * 2 + i), 1500 - (b * 1200 + t * 130 * s) % 1200; c.drawCircle(x, y, 26 * s, fill('#ffffff', .25)); c.drawCircle(x, y, 26 * s, line('#ffffff', 4, .9)); c.drawCircle(x - 8 * s, y - 9 * s, 5 * s, fill('#ffffff')); continue
        v = dict(leaves=170, snow=150, petals=130, rain=1700)[kind]
        x = (a * 1400 + 60 * math.sin(t * 1.2 + i) - o * .8 - t * (60 if kind != 'snow' else 20)) % 1400 - 160; y = (b * 2100 + t * v * s) % 2100 - 100
        if kind == 'snow': c.drawCircle(x, y, 11 * s, fill('#ffffff', .95)); continue
        if kind == 'rain': c.drawLine(x, y, x - 10, y + 60, line('#ffffff', 5, .55)); continue
        c.save(); c.translate(x, y); c.rotate(t * 120 * s + i * 50); c.drawPath(path(('M', -22 * s, 0), ('Q', 0, -20 * s, 22 * s, 0), ('Q', 0, 20 * s, -22 * s, 0)), fill(['#e8663a', '#f5b942', '#d9503c'][i % 3] if kind == 'leaves' else ['#ffc4d6', '#ffe1ea', '#ffaec6'][i % 3])); c.restore()
