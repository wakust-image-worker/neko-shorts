"""背景・小物・エフェクト"""
import math, random, skia
from .draw import *
from .cat import shape, OUT, LW

W, H = 1080, 1920
LANG = 'ja'
GROUND = 1400          # 猫の足元の標準位置


def _room(c, wall, wall2, floor, floor2, base='#fff7ec', y=1240):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, y), grad(0, y, wall, wall2))
    for x in range(-180, W + 200, 120):
        c.drawRect(skia.Rect.MakeXYWH(x, -200, 60, y + 200), fill('#ffffff', .10))
    c.drawRect(skia.Rect.MakeLTRB(-200, y, W + 200, H + 200), grad(y, H, floor, floor2))
    for i in range(1, 8):
        yy = y + i * i * 15 + 20; c.drawLine(-200, yy, W + 200, yy, line('#7a4a2a', 3, .13))
    c.drawRect(skia.Rect.MakeLTRB(-200, y - 26, W + 200, y), fill(base))


def _window(c, t, x, y, w, h, kind):
    r = rrect(x, y, w, h, 24)
    c.save(); c.clipPath(r, skia.ClipOp.kIntersect, True)
    if kind == 'day':
        c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), grad(y, y + h, '#8fd4f7', '#e4f7ff'))
        for i in range(3): cloud(c, x + (i * 190 + t * 16) % (w + 260) - 130, y + 90 + i * 74, .55)
        c.drawPath(oval(x + w * .3, y + h + 50, w * .6, 130), fill('#a5d98a')); c.drawPath(oval(x + w * .9, y + h + 40, w * .5, 110), fill('#8ccb7c'))
    elif kind == 'night':
        c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), grad(y, y + h, '#27346b', '#5d62a8'))
        rnd = random.Random(4)
        for i in range(24):
            c.drawPath(star(x + rnd.random() * w, y + rnd.random() * h * .8, 6 + 4 * math.sin(t * 2 + i)), fill('#fff3b8', .9))
        c.drawPath(oval(x + w * .74, y + h * .28, 46, 46), fill('#fff0b0')); c.drawPath(oval(x + w * .74 + 20, y + h * .28 - 10, 38, 38), fill('#2f3c75'))
    elif kind == 'rain':
        c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), grad(y, y + h, '#8b9fb6', '#c5d2de'))
        rnd = random.Random(2)
        for i in range(46):
            px, sp = rnd.random() * w, 620 + rnd.random() * 300
            py = (rnd.random() * h + t * sp) % (h + 60) - 60
            c.drawLine(x + px, y + py, x + px - 7, y + py + 42, line('#ffffff', 4, .6))
    elif kind == 'sunset':
        c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), grad(y, y + h, '#f58f6c', '#ffe0a0'))
        c.drawPath(oval(x + w * .5, y + h * .8, 80, 80), fill('#fff3cf'))
    c.restore()
    c.drawPath(r, line('#fffaf0', 26)); c.drawLine(x + w / 2, y, x + w / 2, y + h, line('#fffaf0', 14)); c.drawLine(x, y + h / 2, x + w, y + h / 2, line('#fffaf0', 14))
    c.drawPath(rrect(x - 36, y + h + 6, w + 72, 34, 12), fill('#fffaf0'))


def _curtain(c, t, x, y, w, h, col):
    for s, x0 in ((1, x - 60), (-1, x + w + 60)):
        k = math.sin(t * 1.1 + s) * 14
        c.drawPath(path(('M', x0, y - 40), ('L', x0 + s * 130, y - 40), ('Q', x0 + s * (120 + k), y + h * .5, x0 + s * (70 + k), y + h + 50), ('L', x0 - s * 20, y + h + 50)), fill(col))
        for j in (35, 75): c.drawPath(path(('M', x0 + s * j, y - 40), ('Q', x0 + s * (j + k * .5), y + h * .5, x0 + s * (j * .6 + k), y + h + 50), close=False), line('#7a3a4a', 5, .14))
    c.drawPath(rrect(x - 90, y - 60, w + 180, 24, 12), fill('#c79a6a'))


