"""The MapLibre styles of each sector collection.

Every style reads the collection's PMTiles (<sector>.pmtiles, layer
"sources"), one point per located source with its totals for the summary year.
tools/stac.py calls write_styles and registers the files as assets.

Class breaks come from state/release.json: build.py takes the 50th, 75th,
90th, 97th and 99.5th percentiles of each gas's positive totals and rounds
them down to 1, 2 or 5 times a power of ten. So every class holds sources
by construction, and a new release re-derives them. The match values of
the confidence and subsector styles are the values build.py counted in the
sources file; tests/test_styles.py checks both against the state.
"""
from __future__ import annotations

import json
from pathlib import Path

import ct

FALLBACK = "#bdbdbd"

# One sequential ramp per sector, so sibling collections do not look alike.
# Six colours: below the first break, then one per break.
RAMPS = {
    "power": ["#fff5eb", "#fdd0a2", "#fd8d3c", "#e6550d", "#a63603", "#5c1d02"],
    "manufacturing": ["#f7fcfd", "#bfd3e6", "#8c96c6", "#8c6bb1", "#88419d", "#4d004b"],
    "fossil-fuel-operations": ["#ffffcc", "#fed976", "#fd8d3c", "#e31a1c", "#bd0026", "#67000d"],
    "mineral-extraction": ["#f7f4f9", "#d4b9da", "#c994c7", "#df65b0", "#ce1256", "#67001f"],
    "transportation": ["#f7fbff", "#c6dbef", "#6baed6", "#2171b5", "#08519c", "#08306b"],
    "buildings": ["#fff7f3", "#fcc5c0", "#f768a1", "#dd3497", "#ae017e", "#49006a"],
    "waste": ["#ffffe5", "#d9f0a3", "#addd8e", "#41ab5d", "#006837", "#004529"],
    "agriculture": ["#ffffd4", "#fee391", "#fec44f", "#ec7014", "#cc4c02", "#662506"],
    "forestry-and-land-use": ["#f7fcf5", "#c7e9c0", "#74c476", "#31a354", "#006d2c", "#00441b"],
}

CONFIDENCE_COLOURS = {"very high": "#1a9850", "high": "#91cf60", "medium": "#fee08b", "low": "#fc8d59",
                      "very low": "#d73027"}

# Twelve distinct categorical colours (ColorBrewer Paired), reused in order.
# Distinct colours for up to 16 subsectors (manufacturing has 13).
CATEGORICAL = ["#1f78b4", "#33a02c", "#e31a1c", "#ff7f00", "#6a3d9a", "#b15928", "#a6cee3", "#b2df8a",
               "#fb9a99", "#fdbf6f", "#cab2d6", "#ffff99", "#000000", "#01665e", "#c51b7d", "#8c8c8c"]


def fmt(x: float) -> str:
    if x >= 1e6:
        return f"{x / 1e6:g} Mt"
    if x >= 1e3:
        return f"{x / 1e3:g} kt"
    return f"{x:g} t"


def radius(gas: str) -> list:
    """Circles grow with zoom, and the biggest emitters are drawn larger."""
    return ["interpolate", ["linear"], ["zoom"],
            0, ["case", [">", ["coalesce", ["get", gas], 0], 1e6], 3, 1.2],
            6, ["case", [">", ["coalesce", ["get", gas], 0], 1e6], 6, 2.5],
            12, ["case", [">", ["coalesce", ["get", gas], 0], 1e6], 12, 6]]


def gas_style(sector: str, gas: str, breaks: list[float], year: int) -> dict:
    ramp = RAMPS[sector]
    color = ["step", ["coalesce", ["get", gas], -1], FALLBACK, 0, ramp[0]]
    for b, c in zip(breaks, ramp[1:]):
        color += [b, c]
    unit = "t CO2e" if gas.startswith("co2e") else "t"
    classes = ", ".join(fmt(b) for b in breaks)
    return {
        "name": gas.replace("_", "-"),
        "default": gas == "co2e_100yr",
        "title": f"Sources by {year} {ct.GAS_TITLES[gas]} emissions",
        "description": (f"Each source coloured by its {year} total of {gas} ({unit}), light to dark at "
                        f"{classes} (the 50th, 75th, 90th, 97th and 99.5th percentiles of the sector's positive "
                        "totals, rounded down to 1, 2 or 5 times a power of ten, duplicates dropped). Grey: no "
                        f"{gas} row "
                        "that year or a negative total (net removals). Sources over 1 Mt are drawn larger."),
        "color": color,
        "radius": radius(gas),
        "sort": ["coalesce", ["get", gas], 0],
    }


