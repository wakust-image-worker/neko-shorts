#!/usr/bin/env python3
"""使い方:
  python3 make.py check  scripts/xxx.json ...   台本の間違いと、ナレーションの読み方を確認
  python3 make.py render scripts/xxx.json ...   動画を作る → out/<slug>/
"""
import glob, json, os, sys
from neko import render, audio

def places(s): return [sc.get('bg', 'pop_yellow') for sc in s['scenes']]


def variety(f, s):
    """同じ景色の使い回しを防ぐ。1日分ほど前まで(直近6本)と比べる"""
    e = []; me = places(s); real = [b for b in me if not b.startswith('pop_')]
    old = [json.load(open(g, encoding='utf-8')) for g in sorted(glob.glob('scripts/2*.json')) if os.path.basename(g) != os.path.basename(f)]
    old = [o for o in old if o['slug'][:8] <= s['slug'][:8]][-6:]
    if len(me) - len(real) > 1: e.append('pop_ の無地背景は1本に1場面まで')
    if len(set(real)) < min(3, len(real)): e.append('場所は1本に3種類以上使う')
    for b in sorted(set(real)):
        n = sum(b in places(o) for o in old)
        if n >= 2: e.append(f'{b} は直近6本のうち{n}本で使用済み。別の場所にする')
    if any(render.style_of(o) % 8 == render.style_of(s) % 8 for o in old[-3:]): e.append(f'部屋の模様(style {render.style_of(s) % 8})が直近3本と同じ。"style" に別の番号を書く')
    if not any(d.get('roam') or sc.get('scroll') or d.get('pose') in ('run', 'jump', 'dance', 'roll', 'swat', 'pounce', 'climb', 'hang', 'tub', 'shakeoff', 'hide')
               for sc in s['scenes'] for d in sc.get('cats', []) + [x for l in sc['lines'] for x in (l.get('set') or {}).values()]): e.append('大きな動き(走る・跳ぶ・転がる など)が1つもない')
    return e


cmd, files = (sys.argv[1], sys.argv[2:]) if len(sys.argv) > 2 else sys.exit(__doc__)
bad = False
for f in files:
    s = json.load(open(f, encoding='utf-8'))
    render.set_lang(s)
    if cmd == 'check':
        err = render.validate(s) + (variety(f, s) if s['slug'][:8] >= '20261228' and s['slug'][:1] == '2' else []); bad |= bool(err); print(f'== {f}:', 'OK' if not err else '\n- ' + '\n- '.join(err))
        for sc in s['scenes']:
            for l in sc['lines']:
                if l.get('text'): print('  ', render.plain(l['text']), *(['→', audio.reading(l.get('yomi') or render.plain(l['text']))] if render.LANG == 'ja' else []))
    elif cmd == 'render':
        mp4, tl = render.render(s, f'out/{s["slug"]}'); print(f'{mp4}  {tl["dur"]:.1f}秒')
    else: sys.exit(__doc__)
sys.exit(bad)
