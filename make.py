#!/usr/bin/env python3
"""使い方:
  python3 make.py check  scripts/xxx.json ...   台本の間違いと、ナレーションの読み方を確認
  python3 make.py render scripts/xxx.json ...   動画を作る → out/<slug>/
"""
import json, sys
from neko import render, audio

cmd, files = (sys.argv[1], sys.argv[2:]) if len(sys.argv) > 2 else sys.exit(__doc__)
bad = False
for f in files:
    s = json.load(open(f, encoding='utf-8'))
    render.set_lang(s)
    if cmd == 'check':
        err = render.validate(s); bad |= bool(err); print(f'== {f}:', 'OK' if not err else '\n- ' + '\n- '.join(err))
        for sc in s['scenes']:
            for l in sc['lines']:
                if l.get('text'): print('  ', render.plain(l['text']), *(['→', audio.reading(l.get('yomi') or render.plain(l['text']))] if render.LANG == 'ja' else []))
    elif cmd == 'render':
        mp4, tl = render.render(s, f'out/{s["slug"]}'); print(f'{mp4}  {tl["dur"]:.1f}秒')
    else: sys.exit(__doc__)
sys.exit(bad)
