"""台本(JSON) → ショート動画(MP4)"""
import json, math, os, subprocess, sys, wave, random
from concurrent.futures import ProcessPoolExecutor
import numpy as np, skia
from . import audio, cat, world
from .draw import *

W, H, FPS, SR = 1080, 1920, 30, audio.SR
ROOT = audio.ROOT
G = world.GROUND
ACTIONS = ['none', 'bounce', 'shake', 'sway', 'spin', 'float', 'tremble', 'nod']
PANIMS = ['none', 'bounce', 'fall', 'roll', 'slide_l', 'slide_r', 'float', 'pet', 'pop', 'shake', 'drop']
ENTERS = ['none', 'left', 'right', 'up', 'down', 'pop']
CAMS = ['zoom_in', 'zoom_out', 'pan_l', 'pan_r', 'still']
CUTS = ['punch', 'shake', 'close', 'wide']
ROAMS = ['none', 'laps', 'zigzag', 'hops', 'circle', 'bob', 'dash', 'up']


def style_of(s):
    """部屋の模様替えの番号。台本に style がなければ slug から決める"""
    import zlib
    return int(s.get('style', zlib.crc32(s.get('slug', '').encode()) % 40))


def roam(kind, q, x, y, sp=1.):
    """走り回る動き。戻り値: x, y, 向き(1=右, -1=左, 0=そのまま), 大きさ"""
    a = q * 2.3 * sp
    if kind == 'laps': return 540 + 240 * math.sin(a), y, 1 if math.cos(a) >= 0 else -1, 1
    if kind == 'zigzag': return 540 + 240 * math.sin(a), y - 90 + 90 * math.cos(a * 2), 1 if math.cos(a) >= 0 else -1, 1
    if kind == 'hops': return 540 + 230 * math.sin(a * .7), y - 230 * abs(math.sin(a * 2)), 1 if math.cos(a * .7) >= 0 else -1, 1
    if kind == 'circle': return 540 + 240 * math.sin(a), y - 60 + 70 * math.cos(a + math.pi) * -1, 1 if math.cos(a) >= 0 else -1, 1 + .16 * math.cos(a)
    if kind == 'bob': return x, y + 130 * (1 + math.sin(a * 1.4)) / 2, 0, 1
    if kind == 'dash': k = (q * .75 * sp) % 1; n = int(q * .75 * sp); return (-420 + 1920 * k) if n % 2 == 0 else (1500 - 1920 * k), y, 1 if n % 2 == 0 else -1, 1
    if kind == 'up': return x, y - 260 * smooth(q * .45 * sp), 0, 1
    return x, y, 0, 1


def set_lang(s):
    """台本の lang(ja / en) に合わせて、声・書体・改行を切り替える"""
    global LANG, FONT
    LANG = audio.LANG = world.LANG = s.get('lang', 'ja'); FONT = None; world.STYLE = style_of(s)
LANG = 'ja'


