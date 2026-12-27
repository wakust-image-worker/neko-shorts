"""猫のキャラクター。原点は足元の中央、上がマイナス。全てコードで描くオリジナル。"""
import math, skia
from .draw import *

OUT = '#4b342c'
LW = 9
# main=地の色 dark=模様 light=白い部分 iris=目 pat=模様の種類
COATS = {
    'chatora':   dict(main='#f6b05e', dark='#dd8434', light='#fff4e2', iris='#8cbf4a', pat='tabby', name='茶トラ'),
    'sabatora':  dict(main='#b4bcc6', dark='#7b8794', light='#ffffff', iris='#e6b93c', pat='tabby', name='サバトラ'),
    'kijitora':  dict(main='#b99772', dark='#77573c', light='#f7ead8', iris='#9cc24e', pat='tabby', name='キジトラ'),
    'kuro':      dict(main='#565064', dark='#474155', light='#565064', iris='#f3cd45', pat='solid', name='黒猫'),
    'shiro':     dict(main='#fffaf3', dark='#f0e4d8', light='#ffffff', iris='#68b7e6', pat='solid', name='白猫'),
    'mike':      dict(main='#fffaf3', dark='#5d5058', light='#ffffff', iris='#a5bf4d', pat='calico', alt='#f2a24f', name='三毛'),
    'hachiware': dict(main='#565064', dark='#474155', light='#ffffff', iris='#84c767', pat='tux', name='ハチワレ'),
    'siamese':   dict(main='#fbeedb', dark='#8a6a5a', light='#fffaf0', iris='#5cb3ec', pat='point', name='シャム'),
    'gray':      dict(main='#8f9db4', dark='#7a88a0', light='#a3b0c5', iris='#f0b93d', pat='solid', name='グレー'),
    'cream':     dict(main='#fbdcae', dark='#efc088', light='#fff8ec', iris='#74b8d8', pat='tabby', name='クリーム'),
}
EXPR = {  # eyes, mouth, extras
    'normal': ('open', 'w', ()), 'happy': ('arc', 'smile', ('blush',)), 'smile': ('open', 'smile', ('blush',)),
    'sleepy': ('half', 'w', ()), 'sleep': ('shut', 'w', ('blush',)), 'surprised': ('wide', 'o', ()),
    'angry': ('angry', 'frown', ()), 'jito': ('jito', 'flat', ()), 'smug': ('smug', 'smirk', ('blush',)),
    'love': ('heart', 'smile', ('blush',)), 'sad': ('sad', 'frown', ('tear',)), 'sparkle': ('big', 'w', ('blush',)),
    'yawn': ('shut', 'yawn', ()), 'wink': ('wink', 'smile', ('blush',)), 'hungry': ('big', 'tongue', ('blush',)),
}
POSES = ['sit', 'wave', 'groom', 'loaf', 'knead', 'walk', 'run', 'jump', 'stretch', 'sleep', 'stand', 'belly', 'peek', 'box',
         'pounce', 'swat', 'shakeoff', 'dance', 'hang', 'climb', 'roll', 'tub', 'hide']


def shape(c, p, col, inner=None, lw=LW):
    c.drawPath(p, fill(col))
    if inner:
        c.save(); c.clipPath(p, skia.ClipOp.kIntersect, True); inner(); c.restore()
    if lw:
        c.drawPath(p, line(OUT, lw))


