"""Column types and meanings of the published files.

The meanings of the upstream columns are quoted, shortened only where
marked, from Climate TRACE's "Data Licensing, Schema, and Citation Guide"
(about_the_data_<v>.pdf in every sector package). Columns this mirror adds
say so.
"""
from __future__ import annotations

CONFIDENCE_NOTE = ('Qualitative confidence level: "very high", "high", "medium", "low" or "very low". '
                   "From <subsector>_emissions_sources_confidence.csv, joined on source_id, start_time and gas.")

EMISSIONS_COLUMNS = [
    ("source_id", "int64", "The internal Climate TRACE identifier for each individual source of emissions. Every "
     "distinct emissions source is defined by a unique combination of facility name, country, source type, and "
     "subsector."),
    ("source_type", "string", "Description of the emission source classification."),
    ("source_name", "string", "Name of the entity or source that produced the emissions. Where exact names were not "
     "available, Climate TRACE has created descriptive names based on source location. NULL in this mirror where "
     "geometry_ref starts with gadm_: those names are GADM region names, which GADM's licence does not let us "
     "redistribute."),
    ("subsector", "string", "The more granular sector name for the emissions being measured (i.e. rice-cultivation, "
     "copper-mining, etc.)"),
    ("start_time", "timestamp", "The time using Coordinated Universal Time (UTC) of emissions, either as an instance "
     "of start time of observation."),
    ("end_time", "timestamp", "The time using Coordinated Universal Time (UTC) of emissions, either as an instance of "
     "end time of observation."),
    ("geometry_ref", "string", "Corresponds to the reference id in the global geopackage at climatetrace.org/data. "
     "This id allows matching an aggregated emission source with its boundary geometry. gadm_* ids name GADM 4.1 "
     "areas, ghs-fua_* ids name GHSL functional urban areas (see the city-boundaries collection)."),
    ("gas", "string", "The gas this row reports: co2e_100yr or co2e_20yr (CO2, CH4 and N2O combined as "
     "CO2-equivalents with IPCC AR6 global warming potentials over 100 or 20 years), co2, ch4 or n2o. Each source "
     "has one row per time step per gas. Filter on it before you sum emissions_quantity."),
    ("emissions_quantity", "double", "Quantity of gas emitted in metric tonnes. If reported quantity is zero, it means "
     "that gas is not emitted. If reported quantity is empty/null/N-A, data is not yet available. For co2e_* rows "
     "the unit is tonnes of CO2-equivalent."),
    ("temporal_granularity", "string", "Resolution of the data available (month or year)."),
    ("activity", "double", "Activity of the entity producing the emissions, not including units. Activity data are "
     "not available for some subsectors due to licensing restrictions."),
    ("activity_units", "string", 'Units of reported "activity".'),
    ("emissions_factor", "double", "Emissions factor of reported activity. Emissions factors vary by sector, "
     "subsector, and source type. Differs by gas."),
    ("emissions_factor_units", "string", 'Units of reported "emissions factor" field, for example "t of '
     'CO2e_100yr per MWh".'),
    ("capacity", "double", "Capacity of the entity producing emissions, not including units. Because 'capacity' has "
     "different definitions in different sectors, see capacity_units."),
    ("capacity_units", "string", 'Units of reported "capacity" field.'),
    ("capacity_factor", "double", "Corresponds to the ratio of the actual source output (activity) to the source "
     "capacity. When data not available, this is not relevant for the subsector."),
    *[(f"other{i}{suffix}", "string",
       (f"Additional data field available for the subsector; other{i}_def names it. Text, because its meaning and "
        "type change by subsector. Empty or null: no additional data for the subsector.")
       if not suffix else f"Definition of reported data of the other{i} field.")
      for i in range(1, 11) for suffix in ("", "_def")],
    ("created_date", "timestamp", "Date emissions source was added to the Climate TRACE database."),
    ("modified_date", "timestamp", "Last date on which any updates were made to the dataset for the specific source."),
    ("confidence_source_type", "string", "Confidence in the source_type classification. " + CONFIDENCE_NOTE),
    ("confidence_capacity", "string", "Confidence in capacity. " + CONFIDENCE_NOTE),
    ("confidence_capacity_factor", "string", "Confidence in capacity_factor. " + CONFIDENCE_NOTE),
    ("confidence_activity", "string", "Confidence in activity. " + CONFIDENCE_NOTE),
    ("confidence_emissions_factor", "string", "Confidence in this gas's emissions_factor. " + CONFIDENCE_NOTE),
    ("confidence_emissions_quantity", "string", "Confidence in this gas's emissions_quantity. " + CONFIDENCE_NOTE),
    ("ne_adm0_a3", "string", "Added by this mirror: the Natural Earth 1:10m admin-0 code (ADM0_A3, mostly ISO "
     "3166-1 alpha-3) of the country polygon that holds the source point, or of the nearest one within 0.25 "
     "degrees. NULL further out at sea. Replaces Climate TRACE's iso3_country, which is GADM data. Natural "
     "Earth draws some borders differently from GADM, so a few sources near borders fall in another country."),
    ("ne_country", "string", "Added by this mirror: the Natural Earth NAME of that country."),
    ("geometry", "geometry", "Added by this mirror: Point at (lon, lat) from the CSV, WKB, OGC:CRS84. Climate TRACE: "
     "approximate location; for an aggregated source (county, urban area, ...) the centroid of the area. NULL "
     "when Climate TRACE publishes no coordinates for the source: a bounding-box filter leaves those rows out, "
     "and a city-aggregated one still joins to city-boundaries by geometry_ref."),
    ("bbox", "struct", "Added by this mirror: bounding box of the geometry (xmin, ymin, xmax, ymax), the GeoParquet "
     "covering column. Filter on it to skip row groups. Its members are NULL where geometry is NULL; find "
     "unlocated rows with geometry IS NULL."),
]