# ---------------- 台本の検査 ----------------
def validate(s):
    e = []
    def ok(v, allowed, where):
        if v is not None and v not in allowed: e.append(f'{where}: "{v}" は使えません。候補: {", ".join(allowed)}')
    for k in ('slug', 'title', 'description', 'scenes'):
        if not s.get(k): e.append(f'"{k}" がありません')
    if len(s.get('title', '')) > 90: e.append('title は90文字以内')
    if not all(ch.isascii() and (ch.isalnum() or ch in '-_') for ch in s.get('slug', '')): e.append('slug は英数字と - _ だけ')
    ok(s.get('lang', 'ja'), ['ja', 'en'], 'lang')
    if s.get('lang') == 'en':
        import re
        bad = re.findall(r'[\u3040-\u30ff\u4e00-\u9fff]+', json.dumps(s, ensure_ascii=False))
        if bad: e.append('英語の台本に日本語が残っています: ' + ' '.join(bad[:5]))
    ok(s.get('bgm', 'cheerful'), list(audio.MOODS), 'bgm')
    for i, sc in enumerate(s.get('scenes', [])):
        w = f'scenes[{i}]'; ok(sc.get('bg', 'pop_yellow'), world.BACKGROUNDS, w + '.bg'); ok(sc.get('camera'), CAMS, w + '.camera'); ok(sc.get('air'), world.pl.AIR, w + '.air')
        if sc.get('scroll') and sc.get('bg') not in world.pl.SCROLL: e.append(f'{w}.scroll: 流せる場所は {", ".join(world.pl.SCROLL)}')
        ids = [k['id'] for k in sc.get('cats', [])]
        def chk(d, w):
            ok(d.get('coat'), list(cat.COATS), w + '.coat'); ok(d.get('pose'), cat.POSES, w + '.pose'); ok(d.get('expr'), list(cat.EXPR), w + '.expr')
            ok(d.get('action'), ACTIONS, w + '.action'); ok(d.get('enter'), ENTERS, w + '.enter'); ok(d.get('roam'), ROAMS, w + '.roam')
        for d in sc.get('cats', []):
            chk(d, f'{w}.cats[{d["id"]}]'); ok(d.get('voice'), list(audio.VOICES), w + '.voice')
        for d in sc.get('props', []): ok(d['type'], world.PROPS, w + '.props'); ok(d.get('anim'), PANIMS, w + '.props.anim')
        if not sc.get('lines'): e.append(w + ': lines がありません')
        for j, l in enumerate(sc.get('lines', [])):
            v = f'{w}.lines[{j}]'; ok(l.get('who', 'narrator'), ['narrator', 'soft'] + ids, v + '.who'); ok(l.get('camera'), CUTS, v + '.camera')
            for x in _lst(l.get('sfx')): ok(x, audio.SFX, v + '.sfx')
            for x in _lst(l.get('fx')): ok(x if isinstance(x, str) else x['type'], world.FX, v + '.fx')
            for k, d in (l.get('set') or {}).items():
                ok(k, ids, v + '.set'); chk(d, f'{v}.set.{k}')
    return e


def _lst(x): return [] if x is None else x if isinstance(x, list) else [x]
def plain(s): return s.replace('*', '').replace('\n', ' ' if LANG == 'en' else '')


# ---------------- 字幕の改行 ----------------
_P = None
def rows(text, maxw=11):
    """文節で改行。*強調* は色つき。戻り値: [[(文字,強調)...]...]"""
    global _P
    en = LANG == 'en'
    if _P is None and not en:
        import budoux; _P = budoux.load_default_japanese_parser()
    flags = []; on = False; pl = ''
    for ch in text:
        if ch == '*': on = not on; continue
        pl += ch; flags.append(on)
    width = lambda r: sum(.55 if ch.isascii() else 1 for ch, _ in r)
    units, i = [], 0; out = []
    for block in pl.split('\n'):
        seg = list(zip(block, flags[i:i + len(block)])); i += len(block) + 1; cuts = {0, len(seg)}; q = 0
        for w in ([x + ' ' for x in block.split(' ')] if en else _P.parse(block)) if block else []: q += len(w); cuts.add(min(q, len(seg)))
        for j in range(1, 0 if en else len(seg)):                 # 強調のとちゅう・カタカナ語のとちゅうでは切らない
            if seg[j - 1][1] and seg[j][1]: cuts.discard(j)
            if seg[j][0] in '、。！？!?」』…〜ー)）': cuts.discard(j)
            if seg[j - 1][0] in '「『(（': cuts.discard(j)
        cs = sorted(cuts); us = []
        for a, b in zip(cs, cs[1:]):
            u = seg[a:b]
            while width(u) > maxw: us.append(u[:maxw]); u = u[maxw:]
            if u: us.append(u)
        n = len(us); best = [(0, [])] + [None] * n   # 行の長さがそろう分け方を選ぶ
        for b in range(1, n + 1):
            for a in range(b):
                r = sum(us[a:b], [])
                while len(r) > 1 and r[-1][0] in '、。 ': r = r[:-1]
                if best[a] is None or width(r) > maxw: continue
                cost = best[a][0] + 60 + (maxw - width(r)) ** 2
                if best[b] is None or cost < best[b][0]: best[b] = (cost, best[a][1] + [r])
        if n: out += best[n][1]
    return out


