"""Score, sound design and mix for "How Costco Built Its Unusual Business Model"
→ out/mix.wav (48 kHz stereo), plus stems.
Reads the same timeline as the picture: scenes/film.json (dur, cues, sound events) and audio/vo/.

    $LIB/.venv/bin/python audio/mix.py

Score: 104 BPM, a 4-bar F–Gm–Bb–C loop (I–vi–IV–V in F). Small rhythmic ensemble:
fingered bass, claves and woodblock, a light kit that grows by section, low-brass
stabs on the money numbers, a glockenspiel glint on the flywheel ring, and a warm
low-brass resolution under the pull-back. No piano, no string pad. Two near-
silences gate everything: before the 92.3% renewal number (sil1) and before the
stamp (sil2). Music sits ~8.5 dB under the voice.
"""
import json, os, sys
import numpy as np, soundfile as sf, soxr
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE)
LIB = os.environ.get('LIB') or os.path.abspath(os.path.join(PROJ, '../..'))
sys.path.insert(0, LIB)
from core.audio import sampler as S
from core.audio.sfx import SR, add, compress, noise, bp, lp, hp, t_, env_exp, norm, whoosh, thump, clack, brown

S.seed(11)
rng = np.random.default_rng(7)
scene = json.load(open(os.path.join(PROJ, 'scenes', 'film.json')))
DUR = scene['dur']; EV = scene['ev']; C = scene['cues']
N = int((DUR + 1) * SR)
music = np.zeros((N, 2), np.float32); fx = np.zeros((N, 2), np.float32); amb = np.zeros((N, 2), np.float32); vo = np.zeros((N, 2), np.float32)

# ── clocks
BPM = C['bpm']; B = 60.0 / BPM; BAR = 4 * B                      # beat & bar in s
SIL = [tuple(C['sil1']), tuple(C['sil2'])]
def silent(t, pad=.0): return any(a - pad <= t < b for a, b in SIL)
def in_sil(t, pad=0): return any(a - pad <= t < b + pad for a, b in SIL)
S1 = C['beats']['S1']; S2 = C['beats']['S2']; S3 = C['beats']['S3']
S4 = C['beats']['S4']; S5 = C['beats']['S5']; S6 = C['beats']['S6']
PULL = C['pullback']; OUT = C['out']; RING = C['ring']; STAMP = C['stamp']

# ── note / hit helpers (gate into the silences, like the demo)
ev = []
def note(t, inst, p, d, v, pan=0, **k):
    if t < 0 or t >= DUR: return
    for a, b in SIL:
        if t < a < t + d: d = max(.05, a - t - .03)
        if a <= t < b: return
    ev.append(dict(t=t, inst=inst, pitch=p, dur=d, vel=v, pan=pan, **k))
def hit(t, inst, var, v, gain=1.0, pan=0):
    if in_sil(t) or t < 0 or t >= DUR: return
    x = S.hit(inst, var, v); add(music, x, t, gain, pan)