def cloud(c, x, y, s=1., a=.95):
    for dx, dy, r in ((-70, 10, 44), (-20, -18, 60), (48, -4, 50), (90, 14, 34)):
        c.drawPath(oval(x + dx * s, y + dy * s, r * s, r * s * .85), fill('#ffffff', a))


def _frame(c, x, y):
    shape(c, rrect(x, y, 150, 180, 10), '#fffaf0', lambda: (c.drawPath(oval(x + 75, y + 105, 42, 36), fill('#f7a6a0')),
          [c.drawPath(oval(x + 75 + d, y + 58 - abs(d) * -.25, 15, 19), fill('#f7a6a0')) for d in (-42, -15, 15, 42)]), 7)


def _shelf(c, x, y, w):
    for i, (bw, bh, co) in enumerate(((34, 120, '#ef8d7b'), (28, 104, '#74b8b0'), (40, 130, '#f3c765'), (30, 112, '#8c9fd6'))):
        c.drawPath(rrect(x + 26 + sum((34, 28, 40, 30)[:i]) + i * 5, y - bh, bw, bh, 5), fill(co))
    c.drawPath(rrect(x, y, w, 22, 8), fill('#b98555'))


def background(c, name, t, seed=0):
    if name == 'living_day':
        _room(c, '#ffe9c9', '#ffdcb0', '#e2b07c', '#c98f5c'); _window(c, t, 330, 560, 420, 420, 'day'); _curtain(c, t, 330, 560, 420, 420, '#f7a99a')
        _frame(c, 60, 650); _shelf(c, 830, 860, 220)
        c.drawPath(oval(540, 1430, 500, 95), fill('#fff3df')); c.drawPath(oval(540, 1430, 440, 78), fill('#f9c9b0'))
    elif name == 'living_night':
        _room(c, '#5b5a8c', '#7a719f', '#7d6078', '#5e4860', '#a297b8'); _window(c, t, 330, 560, 420, 420, 'night'); _curtain(c, t, 330, 560, 420, 420, '#8e6fa8')
        c.drawPath(oval(540, 1430, 500, 95), fill('#a88fb5')); c.drawPath(oval(540, 1430, 440, 78), fill('#bda4c6'))
    elif name == 'bedroom':
        _room(c, '#41477d', '#6a6aa3', '#5e5480', '#463e66', '#8a86b4'); _window(c, t, 90, 540, 340, 340, 'night')
        c.drawPath(oval(860, 700, 260, 260), fill('#ffe7a0', .10 + .02 * math.sin(t))); c.drawPath(oval(860, 700, 150, 150), fill('#ffe7a0', .16))
        c.drawPath(path(('M', 800, 750), ('L', 920, 750), ('L', 890, 660), ('L', 830, 660)), fill('#ffe3a3'))
        c.drawPath(rrect(-40, 1000, 1160, 260, 60), fill('#b98a68')); c.drawPath(rrect(-60, 1180, 1200, 800, 70), fill('#f5efff')); c.drawPath(rrect(-60, 1330, 1200, 800, 70), fill('#9db4e8'))
        for i in range(12): c.drawPath(star(40 + (i * 211) % 1040, 1480 + (i * 137) % 400, 20, 5, .5), fill('#ffffff', .4))
    elif name == 'kitchen':
        _room(c, '#d6f0e6', '#bfe5d8', '#f2dfc2', '#dcc09a'); 
        for i in range(10):
            for j in range(4): c.drawPath(rrect(i * 112 - 20, 600 + j * 92, 104, 84, 8), fill('#ffffff', .45))
        c.drawPath(rrect(-40, 980, 700, 262, 14), fill('#f6b99b')); c.drawPath(rrect(-60, 960, 740, 34, 12), fill('#fffaf0'))
        for x in (40, 260, 480): c.drawPath(rrect(x, 1030, 180, 180, 14), fill('#fbd0b8')); c.drawPath(rrect(x + 70, 1050, 40, 12, 6), fill('#c98f6c'))
        c.drawPath(rrect(740, 560, 290, 684, 26), fill('#fffdf7')); c.drawLine(740, 800, 1030, 800, line('#cfd6d6', 6)); c.drawPath(rrect(764, 700, 14, 70, 7), fill('#b9c4c6')); c.drawPath(rrect(764, 830, 14, 110, 7), fill('#b9c4c6'))
        c.drawPath(heart(900, 660, 26), fill('#f58a93'))
    elif name in ('window_rain', 'window_sunset', 'window_day'):
        k = name.split('_')[1]
        w = {'rain': ('#a9b8c9', '#c3cfda'), 'sunset': ('#ffcf9e', '#ffb98c'), 'day': ('#d9f0fb', '#c2e4f5')}[k]
        _room(c, *w, '#c8a07c', '#a98060'); _window(c, t, 130, 520, 820, 620, k)
        if k != 'rain': c.drawPath(path(('M', 200, 1260), ('L', 860, 1260), ('L', 1040, 1760), ('L', 40, 1760)), fill('#fff3b8', .32))
    elif name == 'garden':
        c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, 1300), grad(0, 1300, '#7cccf5', '#e0f6ff'))
        c.drawPath(oval(890, 560, 92 + 4 * math.sin(t * 2), 92 + 4 * math.sin(t * 2)), fill('#ffe27a'))
        for i in range(4): cloud(c, (i * 370 + t * 24) % 1500 - 200, 620 + (i % 3) * 120, 1 + .2 * (i % 2))
        c.drawPath(oval(180, 1330, 620, 250), fill('#a9dd8c')); c.drawPath(oval(950, 1340, 560, 220), fill('#96d27c'))
        c.drawRect(skia.Rect.MakeLTRB(-200, 1260, W + 200, H + 200), grad(1260, H, '#8ccc70', '#6cb35a'))
        for i in range(16):
            x, y = (i * 173) % 1080, 1290 + (i * 97) % 560; k = math.sin(t * 2 + i) * 6
            c.drawLine(x, y + 34, x + k, y, line('#5ca34c', 6))
            for a in range(5): c.drawPath(oval(x + k + 14 * math.cos(a * 1.257), y + 14 * math.sin(a * 1.257), 10, 10), fill(['#ffffff', '#ffd1dc', '#fff0a0'][i % 3]))
            c.drawPath(oval(x + k, y, 8, 8), fill('#f7b93e'))
    elif name == 'kotatsu':
        _room(c, '#f6e3bd', '#eed3a0', '#cfc487', '#b5a86a', '#a8794e')
        for x in range(110, 960, 215): c.drawPath(rrect(x, 580, 205, 600, 4), fill('#fffbf0')); c.drawPath(rrect(x, 580, 205, 600, 4), line('#a8794e', 9)); [c.drawLine(x, 580 + j * 120, x + 205, 580 + j * 120, line('#a8794e', 5)) for j in range(1, 5)]
        for x in (-100, 440, 980): c.drawLine(x, 1240, x * 1.5 - 270, H, line('#6d7a4a', 14, .6))
    elif name == 'christmas':
        _room(c, '#8c3f4c', '#a9545a', '#a87450', '#875838', '#e9d3b6'); _window(c, t, 90, 560, 380, 400, 'night')
        for i, (y, w) in enumerate(((1190, 210), (1030, 170), (880, 125))): c.drawPath(path(('M', 820 - w, y), ('Q', 820, y + 40, 820 + w, y), ('L', 820, y - 250)), fill(['#3f8a5c', '#48996a', '#54a878'][i]))
        c.drawRect(skia.Rect.MakeXYWH(795, 1205, 50, 60), fill('#7a5236')); c.drawPath(star(820, 635, 46, 5, .5), fill('#ffd95e'))
        for i in range(12): c.drawPath(oval(820 + ((i * 67) % 240 - 120) * (.4 + i / 20), 800 + i * 33, 14, 14), fill(['#ff6b6b', '#ffd95e', '#7cc9f5'][i % 3], .6 + .4 * math.sin(t * 5 + i)))
        c.drawPath(oval(540, 1430, 500, 95), fill('#f3e4d0'))
    else:   # pop_xxx: 放射状のポップな背景(解説・ランキング向き)
        a, b = {'pop_pink': ('#ffc4d2', '#ffb0c3'), 'pop_blue': ('#b8e2f8', '#a2d5f2'), 'pop_green': ('#cdebb8', '#bbe0a2'),
                'pop_purple': ('#d9ccf6', '#cbbaf0')}.get(name, ('#ffe28f', '#ffd76e'))
        c.drawRect(skia.Rect.MakeLTRB(-400, -400, W + 400, H + 400), fill(a))
        for i in range(12):
            q = i * math.pi / 6 + t * .12
            c.drawPath(path(('M', 540, 1100), ('L', 540 + 2200 * math.cos(q), 1100 + 2200 * math.sin(q)), ('L', 540 + 2200 * math.cos(q + .262), 1100 + 2200 * math.sin(q + .262))), fill(b))
        for i in range(10):
            x, y = (i * 283) % 1080, (i * 391 - t * 40) % 1960
            c.save(); c.translate(x, y); c.rotate(math.sin(t + i) * 20)
            c.drawPath(oval(0, 12, 26, 21), fill('#ffffff', .5)); [c.drawPath(oval(d, -14 + abs(d) * .4, 9, 12), fill('#ffffff', .5)) for d in (-27, -10, 10, 27)]
            c.restore()
        c.drawPath(oval(540, 1430, 430, 74), fill('#ffffff', .5))


