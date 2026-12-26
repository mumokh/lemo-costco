#!/usr/bin/env python3
"""Costco film scene generator: board layout, elements, camera, events, subtitles.

Reads audio/vo/dur.json (TTS line durations) and audio/subs.json (subtitle text)
and produces:
  scenes/film.json   the world for kit/board.js
  audio/cues.json    subtitle timings for srt.py

    python3 scenes/_gen_film.py

Every element is anchored to the line that introduces it (the sales number is
drawn while L04 is spoken). The camera makes one continuous journey across the
wall and pulls back to the whole wall on the final lines.
"""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
VO = json.load(open(os.path.join(PROJ, 'audio', 'vo', 'dur.json')))
SUBS = json.load(open(os.path.join(PROJ, 'audio', 'subs.json')))

# ── line timing: each line starts when the previous ends (0.25 s gap)
GAP = 0.25
LT = {}
_t = 0.3
for i in sorted(VO, key=lambda x: int(x[1:])):
    LT[i] = _t
    _t += VO[i] + GAP
DUR = round(_t + 1.2, 1)
def L(n):  return LT[f'L{n:02d}']

BEATS = {'S1': L(1), 'S2': L(16), 'S3': L(46), 'S4': L(85), 'S5': L(128), 'S6': L(156)}

# ── board: 7000 × 3938 board px; at z = 1, 1920 board px span the frame.
BW, BH = 7000, 3938
WALL_Z = round(1920 / BW, 4)          # the whole wall fills the frame

E, EV = [], []
def el(**k): E.append(k)
def ev(t, ty, **k): EV.append(dict(t=round(t, 3), type=ty, **k))

def w(t, id_, text, x=None, y=None, size=12, color='graphite', d=1.0, kind='write', seed=1, v=.5, **extra):
    """an ink element + its marker sound event, anchored to line time t"""
    e = dict(type='ink', kind=kind, id=id_, t=round(t, 3), d=d, seed=seed)
    if kind == 'write':
        e.update(text=text, xy=[x, y], size=size, color=color)
    elif kind == 'line':
        e.update(points=text, lw=size, color=color)
    elif kind == 'dim':
        e.update(**text)
    elif kind == 'ring':
        e.update(c=text, r=x, color=color, lw=size)
    e.update(extra)
    el(**e)
    ev(t, 'ink', d=d, kind=kind, v=v)

# ═══ Z1 · THE PARADOX (x 400–2300, y 300–1350) ═══════════════════════════
w(L(3), 'z1_title', 'COSTCO', 500, 560, 220, d=2.2, seed=11, v=.7)
w(L(3) + 2.3, 'z1_sub', 'the math of a warehouse club', 500, 720, 84, color='blue', d=1.4, seed=12)
w(L(4), 'z1_sales', '$270B sales', 500, 900, 88, color='blue', d=.9, seed=13)
ev(L(4), 'num', v=.5)
w(L(6), 'z1_margin', '11% margin', 1350, 900, 88, color='blue', d=.9, seed=14)
ev(L(6), 'num', v=.5)
# the warehouse, a marker stand-in (no brand imagery)
w(L(9), 'z1_wh', [[1500, 660], [1500, 1120], [2300, 1120], [2300, 660], [1500, 660]], 10, d=1.1, kind='line', seed=15)
w(L(9) + 1.1, 'z1_whlbl', 'warehouse', 1650, 920, 80, d=.8, seed=16)
w(L(11), 'z1_why', 'why?', 1850, 1200, 110, d=.6, seed=17)
w(L(15), 'z1_belief', 'belief → recurring revenue', 500, 1180, 96, d=1.3, seed=18)

# ═══ Z2 · THE ORIGIN (x 400–2300, y 1500–2750) ═════════════════════════
w(L(17), 'z2_head', 'the origin', 500, 1640, 110, d=.9, seed=21)
w(L(19), 'z2_spine', [[620, 1820], [620, 2700]], 8, color='blue', d=1.6, kind='line', seed=22)
for ln, yr, y, sd in ((19, '1976', 1870, '23'), (40, '1983', 2120, '24'),
                      (43, '1993', 2370, '25'), (93, '1995', 2600, '26')):
    el(type='tag', id=f'tag_{yr}', text=yr, xy=[740, y + 40], size=84, color='graphite', rot=-1,
       arrive=dict(t=round(L(ln) + .4, 3), kind='snap', d=.5), seed=int(sd))
    ev(L(ln) + .4, 'tag', v=.55)
    w(L(ln) + .2, f'z2_tick{yr}', [[580, y + 40], [660, y + 40]], 8, color='blue', d=.3, kind='line', seed=int(sd) + 1)
    ev(L(ln) + .2, 'tick', v=.4)