# ---------------- 時間割づくり ----------------
def plan(s):
    tl = dict(scenes=[], lines=[], title=s.get('strip', '')); T = 0.; voice = []; fxs = []
    for i, sc in enumerate(s['scenes']):
        S = dict(t0=T, sc=sc, keys={}, cams=[], fx=[], cat_t={})
        for d in sc.get('cats', []): S['keys'][d['id']] = [(T - 9, d)]
        if i: fxs.append(('whoosh', T - .16, .32))
        T += sc.get('lead', .12 if i == 0 else .28); ends = []
        voices = {d['id']: d.get('voice', 'cat') for d in sc.get('cats', [])}; S['line_t'] = []
        for l in sc['lines']:
            S['line_t'].append(T)
            for k, d in (l.get('set') or {}).items():
                base = {**S['keys'][k][-1][1], **d}; S['keys'][k].append((T, base))
            if l.get('camera'): S['cams'].append((T, l['camera'], l.get('who') if l.get('who') in voices else l.get('focus')))
            for x in _lst(l.get('fx')):
                x = {'type': x} if isinstance(x, str) else x
                on = x.get('on') or (l.get('who') if l.get('who') in voices else None) or next(iter(voices), None)
                S['fx'].append((T, x['type'], on))
            for x in _lst(l.get('sfx')): fxs.append((x, T, .55))
            txt = l.get('text', '')
            if txt:
                who = l.get('who', 'narrator'); v = voices.get(who, who)
                a = audio.speak(l.get('yomi') or plain(txt), v); d = len(a) / SR
                voice.append((a, T))
                n = int(SR / FPS); env = np.array([np.sqrt(np.mean(a[q * n:(q + 1) * n] ** 2) + 1e-9) for q in range(len(a) // n + 1) if len(a[q * n:(q + 1) * n])])
                env = np.clip(env / (np.percentile(env, 92) + 1e-6), 0, 1); env = np.convolve(env, [.25, .5, .25], 'same')
                R = rows(txt); pages = [R] if len(R) <= 3 else [R[q:q + 2] for q in range(0, len(R), 2)]; tot = sum(len(r) for r in R); t = T
                for pg in pages:
                    pd = d * sum(len(r) for r in pg) / tot
                    tl['lines'].append(dict(t0=t, t1=t + pd, rows=pg, who=who if who in voices else None, first=pg is pages[0], v=v)); t += pd
                tl['lines'][-1]['t1'] += min(.25, l.get('pause', .14))
                S.setdefault('talk', []).append((T, T + d, who, env))
                T += d
            T += l.get('pause', .14)
        T += sc.get('tail', .1 if i < len(s['scenes']) - 1 else .7)
        S['t1'] = T; tl['scenes'].append(S)
    tl['dur'] = math.ceil(T * FPS) / FPS
    return tl, voice, fxs


def mix(s, tl, voice, fxs, out):
    n = int(tl['dur'] * SR); v = np.zeros(n); f = np.zeros(n)
    for a, t in voice: audio.add(v, a, t)
    for k, t, g in fxs: audio.add(f, audio.sfx(k), t, g * .5)
    b = audio.bgm(s.get('bgm', 'cheerful'), tl['dur'], s['slug'])[:n] * .032
    k = int(SR * .12); env = np.convolve(np.abs(v), np.ones(k) / k, 'same'); b = b * (1 - .5 * np.clip(env / .05, 0, 1))
    x = v + f + b; x = np.tanh(x / max(.6, np.abs(x).max()) * 1.0)
    with wave.open(out, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32000).astype('<i2').tobytes())


# ---------------- 1コマの描画 ----------------
FONT = None
def font():
    global FONT
    if FONT is None: FONT = skia.Typeface.MakeFromFile(f'{ROOT}/vendor/caption_en.ttf' if LANG == 'en' else f'{ROOT}/vendor/caption.ttf')
    return FONT


def cat_state(S, cid, t):
    ks = S['keys'][cid]; i = max(j for j, (kt, _) in enumerate(ks) if kt <= t); kt, d = ks[i]
    st = dict(d); st['since'] = t - max(kt, S['t0'])
    p = ks[i - 1][1] if i else d
    dur = d.get('move', .5); k = smooth((t - kt) / dur)
    for key, df in (('x', 540), ('y', G), ('scale', 1.0)):
        st[key] = lerp(p.get(key, df), d.get(key, df), k)
    st['moving'] = i and abs(p.get('x', 540) - d.get('x', 540)) > 30 and t - kt < dur
    r = i
    while r and ks[r - 1][1].get('roam') == d.get('roam'): r -= 1
    st['roam_t'] = t - max(ks[r][0], S['t0'])     # 行が変わっても動きを途切れさせない
    if d.get('roam', 'none') != 'none':
        rx, ry, face, rs = roam(d['roam'], st['roam_t'], st['x'], st['y'], d.get('speed', 1)); e = 1 if r == 0 else smooth(st['roam_t'] / .4)
        st['x'] = lerp(st['x'], rx, e); st['y'] = lerp(st['y'], ry, e); st['scale'] *= rs
        if face: st['flip'] = face < 0
    pose_t = kt
    while i and ks[i - 1][1].get('pose', 'sit') == d.get('pose', 'sit'): i -= 1; pose_t = ks[i][0]
    st['pose_t'] = t - max(pose_t, S['t0']); st['posed'] = i > 0
    return st


def draw_cat(c, S, d, t, heads):
    cid = d['id']; st = cat_state(S, cid, t); lt = t - S['t0']; x, y, sc = st['x'], st['y'], st['scale']
    k = back(lt / .5); en = d.get('enter', 'none')
    if en == 'left': x -= (1 - smooth(lt / .55)) * 900
    if en == 'right': x += (1 - smooth(lt / .55)) * 900
    if en == 'up': y += (1 - k) * 900
    if en == 'down': y -= (1 - smooth(lt / .4) ** 2) * 1500
    if en == 'pop': sc *= max(.01, k)
    talk = 0
    for a, b, who, env in S.get('talk', []):
        if who == cid and a <= t < b: talk = float(env[min(len(env) - 1, int((t - a) * FPS))])
    act = st.get('action', 'none'); rot = 0; sx = sy = 1
    if act == 'bounce': q = abs(math.sin(t * 7)); y -= q * 60; sy = 1 + .05 * q - .06 * (q < .2); sx = 2 - sy
    if act == 'shake': x += math.sin(t * 44) * 11
    if act == 'tremble': x += math.sin(t * 62) * 4
    if act == 'sway': rot = math.sin(t * 3.4) * 5
    if act == 'nod': y += abs(math.sin(t * 6)) * 14
    if act == 'float': y -= 40 + math.sin(t * 2.2) * 34
    if act == 'spin': sx = math.cos(st['since'] * 8) or .01
    if st['posed'] and st['pose_t'] < .5:       # ポーズが変わる瞬間のぷるん
        q = math.exp(-st['pose_t'] * 9) * math.cos(st['pose_t'] * 24) * .16; sy *= 1 - q; sx *= 1 + q
    fl = -1 if st.get('flip') else 1
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc * sx * fl, sc * sy)
    hx, hy = cat.draw(c, st['pose_t'] if st.get('pose') == 'peek' else t, st.get('coat', 'chatora'), st.get('pose', 'sit'), st.get('expr', 'normal'), talk,
                      st.get('look', (math.sin(t * .8) * .4, 0)), seed=sum(map(ord, cid)) % 7, speed=st.get('speed', 1))
    c.restore(); heads[cid] = (x + hx * sc * fl, y + hy * sc)


def draw_prop(c, S, d, t):
    lt_ = S['line_t']; at = d.get('at_line'); t0 = lt_[min(at, len(lt_) - 1)] if at is not None else S['t0'] - 1
    un = d.get('until_line')
    if t < t0 or (un is not None and un < len(lt_) and t >= lt_[un]): return
    a_at = d.get('anim_line'); at0 = lt_[min(a_at, len(lt_) - 1)] if a_at is not None else max(t0, S['t0']); q = t - at0
    x, y, s, r = d.get('x', 540), d.get('y', G), d.get('scale', 1.), d.get('rot', 0); an = d.get('anim', 'none')
    if at is not None and an in ('none', 'bounce', 'shake', 'float'): s *= max(.01, back((t - t0) / .35))
    if q >= 0:
        if an == 'bounce': y -= abs(math.sin(q * 6)) * 50
        if an == 'fall': y += 1500 * q * q; r += q * 260; x += d.get('dx', 160) * q
        if an == 'roll': x += d.get('dx', 700) * smooth(q / 1.6); r += d.get('dx', 700) * smooth(q / 1.6) * .75
        if an == 'slide_l': x -= (1 - smooth(q / .5)) * 1000
        if an == 'slide_r': x += (1 - smooth(q / .5)) * 1000
        if an == 'drop': y -= (1 - min(1, q / .35) ** 2) * 1300
        if an == 'float': y -= math.sin(q * 2.4) * 24
        if an == 'pet': x += math.sin(q * 4.2) * 46; r += math.sin(q * 4.2) * 5
        if an == 'pop': s *= max(.01, back(q / .35))
        if an == 'shake': r += math.sin(q * 40) * 5
    elif an in ('slide_l', 'slide_r', 'drop', 'pop'): return
    c.save(); c.translate(x, y)
    if an == 'roll': c.translate(0, -72 * s); c.rotate(r); c.translate(0, 72 * s)
    else: c.rotate(r)
    c.scale(s * (-1 if d.get('flip') else 1), s); world.prop(c, d['type'], t, font(), d.get('text')); c.restore()


def draw_scene(c, S, t):
    sc = S['sc']; lt = t - S['t0']; D = S['t1'] - S['t0']; k = lt / D
    z, px, py = 1., 0., 0.; cam = sc.get('camera', 'zoom_in')
    if cam == 'zoom_in': z = 1 + .09 * k
    if cam == 'zoom_out': z = 1.09 - .09 * k
    if cam in ('pan_l', 'pan_r'): z = 1.08; px = (k - .5) * 70 * (1 if cam == 'pan_l' else -1)
    fx_, fy_ = 540, 1150
    for i, (kt, kind, who) in enumerate(S['cams']):
        if t < kt: continue
        q = t - kt
        if kind == 'punch': z *= 1 + .13 * math.exp(-q * 5)
        if kind == 'shake' and q < .6: a = 26 * (1 - q / .6); px += math.sin(q * 70) * a; py += math.cos(q * 83) * a
        if kind in ('close', 'wide'):
            nxt = next((x[0] for x in S['cams'][i + 1:] if x[1] in ('close', 'wide')), 1e9)
            if kind == 'close' and S['keys']:
                e = smooth(q / .25) * (1 - smooth((t - nxt) / .25)); st = cat_state(S, who or next(iter(S['keys'])), t)
                z *= 1 + .38 * e; fx_ = lerp(540, st['x'], e); fy_ = lerp(1150, st['y'] - 330 * st['scale'], e)
    c.save(); c.translate(540 + px, lerp(1150, 1080, min(1, max(0, (z - 1.1) / .3))) + py); c.scale(z, z); c.translate(-fx_, -fy_)
    off = lt * sc.get('scroll', 0); bg = sc.get('bg', 'pop_yellow'); world.background(c, bg, t, o=off, st=sc.get('style'))
    heads = {}; pr = sc.get('props', [])
    for d in pr:
        if d.get('layer', 'front') == 'back': draw_prop(c, S, d, t)
    for d in sc.get('cats', []): draw_cat(c, S, d, t, heads)
    for d in pr:
        if d.get('layer', 'front') != 'back': draw_prop(c, S, d, t)
    if bg in world.pl.FRONT: world.pl.FRONT[bg](c, t, off)
    if sc.get('air'): world.pl.air(c, sc['air'], t, off)
    for kt, kind, on in S['fx']:
        life = {'dust': .8, 'exclaim': 1.6, 'question': 2.2, 'angry': 2.2, 'focus': 1.0, 'confetti': 4}.get(kind, 3.4)
        life = min([life] + [k2 - kt for k2, _, o2 in S['fx'] if k2 > kt and o2 == on])   # 次のエフェクトが出たら消す
        if kt <= t < kt + life:
            x, y = heads.get(on, (540, 1000)); world.fx(c, kind, t - kt, x, y, font())
    c.restore()
    return heads, z


def text_rows(c, R, cy, size, base, hl, stroke, sw, scale=1.):
    f = skia.Font(font(), size); lh = size * 1.28; m = max(sum(f.measureText(ch) for ch, _ in r) for r in R)
    c.save(); c.translate(540, cy); c.scale(scale, scale)
    if m > 960: c.scale(960 / m, 960 / m)
    for i, r in enumerate(R):
        w = sum(f.measureText(ch) for ch, _ in r); y = (i - (len(R) - 1) / 2) * lh + size * .36
        for ps in ((stroke, sw), None):
            x = -w / 2
            for ch, h in r:
                if ps: c.drawString(ch, x, y, f, line(*ps))
                else: c.drawString(ch, x, y, f, fill(hl if h else base))
                x += f.measureText(ch)
    c.restore(); return m


def frame(c, tl, t):
    i = max(j for j, S in enumerate(tl['scenes']) if S['t0'] <= t + 1e-6); S = tl['scenes'][i]
    c.clear(C('#ffffff')); heads, z = draw_scene(c, S, t)
    q = (t - S['t0']) / .32
    if i and q < 1:                      # 場面転換(前の場面を残して切り替え)
        P = tl['scenes'][i - 1]; e = smooth(q); m = i % 3; c.save()
        if m == 0: p = skia.Path(); p.addCircle(540, 1100, 1400 * e); c.clipPath(p, skia.ClipOp.kDifference, True)
        elif m == 1: c.clipRect(skia.Rect.MakeLTRB(0, 0, W * (1 - e), H))
        else: c.clipRect(skia.Rect.MakeLTRB(0, 0, W, H * (1 - e)))
        draw_scene(c, P, P['t1'] - 1e-3); c.restore()
        if m == 0: c.drawCircle(540, 1100, 1400 * e, line('#ffffff', 26))
        elif m == 1: c.drawRect(skia.Rect.MakeLTRB(W * (1 - e) - 13, 0, W * (1 - e) + 13, H), fill('#ffffff'))
        else: c.drawRect(skia.Rect.MakeLTRB(0, H * (1 - e) - 13, W, H * (1 - e) + 13), fill('#ffffff'))
    if tl['title']:                      # 上のタイトル帯
        f = skia.Font(font(), 50); w = f.measureText(tl['title']); k = min(1, 900 / w)
        c.save(); c.translate(540, 232); c.scale(k, k); p = rrect(-w / 2 - 42, -46, w + 84, 92, 46)
        c.drawPath(p, fill('#ff7d92')); c.drawPath(p, line('#ffffff', 7)); c.drawString(tl['title'], -w / 2, 18, f, fill('#ffffff')); c.restore()
    for l in tl['lines']:
        if not l['t0'] <= t < l['t1']: continue
        pop = .86 + .14 * back((t - l['t0']) / .18)
        if l['who']:                     # 猫のせりふは吹き出し
            n = len(l['rows']); f = skia.Font(font(), 80); m = min(960, max(sum(f.measureText(ch) for ch, _ in r) for r in l['rows']))
            h = 104 * n + 64; hx = max(200, min(880, 540 + (heads.get(l['who'], (540, 0))[0] - 540) * z)); cy = 420 if n < 3 else 480; b = cy + h / 2; w2 = max(m / 2 + 56, 150)
            hx = max(540 - w2 + 70, min(540 + w2 - 70, hx))
            p = skia.Op(rrect(540 - w2, cy - h / 2, 2 * w2, h, 56), path(('M', hx - 34, b - 6), ('L', hx + 34, b - 6), ('L', hx + (12 if hx > 540 else -12), b + 58)), skia.PathOp.kUnion_PathOp)
            c.save(); c.translate(540, cy); c.scale(pop, pop); c.translate(-540, -cy); c.drawPath(p, fill('#ffffff')); c.drawPath(p, line('#4b342c', 9)); c.restore()
            text_rows(c, l['rows'], cy, 80, '#4b342c', '#ef4d6a', '#ffffff', 0.01, pop)
        else:
            text_rows(c, l['rows'], 420 if len(l['rows']) < 3 else 470, 86, '#ffffff', '#ffe14d', '#43302a', 26, pop)


_TL = None
def _chunk(a):
    n0, n1, out = a; s = skia.Surface(W, H); c = s.getCanvas()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264',
                          '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-threads', '1', out], stdin=subprocess.PIPE)
    for n in range(n0, n1):
        c.save(); frame(c, _TL, n / FPS); c.restore(); p.stdin.write(s.toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
    p.stdin.close()
    if p.wait(): raise RuntimeError('ffmpeg に失敗しました')
    return out


def render(s, outdir):
    global _TL
    set_lang(s); err = validate(s)
    if err: raise SystemExit('台本の間違い:\n- ' + '\n- '.join(err))
    os.makedirs(outdir, exist_ok=True); tl, voice, fxs = plan(s); _TL = tl
    if not 12 <= tl['dur'] <= 58: raise SystemExit(f'長さが {tl["dur"]:.1f}秒 です。12〜58秒(おすすめ25〜45秒)に直してください')
    wav = f'{outdir}/audio.wav'; mix(s, tl, voice, fxs, wav)
    N = round(tl['dur'] * FPS); k = os.cpu_count() or 2; step = math.ceil(N / k)
    jobs = [(a, min(N, a + step), f'{outdir}/p{j}.mp4') for j, a in enumerate(range(0, N, step))]
    import multiprocessing as mp
    with ProcessPoolExecutor(k, mp_context=mp.get_context('fork')) as ex: parts = list(ex.map(_chunk, jobs))
    with open(f'{outdir}/list.txt', 'w') as f: f.writelines(f"file '{os.path.basename(p)}'\n" for p in parts)
    mp4 = f'{outdir}/{s["slug"]}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-i', f'{outdir}/list.txt', '-i', wav, '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
                    '-ar', '48000', '-ac', '2', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', mp4], check=True)
    for p in parts + [wav, f'{outdir}/list.txt']: os.remove(p)
    sheet(tl, f'{outdir}/check.jpg')
    tags = s.get('hashtags', ['#cat', '#cats', '#shorts'] if LANG == 'en' else ['#猫', '#ねこ', '#shorts'])
    if LANG == 'en':
        credit = 'Voice: Kokoro TTS (AI)\nArt, animation and music are original and program-generated (made with AI).'
    else:
        used = sorted({audio.VOICES[l['v']]['credit'] for l in tl['lines']})
        credit = '音声: ' + '、'.join('VOICEVOX:' + u for u in used) + '\nイラスト・動画・音楽: プログラムで自動生成したオリジナルです(制作にAIを使用)'
    desc = s['description'].strip() + '\n\n' + ' '.join(tags) + '\n\n' + credit
    json.dump(dict(slug=s['slug'], title=s['title'], description=desc, hashtags=tags, seconds=round(tl['dur'], 1), file=mp4), open(f'{outdir}/meta.json', 'w'), ensure_ascii=False, indent=1)
    return mp4, tl


def sheet(tl, out, cols=5):
    """目で確認するための一覧画像"""
    ts = []
    for l in tl['lines']: ts.append(min(l['t0'] + .45, (l['t0'] + l['t1']) / 2))
    if len(ts) > 20: ts = [ts[round(i * (len(ts) - 1) / 19)] for i in range(20)]
    r = math.ceil(len(ts) / cols); s = skia.Surface(cols * 360, r * 640); c = s.getCanvas()
    for i, t in enumerate(ts):
        c.save(); c.translate(i % cols * 360, i // cols * 640); c.clipRect(skia.Rect.MakeWH(360, 640)); c.scale(1 / 3, 1 / 3); 
        g = skia.Surface(W, H); frame(g.getCanvas(), tl, t); c.drawImage(g.makeImageSnapshot(), 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)); c.restore()
    s.makeImageSnapshot().save(out, skia.kJPEG)
