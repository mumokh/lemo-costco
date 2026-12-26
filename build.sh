#!/bin/sh
# How Costco Built Its Unusual Business Model — one-command build.
# voice (if missing) → scene → checks → picture → score & mix → subtitles → master → poster.
#
# The heavy picture render and mix are meant to run on a machine with room, or in
# the cloud (.github/workflows/render.yml). On a laptop you can still run the whole
# thing here; the render step is the slow one (~15 000 frames @ 24 fps).
#
# Prereq: a Lemo-Opuscar library set up with `sh plugin/skills/lemo-opuscar/scripts/setup.sh deps voice`.
# Point LIB at it (or put the project at <repo>/films/costco so the default works).
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
LIB=${LIB:-$(cd "$HERE/../.." && pwd)}          # <repo>/films/costco  →  <repo>
export LIB
[ -f "$LIB/core/render/video.mjs" ] || { echo "set LIB to the library folder (env LIB=…)"; exit 1; }
PY="$LIB/.venv/bin/python"
cd "$HERE"

# voice: fetch the Kokoro model + the sample libraries mix.py plays, only if not already there
[ -f "$LIB/core/tts/kokoro-v1.0.onnx" ] && [ -f "$LIB/core/tts/voices-v1.0.bin" ] || (cd "$LIB" && sh tools/fetch.sh voice)
for l in vsco2ce vcsl freepats; do [ -d "$LIB/core/audio/instruments/$l" ] || (cd "$LIB" && sh tools/fetch.sh instruments "$l"); done

# fonts (SIL OFL) — fetch only if the project does not ship them
for f in Archivo-VF.ttf IBMPlexMono-Medium.ttf IBMPlexMono-SemiBold.ttf LXGWMarkerGothic-sub.woff2 NotoSansSC-500-sub.woff2 NotoSansSC-700-sub.woff2 NotoSansSC-900-sub.woff2; do
  [ -f "kit/fonts/$f" ] || { python3 tools/fetch_fonts.py; break; }
done

# voice: regenerate only if the wavs are not committed (they are the timing source)
[ -f audio/vo/L9.wav ] || "$PY" "$LIB/core/tts/tts.py" audio/lines.json audio/vo

# scene + subtitle timings (single source of truth)
python3 scenes/_gen_film.py

# gates: the style invariants — one continuous camera move, readable type
node tools/camcheck.mjs
(cd "$LIB" && node core/render/readcheck.mjs "$HERE" --step 0.05)

# picture → sound → subtitles → master
(cd "$LIB" && node core/render/events.mjs "$HERE")
mkdir -p out
(cd "$LIB" && node core/render/video.mjs "$HERE" --fps 24 --workers "${WORKERS:-4}" --out "$HERE/out/video.mp4")
"$PY" audio/mix.py
"$PY" "$LIB/core/render/srt.py" audio/cues.json out/costco.srt
node tools/subcheck.mjs out/costco.srt
sh "$LIB/core/render/mux.sh" out/video.mp4 out/mix.wav out/costco.mp4 24 1
node "$LIB/core/render/still.mjs" . 615 --prefix poster_ --out stills
cp stills/poster_615.jpg out/poster.jpg

# reports (advisory — they must not block the picture)
python3 tools/cuecheck.py --grid 0.14423076923076923 --tol 0.03 || true
"$PY" tools/rhythm_report.py out/costco.mp4 || true
"$PY" "$LIB/core/tts/asr_check.py" audio/lines.json audio/vo --lang en || true
"$PY" tools/final_asr.py out/costco.mp4 --model base.en || true

echo "done: $HERE/out/costco.mp4"
