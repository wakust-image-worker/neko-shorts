"""ナレーション(VOICEVOX)・BGM・効果音。BGMと効果音は全て計算で作るオリジナル。"""
import glob, os, random
import numpy as np
from scipy.signal import lfilter, butter, resample_poly

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# 声: 規約上、概要欄に「VOICEVOX:名前」の表記が必要(自動で入る)
VOICES = {
    'narrator': dict(id=8, credit='春日部つむぎ', speed=1.16, pitch=0.0, into=1.25),
    'cat': dict(id=3, credit='ずんだもん', speed=1.10, pitch=0.03, into=1.35),
    'cat2': dict(id=6, credit='四国めたん', speed=1.10, pitch=0.0, into=1.25),
    'soft': dict(id=0, credit='四国めたん', speed=1.05, pitch=0.0, into=1.15),
}
LANG = 'ja'
# 英語の声: Kokoro (Apache-2.0)。shift は猫らしく高くする割合
VOICES_EN = {
    'narrator': dict(id='af_heart', speed=1.12, shift=1.0),
    'cat': dict(id='am_puck', speed=1.0, shift=1.22),
    'cat2': dict(id='af_bella', speed=1.0, shift=1.16),
    'soft': dict(id='af_sarah', speed=1.08, shift=1.0),
}
_S = None
_K = None


def speak_en(text, voice):
    global _K
    if _K is None:
        from kokoro_onnx import Kokoro
        _K = Kokoro(f'{ROOT}/vendor/kokoro/model.onnx', f'{ROOT}/vendor/kokoro/voices.bin')
    v = VOICES_EN[voice]
    x, sr = _K.create(text, voice=v['id'], speed=v['speed'] / v['shift'], lang='en-us')
    x = resample_poly(x, 200, int(round(100 * v['shift'])))   # 24kHz → 48kHz(shift分だけ高く)
    loud = np.flatnonzero(np.abs(x) > .01)                     # 前後の無音を詰める
    if len(loud): x = x[max(0, loud[0] - 1500):loud[-1] + 3500]
    return x.astype(np.float32) / max(1e-6, np.sqrt(np.mean(x ** 2))) * .13



def synth():
    global _S
    if _S is None:
        from voicevox_core.blocking import Onnxruntime, OpenJtalk, Synthesizer, VoiceModelFile
        ort = Onnxruntime.load_once(filename=glob.glob(f'{ROOT}/vendor/ort/lib/libvoicevox_onnxruntime.so.*')[0])
        _S = Synthesizer(ort, OpenJtalk(f'{ROOT}/vendor/dic'))
        with VoiceModelFile.open(f'{ROOT}/vendor/0.vvm') as m:
            _S.load_voice_model(m)
    return _S


def query(text, voice):
    text = text.translate(str.maketrans('', '', '「」『』*'))
    v = VOICES[voice]; q = synth().create_audio_query(text, v['id'])
    q.speed_scale = v['speed']; q.pitch_scale = v['pitch']; q.intonation_scale = v['into']
    q.pre_phoneme_length = .05; q.post_phoneme_length = .08; q.output_stereo = False
    return q


def speak(text, voice):
    if LANG == 'en': return speak_en(text, voice)
    wav = synth().synthesis(query(text, voice), VOICES[voice]['id'])
    i = wav.index(b'data') + 8
    x = np.frombuffer(wav[i:], dtype='<i2').astype(np.float32) / 32768
    x = resample_poly(x, 2, 1)      # 24kHz → 48kHz
    return x / max(1e-6, np.sqrt(np.mean(x ** 2))) * .13


def reading(text, voice='narrator'):
    return query(text, voice).kana


# ---- 音作り ----
def _t(d): return np.arange(int(d * SR)) / SR
def _hz(n): return 440 * 2 ** ((n - 69) / 12)

def marimba(n, d=.5):
    t = _t(d); f = _hz(n)
    return (np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + .35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 22)) * np.minimum(1, t * 600)

def pluck(n, d=.7):
    t = _t(d); f = _hz(n)
    return sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (3 + 2.2 * k)) / k for k in range(1, 6)) * .6 * np.minimum(1, t * 400)