def tube(c, pts, w, col, tip=None, tipfrom=.7, join=False):
    """太い線で描く手足・しっぽ"""
    p = skia.Path(); p.moveTo(*pts[0])
    for i in range(1, len(pts) - 1):
        mx, my = (pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2
        p.quadTo(*pts[i], mx, my)
    p.lineTo(*pts[-1])
    c.drawPath(p, line(OUT, w + LW * 2)); c.drawPath(p, line(col, w))
    if tip:
        m = skia.PathMeasure(p, False); L = m.getLength(); q = skia.Path()
        m.getSegment(L * tipfrom, L, q, True)
        c.drawPath(q, line(tip, w))
    if join:   # 付け根の輪郭線を消して体となじませる
        c.drawPath(oval(*pts[0], w / 2 + LW, w / 2 + LW), fill(col))


def tail(c, x, y, ang, t, co, n=9, seg=30, curl=.16, wag=.5, sp=2.4, w=36):
    pts = [(x, y)]; a = ang
    for i in range(n):
        a += curl + wag * .22 * math.sin(t * sp - i * .55)
        x += seg * math.cos(a); y += seg * math.sin(a); pts.append((x, y))
    pat = co['pat']
    tip = {'tabby': co['dark'], 'point': co['dark'], 'calico': co['alt'] if 'alt' in co else None, 'tux': co['light']}.get(pat)
    tube(c, pts, w, co['main'], tip, .68)


def paw(c, x, y, co, rx=52, ry=33, sock=True):
    col = {'tabby': co['light'], 'tux': co['light'], 'point': co['dark']}.get(co['pat'], co['main']) if sock else co['main']
    shape(c, oval(x, y, rx, ry), col)
    for d in (-15, 15):
        c.drawLine(x + d, y + ry * .15, x + d, y + ry * .72, line(OUT, 5))


def stripes(c, co, xs, y, h, w=20):
    for x in xs:
        c.drawPath(path(('M', x - w, y), ('Q', x, y + h * 1.9, x + w, y)), fill(co['dark']))


def body_marks(c, co, cx, cy, rx, ry, side=False):
    pat = co['pat']
    if pat == 'tabby':
        if side:
            stripes(c, co, [cx - rx * .55, cx - rx * .15, cx + rx * .25], cy - ry * 1.05, ry * .8, 22)
        else:
            for s in (-1, 1):
                for k in (-.35, .05, .45):
                    yy = cy + ry * k
                    c.drawPath(path(('M', cx + s * rx * 1.1, yy - 20), ('Q', cx + s * rx * .35, yy + 4, cx + s * rx * 1.1, yy + 24)), fill(co['dark']))
    elif pat == 'calico':
        c.drawPath(oval(cx - rx * .8, cy - ry * .25, rx * .6, ry * .5), fill(co['alt']))
        c.drawPath(oval(cx + rx * .85, cy + ry * .3, rx * .55, ry * .5), fill(co['dark']))
    if pat in ('tabby', 'tux') and not side:
        c.drawPath(oval(cx, cy + ry * .15, rx * .5, ry * .85), fill(co['light']))
    elif pat == 'tux':
        c.drawPath(oval(cx + rx * .3, cy + ry * .95, rx * .9, ry * .45), fill(co['light']))
    c.drawPath(oval(cx, cy + ry * 1.15, rx * 1.1, ry * .4), fill('#7a4a5a', .10))


def eye(c, kind, s, co, blink, look):
    x, y = s * 80, 14
    ln = line('#ffe9d8' if co['main'] == '#565064' else OUT, 9)
    dark = '#33241f'
    if kind == 'wink':
        kind = 'arc' if s > 0 else 'open'
    if kind == 'arc':
        c.drawPath(path(('M', x - 30, y + 12), ('Q', x, y - 32, x + 30, y + 12), close=False), ln); return
    if kind == 'shut' or blink > .75:
        c.drawPath(path(('M', x - 30, y), ('Q', x, y + 26, x + 30, y), close=False), ln); return
    if kind == 'heart':
        c.drawPath(heart(x, y, 36), fill('#f0567c')); c.drawPath(oval(x - 14, y - 12, 7, 8), fill('#ffffff')); return
    k = {'wide': 1.22, 'big': 1.18}.get(kind, 1)
    rx, ry = 34 * k, 40 * k
    e = oval(x, y, rx, ry * (1 - blink))
    c.save(); c.clipPath(e, skia.ClipOp.kIntersect, True)
    c.drawPath(oval(x, y, rx, ry), fill('#ffffff' if kind == 'wide' else co['iris']))
    lx, ly = look[0] * 10, look[1] * 9
    pr = {'wide': (13, 15), 'big': (35, 42), 'angry': (15, 27), 'jito': (18, 26), 'smug': (22, 30)}.get(kind, (25, 32))
    c.drawPath(oval(x + lx, y + ly, *pr), fill(dark))
    if kind != 'wide':
        c.drawPath(oval(x + lx - 10, y + ly - 14, 11, 12), fill('#ffffff'))
        c.drawPath(oval(x + lx + 11, y + ly + 13, 5.5, 6), fill('#ffffff', .9))
        if kind == 'big':
            c.drawPath(star(x + lx + 13, y + ly + 8, 14), fill('#ffffff'))
    lid = {'half': (.55, 0), 'jito': (.42, 0), 'smug': (.4, 0), 'angry': (.36, .55), 'sad': (.2, -.4)}.get(kind)
    if lid:
        top = y - ry + 2 * ry * lid[0]; tilt = lid[1] * 34 * -s
        lc = co['main'] if co['pat'] != 'point' else co['dark']
        c.drawPath(path(('M', x - 60, y - 90), ('L', x + 60, y - 90), ('L', x + 50, top + tilt), ('L', x - 50, top - tilt)), fill(lc))
        c.drawLine(x - 50, top - tilt, x + 50, top + tilt, line(OUT, 9))
    c.restore()
    c.drawPath(e, line(OUT, 6))


def head(c, t, co, expr, talk=0., blink=0., look=(0, 0), seed=0):
    eyes, mouth, ex = EXPR.get(expr, EXPR['normal'])
    tw = max(0, math.sin(t * 1.3 + seed * 2)) ** 24 * 14   # 耳がぴくっとする
    flat = 38 if expr in ('angry', 'sad') else 0
    base = path(('M', 0, -138), ('C', 112, -140, 190, -84, 200, 14), ('C', 204, 98, 112, 140, 0, 140),
                ('C', -112, 140, -204, 98, -200, 14), ('C', -190, -84, -112, -140, 0, -138))
    ears = []
    for s in (-1, 1):
        d = tw if s > 0 else 0
        ears.append(path(('M', s * 188, 0), ('C', s * (196 + flat), -90, s * (188 + flat + d), -150, s * (172 + flat + d), -206 + flat + d),
                         ('Q', s * (164 + flat), -222 + flat + d, s * (146 + flat * .6), -210 + flat + d), ('L', s * 40, -120)))
    sil = skia.Op(skia.Op(base, ears[0], skia.PathOp.kUnion_PathOp), ears[1], skia.PathOp.kUnion_PathOp)

    def inner():
        pat = co['pat']
        for i, s in enumerate((-1, 1)):
            if pat == 'point': c.drawPath(ears[i], fill(co['dark']))
            if pat == 'calico': c.drawPath(ears[i], fill(co['alt'] if s < 0 else co['dark']))
        if pat == 'tabby':
            for x, h in ((-44, 62), (0, 82), (44, 62)):
                c.drawPath(path(('M', x - 15, -150), ('L', x + 15, -150), ('Q', x + 8, -138 + h * .6, x * .8, -138 + h), ('Q', x - 8, -138 + h * .6, x - 15, -150)), fill(co['dark']))
            for s in (-1, 1):
                for yy in (18, 62):
                    c.drawPath(path(('M', s * 215, yy - 13), ('Q', s * 160, yy, s * 146, yy + 8), ('Q', s * 170, yy + 14, s * 215, yy + 14)), fill(co['dark']))
            c.drawPath(oval(-34, 84, 54, 42), fill(co['light'])); c.drawPath(oval(34, 84, 54, 42), fill(co['light']))
            c.drawPath(oval(0, 125, 70, 40), fill(co['light']))
        elif pat == 'calico':
            c.drawPath(path(('M', -30, -150), ('C', -20, -60, -70, -30, -130, -36), ('L', -230, 10), ('L', -230, -160)), fill(co['alt']))
            c.drawPath(path(('M', 40, -150), ('C', 40, -70, 90, -40, 140, -50), ('L', 230, 0), ('L', 230, -160)), fill(co['dark']))
        elif pat == 'tux':
            c.drawPath(path(('M', 0, -122), ('C', 14, -60, 40, -10, 62, 40), ('C', 150, 60, 190, 150, 100, 160), ('L', -100, 160),
                            ('C', -190, 150, -150, 60, -62, 40), ('C', -40, -10, -14, -60, 0, -122)), fill(co['light']))
        elif pat == 'point':
            c.drawPath(oval(0, 50, 128, 96), skia.Paint(Color=C(co['dark'], .9), AntiAlias=True,
                       MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16)))
        for i, s in enumerate((-1, 1)):
            q = skia.Path(ears[i]); q.transform(skia.Matrix().setScale(.56, .6, s * 150, -112))
            c.drawPath(q, fill('#f9b3b1'))
        c.drawPath(oval(0, 168, 190, 46), fill('#7a4a5a', .10))
    shape(c, sil, co['main'], inner)
    if 'blush' in ex or True:
        a = .75 if 'blush' in ex else .32
        for s in (-1, 1):
            c.drawPath(oval(s * 134, 66, 32, 19), fill('#ff8f97', a))
    for s in (-1, 1):
        eye(c, eyes, s, co, blink, look)
    if eyes == 'wide':
        for s in (-1, 1): c.drawPath(path(('M', s * 58, -62), ('Q', s * 84, -78, s * 106, -60), close=False), line(OUT, 7))
    pale = co['main'] == '#565064' and co['pat'] == 'solid' or co['pat'] == 'point'
    mc = '#ffe9d8' if pale else OUT
    c.drawPath(path(('M', -15, 48), ('Q', 0, 42, 15, 48), ('Q', 10, 64, 0, 66), ('Q', -10, 64, -15, 48)), fill('#ef7f86'))
    ln = line(mc, 7); op = max(0, min(1, talk))
    if mouth == 'yawn' or (op > .12 and mouth != 'frown'):
        o = 1.5 if mouth == 'yawn' else op
        w = 24 + 8 * o
        p = path(('M', -w, 76), ('Q', 0, 88, w, 76), ('C', w, 80 + 52 * o, -w, 80 + 52 * o, -w, 76))
        c.drawPath(p, fill('#a8404e')); c.save(); c.clipPath(p, skia.ClipOp.kIntersect, True)
        c.drawPath(oval(0, 84 + 40 * o, 20, 15 * o + 3), fill('#ff9aa2')); c.restore(); c.drawPath(p, line(mc, 6))
    elif mouth == 'smile':
        p = path(('M', -26, 76), ('Q', -13, 88, 0, 76), ('Q', 13, 88, 26, 76), ('C', 24, 116, -24, 116, -26, 76))
        c.drawPath(p, fill('#d9596a')); c.drawPath(p, line(mc, 6))
    elif mouth == 'o':
        c.drawPath(oval(0, 92, 13, 17), fill('#a8404e')); c.drawPath(oval(0, 92, 13, 17), line(mc, 6))
    elif mouth == 'flat':
        c.drawLine(-22, 84, 22, 84, ln)
    elif mouth == 'frown':
        c.drawPath(path(('M', -24, 96 + op * 6), ('Q', 0, 68 - op * 6, 24, 96 + op * 6), close=False), ln)
    elif mouth == 'smirk':
        c.drawPath(path(('M', -20, 80), ('Q', 8, 100, 34, 72), close=False), ln)
    else:
        c.drawPath(path(('M', -30, 76), ('Q', -24, 94, -2, 82), ('L', 0, 68), ('L', 2, 82), ('Q', 24, 94, 30, 76), close=False), ln)
        if mouth == 'tongue':
            p = path(('M', -13, 86), ('L', 13, 86), ('C', 14, 118, -14, 118, -13, 86))
            c.drawPath(p, fill('#ff8d97')); c.drawPath(p, line(OUT, 5))
    for s in (-1, 1):
        for i, dy in enumerate((-8, 12)):
            j = math.sin(t * 2 + i) * 3
            c.drawLine(s * 168, 62 + dy * .6, s * 238, 54 + dy * 1.9 + j, line(OUT, 4.5, .75))
    if 'tear' in ex:
        for s in (-1, 1): c.drawPath(oval(s * 92, 52 + (t * 40 + s * 8) % 28, 9, 12), fill('#7cc9f5', .95))