w(L(18), 'z2_price', 'Sol Price', 1750, 1900, 90, d=.8, seed=31)
w(L(20), 'z2_priceclub', 'Price Club · hangar', 950, 1900, 80, d=1.0, seed=32)
w(L(36), 'z2_sinegal', 'Jim Sinegal', 1750, 2050, 84, d=.8, seed=33)
w(L(40), 'z2_costco', 'Costco · Seattle', 950, 2150, 80, d=1.0, seed=34)
w(L(40) + 1.1, 'z2_brotman', 'Jeff Brotman', 1750, 2180, 80, d=.8, seed=35)
w(L(44), 'z2_merger', '206 stores · $16B', 950, 2400, 80, d=1.0, seed=36)
ev(L(44), 'num', v=.45)
w(L(45), 'z2_empire', 'experiment → empire', 950, 2560, 88, d=1.1, seed=37)

# ═══ Z3 · THE ARCHITECTURE (x 2500–4550, y 300–2200) ═══════════════════
w(L(47), 'z3_head', 'the architecture', 2600, 480, 110, d=.9, seed=41)
w(L(49), 'z3_fee', 'the fee', 2600, 680, 96, d=.7, seed=42)
# fee card, marker stand-in
w(L(53), 'z3_card', [[2600, 780], [2600, 1000], [3500, 1000], [3500, 780], [2600, 780]], 10, d=.8, kind='line', seed=43)
w(L(53) + .8, 'z3_card1', 'MEMBER', 2680, 890, 84, d=.7, seed=44)
w(L(56), 'z3_card2', '$65 / year', 2680, 980, 84, color='blue', d=.7, seed=45)
ev(L(56), 'num', v=.5)
w(L(60), 'z3_fees', '5.3B a year', 2600, 1130, 88, color='blue', d=.9, seed=46)
ev(L(60), 'num', v=.6)
w(L(64), 'z3_vol', 'volume', 2600, 1310, 96, d=.7, seed=47)
# two stores to scale: $20 × 100 = $2,000  ·  $5 × 1,000 = $5,000
w(L(67), 'z3_sa', 'store A', 2600, 1390, 84, d=.6, seed=48)
w(L(68), 'z3_bara', {'from': [2600, 1480], 'to': [3000, 1480], 'ext': [[2600, 1420, 1540], [3000, 1420, 1540]], 'lw': 14, 'color': 'graphite'}, 14, kind='dim', seed=49)
w(L(68) + .9, 'z3_baratxt', '$20 × 100 = $2,000', 3100, 1490, 84, d=.9, seed=50)
ev(L(70), 'num', v=.5)
w(L(69), 'z3_sb', 'store B', 2600, 1570, 84, d=.6, color='blue', seed=51)
w(L(69) + .6, 'z3_barb', {'from': [2600, 1660], 'to': [3600, 1660], 'ext': [[2600, 1600, 1720], [3600, 1600, 1720]], 'lw': 14, 'color': 'blue'}, 14, kind='dim', seed=52)
w(L(69) + 1.7, 'z3_barbtxt', '$5 × 1,000 = $5,000', 3700, 1670, 84, color='blue', d=.9, seed=53)
ev(L(71), 'num', v=.65)
w(L(73), 'z3_verd', 'smaller margin · bigger total', 2600, 1830, 84, color='blue', d=1.1, seed=54)
# the chain: fewer products → bigger orders → more power → better prices
w(L(77), 'z3_c1', 'fewer products', 2600, 1980, 84, d=.9, seed=55)
w(L(79), 'z3_c2', 'bigger orders', 3350, 1980, 84, d=.9, seed=56)
w(L(80), 'z3_c3', 'more power', 4100, 1980, 84, d=.9, seed=57)
w(L(77) + .4, 'z3_a1', [[3260, 2020], [3320, 2020]], 6, kind='line', seed=58)
w(L(79) + .4, 'z3_a2', [[4010, 2020], [4070, 2020]], 6, kind='line', seed=59)
w(L(81), 'z3_c4', 'better prices', 2600, 2140, 88, color='blue', d=.9, seed=60)
w(L(81) + .4, 'z3_a3', [[4400, 2040], [4400, 2100]], 6, kind='line', seed=61)