def pad(n, d):
    t = _t(d); f = _hz(n); e = np.minimum(1, t * 3) * np.minimum(1, (d - t) * 3)
    return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.004 * t) + .2 * np.sin(4 * np.pi * f * t)) * e * .4

def bass(n, d=.4):
    t = _t(d); f = _hz(n); return (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 4) * np.minimum(1, t * 200)

def kick():
    t = _t(.25); return np.sin(2 * np.pi * (48 * t + 9 * (1 - np.exp(-t * 28)))) * np.exp(-t * 15)

_rng = np.random.default_rng(3)
def noise(d, lo, hi, decay):
    t = _t(d); b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, _rng.standard_normal(len(t))) * np.exp(-t * decay) * np.minimum(1, t * 900)

def add(buf, x, at, g=1.):
    i = int(at * SR)
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), len(buf) - i)
    if n > 0: buf[i:i + n] += x[:n] * g


MOODS = {  # bpm, 進行(ルート,メジャー?), 楽器
    'cheerful': (124, [(0, 1), (7, 1), (9, 0), (5, 1)], marimba, True),
    'lofi': (84, [(5, 1), (4, 0), (2, 0), (0, 1)], pluck, True),
    'gentle': (92, [(0, 1), (9, 0), (5, 1), (7, 1)], pluck, False),
    'mystery': (104, [(9, 0), (5, 1), (2, 0), (4, 1)], marimba, True),
    'chase': (150, [(0, 1), (0, 1), (5, 1), (7, 1)], marimba, True),
}

def bgm(mood, dur, seed):
    bpm, prog, ins, drums = MOODS.get(mood, MOODS['cheerful'])
    rnd = random.Random(seed); bpm *= rnd.uniform(.96, 1.05); key = rnd.choice([58, 60, 62, 63, 65]); prog = prog[:] 
    if rnd.random() < .5: prog = prog[2:] + prog[:2]
    buf = np.zeros(int(dur * SR) + SR); b = 60 / bpm; bar = 4 * b
    k, sh, cl = kick(), noise(.06, 6000, 12000, 60), noise(.16, 1200, 5000, 28)
    motif = [[rnd.choice([0, 1, 2, 3, 4, None]) for _ in range(8)] for _ in range(2)]
    for m in motif: m[0] = 0
    nb = int(dur / bar) + 1
    for j in range(nb):
        root, maj = prog[j % 4]; ch = [0, 4 if maj else 3, 7, 12, 16 if maj else 15]; t0 = j * bar
        for n in ch[:3]:
            for q in ((1, 3) if drums else (0, 2)): add(buf, pluck(key + root % 12 + n, .5), t0 + q * b, .10)
            if mood in ('lofi', 'gentle'): add(buf, pad(key - 12 + root + n, bar), t0, .09)
        for q in (0, 1.5, 2, 3): add(buf, bass(key - 24 + root % 12), t0 + q * b, .34)
        for i, d in enumerate(motif[j % 2] if j % 4 != 3 else motif[0][::-1]):
            if d is not None: add(buf, ins(key + 12 + root % 12 + ch[d]), t0 + i * b / 2, .22 if i % 2 == 0 else .16)
        if drums:
            for q in (0, 2): add(buf, k, t0 + q * b, .42)
            for q in (1, 3): add(buf, cl, t0 + q * b, .22)
            for q in range(8): add(buf, sh, t0 + q * b / 2, .10)
    buf = buf[:int(dur * SR)]; n = int(1.0 * SR); buf[-n:] *= np.linspace(1, 0, n)
    return buf / max(1e-6, np.sqrt(np.mean(buf ** 2)))


