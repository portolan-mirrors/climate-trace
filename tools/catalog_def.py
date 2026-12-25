"""The fixed parts of the catalog: ids, titles, descriptions, providers and
links. tools/stac.py combines these with the measured facts in
state/release.json to write the STAC.

Prose here holds no numbers measured from the data and no release number:
counts and extents come from the build, the release comes from the state,
and the docs point to `table:row_count` and queries instead.
"""
from __future__ import annotations

SLUG = "climate-trace"
PUBLIC_BASE = f"https://data.source.coop/portolan-mirrors/{SLUG}"
S3_BASE = f"s3://us-west-2.opendata.source.coop/portolan-mirrors/{SLUG}"
REPO = f"https://github.com/portolan-mirrors/{SLUG}"
HOSTING = f"https://source.coop/portolan-mirrors/{SLUG}"
BROWSER = f"https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/{SLUG}"
CONTACT = "nissim@radiant.earth"

DATA_PAGE = "https://climatetrace.org/data"
TERMS = "https://climatetrace.org/terms"
HOME = "https://climatetrace.org"
METHODOLOGY = "https://github.com/climatetracecoalition/methodology-documents"
ZENODO = "https://zenodo.org/records/19952746"
CC_BY = "https://creativecommons.org/licenses/by/4.0/"
GADM_LICENSE = "https://gadm.org/license.html"
GHSL_FUA = "https://human-settlement.emergency.copernicus.eu/ghs_fua.php"
NATURAL_EARTH = "https://www.naturalearthdata.com/about/terms-of-use/"

PROVIDERS = [
    {
        "name": "Climate TRACE coalition",
        "description": "Produces the Climate TRACE emissions inventory: modelled greenhouse-gas emissions of "
                       "individual sources from satellite and other remote sensing, AI and public data.",
        "roles": ["producer", "licensor"],
        "url": HOME,
    },
    {
        "name": "Portolan Mirrors",
        "description": "Converts the Climate TRACE sector packages (CSV in zip) to GeoParquet and PMTiles, "
                       "drops the fields the terms exclude from CC BY 4.0, and keeps the copy current.",
        "roles": ["host", "processor"],
        "url": REPO,
        "email": CONTACT,
    },
]


def citation(version: str) -> str:
    """Climate TRACE's suggested citation, from about_the_data_<v>.pdf."""
    return (f"Climate TRACE (2026), Climate TRACE Emissions Inventory {version}, https://climatetrace.org "
            "[Date Accessed]")


LICENSE_LINKS = [
    {"rel": "license", "href": CC_BY, "type": "text/html", "title": "Creative Commons Attribution 4.0 (CC BY 4.0)"},
    {"rel": "license", "href": TERMS, "type": "text/html",
     "title": "Climate TRACE terms of use, with the third-party data excluded from CC BY 4.0"},
]

UPSTREAM_LINKS = [
    {"rel": "via", "href": DATA_PAGE, "type": "text/html", "title": "Climate TRACE data downloads"},
    {"rel": "related", "href": METHODOLOGY, "type": "text/html",
     "title": "Climate TRACE methodology documents and changelog"},
    {"rel": "related", "href": ZENODO, "type": "text/html",
     "title": "Earlier Climate TRACE releases on Zenodo (archived by Climate TRACE)"},
]


def nav_links(json_path: str) -> list[dict]:
    """The four navigation links, for the object published at json_path."""
    return [
        {"rel": "alternate", "href": f"{BROWSER}/{json_path}", "type": "text/html",
         "title": "Open in the Portolan data browser"},
        {"rel": "vcs", "href": REPO, "type": "text/html", "title": "Source repository of this catalog"},
        {"rel": "issues", "href": f"{REPO}/issues", "type": "text/html", "title": "Report a problem with this catalog"},
        {"rel": "about", "href": HOSTING, "type": "text/html", "title": "The mirror's page on Source Cooperative"},
    ]


CATALOG = {
    "id": SLUG,
    "title": "Climate TRACE emissions inventory: greenhouse-gas emissions by source",
    "description": (
        f"A mirror of the [Climate TRACE]({HOME}) emissions inventory: modelled monthly emissions of carbon "
        "dioxide, methane and nitrous oxide, and their CO2-equivalents over 20 and 100 years, for individual "
        "power plants, steel mills, cement plants, mines, oil and gas fields, ports, airports, landfills, cattle "
        "operations, and for aggregated sources such as the road traffic or the forest fires of a district. "
        "One collection per Climate TRACE sector. Each subsector is one item with one GeoParquet file of every "
        "source, month and gas, joined to Climate TRACE's confidence levels. Each collection also has one "
        "row per source with its totals for the latest full year, as GeoParquet, and vector tiles of the "
        "located ones. Converted "
        f"from the CSV sector packages on the [Climate TRACE downloads page]({DATA_PAGE}). CC BY 4.0, except "
        f"for third-party fields that the [terms]({TERMS}) exclude: this mirror drops Climate TRACE's country "
        "codes and GADM region names and the ownership data. Read [AGENTS.md](./AGENTS.md) before you query it."
    ),
    "keywords": ["greenhouse gas", "emissions", "carbon dioxide", "methane", "nitrous oxide", "CO2e",
                 "climate", "Climate TRACE", "facility emissions", "inventory"],
}