# ── the loop: 4 bars, roots + chords (I–vi–IV–V in F major)
LOOP = [  # (bass root, chord name, chord tones)
    ('F2',  'F',  ['F3', 'A3', 'C3']),
    ('G1',  'Gm', ['G2', 'Bb2', 'D3']),
    ('Bb1', 'Bb', ['Bb2', 'D3', 'F3']),
    ('C2',  'C',  ['C3', 'E3', 'G3']),
]
def chord_at(t): return LOOP[int(t // BAR) % 4]

# ================================================================= score
# --- bass: sparse quarters in the paradox, eighth-note 8th feel from the
#     architecture on, held roots under the verdict, whole notes under the pull-back
FIG = [0, 0, 3, 0, 0, -2, 0, 3]          # semitone walk over the root (8ths)
nb = int(np.ceil(DUR / BAR))
for i in range(nb):
    root, ch, _ = LOOP[i % 4]
    t0 = i * BAR
    if t0 >= OUT: continue
    if t0 < S2:
        # paradox: open quarter notes, low energy
        for q in (0, 2):
            t = t0 + q * B
            if in_sil(t): continue
            note(t, 'electric_bass', S.midi(root) + (0 if q == 0 else 7), .5, .5 if q == 0 else .42, 0)
    elif t0 < S3:
        # origin: quarter on 1&3 + a rising 3rd on 2
        for q in (0, 2, 4, 6):
            t = t0 + q * B / 2
            if in_sil(t): continue
            iv = FIG[q]
            note(t, 'electric_bass', S.midi(root) + iv, .34, .55 - .05 * q / 6, 0)
    elif t0 < S6:
        # architecture / decisions / flywheel: steady eighth feel
        for q in range(8):
            t = t0 + q * B / 2
            if in_sil(t): continue
            v = (.6 if q % 2 == 0 else .46)
            if S5 <= t0: v *= .8          # under the flywheel, let the picture breathe
            note(t, 'electric_bass', S.midi(root) + FIG[q], .3, v, 0)
    else:
        # verdict: held root, low toms
        note(t0, 'electric_bass', root, 2.0, .6, 0)
        if t0 < STAMP: hit(t0 + B, 'toms', 'low_mallet', .45, .7, -.2)
# held roots under the pull-back
for dt, p in ((0, 'F1'), (2.0, 'F1'), (4.0, 'C2'), (6.0, 'C2'), (8.0, 'F2')):
    note(PULL + dt, 'contrabass', p, 3.0, .5, 0, attack=.3)

# --- wooden percussion: claves offbeats (from the origin on), shaker ride in the build
for i in range(nb):
    t0 = i * BAR
    if t0 < S2 or t0 >= OUT: continue
    for q in (1, 3, 5, 7):              # the 'and' of each beat
        t = t0 + q * B / 2
        if in_sil(t): continue
        v = .34 if t < S3 else .4
        hit(t, 'claves', None, v, .3, .25)
    if S5 <= t0 < PULL:                 # a soft ride under the flywheel
        for q in range(0, 8, 2):
            t = t0 + q * B / 2
            if not in_sil(t): hit(t, 'shaker', 'down' if q % 4 else 'up', .18, .35, .3)

# --- kit: a light groove that grows, section by section
for i in range(nb):
    t0 = i * BAR
    if t0 < S3 or t0 >= OUT: continue
    full = t0 >= S4
    for s in range(16):
        t = t0 + s * B / 4
        if in_sil(t): continue
        if full:
            if s in (0, 8, 10): hit(t, 'drum_kit', 'kick_drum_left', .6, .85)
            if s in (4, 12): hit(t, 'drum_kit', 'snare_1', .4, .45, -.05)
            if s % 2 == 0: hit(t, 'hihat', 'closed', .3 if s % 4 == 0 else .2, .28, .35)
        else:
            if s in (0, 8): hit(t, 'drum_kit', 'kick_drum_left', .5, .7)
            if s in (4, 12) and t >= S3 + 40: hit(t, 'drum_kit', 'snare_1', .3, .35, -.05)
            if s % 2 == 0: hit(t, 'hihat', 'closed', .26 if s % 4 == 0 else .18, .25, .35)
# the build into sil1: a snare+shaker roll that dies into the hush
for k in range(20): hit(C['sil1'][0] - .9 + k * .045, 'snare_2', .18 + k * .02, .5, -.1)
for k in range(24): hit(C['sil1'][0] - 1.1 + k * .04, 'shaker', 'down' if k % 2 else 'up', .2 + k * .02, .45, .4)

# --- low brass stabs on the money numbers (picture's own 'num' events)
EVT = lambda ty: [e for e in EV if e['type'] == ty]
def stab(t, v=.6):
    root, ch, tones = chord_at(t)
    for j, p in enumerate(tones):
        note(t + j * .008, 'trombone_stac', p, .3, v, -.25 + .28 * j)
    note(t, 'tuba_stac', root, .32, v * .9)
for e in EVT('num'):
    stab(e['t'], .7 if e.get('v', 0) >= .8 else .5)
# the flywheel ring draws: a bright gliss of glockenspiel over one bar
for k, p in enumerate(['F4', 'A4', 'C5', 'F5']):
    note(RING + .3 + k * .5, 'glockenspiel', p, 1.4, .28 - .03 * k, (-.25, .25)[k % 2])
note(RING + 1.8, 'vibraphone', 'F4', 2.2, .2, -.2)
# the stamp: the one decisive hit of the film — a low timpani + full low brass, no fill
stab(STAMP, .9)
hit(STAMP, 'timpani', 'drum1', .85, .9)
hit(STAMP, 'gran_cassa', 'hit', .7, .8)
for p, pan in (('F3', -.25), ('C4', .2)): note(STAMP + .02, 'trombone', p, 1.6, .5, pan)
# the pull-back: a warm resolution under the closing lines
for j, p in enumerate(['F3', 'C4', 'F4', 'A4']):
    note(PULL + .05 + j * .03, 'trombone' if j < 2 else 'horn', p, 4.5, .5 - .06 * j, -.3 + .3 * j, attack=.25)
note(PULL, 'tuba', 'F1', 5.0, .6)
note(PULL + .5, 'tubular_bells', 'F4', 4.0, .4, .2)
for k, p in enumerate(('F5', 'A5', 'C6', 'F6')):
    note(PULL + 3.0 + k * .5, 'glockenspiel', p, 1.6, .2 - .03 * k, (-.3, .3)[k % 2])
# out: whole-note settle + crash
hit(OUT, 'sus_cymbal', 'cresc', .35, .3, .1)

# ── render the score
mus = S.render([(e['t'], e['inst'], e['pitch'], e['dur'], e['vel'], e['pan']) if 'attack' not in e else
                dict(t=e['t'], inst=e['inst'], pitch=e['pitch'], dur=e['dur'], vel=e['vel'], pan=e['pan'], attack=e['attack'])
                for e in ev], dur=N / SR, master=False)
music[:len(mus)] += mus[:N]
music = S.room(music, size=.35, mix=.12)
# nothing sounds into a near-silence
for a, b in SIL: music[int(a * SR):int(b * SR)] *= 0.0

# ================================================================= foley (procedural, on the picture's events)
def marker(d, kind='line', seed=0, v=1.0):
    r = np.random.default_rng(abs(int(seed))); n = int(max(.05, d) * SR); tt = np.arange(n) / SR
    bed = bp(r.standard_normal(n), 1800, 6500) * (.5 + .5 * np.sin(2 * np.pi * (7 + r.random() * 5) * tt)) * .35
    x = bed.copy(); count = int(d * (10 if kind == 'write' else 4)) + 1
    for k in range(count):
        st = r.uniform(0, max(.01, d - .1)); ln = r.uniform(.035, .12); m = int(ln * SR); s0 = int(st * SR)
        f0 = r.uniform(1900, 3400); f = f0 * (1 + .18 * np.sin(np.linspace(0, np.pi * r.uniform(1, 3), m))) + 40 * np.sin(2 * np.pi * 30 * np.arange(m) / SR)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sq = (np.sin(ph) + .35 * np.sin(2 * ph) + .15 * np.sin(3 * ph)) * np.sin(np.linspace(0, np.pi, m)) ** 1.5
        x[s0:s0 + m] += sq[:max(0, min(m, n - s0))] * r.uniform(.25, .6)
    fade = np.minimum(1, np.minimum(tt / .015, (d - tt) / .03))
    return (x * fade * v).astype(np.float32)
def tap(v=1.0, f=1.0):
    d = .06; tt = t_(d)
    return (norm(hp(noise(d), 2500) * env_exp(d, .002) + np.sin(2 * np.pi * 900 * f * tt) * env_exp(d, .008) * .6
                 + np.sin(2 * np.pi * 180 * tt) * env_exp(d, .02) * .4) * v).astype(np.float32)
def magnet_snap(v=1.0, pitch=1.0):
    d = .14; tt = t_(d)
    tr = hp(noise(d), 3000) * env_exp(d, .0012)
    ring = sum(a * np.sin(2 * np.pi * fq * pitch * tt) * env_exp(d, tau) for fq, a, tau in [(3400, .35, .006), (1850, .3, .01)])
    body = np.sin(2 * np.pi * 210 * pitch * tt) * env_exp(d, .025) * .45
    return (norm(tr + ring + body) * v).astype(np.float32)
def steel_ruler(v=1.0):
    d = 1.1; tt = t_(d)
    ring = sum(a * np.sin(2 * np.pi * fq * tt + p) * env_exp(d, tau) for fq, a, tau, p in [(523, .5, .35, 0), (1391, .4, .22, 1), (2716, .3, .14, 2), (4107, .2, .08, .5)])
    out = norm(ring * .6 + tap(.6)) * v
    m2 = magnet_snap(.6); out[int(.03 * SR):int(.03 * SR) + len(m2)] += m2[:len(out) - int(.03 * SR)]
    return out.astype(np.float32)
def stamp_sfx(v=1.0):
    d = .6; tt = t_(d)
    low = np.sin(2 * np.pi * 58 * tt * (1 - .3 * tt)) * env_exp(d, .09)
    squish = lp(noise(d), 900) * env_exp(d, .025) * .9
    slap = hp(noise(d), 1500) * env_exp(d, .004) * .7
    return (norm(low * 1.2 + squish + slap) * v).astype(np.float32)
def thock(v=1.0):   # a short wooden "number" tick
    d = .09; tt = t_(d)
    return (norm(lp(noise(d), 2200) * env_exp(d, .006) + np.sin(2 * np.pi * 1200 * tt) * env_exp(d, .012) * .5) * v).astype(np.float32)

for e in EV:
    t, ty, v = e['t'], e['type'], e.get('v', 1.0)
    if ty == 'ink':
        kind = e.get('kind', 'line')
        if kind == 'dim': add(fx, steel_ruler(.9), t, .4 * v)
        elif kind == 'ring': add(fx, marker(max(e['d'], 1.0), 'line', int(t * 100), .5), t, .1, pan=.05)
        elif kind == 'write': add(fx, marker(e['d'], 'write', int(t * 100), .7), t, .15 * v, pan=.08)
        else: add(fx, marker(e['d'], 'line', int(t * 100), 1.0), t, .12 * v, pan=.08)
    elif ty == 'num':
        add(fx, thock(.5), t, .35 * v, pan=-.15)
    elif ty == 'tick': add(fx, tap(.5), t, .22, pan=-.15)
    elif ty == 'tag': add(fx, magnet_snap(.7), t, .4 * v, pan=rng.uniform(-.2, .2))
    elif ty == 'whoosh': add(fx, whoosh(.5, .8), t - .08, .16 * v)
    elif ty == 'stamp': add(fx, stamp_sfx(1.0), t, .8)

# the silences keep only the room tone: gate every bed but ambience
gate = np.ones(N, np.float32)
for a, b in SIL:
    i0, i1, f = int(a * SR), int(b * SR), int(.04 * SR)
    gate[i0:i1] = .02; gate[i0 - f:i0] = np.linspace(1, .02, f)
fx *= gate[:, None]

# ================================================================= voice
for e in EV:
    if e['type'] != 'vo': continue
    p = os.path.join(HERE, 'vo', e['id'] + '.wav')
    if not os.path.exists(p):
        print(f'WARN missing {e["id"]}.wav'); continue
    x, sr = sf.read(p, dtype='float32')
    if x.ndim > 1: x = x.mean(1)
    x = soxr.resample(x, sr, SR) if sr != SR else x
    x = hp(x, 80); x = compress(x / (np.abs(x).max() + 1e-9), thr=.3, ratio=3.0)
    add(vo, x, e['t'], 1.0)

# ================================================================= room + balance
def rms(x): return float(np.sqrt(np.mean(x ** 2) + 1e-12))
v_rms = rms(vo[np.abs(vo).max(1) > 1e-4])
# room tone: air-conditioning wash (right) + a faint traffic bed (left), ~20 dB under the voice
d = round((DUR + .5) * SR) / SR; n = len(t_(d)); tt = np.arange(n) / SR
hvac = bp(rng.standard_normal(n), 120, 1500) * .5 + lp(brown(d), 300) * .3 + (np.sin(2 * np.pi * 118 * tt) + .4 * np.sin(2 * np.pi * 236 * tt)) * .05
traffic = lp(brown(d), 260) * .4
room = np.zeros((len(hvac), 2), np.float32); add(room, hvac, 0, 1.0, .25); add(room, traffic, 0, 1.0, -.5)
room *= v_rms * 10 ** (-20 / 20) / rms(room)
amb += room
music *= (v_rms / rms(music[np.abs(music).max(1) > 1e-4])) * 10 ** (-8.5 / 20)   # music ~8.5 dB under the voice
win = int(.12 * SR); venv = np.convolve(np.abs(vo).max(1), np.ones(win) / win, 'same')
duck = 1 - .38 * np.clip(venv / (venv.max() * .25 + 1e-9), 0, 1)
music *= duck[:, None]
music = hp(music.T, 36).T.astype(np.float32)
mix = music + fx * .78 + amb + vo
mix = hp(mix.T, 30).T.astype(np.float32)

from scipy.ndimage import maximum_filter1d, uniform_filter1d
def bus_limit(x, ceil, look=.006, rel=.06):
    nn = int(look * SR); pk = np.abs(x).max(1)
    m = maximum_filter1d(pk, size=2 * nn + 1); g = np.minimum(1, ceil / np.maximum(m, 1e-9))
    g = uniform_filter1d(g, size=nn); g = np.minimum(g, uniform_filter1d(g, size=int(rel * SR)))
    return x * g[:, None]
peak_rms = np.sqrt(np.mean(mix[np.abs(mix).max(1) > 1e-4] ** 2))
mix = bus_limit(mix, peak_rms * 4.5)
mix = mix / np.abs(mix).max() * .7
end = int(DUR * SR); fo = int(1.5 * SR)
mix[end - fo:end] *= np.linspace(1, 0, fo)[:, None] ** 1.5

os.makedirs(os.path.join(PROJ, 'out'), exist_ok=True)
sf.write(os.path.join(PROJ, 'out/mix.wav'), mix[:end], SR)
os.makedirs(os.path.join(HERE, 'stems'), exist_ok=True)
for nm, s in (('music', music), ('fx', fx), ('amb', amb), ('vo', vo)):
    sf.write(os.path.join(HERE, 'stems', nm + '.wav'), s[:end], SR)
print(f'out/mix.wav  {round(DUR, 2)} s · {len(ev)} score notes')