BACKGROUNDS = ['living_day', 'living_night', 'bedroom', 'kitchen', 'window_rain', 'window_sunset', 'window_day', 'garden', 'kotatsu',
               'christmas', 'pop_yellow', 'pop_pink', 'pop_blue', 'pop_green', 'pop_purple']


# ---- 小物(原点は底の中央) ----
def _emojiless_text(c, s, x, y, size, col, font):
    f = skia.Font(font, size); c.drawString(s, x - f.measureText(s) / 2, y, f, fill(col))


def prop(c, kind, t, font=None, text=None):
    if kind == 'bowl':
        for i in range(9): shape(c, oval(-76 + i * 19, -92 - 10 * math.sin(i * 1.4) - 12 * math.sin(i * math.pi / 8), 18, 15), ['#a8683c', '#bd7a48'][i % 2], lw=5)
        shape(c, path(('M', -112, -84), ('L', 112, -84), ('L', 134, 0), ('L', -134, 0)), '#6cb5e0', lambda: c.drawPath(heart(0, -42, 20), fill('#ffffff')))
    elif kind == 'empty_bowl':
        shape(c, oval(0, -84, 112, 20), '#4f86a8'); shape(c, path(('M', -112, -84), ('Q', 0, -48, 112, -84), ('L', 134, 0), ('L', -134, 0)), '#6cb5e0', lambda: c.drawPath(heart(0, -34, 16), fill('#ffffff')))
    elif kind == 'fish':
        shape(c, path(('M', 80, -60), ('L', 150, -112), ('L', 136, -60), ('L', 150, -8)), '#6fa9d6'); shape(c, oval(0, -60, 104, 52), '#8cc3ea', lambda: c.drawPath(oval(0, -26, 100, 34), fill('#ffffff', .7)))
        c.drawPath(oval(-58, -70, 11, 12), fill('#33241f'))
    elif kind == 'churu':
        c.save(); c.rotate(-18); shape(c, rrect(-38, -250, 76, 220, 12), '#ff9e7a', lambda: (c.drawRect(skia.Rect.MakeXYWH(-38, -170, 76, 90), fill('#fff4e2')), c.drawPath(heart(0, -128, 18), fill('#f0567c'))))
        shape(c, path(('M', -22, -250), ('L', 22, -250), ('L', 14, -296), ('L', -14, -296)), '#ffd1a8'); c.restore()
    elif kind == 'yarn':
        shape(c, oval(0, -72, 72, 72), '#f27d92', lambda: [c.drawPath(oval(d, -72 + d * .4, 66, 30 + abs(d) * .4), line('#d95c76', 6)) for d in (-40, -14, 14, 40)])
    elif kind == 'mouse':
        c.drawPath(path(('M', 80, -28), ('Q', 140, -80, 170, -20), close=False), line(OUT, 9)); shape(c, path(('M', -100, -14), ('Q', -40, -110, 60, -76), ('Q', 110, -40, 80, 0), ('L', -80, 0)), '#c3c7d2')
        shape(c, oval(-22, -84, 24, 24), '#f7b6bb', lw=7); c.drawPath(oval(-64, -36, 8, 8), fill('#33241f')); c.drawPath(oval(-102, -14, 9, 9), fill('#ef7f86'))
    elif kind == 'cup':
        c.drawPath(oval(78, -66, 30, 32), line(OUT, 30)); c.drawPath(oval(78, -66, 30, 32), line('#ffffff', 13))
        shape(c, path(('M', -72, -136), ('L', 72, -136), ('L', 60, 0), ('L', -60, 0)), '#ffffff', lambda: c.drawRect(skia.Rect.MakeXYWH(-90, -92, 180, 34), fill('#f79a8c')))
    elif kind == 'laptop':
        shape(c, rrect(-170, -240, 340, 220, 18), '#59606e', lambda: c.drawRect(skia.Rect.MakeXYWH(-148, -220, 296, 180), fill('#bfe6fb')))
        for i in range(4): c.drawPath(rrect(-120, -195 + i * 34, 90 + (i * 67) % 130, 14, 7), fill('#ffffff'))
        shape(c, path(('M', -190, -24), ('L', 190, -24), ('L', 220, 0), ('L', -220, 0)), '#c9ced8')
    elif kind == 'phone':
        shape(c, rrect(-68, -240, 136, 240, 22), '#474155', lambda: c.drawPath(rrect(-54, -220, 108, 196, 10), fill('#c5ecff'))); c.drawPath(heart(0, -124, 26), fill('#f0567c'))
    elif kind == 'clock':
        shape(c, oval(0, -104, 96, 96), '#ffd65e'); c.drawPath(oval(0, -104, 74, 74), fill('#ffffff'))
        _emojiless_text(c, text or '4:00', 0, -86, 48, '#e0525f', font)
        for s in (-1, 1): shape(c, oval(s * 64, -196, 30, 22), '#ff8d7a'); 
    elif kind == 'kotatsu':
        shape(c, path(('M', -330, -190), ('L', 330, -190), ('Q', 420, -60, 450, 0), ('L', -450, 0), ('Q', -420, -60, -330, -190)), '#e2715f', lambda: [c.drawPath(oval(-380 + i * 110, -50 - (i % 2) * 70, 24, 24), fill('#ffd9a0')) for i in range(8)])
        shape(c, rrect(-350, -230, 700, 46, 14), '#c08a58')
        for d in (-52, 0, 52): shape(c, oval(d + 120, -256, 32, 28), '#ffa53d', lw=6)
    elif kind == 'cushion':
        shape(c, path(('M', -230, -20), ('Q', -260, -90, -190, -84), ('Q', 0, -120, 190, -84), ('Q', 260, -90, 230, -20), ('Q', 220, 10, 0, 6), ('Q', -220, 10, -230, -20)), '#8fd0c4')
    elif kind == 'box':
        shape(c, path(('M', -210, -190), ('L', 210, -190), ('L', 200, 0), ('L', -200, 0)), '#d9a566', lambda: c.drawRect(skia.Rect.MakeXYWH(-30, -190, 60, 190), fill('#f0d9a6')))
        for s in (-1, 1): shape(c, path(('M', s * 210, -190), ('L', s * 280, -120), ('L', s * 262, -100), ('L', s * 208, -150)), '#c8935a')
    elif kind == 'tower':
        for x, h in ((-90, 520), (110, 300)): shape(c, rrect(x - 26, -h, 52, h, 6), '#e8cfa4', lambda: [c.drawLine(x - 30, -h + j * 22, x + 30, -h + j * 22 + 8, line('#c9a878', 5)) for j in range(26)])
        shape(c, rrect(-230, -30, 460, 34, 14), '#c08a58'); shape(c, rrect(-220, -540, 270, 36, 16), '#f0a58f'); shape(c, rrect(0, -320, 230, 34, 16), '#f0a58f')
    elif kind == 'plant':
        for a in (-50, -22, 8, 36, 60): c.save(); c.translate(0, -120); c.rotate(a + math.sin(t * 1.5 + a) * 3); shape(c, oval(0, -96, 26, 92), '#6fbd76', lw=7); c.restore()
        shape(c, path(('M', -76, -130), ('L', 76, -130), ('L', 56, 0), ('L', -56, 0)), '#f1a37a')
    elif kind == 'gift':
        shape(c, rrect(-100, -150, 200, 150, 10), '#ef6a72', lambda: c.drawRect(skia.Rect.MakeXYWH(-20, -150, 40, 150), fill('#ffe28f')))
        shape(c, rrect(-114, -178, 228, 46, 10), '#f58289'); shape(c, heart(0, -200, 34), '#ffe28f', lw=7)
    elif kind == 'hand':     # 下から伸びる飼い主の手
        shape(c, path(('M', -62, 500), ('L', -58, 60), ('C', -110, 20, -104, -40, -66, -60), ('C', -40, -130, 60, -130, 72, -56), ('C', 84, 0, 64, 40, 60, 60), ('L', 66, 500)), '#ffd9bd', lambda: c.drawRect(skia.Rect.MakeXYWH(-120, 190, 240, 400), fill('#8cc3ea')))
        for d in (-26, 6, 36): c.drawLine(d, -100, d + 2, -62, line(OUT, 6))
    elif kind == 'pethand':  # 横から伸びてなでる手
        shape(c, path(('M', 520, -70), ('L', 90, -62), ('C', 20, -84, -76, -70, -108, -26), ('C', -120, 6, -70, 22, -20, 16), ('C', 20, 40, 70, 44, 110, 34), ('L', 520, 44)), '#ffd9bd', lambda: c.drawRect(skia.Rect.MakeXYWH(230, -120, 400, 240), fill('#f3c765')))
        for y in (-22, 2): c.drawLine(-86, y, -40, y - 4, line(OUT, 6))
    elif kind == 'sign':     # 文字入りの看板
        f = skia.Font(font, 66); ls = (text or '').split('\n'); w = max([f.measureText(s) for s in ls] + [120]) + 90; h = 84 * len(ls) + 50
        shape(c, rrect(-13, -120, 26, 120, 4), '#b98555'); shape(c, rrect(-w / 2, -120 - h, w, h, 26), '#fffaf0')
        for i, s in enumerate(ls): _emojiless_text(c, s, 0, -120 - h + 88 + i * 84, 66, '#4b342c', font)


