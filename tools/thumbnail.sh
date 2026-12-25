#!/usr/bin/env bash
# Render catalog/<collection>/thumbnail.png with the portolan-thumbnails
# skill: the default style over the collection PMTiles, on a basemap, framed
# to 3:2.
#
#   CHIITILER=/path/to/chiitiler SKILL=/path/to/portolan-thumbnails \
#     bash tools/thumbnail.sh [collection ...]   # default: every collection
#
# Run tools/build.py first (it writes the PMTiles), and tools/stac.py
# afterwards so file:size and file:checksum match the new PNGs. Look at every
# image before publishing (the skill's Gate 2); this script runs Gate 1 only.
#
# Framing: every collection is global, so all use full-extent framing
# (Strategy A): a world map of the sector's sources, which a new release
# barely changes. That is why the scheduled sync keeps the committed
# thumbnails rather than re-rendering. A world bbox is taller than 3:2 in Web
# Mercator and frame.py cannot widen past 360 degrees, so the frame trims the
# poles instead: FRAME (60S to 78N) is close to 3:2 and cuts only polar
# areas with few sources.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
: "${CHIITILER:?set CHIITILER to a chiitiler checkout (corepack pnpm install --frozen-lockfile)}"
: "${SKILL:?set SKILL to the portolan-thumbnails skill directory}"
export PORT="${PORT:-13579}"
export WORK="${WORK:-$(mktemp -d)}"

if ! curl -s -o /dev/null "http://localhost:$PORT/health"; then
    (cd "$CHIITILER" && CHIITILER_PORT="$PORT" CHIITILER_PROCESSES=0 \
        CHIITILER_CACHE_METHOD=none nohup npx tsx src/main.ts \
        > "$WORK/chiitiler.log" 2>&1 &)
    for _ in $(seq 60); do
        curl -s -o /dev/null "http://localhost:$PORT/health" && break
        sleep 1
    done
fi

[ "$#" -gt 0 ] || set -- power manufacturing fossil-fuel-operations mineral-extraction transportation \
    buildings waste agriculture forestry-and-land-use city-boundaries
for coll in "$@"; do
    dir="$ROOT/catalog/$coll"
    bbox="${FRAME:--180,-60,180,78}"
    framed=$(python3 "$SKILL/scripts/frame.py" --bbox="$bbox" --size 1024 \
        --max-context 99 --margin 0 \
        | python3 -c "import json,sys; print(json.load(sys.stdin)['bbox'])")
    echo "$coll: $bbox -> $framed"
    BASEMAP_OPACITY="${BASEMAP_OPACITY:-0.8}" \
        bash "$SKILL/scripts/render_one.sh" "$dir" "$framed" png 1024
done