# ═══ Z4 · THE DECISIONS (x 4700–6600, y 300–2350) ═════════════════════
w(L(86), 'z4_head', 'decisions that work', 4800, 480, 100, d=.9, seed=71)
w(L(88), 'z4_conv', 'less convenience, on purpose', 4800, 660, 84, d=1.1, seed=72)
w(L(92), 'z4_kirk', 'KIRKLAND', 4800, 950, 150, d=1.2, seed=73)
w(L(93), 'z4_kirk2', 'private label · 1995', 4800, 1130, 84, d=1.0, seed=74)
w(L(95), 'z4_own', 'its own brand', 4800, 1310, 84, d=.8, seed=75)
w(L(98), 'z4_trust', 'trust', 5800, 1310, 100, d=.7, seed=76)
# the treasure hunt: a box of unknowns
w(L(103), 'z4_trease', 'the treasure hunt', 4800, 1560, 88, d=1.0, seed=77)
w(L(104), 'z4_box', [[5800, 1480], [5800, 1780], [6250, 1780], [6250, 1480], [5800, 1480]], 10, d=.7, kind='line', seed=78)
w(L(105), 'z4_q', '?', 5950, 1740, 140, color='blue', d=.5, seed=79)
w(L(114), 'z4_wc', 'buy bulk · sell first · pay later', 4800, 1950, 84, d=1.2, seed=80)
w(L(118), 'z4_wc2', 'negative working capital', 4800, 2130, 92, color='blue', d=1.1, seed=81)
ev(L(118), 'num', v=.5)
w(L(123), 'z4_269', '269.9B sales', 4800, 2320, 88, color='blue', d=.9, seed=82)
ev(L(123), 'num', v=.65)

# ═══ Z5 · THE FLYWHEEL (ring c (3600, 3000) r (950, 580)) ═════════════
FCX, FCY, FRX, FRY = 3600, 3000, 950, 580
w(L(143), 'z5_head', 'the flywheel', 3050, 2380, 100, d=.9, seed=91)
w(L(133), 'z5_ring', [FCX, FCY], [FRX, FRY], color='blue', size=10, d=3.0, kind='ring', seed=92, v=.6)
for txt, x, y, ln, sd in (
        ('members', 3450, 2350, 134, '93'), ('volume', 2520, 2720, 138, '94'),
        ('power', 4520, 2720, 139, '95'), ('prices', 4520, 3320, 140, '96'),
        ('loyalty', 2520, 3320, 141, '97'), ('renewals', 3400, 3700, 142, '98')):
    w(L(ln), f'z5_{txt}', txt, x, y, 84, color='blue', d=.7, seed=int(sd))
w(L(149), 'z5_pct', '92.3% · 89.8%', 3300, 3820, 88, color='blue', d=1.0, seed=99)
ev(L(149), 'num', v=.85)

# ═══ Z6 · THE VERDICT (x 400–2600, y 2900–3900) ═══════════════════════
el(type='tag', id='tag_fy25', text='FY2025', xy=[540, 3020], size=96, color='graphite', rot=1,
   arrive=dict(t=round(L(159) + .3, 3), kind='snap', d=.5), seed=4)
ev(L(159) + .3, 'tag', v=.7)
w(L(159) + .5, 'z6_head', 'the verdict', 500, 3220, 110, d=.9, seed=101)
for ln, txt in ((160, '269.9B sales'), (161, '11% margin'), (162, '5.3B fees'), (163, '92.3% renewals')):
    w(L(ln), f'z6_n{ln}', txt, 500, 3380 + (ln - 160) * 150, 88, color='blue', d=.8, seed=100 + ln - 160)
    ev(L(ln), 'num', v=.55)
w(L(169), 'z6_cav', 'must keep the deal real', 1500, 3220, 84, d=1.0, seed=105)
w(L(175), 'z6_obl', 'strength = obligation', 1500, 3450, 84, d=1.0, seed=106)
STAMP_T = round(L(177) + 1.2, 3)
el(type='stamp', id='stamp_verdict', text='THE PROMISE IS THE BUSINESS', xy=[560, 3800], size=96, rot=-4, t=STAMP_T, seed=9)
ev(STAMP_T, 'stamp')
ev(STAMP_T, 'num', v=1.0)

# ═══ camera: one continuous journey, no cuts ═══════════════════════════
class Cam:
    def __init__(s, x, y, z):
        s.cur = dict(x=x, y=y, lz=math.log(z)); s.moves = []; s.shakes = []
        s.base = dict(x=x, y=y, z=z, roll=0)
    def to(s, t, d, x=None, y=None, z=None, a=2, b=2.8):
        m = dict(t=round(t, 3), d=d, a=a, b=b)
        if x is not None: m['dx'] = round(x - s.cur['x'], 1); s.cur['x'] = x
        if y is not None: m['dy'] = round(y - s.cur['y'], 1); s.cur['y'] = y
        if z is not None: m['dl'] = round(math.log(z) - s.cur['lz'], 4); s.cur['lz'] = math.log(z)
        s.moves.append(m)
    def shake(s, t, amp=7, f=8, k=6, dir_=(0, 1)):
        s.shakes.append(dict(t=round(t, 3), amp=amp, f=f, k=k, dir=list(dir_)))
    def json(s):
        return dict(x=s.base['x'], y=s.base['y'], z=s.base['z'], roll=s.base['roll'],
                    moves=s.moves, shakes=s.shakes)