PROPS = ['bowl', 'empty_bowl', 'fish', 'churu', 'yarn', 'mouse', 'cup', 'laptop', 'phone', 'clock', 'kotatsu', 'cushion', 'box', 'tower',
         'plant', 'gift', 'hand', 'pethand', 'sign']
FX = ['heart', 'sparkle', 'zzz', 'note', 'question', 'exclaim', 'sweat', 'angry', 'dust', 'focus', 'confetti', 'purr', 'dots']


def fx(c, kind, t, x, y, font):
    """t=出てからの秒数。(x,y)=猫の頭のあたり"""
    if t < 0: return
    pop = back(t / .25)
    if kind in ('heart', 'note', 'zzz'):
        for i in range(6):
            q = (t * .55 - i * .24)
            if q < 0: continue
            q %= 1.4
            if q > 1: continue
            px = x + (90 if kind == 'zzz' else (-1) ** i * (110 + 30 * (i % 3))) + math.sin(q * 5 + i) * 24 + (q * 90 if kind == 'zzz' else 0); py = y - 110 - q * 270; a = min(1, (1 - q) * 3)
            if kind == 'heart': p = heart(px, py, 28 + 8 * (i % 3)); c.drawPath(p, line('#ffffff', 10, a)); c.drawPath(p, fill('#ff6f91', a))
            else:
                s = 'z' if kind == 'zzz' else None; sz = 46 + 44 * q
                if s: f = skia.Font(font, sz); c.drawString('Z', px, py, f, line('#ffffff', 12, a)); c.drawString('Z', px, py, f, fill('#7c8fe0', a))
                else:
                    c.drawPath(oval(px, py, 19, 15), fill('#8a62d6', a)); c.drawLine(px + 16, py, px + 16, py - 60, line('#8a62d6', 8, a)); c.drawLine(px + 16, py - 60, px + 42, py - 46, line('#8a62d6', 10, a))
    elif kind == 'sparkle':
        for i in range(7):
            a = i * .9 + 3.5; r = 250 + 50 * (i % 2); s = max(0, math.sin(t * 5 + i * 1.7)) * 36
            c.drawPath(star(x + r * math.cos(a), y + r * .75 * math.sin(a), s), fill('#ffffff')); c.drawPath(star(x + r * math.cos(a), y + r * .75 * math.sin(a), s * .75), fill('#ffd23e'))
    elif kind in ('question', 'exclaim'):
        s = '？' if kind == 'question' else '！'; en = LANG == 'en'; g = {'？': '?', '！': '!'}[s] if en else s; dx = -40 if en else -85; f = skia.Font(font, 170)
        c.save(); c.translate(x + 190, y - 170); c.rotate(14 + math.sin(t * 6) * 5); c.scale(pop, pop)
        c.drawString(g, dx, 40, f, line('#ffffff', 34)); c.drawString(g, dx, 40, f, fill('#5a8fe8' if s == '？' else '#f0525f')); c.restore()
    elif kind == 'sweat':
        for i in range(2):
            q = (t * .8 + i * .5) % 1; px, py = x + 190 + i * 34, y - 90 + q * 60
            p = path(('M', px, py - 34), ('Q', px + 26, py + 8, px, py + 20), ('Q', px - 26, py + 8, px, py - 34)); c.drawPath(p, fill('#7cc9f5', 1 - q * .6)); c.drawPath(p, line('#ffffff', 5, 1 - q))
    elif kind == 'angry':
        c.save(); c.translate(x + 150, y - 150); k = pop * (1 + .12 * math.sin(t * 14)); c.scale(k, k)
        for r in range(4): c.save(); c.rotate(r * 90); c.drawPath(path(('M', 12, 48), ('Q', 14, 14, 48, 12), close=False), line('#e8404f', 14)); c.restore()
        c.restore()
    elif kind == 'dust':
        for i in range(6):
            q = min(1, t / .7); a = 1 - q; s = -1 if i % 2 else 1
            c.drawPath(oval(x + s * (120 + 60 * (i // 2) + 130 * q), GROUND - 10 - 40 * q * (1 + i % 3), 34 + 30 * q, 28 + 24 * q), fill('#ffffff', a * .85))
    elif kind == 'focus':
        rnd = random.Random(int(t * 12))
        for i in range(60):
            a = rnd.random() * math.tau; r = 560 + rnd.random() * 160
            c.drawPath(path(('M', x + r * math.cos(a), y + 100 + r * 1.2 * math.sin(a)), ('L', x + 2200 * math.cos(a - .014), y + 2200 * math.sin(a - .014)), ('L', x + 2200 * math.cos(a + .014), y + 2200 * math.sin(a + .014))), fill('#ffffff', .8))
    elif kind == 'confetti':
        rnd = random.Random(7)
        for i in range(54):
            px, v = rnd.random() * W, 360 + rnd.random() * 380; py = -60 - rnd.random() * 900 + t * v
            c.save(); c.translate(px + math.sin(t * 3 + i) * 30, py); c.rotate(t * 200 + i * 40); c.drawRect(skia.Rect.MakeXYWH(-13, -8, 26, 16), fill(['#ff6f91', '#ffd23e', '#5cc8a8', '#7ca6f5'][i % 4])); c.restore()
    elif kind == 'purr':
        f = skia.Font(font, 54)
        for i in range(2):
            s = 'purrrr' if LANG == 'en' else 'ゴロゴロ'; k = math.sin(t * 34 + i) * 4; px = x + (-470 if i == 0 else 210); py = y - 40 + i * 110
            px = max(40, min(W - 270, px)); c.drawString(s, px + k, py, f, line('#ffffff', 16)); c.drawString(s, px + k, py, f, fill('#f08a4b'))
    elif kind == 'dots':
        for i in range(3):
            if t > i * .3: c.drawPath(oval(x + 170 + i * 46, y - 170, 15, 15), fill('#4b342c')); c.drawPath(oval(x + 170 + i * 46, y - 170, 15, 15), line('#ffffff', 5))