def confidence_style(sector: str, counts: dict, year: int) -> dict:
    present = [c for c in ct.CONFIDENCE_LEVELS if c in counts]
    color = ["match", ["get", "confidence_co2e_100yr"]]
    for c in present:
        color += [c, CONFIDENCE_COLOURS[c]]
    color.append(FALLBACK)
    return {
        "name": "confidence",
        "title": f"Sources by confidence in their {year} CO2e (100-year) estimate",
        "description": ("Each source coloured by Climate TRACE's confidence in its co2e_100yr emissions "
                        f"(the most frequent level over {year}): " + ", ".join(present)
                        + ", from green to red. Grey: no level reported."),
        "color": color,
        "radius": radius("co2e_100yr"),
        "sort": ["coalesce", ["get", "co2e_100yr"], 0],
    }


def subsector_style(sector: str, counts: dict) -> dict:
    subs = sorted(counts)
    color = ["match", ["get", "subsector"]]
    for i, s in enumerate(subs):
        color += [s, CATEGORICAL[i % len(CATEGORICAL)]]
    color.append(FALLBACK)
    return {
        "name": "subsector",
        "title": "Sources by subsector",
        "description": "Each source coloured by its Climate TRACE subsector: " + ", ".join(subs) + ".",
        "color": color,
        "radius": radius("co2e_100yr"),
        "sort": ["coalesce", ["get", "co2e_100yr"], 0],
    }


def styles_for(sector: str, facts: dict) -> list[dict]:
    year = facts["summary_year"]
    src = facts["sources"]
    out = [gas_style(sector, g, src["breaks"][g], year) for g in ct.GASES if src["breaks"].get(g)]
    out.append(confidence_style(sector, src["confidence_counts"], year))
    if len(src["subsector_counts"]) > 1:
        out.append(subsector_style(sector, src["subsector_counts"]))
    return out


def document(sector: str, spec: dict, maxzoom: int) -> dict:
    return {
        "version": 8,
        "name": spec["title"],
        "metadata": {"description": spec["description"]},
        "sources": {
            "climatetrace": {
                "type": "vector",
                "url": f"pmtiles://../{sector}.pmtiles",
                "minzoom": 0,
                "maxzoom": maxzoom,
                "attribution": "Climate TRACE (CC BY 4.0); countries: Natural Earth",
            }
        },
        "layers": [
            {
                "id": "sources",
                "type": "circle",
                "source": "climatetrace",
                "source-layer": "sources",
                "layout": {"circle-sort-key": spec["sort"]},
                "paint": {
                    "circle-color": spec["color"],
                    "circle-radius": spec["radius"],
                    "circle-opacity": 0.85,
                    "circle-stroke-color": "#333333",
                    "circle-stroke-width": ["interpolate", ["linear"], ["zoom"], 0, 0, 8, 0.4],
                },
            },
        ],
    }


def write_styles(catalog: Path, sector: str, facts: dict, maxzoom: int = 10) -> list[dict]:
    out = catalog / sector / "styles"
    out.mkdir(parents=True, exist_ok=True)
    specs = styles_for(sector, facts)
    for spec in specs:
        (out / f"{spec['name']}.json").write_text(json.dumps(document(sector, spec, maxzoom), indent=2) + "\n")
    return specs


CITY_STYLE = {
    "name": "boundaries",
    "default": True,
    "title": "City boundaries",
    "description": "Each functional urban area as a translucent teal polygon with a darker outline.",
}


def write_city_style(catalog: Path) -> list[dict]:
    out = catalog / "city-boundaries" / "styles"
    out.mkdir(parents=True, exist_ok=True)
    doc = {
        "version": 8,
        "name": CITY_STYLE["title"],
        "metadata": {"description": CITY_STYLE["description"]},
        "sources": {"cities": {"type": "vector", "url": "pmtiles://../city-boundaries.pmtiles", "minzoom": 0,
                               "maxzoom": 10, "attribution": "GHSL FUA 2019 (EC JRC, CC BY 4.0) via Climate TRACE"}},
        "layers": [
            {"id": "fill", "type": "fill", "source": "cities", "source-layer": "cities",
             "paint": {"fill-color": "#1b9e77", "fill-opacity": 0.35}},
            {"id": "outline", "type": "line", "source": "cities", "source-layer": "cities",
             "paint": {"line-color": "#0b5d45", "line-width": ["interpolate", ["linear"], ["zoom"], 0, 0.3, 10, 1.2]}},
        ],
    }
    (out / "boundaries.json").write_text(json.dumps(doc, indent=2) + "\n")
    return [CITY_STYLE]