cam = Cam(1350, 800, 0.87)
cam.to(L(1) + .4, 2.0, z=0.87, a=2, b=2.6)                     # settle on the paradox
cam.to(L(16), 4.0, x=1350, y=2150, z=0.80, a=2, b=3.0)         # to the origin
cam.to(L(46), 4.5, x=3500, y=950, z=0.80, a=2, b=3.0)          # to the architecture
cam.to(L(64), 3.0, y=1500, a=2, b=2.8)                          # ride down to volume
cam.to(L(77), 3.0, y=1950, a=2, b=2.8)                          # ride down to the chain
cam.to(L(85), 4.5, x=5650, y=1100, z=0.85, a=2, b=3.0)         # to the decisions
cam.to(L(103), 3.0, y=1550, a=2, b=2.8)                         # treasure hunt
cam.to(L(114), 3.0, y=1850, a=2, b=2.8)                         # working capital
cam.to(L(128), 5.0, x=3600, y=3000, z=0.78, a=1.8, b=3.4)      # into the flywheel
cam.to(L(148), 3.0, y=3200, a=1.8, b=2.8)                       # settle under the ring
cam.to(L(156), 4.5, x=1350, y=3200, z=0.87, a=2, b=3.0)         # to the verdict
cam.to(L(169), 3.0, y=3350, a=2, b=2.8)                         # the caveat
cam.to(L(181), 28.0, x=BW / 2, y=BH / 2, z=WALL_Z, a=1.4, b=3.4)   # the pull-back
cam.to(L(186), 2.5, z=WALL_Z * .94, a=1.6, b=1.4)               # a final breath
cam.shake(STAMP_T, amp=7, f=8, k=6)

# motion blur while the camera travels
MB = []
for m in cam.moves:
    if abs(m.get('dx', 0)) + abs(m.get('dy', 0)) > 600 or abs(m.get('dl', 0)) > .15:
        MB.append(dict(t0=m['t'], t1=round(m['t'] + m['d'], 2), n=6))

for ln, v in ((16, .5), (46, .5), (85, .5), (128, .45), (156, .45), (181, .3)):
    ev(L(ln), 'whoosh', v=v)

for i in sorted(LT, key=lambda x: int(x[1:])):
    ev(LT[i], 'vo', id=i)

# ═══ subtitles: one cue per line, held to the speech ══════════════════
subs = []
for i in sorted(LT, key=lambda x: int(x[1:])):
    t0 = LT[i]
    subs.append(dict(t0=round(t0, 3), t1=round(t0 + VO[i] + .15, 3), zh='', en=SUBS.get(i, ''), speech=VO[i]))

# ═══ mix cues ══════════════════════════════════════════════════════════
SIL1 = [round(L(148) + VO['L148'] + .1, 3), round(L(148) + VO['L148'] + 1.6, 3)]   # hush before the 92.3%
SIL2 = [round(STAMP_T - 1.2, 3), round(STAMP_T - .15, 3)]                    # hush before the stamp
cues = dict(
    bpm=104,
    beats=BEATS,
    pullback=L(181),
    out=L(186),
    sil1=SIL1, sil2=SIL2,
    stamp=STAMP_T,
    ring=L(133),
    end=DUR,
)

# ═══ assemble ══════════════════════════════════════════════════════════
TRAY = [
    dict(kind='marker', color='graphite', x=1200, rot=-2),
    dict(kind='marker', color='blue', x=1700, rot=1.5),
    dict(kind='marker', color='red', x=2200, rot=-1),
    dict(kind='eraser', x=4800, rot=.5),
    dict(kind='marker', color='graphite', x=5600, rot=3),
]
scene = dict(
    dur=DUR,
    board=dict(w=BW, h=BH, seed=7, texScale=.42, ghosts=40),
    light=dict(x=-1800, y=-2400, r=17000, min=.8),
    hand=1.0, sheen=.07,
    tray=TRAY, cam=cam.json(), mb=MB,
    elements=E,
    ev=sorted(EV, key=lambda e: e['t']),
    subs=subs,
    cues=cues,
)
json.dump(scene, open(os.path.join(HERE, 'film.json'), 'w'), ensure_ascii=False, indent=1)
json.dump([dict(t0=s['t0'], t1=s['t1'], text=s['en']) for s in subs],
          open(os.path.join(PROJ, 'audio', 'cues.json'), 'w'), ensure_ascii=False, indent=1)
print(f'scenes/film.json: {DUR}s · {len(E)} elements · {len(EV)} events · {len(subs)} subs · {len(cam.moves)} cam moves')
overlap = [(a['en'][:24], b['en'][:24]) for a, b in zip(subs, subs[1:]) if a['t1'] > b['t0']]
print(f'subtitle overlaps: {len(overlap)}')
for o in overlap[:5]: print('  ', o)