GAS_SUMMARY = {
    "co2e_100yr": "CO2-equivalent, 100-year GWP (IPCC AR6)",
    "co2e_20yr": "CO2-equivalent, 20-year GWP (IPCC AR6)",
    "co2": "carbon dioxide",
    "ch4": "methane",
    "n2o": "nitrous oxide",
}

SOURCES_COLUMNS = [
    ("source_id", "int64", "Climate TRACE source id; joins to source_id in the subsector files."),
    ("subsector", "string", "Subsector of the source; the item id of its subsector file."),
    ("source_name", "string", "As in the subsector files (NULL for GADM-aggregated sources). From the latest "
     "time step."),
    ("source_type", "string", "As in the subsector files. From the latest time step."),
    ("geometry_ref", "string", "As in the subsector files."),
    ("capacity", "double", "capacity of the latest co2e_100yr time step."),
    ("capacity_units", "string", "Units of capacity."),
    ("ne_adm0_a3", "string", "Natural Earth country code, as in the subsector files."),
    ("ne_country", "string", "Natural Earth country name, as in the subsector files."),
    ("summary_year", "int32", "The calendar year the totals below cover: the latest year in which the sector's "
     "co2e_100yr rows cover all twelve months. Recorded per collection as climatetrace:summary_year."),
    *[(g, "double", f"Added by this mirror: total {desc} emitted in summary_year, in tonnes"
       + (" of CO2-equivalent" if g.startswith("co2e") else "")
       + ": the sum of emissions_quantity over that year's rows of this gas. NULL when the source reported no "
         "row of this gas in that year.")
      for g, desc in GAS_SUMMARY.items()],
    ("confidence_co2e_100yr", "string", "Added by this mirror: the most frequent confidence_emissions_quantity of the "
     "source's co2e_100yr rows in summary_year."),
    ("months_reported", "int64", "Added by this mirror: distinct months with a co2e_100yr row in summary_year. 12 "
     "for a source that reported all year; 0 for one with no row that year."),
    ("geometry", "geometry", "Point, as in the subsector files (the latest time step's location); NULL for a "
     "source published without coordinates, which the vector tiles leave out."),
    ("bbox", "struct", "Bounding box of the geometry, the GeoParquet covering column."),
]

CITY_COLUMNS = [
    ("geometry_ref", "string", "ghs-fua_<id>: the geometry_ref that city-aggregated sources carry."),
    ("name", "string", "Name of the functional urban area, as Climate TRACE publishes it."),
    ("alternate_names", "string", "Local-script name of the area, as Climate TRACE publishes it."),
    ("geometry", "geometry", "MultiPolygon boundary of the functional urban area, OGC:CRS84."),
    ("bbox", "struct", "Bounding box of the geometry, the GeoParquet covering column."),
]


def columns(spec: list[tuple[str, str, str]]) -> list[dict]:
    return [{"name": n, "type": t, "description": d} for n, t, d in spec]
