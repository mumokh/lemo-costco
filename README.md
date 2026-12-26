# How Costco Built Its Unusual Business Model

A ~12½-minute film in the **Engineering Briefing Board** style (one filmed
whiteboard wall, marker-ink diagrams, a single continuous camera that ends in a
pull-back reveal). It walks through Costco's business model — the membership fee
as an independent revenue stream, volume-based purchasing power, the Kirkland
private label, negative working capital, and the membership flywheel — against
its fiscal-2025 numbers.

All real brand imagery is replaced with neutral marker stand-ins; the facts
(never the logos) carry the content. Facts and their sources of record:
[FACTS.md](FACTS.md). Credits and licences: [CREDITS](CREDITS).

## Deliverables

| File | What it is |
|---|---|
| `out/costco.mp4` | the film (1920×1080, 24 fps, two-pass loudnorm) |
| `out/costco.srt` | English subtitles, one cue per narration line |
| `out/poster.jpg` | the flywheel shot |
| `stills/sf*.jpg` | style frames (paradox / flywheel / verdict) |

## One command

```
sh build.sh
```

This needs a Lemo-Opuscar library on disk (the renderer, TTS, sampler, muxer):
clone it, point `LIB` at it, then run `sh plugin/skills/lemo-opuscar/scripts/setup.sh deps voice`
inside it. `build.sh` then does: fetch fonts + sample libraries (only what is
missing) → generate the scene and subtitle timings → run the camera and
reading-time checks → render the picture → score, foley and mix → subtitles →
master → poster. The picture render is the slow step.

## Cloud render (recommended)

The heavy work is a GitHub Action, `.github/workflows/render.yml`:

```
git push   # to this repo
```

The workflow checks out this project, clones the library, installs Node 20 +
Python 3.12 + ffmpeg 7, runs the same pipeline, and uploads **artifacts**:
`out/costco.mp4`, `out/costco.srt`, `out/poster.jpg`, `out/rhythm.csv` and the
stills. No local machine is used for the render.

Checks split into two groups:

- **Gates** (must pass): `camcheck` (one continuous camera move, reveal
  discipline) and `readcheck` (every on-screen piece of text stays readable).
- **Advisory** (reported, never block the picture): `cuecheck` (visual hits
  anchored to the spoken word, not the 104-BPM sixteenth grid), `rhythm_report`,
  and two `asr`/`final_asr` speech checks.

## Layout

```
index.html            the renderer page (loads the scene, exposes checks)
scenes/film.json      the generated scene (do not edit by hand)
scenes/_gen_film.py   the single source of truth: reads audio/vo/dur.json + audio/subs.json
audio/lines.json      the 187 narration lines
audio/vo/             TTS wavs + dur.json (committed, so the render is deterministic)
audio/mix.py          score, foley and mix (104 BPM F–Gm–Bb–C)
audio/cues.json       subtitle timings for srt.py
kit/                  board renderer + fonts
tools/                camcheck / readcheck / subcheck / cuecheck / rhythm / asr
.github/workflows/    the cloud render
build.sh              local one-command build
```

To change the film: edit the script in `audio/lines.json` and the drawings in
`scenes/_gen_film.py`, then re-run the voice (if the lines changed) and
`sh build.sh`.