def draw(c, t, coat='chatora', pose='sit', expr='normal', talk=0., look=(0, 0), seed=0, speed=1.0):
    """猫を1匹描く。戻り値は頭の位置(エフェクト用)。"""
    co = COATS.get(coat, COATS['chatora'])
    ph = (t * .37 + seed * .31) % 1.35
    blink = max(0, 1 - abs(ph - .08) / .035) if ph < .14 else 0
    br = math.sin(t * 2.4 + seed)
    H = lambda x, y, s=1., r=0.: _head(c, x, y, s, r, t, co, expr, talk, blink, look, seed)
    nod = math.sin(t * 9) * 5 * min(1, talk * 2)
    limb = {'tux': co['light'], 'tabby': co['light'], 'point': co['dark']}.get(co['pat'])
    if pose != 'jump':
        sw = {'sleep': 260, 'loaf': 235, 'knead': 235, 'walk': 220, 'run': 220, 'stretch': 260, 'belly': 260}.get(pose, 185)
        if pose not in ('peek', 'hang', 'climb', 'tub', 'hide'): c.drawPath(oval(0, 4, sw, 24), fill('#5a3a40', .16))

    if pose in ('sit', 'wave', 'groom', 'swat', 'shakeoff'):
        tail(c, 118, -46, -.35, t + seed, co, curl=-.17, wag=.6)
        b = path(('M', 0, -318), ('C', 110, -318, 132, -210, 160, -110), ('C', 182, -20, 130, 2, 0, 2),
                 ('C', -130, 2, -182, -20, -160, -110), ('C', -132, -210, -110, -318, 0, -318))
        c.save(); c.scale(1 + br * .008, 1 - br * .008)
        shape(c, b, co['main'], lambda: body_marks(c, co, 0, -140, 160, 150))
        for s in (-1, 1): c.drawPath(path(('M', s * 88, -88), ('Q', s * 100, -46, s * 92, -18), close=False), line(OUT, 6, .7))
        c.restore()
        paw(c, 46, -14, co)
        if pose in ('sit', 'shakeoff'): paw(c, -46, -14, co)
        hy = -388 + br * 3 + nod
        if pose == 'groom':
            k = math.sin(t * 6.5 * speed)
            H(0, hy + 6 + k * 5, 1, -7 + k * 3)
            tube(c, [(-96, -190), (-170, -210), (-118 + k * 10, -290 + k * 26)], 48, co['main'], limb, .55, join=True)
        elif pose == 'shakeoff':        # ぶるぶると水を飛ばす
            H(math.sin(t * 34) * 12, hy, 1, math.sin(t * 34) * 13)
        else:
            H(0, hy, 1, math.sin(t * 1.5 + seed) * 2.5)
            if pose == 'swat':          # 猫パンチ
                for s in (-1, 1): k = max(0, math.sin(t * 13 * speed + (0 if s > 0 else math.pi))); tube(c, [(s * 96, -190), (s * (170 + 30 * k), -215 - 30 * k), (s * (150 + 130 * k), -250 - 90 * k)], 50, co['main'], limb, .6, join=True)
            if pose == 'wave':
                k = math.sin(t * 9 * speed)
                tube(c, [(-100, -190), (-210, -230), (-232 + k * 26, -372)], 50, co['main'], limb, .6, join=True)
        return 0, hy
    if pose in ('loaf', 'knead'):
        tail(c, 200, -40, -.2, t + seed, co, n=7, curl=-.24, wag=.5)
        b = path(('M', 0, -232 - br * 5), ('C', 190, -236 - br * 5, 246, -130, 238, -50), ('C', 232, 4, 150, 2, 0, 2),
                 ('C', -150, 2, -232, 4, -238, -50), ('C', -246, -130, -190, -236 - br * 5, 0, -232 - br * 5))
        shape(c, b, co['main'], lambda: body_marks(c, co, 0, -100, 236, 130))
        k = math.sin(t * 5 * speed) if pose == 'knead' else 0
        hy = -238 + br * 4 + nod
        H(0, hy + abs(k) * 5, 1, k * 3)
        if pose == 'knead':
            paw(c, -68, -20 - max(0, k) * 32, co, 56, 36); paw(c, 68, -20 - max(0, -k) * 32, co, 56, 36)
        return 0, hy
    if pose in ('walk', 'run', 'jump'):
        run = pose != 'walk'; w = t * (15 if run else 7.5) * speed; amp = 64 if run else 40
        bob = -abs(math.sin(w)) * (24 if run else 7)
        c.save(); c.translate(0, bob)
        if pose == 'jump': c.translate(0, -40); c.rotate(-16)
        tail(c, -176, -196, -2.3 if not run else -2.9, t + seed, co, curl=.14, wag=.8, sp=5)
        def leg(x, off, back):
            if pose == 'jump': fx, fy = (x + 105, -78) if x > 0 else (x - 105, -46)
            else: fx, fy = x + math.sin(w + off) * amp, -20 - bob - max(0, math.cos(w + off)) * (44 if run else 26)
            tube(c, [(x, -130), ((x + fx) / 2 + (8 if x > 0 else -8), (fy - 130) / 2), (fx, fy)], 50, co['dark'] if back and co['pat'] in ('tabby', 'solid') else co['main'], limb, .72, join=True)
        leg(110, math.pi, True); leg(-118, 0, True)
        b = path(('M', -80, -262), ('C', 20, -244, 60, -262, 130, -250), ('C', 206, -226, 196, -92, 120, -86),
                 ('C', 40, -72, -60, -72, -120, -84), ('C', -232, -96, -218, -262, -80, -262))
        shape(c, b, co['main'], lambda: body_marks(c, co, 0, -168, 200, 94, True))
        leg(96, 0, False); leg(-132, math.pi, False)
        hy = -322 + math.sin(w * 2) * 4
        H(160, hy, .9, math.sin(w) * 2.5)
        c.restore()
        return 160, hy + bob
    if pose == 'stretch':
        k = (math.sin(t * 2.2 * speed) + 1) / 2
        tail(c, -170, -262, -1.9, t + seed, co, curl=.10, wag=.6)
        tube(c, [(-120, -170), (-150, -90), (-124, -24)], 54, co['main'], limb, .75, join=True)
        b = path(('M', -190, -290 - k * 14), ('C', -60, -330, 40, -170, 150, -142), ('C', 230, -120, 210, -40, 130, -44),
                 ('C', 20, -48, -30, -90, -90, -110), ('C', -230, -120, -270, -250, -190, -290 - k * 14))
        shape(c, b, co['main'], lambda: body_marks(c, co, -60, -170, 180, 100, True))
        tube(c, [(-150, -170), (-190, -90), (-170, -24)], 54, co['main'], limb, .75, join=True)
        H(180, -168 + k * 10, .9, 6)
        for y in (0, 1): tube(c, [(120, -60), (230, -40), (300 + k * 26 - y * 40, -24 + y * 4)], 48, co['main'], limb, .7, join=True)
        return 180, -168
    if pose == 'sleep':
        b = oval(10, -122 - br * 4, 238, 122 + br * 5)
        shape(c, b, co['main'], lambda: body_marks(c, co, 40, -122, 230, 122, True))
        tail(c, 220, -70, 1.9, t * .3, co, n=10, seg=34, curl=.17, wag=.12, w=44)
        H(-92, -112 - br * 3, .92, -9)
        return -92, -112
    if pose == 'pounce':     # 伏せてお尻をふりふり、飛びかかる直前
        k = math.sin(t * 15 * speed) * 9
        tail(c, -196 + k, -214, -2.0, t + seed, co, curl=.12, wag=1.1, sp=7)
        tube(c, [(-150 + k, -130), (-190 + k * .5, -70), (-150, -22)], 56, co['main'], limb, .74, join=True)
        b = path(('M', -170 + k, -262), ('C', -60 + k, -280, 60, -190, 150, -170), ('C', 230, -150, 220, -14, 120, -12), ('C', 0, -4, -80, -20, -140, -50), ('C', -262 + k, -80, -270 + k, -250, -170 + k, -262))
        shape(c, b, co['main'], lambda: body_marks(c, co, -20, -150, 200, 100, True))
        tube(c, [(-90 + k, -100), (-130 + k * .5, -56), (-84, -20)], 56, co['main'], limb, .74, join=True)
        for x in (110, 210): paw(c, x + 26, -16, co, 54, 30)
        H(150, -186 + abs(k) * .5, .95, 3); return 150, -186
    if pose in ('hang', 'climb'):   # 前足でつかまる。原点=つかんでいる所(上端)
        q = math.sin(t * (8 if pose == 'climb' else 2.4) * speed); c.save(); c.rotate(q * (3 if pose == 'climb' else 9))
        tail(c, 20, 560, 1.4, t + seed, co, curl=.1, wag=.9, sp=5)
        for s in (-1, 1): k = q * s * (34 if pose == 'climb' else 14); tube(c, [(s * 70, 500), (s * 120, 560 + k), (s * 96, 640 + k)], 54, co['main'], limb, .65, join=True)
        shape(c, path(('M', 0, 190), ('C', 110, 200, 130, 330, 138, 430), ('C', 146, 560, 90, 580, 0, 580), ('C', -90, 580, -146, 560, -138, 430), ('C', -130, 330, -110, 200, 0, 190)), co['main'], lambda: body_marks(c, co, 0, 390, 138, 180))
        for s in (-1, 1): k = q * s * (40 if pose == 'climb' else 0); tube(c, [(s * 80, 300), (s * 270, 230 + k * .5), (s * 232, 10 + k)], 50, co['main'], limb, .62, join=True)
        H(0, 190, .94, -q * 5); c.restore(); return 0, 190
    if pose == 'roll':       # ごろごろ転がる
        c.save(); c.translate(0, -170); c.rotate((t * 260 * speed) % 360)
        shape(c, oval(0, 0, 178, 172), co['main'], lambda: body_marks(c, co, 0, 20, 178, 172))
        tail(c, 120, 118, 2.6, t, co, n=7, curl=.2, wag=.1)
        for x, y in ((-90, 110), (-10, 146), (96, 60)): paw(c, x, y, co, 44, 32)
        H(0, -56, .86, 0); c.restore(); return 0, -200
    if pose == 'dance':      # 左右にステップ
        q = math.sin(t * 7 * speed); c.save(); c.translate(q * 34, -abs(math.cos(t * 7 * speed)) * 34); c.rotate(q * 9)
        tail(c, 90, -70, -.1, t + seed, co, curl=-.2, wag=1.1, sp=7)
        for s in (-1, 1): paw(c, s * 62, -14 - max(0, q * s) * 34, co, 58, 32)
        shape(c, path(('M', 0, -360), ('C', 100, -360, 118, -240, 138, -130), ('C', 150, -30, 100, -12, 0, -12), ('C', -100, -12, -150, -30, -138, -130), ('C', -118, -240, -100, -360, 0, -360)), co['main'], lambda: body_marks(c, co, 0, -180, 138, 160))
        H(0, -436, 1, -q * 10)
        for s in (-1, 1): k = max(0, q * s); tube(c, [(s * 92, -232), (s * (180 + 20 * k), -230 - 60 * k), (s * (220 - 40 * k), -170 - 280 * k)], 48, co['main'], limb, .6, join=True)
        c.restore(); return 0, -436
    if pose == 'tub':        # 泡のお風呂で大あばれ
        w = 640; q = math.sin(t * 12 * speed)
        for s in (-1, 1): tube(c, [(s * 90, -250), (s * 210, -300 - 40 * q * s), (s * 236, -400 - 80 * q * s)], 50, co['main'], limb, .6, join=True)
        H(0, -372 + abs(q) * 14, 1, q * 6)
        for i in range(9): shape(c, oval(-256 + i * 64, -240 - 14 * math.sin(t * 5 + i), 58, 48), '#ffffff', lw=6)
        c.save(); c.translate(0, -486 + abs(q) * 14); c.rotate(q * 6); [shape(c, oval(x, y, r, r * .8), '#ffffff', lw=6) for x, y, r in ((-40, -10, 36), (36, -12, 38), (0, -40, 34))]; c.restore()
        for s in (-1, 1): shape(c, oval(s * 210, -14, 36, 26), '#f0c46a')
        shape(c, path(('M', -w / 2, -220), ('L', w / 2, -220), ('C', w / 2 - 6, -60, w / 2 - 70, -20, w / 2 - 130, -20), ('L', -w / 2 + 130, -20), ('C', -w / 2 + 70, -20, -w / 2 + 6, -60, -w / 2, -220)), '#ffffff', lambda: c.drawRect(skia.Rect.MakeXYWH(-400, -90, 800, 90), fill('#d6e6ee')))
        shape(c, rrect(-w / 2 - 26, -250, w + 52, 44, 22), '#ffffff'); return 0, -372
    if pose == 'hide':       # 毛布にもぐって顔だけ出す
        tail(c, 236, -40, -.3, t + seed, co, n=7, curl=-.2, wag=.9)
        k = math.sin(t * 3) * 8; b = path(('M', -300, 0), ('C', -300, -260, -160, -400 - k, 0, -400 - k), ('C', 180, -400 - k, 290, -230, 300, 0))
        shape(c, b, '#8c9fd6', lambda: [c.drawPath(star(x, y, 24, 5, .5), fill('#ffffff', .6)) for x, y in ((-210, -90), (-150, -260), (170, -290), (230, -110), (10, -370))])
        o = path(('M', -190, 0), ('C', -230, -190, -130, -310 - k, 0, -310 - k), ('C', 130, -310 - k, 230, -190, 190, 0)); shape(c, o, '#39345a')
        c.save(); c.clipPath(o, skia.ClipOp.kIntersect, True); H(0, -120 + k + nod, .92, math.sin(t * 1.8) * 5); c.restore(); c.drawPath(o, line(OUT, LW))
        for s in (-1, 1): paw(c, s * 76, -8, co, 48, 30)
        return 0, -130
    if pose == 'stand':
        tail(c, 90, -70, -.1, t + seed, co, curl=-.2, wag=.7)
        paw(c, -62, -14, co, 58, 32); paw(c, 62, -14, co, 58, 32)
        b = path(('M', 0, -360), ('C', 100, -360, 118, -240, 138, -130), ('C', 150, -30, 100, -12, 0, -12),
                 ('C', -100, -12, -150, -30, -138, -130), ('C', -118, -240, -100, -360, 0, -360))
        shape(c, b, co['main'], lambda: body_marks(c, co, 0, -180, 138, 160))
        hy = -436 + br * 3 + nod; k = math.sin(t * 7 * speed) * 18
        H(0, hy, 1, math.sin(t * 2.4) * 3)
        for s in (-1, 1): tube(c, [(s * 92, -232), (s * 190, -250), (s * 226, -360 + k * s)], 48, co['main'], limb, .6, join=True)
        return 0, hy
    if pose == 'belly':
        c.save(); c.translate(40, -150); c.rotate(-82 + math.sin(t * 2) * 5)
        tail(c, 0, 190, 1.2, t + seed, co, n=7, curl=.12, wag=.8)
        for s in (-1, 1): tube(c, [(s * 86, 130), (s * 150, 170), (s * 128, 232 + 8 * math.sin(t * 4 + s))], 54, co['main'], limb, .6, join=True)
        shape(c, oval(0, 40, 140 + br * 3, 190), co['main'], lambda: (body_marks(c, co, 0, 40, 140, 190), c.drawPath(oval(0, 60, 88, 130), fill(co['light']))))
        for s in (-1, 1): tube(c, [(s * 84, -60), (s * 170, -50), (s * 146, 18 + 12 * math.sin(t * 5 + s))], 48, co['main'], limb, .6, join=True)
        H(0, -190, 1, 0); c.restore()
        return -150, -170
    if pose == 'box':
        w, h = 460, 210
        shape(c, path(('M', -w / 2 + 14, -h), ('L', w / 2 - 14, -h), ('L', w / 2 - 40, -h - 44), ('L', -w / 2 + 40, -h - 44)), '#a87846')
        k = back((math.sin(t * 1.6 * speed + seed) + 1) / 2) * 34
        H(0, -h - 92 - k + nod, 1, math.sin(t * 2) * 3)
        def tape():
            c.drawRect(skia.Rect.MakeXYWH(-34, -h, 68, h), fill('#f0d9a6')); c.drawRect(skia.Rect.MakeXYWH(-w / 2, -30, w, 40), fill('#7a4a2a', .12))
        shape(c, path(('M', -w / 2, -h), ('L', w / 2, -h), ('L', w / 2 - 12, 0), ('L', -w / 2 + 12, 0)), '#d9a566', tape)
        for s in (-1, 1): shape(c, path(('M', s * w / 2, -h), ('L', s * (w / 2 + 74), -h + 74), ('L', s * (w / 2 + 60), -h + 96), ('L', s * w / 2, -h + 42)), '#c8935a')
        paw(c, -120, -h + 2, co, 48, 32); paw(c, 120, -h + 2, co, 48, 32)
        return 0, -h - 92
    # peek: ものの陰から顔を出す。y=0 がふちの位置
    k = back(min(1, t * 1.6)) * 158
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-600, -900, 600, 0)); H(0, 10 - k + br * 4 + nod, 1, math.sin(t * 1.4) * 4); c.restore()
    paw(c, -150, 0, co, 46, 32); paw(c, 150, 0, co, 46, 32)
    return 0, -150


def _head(c, x, y, s, r, *a):
    c.save(); c.translate(x, y); c.rotate(r); c.scale(s, s); head(c, *a); c.restore()
