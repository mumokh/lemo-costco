#!/usr/bin/env python3
"""Fetch every font the Costco page uses (all SIL Open Font License 1.1) into kit/fonts/.

    python3 tools/fetch_fonts.py

Latin faces are whole files from github.com/google/fonts (ofl/): Archivo (variable), IBM Plex Mono
Medium / SemiBold. The marker face (LXGW Marker Gothic) and the label / stamp face (Noto Sans SC,
used for the stamp and any 'sc' card lines) are subset to the characters the film uses, through the
Google Fonts CSS API with &text= (a few kB each instead of megabytes). Needs a network connection;
standard library only. The character set is fixed here, so a new film's words must stay within it
(English, ASCII + a few symbols).
"""
import os, re, sys, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.dirname(HERE); FD = os.path.join(KIT, 'fonts')
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36'
GF = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'
LATIN = {'Archivo-VF.ttf': 'archivo/Archivo%5Bwdth,wght%5D.ttf',
         'IBMPlexMono-Medium.ttf': 'ibmplexmono/IBMPlexMono-Medium.ttf',
         'IBMPlexMono-SemiBold.ttf': 'ibmplexmono/IBMPlexMono-SemiBold.ttf'}
LICENCES = {'OFL-Archivo.txt': 'archivo', 'OFL-IBMPlexMono.txt': 'ibmplexmono',
            'OFL-LXGWMarkerGothic.txt': 'lxgwmarkergothic', 'OFL-NotoSansSC.txt': 'notosanssc'}

# every character the film sets: all printable ASCII plus a handful of typographic symbols
CHARS = ''.join(chr(c) for c in range(32, 127)) + '\u00d7\u00b7\u2013\u2014\u2019\u201c\u201d\u2026'

def get(url, timeout=60):
    return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=timeout).read()

def subset(family, weight, text, out):
    q = f'https://fonts.googleapis.com/css2?family={family.replace(" ", "+")}:wght@{weight}&text={urllib.parse.quote(text)}'
    url = re.search(r'url\((https://[^)]+)\)', get(q, 30).decode()).group(1)
    data = get(url); open(out, 'wb').write(data); print(out, len(data), 'bytes')

if __name__ == '__main__':
    os.makedirs(FD, exist_ok=True)
    for name, path in {**LATIN, **{k: v + '/OFL.txt' for k, v in LICENCES.items()}}.items():
        out = os.path.join(FD, name)
        if not os.path.exists(out):
            data = get(GF + path); open(out, 'wb').write(data); print(out, len(data), 'bytes')
    for f, w in (('LXGWMarkerGothic-sub.woff2', 400), ('NotoSansSC-500-sub.woff2', 500),
                 ('NotoSansSC-700-sub.woff2', 700), ('NotoSansSC-900-sub.woff2', 900)):
        subset('LXGW Marker Gothic' if 'LXGW' in f else 'Noto Sans SC', w, CHARS, os.path.join(FD, f))
    print('done:', len(CHARS), 'characters')