COMMON_EXTENSIONS = [
    "https://schemas.portolan-sdi.org/portolan/v0.3.0/schema.json",
    "https://stac-extensions.github.io/table/v1.2.0/schema.json",
    "https://stac-extensions.github.io/file/v2.1.0/schema.json",
    "https://stac-extensions.github.io/web-map-links/v1.3.0/schema.json",
    "https://stac-extensions.github.io/scientific/v1.0.0/schema.json",
    "https://stac-extensions.github.io/version/v1.2.0/schema.json",
]

# Third-party source-level estimates that Climate TRACE reproduces directly
# (about_the_data_<v>.pdf, "Detailed terms of use and licensing information").
# Each is open for redistribution with attribution; the collection lists the
# terms as extra license links.
# The subsectors whose source-level estimates Climate TRACE reproduces from
# the third-party data in THIRD_PARTY (per the data guide); their items
# carry those licences too.
THIRD_PARTY_SUBSECTORS = {
    "agriculture": ["cropland-fires"],
    "manufacturing": ["other-manufacturing"],
    "waste": ["solid-waste-disposal"],
}

THIRD_PARTY = {
    "agriculture": [
        ("EDGAR Community GHG Database (European Commission JRC), CC BY 4.0: source-level cropland fires",
         "https://edgar.jrc.ec.europa.eu/"),
        ("CEDS (PNNL), CC BY 4.0", "https://www.pnnl.gov/projects/ceds"),
    ],
    "manufacturing": [
        ("European Pollutant Release and Transfer Register (EEA): some other-manufacturing sources",
         "https://www.eea.europa.eu/en/legal-notice"),
        ("US EPA FLIGHT (US public domain): some other-manufacturing sources", "https://ghgdata.epa.gov/ghgp/main.do"),
        ("Israel Pollutant Release and Transfer Register: some other-manufacturing sources",
         "https://www.gov.il/en/departments/topics/prtr/govil-landing-page"),
    ],
    "waste": [
        ("US EPA FLIGHT and LMOP (US public domain): some solid-waste-disposal sources",
         "https://ghgdata.epa.gov/ghgp/main.do"),
        ("Canada GHGRP facility data, Open Government Licence - Canada: some solid-waste-disposal sources",
         "https://open.canada.ca/en/open-government-licence-canada"),
        ("European Pollutant Release and Transfer Register (EEA): some solid-waste-disposal sources",
         "https://www.eea.europa.eu/en/legal-notice"),
    ],
}

# Sector collections. Titles and descriptions use Climate TRACE's sector
# names (https://api.climatetrace.org/v6/definitions/sectors).
SECTOR_TEXT = {
    "power": ("Power", "Electricity generation at individual power plants (coal, gas, oil, biomass and other "
              "thermal plants)."),
    "manufacturing": ("Manufacturing", "Steel, cement, aluminium, chemicals, petrochemicals, pulp and paper, glass, "
                      "lime, food, textiles and other plants, partly as individual plants and partly aggregated by "
                      "area."),
    "fossil-fuel-operations": ("Fossil fuel operations", "Coal mines, oil and gas fields (production and transport) "
                               "and refineries."),
    "mineral-extraction": ("Mineral extraction", "Bauxite, copper and iron mines."),
    "transportation": ("Transportation", "Domestic and international aviation by airport, domestic and international "
                       "shipping by port, and road transport aggregated by administrative area and city."),
    "buildings": ("Buildings", "Residential and non-residential onsite fuel use, aggregated by administrative area "
                  "and city."),
    "waste": ("Waste", "Solid-waste disposal sites, domestic and industrial wastewater treatment plants."),
    "agriculture": ("Agriculture", "Cattle feedlots and dairies (enteric fermentation and manure management), and "
                    "pasture, rice, fertilizer, manure, crop-residue and cropland-fire emissions aggregated by "
                    "administrative area."),
    "forestry-and-land-use": ("Forestry and land use", "Forest clearing, degradation and fires, net forest, "
                              "shrubland, wetland and soil-carbon change, removals and water reservoirs, mostly "
                              "aggregated by administrative area."),
}

CITY = {
    "id": "city-boundaries",
    "title": "Climate TRACE city boundaries (GHSL functional urban areas)",
    "description": (
        "The boundaries of the cities that Climate TRACE aggregates emissions to: the city_aggregation_boundaries "
        "layer of Climate TRACE's geometries.gpkg, one MultiPolygon per functional urban area, keyed by "
        "geometry_ref (ghs-fua_<id>). Join it to the sector files on geometry_ref to map city-level sources "
        f"as areas. The boundaries are the [GHSL Functional Urban Areas 2019]({GHSL_FUA}) of the European "
        "Commission JRC, CC BY 4.0. Climate TRACE's iso3_country column is dropped, as in the sector "
        "collections. The gadm_aggregation_boundaries layer is not mirrored: it is GADM 4.1, whose licence "
        "does not allow redistribution. See [README](README.md) and [AGENTS.md](AGENTS.md)."
    ),
    "keywords": ["urban areas", "city boundaries", "GHSL", "functional urban areas", "Climate TRACE"],
}