def sfx(kind):
    if kind == 'pop': t = _t(.12); return np.sin(2 * np.pi * (380 * t + 2600 * t ** 2)) * np.exp(-t * 28) * .8
    if kind == 'boing': t = _t(.55); return np.sin(2 * np.pi * (190 * t + 9 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4) + 160 * t ** 2)) * np.exp(-t * 6) * .7
    if kind == 'whoosh': t = _t(.38); return noise(.38, 500, 4500, 0) * np.sin(np.pi * t / .38) ** 2 * 1.0
    if kind == 'chime': return sum(np.concatenate([np.zeros(int(i * .07 * SR)), marimba(84 + n, .9 - i * .07)]) for i, n in enumerate((0, 4, 7, 12))) * .4
    if kind == 'thud': t = _t(.35); return np.sin(2 * np.pi * (70 * t + 6 * (1 - np.exp(-t * 30)))) * np.exp(-t * 11) * 1.1 + noise(.35, 200, 1500, 24) * .6
    if kind == 'crash': return sum(np.concatenate([np.zeros(int(i * .035 * SR)), marimba(94 + (i * 7) % 13, .8 - i * .035)]) for i in range(9)) * .28 + np.pad(noise(.4, 2500, 11000, 11), (0, int(.8 * SR) - int(.4 * SR)))
    if kind == 'dun': return sum(np.pad(pluck(n, 1.1), (0, 0)) for n in (36, 43, 48, 51)) * .45
    if kind == 'drumroll': x = np.zeros(int(1.3 * SR)); [add(x, noise(.07, 300, 4000, 45), i * .045, .3 + i * .02) for i in range(27)]; return x
    if kind == 'purr': t = _t(1.8); return noise(1.8, 60, 420, 0) * (.5 + .5 * np.sin(2 * np.pi * 25 * t)) * np.sin(np.pi * t / 1.8) * 1.6
    if kind in ('meow', 'mew', 'meow_low'):   # 声帯音+動くフォルマントで作る鳴き声
        d, f0 = {'meow': (.62, 560), 'mew': (.32, 800), 'meow_low': (.8, 380)}[kind]; t = _t(d); u = t / d
        f = f0 * (1 + .32 * np.sin(np.pi * u ** .7) - .22 * u + .012 * np.sin(2 * np.pi * 7 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
        form = 900 + 1500 * np.sin(np.pi * np.clip(u * 1.1, 0, 1)); x = 0
        for h in range(1, 13):
            g = np.exp(-((h * f - form) / 750) ** 2) + .35 * np.exp(-((h * f - 3300) / 700) ** 2) + (.25 if h == 1 else 0); x = x + np.sin(ph * h) * g
        return x * np.minimum(1, t * 22) * np.minimum(1, (d - t) * 9) * .42
    if kind == 'splash': t = _t(.7); return noise(.7, 700, 7000, 5) * 1.1 + sum(np.concatenate([np.zeros(int(q * SR)), np.sin(2 * np.pi * (500 * _t(.12) + 2400 * _t(.12) ** 2)) * np.exp(-_t(.12) * 26), np.zeros(int(SR * .7) + 9)])[:len(t)] for q in (.12, .27, .41)) * .4
    if kind == 'patter': x = np.zeros(int(1.1 * SR)); [add(x, noise(.05, 250, 1800, 55), i * .085, .9 if i % 2 else .6) for i in range(12)]; return x
    if kind == 'bubble': x = np.zeros(int(.8 * SR)); [add(x, np.sin(2 * np.pi * ((420 + 90 * i) * _t(.1) + 1500 * _t(.1) ** 2)) * np.exp(-_t(.1) * 30), i * .12, .6) for i in range(5)]; return x
    if kind == 'bird': x = np.zeros(int(.8 * SR)); [add(x, np.sin(2 * np.pi * (2600 * _t(.13) + 5 * np.sin(2 * np.pi * 14 * _t(.13)))) * np.sin(np.pi * _t(.13) / .13), i * .2, .3) for i in range(3)]; return x
    if kind == 'wind': t = _t(1.6); return noise(1.6, 200, 1400, 0) * np.sin(np.pi * t / 1.6) ** 2 * 1.1
    if kind == 'creak': t = _t(.8); return np.sign(np.sin(2 * np.pi * (70 * t + 45 * t ** 2))) * noise(.8, 300, 1700, 1) * np.sin(np.pi * t / .8) * 1.4
    return np.zeros(10)


SFX = ['pop', 'boing', 'whoosh', 'chime', 'thud', 'crash', 'dun', 'drumroll', 'purr', 'meow', 'mew', 'meow_low', 'splash', 'patter', 'bubble', 'bird', 'wind', 'creak']
