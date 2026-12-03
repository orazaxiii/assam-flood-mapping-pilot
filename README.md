# Assam Flood Mapping Pilot

*A case study in Sivasagar district, Assam, India · July 2026*

Omar Raza

After a flood, which fields should teams visit first? We compared free satellite radar images with farmland maps to identify 16 places for field checks. Two appeared on all three farmland shortlists. Their centre pins help local teams plan where to begin. Farmers and field teams can establish what was planted, when water arrived and what damage occurred.

## Start here

- [Two-page introduction](docs/Pilot_Public_Brief.pdf)
- [Public presentation](docs/Pilot_Public_Deck.pdf)
- [Technical findings](docs/Pilot_Technical_Brief.pdf)
- [Technical presentation](docs/Pilot_Technical_Deck.pdf)
- [Methods and agricultural comparisons](docs/Pilot_Methods.pdf)
- [View the 16 survey squares and map pins](results/survey/Survey_16.md)
- [Excel field workbook](results/survey/Survey_16.xlsx) and [509-square comparison table](results/survey/Sivasagar_509_Cell_Cropland_Comparison.csv)
- [Results guide](results/README.md) and [reproduction guide](data/README.md)

## Principal results

| Observation | Area | Interpretation |
| --- | ---: | --- |
| 3 July earlier signal | 4,430.22 ha | Newly radar dark compared with December only |
| 15 July candidate increase | 5,900.87 ha | Excludes December and 3 July signals |
| 27 July candidate increase | 17,072.28 ha | Excludes December and 3 July signals |
| 27 July flagged squares | 509, covering 12,725 ha | Whole squares for investigation, not an estimate of flooded area |
| DRIMS crop area submerged, 27 July | 13,413.5 ha | Reported agricultural area, a different measure from satellite change across all land |

The 3 July signal overlaps 2021 cropland by 58.5%. Wet paddy and earlier flooding are both plausible. Land cover overlap does not identify the cause of radar darkness.

## Approach

Four supplied Sentinel 1 VV exports, identified in the project as ascending relative Orbit 143, cover 28 December 2025 and 3, 15 and 27 July 2026. A working threshold below −17 dB selects water like pixels. Four partial river masks label December water associated with Brahmaputra, Dikhou, Disang and Burhi Dihing. The automatic Otsu suggestion near −13.56 dB is a sensitivity comparison only.

The classification uses pixels from the supplied Sentinel‑1 exports, each approximately 30 m × 30 m (900 m²). Each eligible 500 metre square is flagged only if strictly more than half of its valid district pixels are candidates. An unflagged square does not establish absence of flooding. We ranked the 509 flagged squares by the area of possible water overlapping ESA cropland. Esri and Google Dynamic World supplied two further farmland maps. See the [509-square comparison](results/survey/Sivasagar_509_Cell_Cropland_Comparison.csv). Run `python src/check_survey_shortlist.py` to recover the 16 IDs and two first checks from the saved rankings.

## Evidence and scope

Radar can include normal cultivation and miss real flooding. Candidate changes are neither confirmed water nor confirmed damage. River masks are partial, the OSM boundary differs from the official area, and exact zero readings are treated as missing. Internal checks confirm accounting consistency, not field accuracy. See [checks](results/checks.json) and the methods.

The survey context uses dated August to October 2026 reporting. A web review on 4 November did not identify a newer consolidated payment total. Eligibility and announced assistance are distinguished from completed payments. See [sources](data/SOURCES.md).

## Reproduction

Download `Assam_Flood_Raw_Inputs.zip` from this repository's release assets and extract it at the repository root. Follow [data/README.md](data/README.md). The analytical script reproduces the radar classifications, two tributary masks, histogram and sensitivity calculations using retained grid eligibility records. The original WorldCover raster and acquisition catalogue metadata are not included, so this package does not independently reproduce the original land cover overlay or verify satellite orbit metadata.

## Files and reuse

[FILE_GUIDE.md](FILE_GUIDE.md) explains every included file in plain language. Geographic files marked UTM46N use metres in EPSG:32646; river guides marked WGS84 use longitude and latitude. Open them in GIS software using the declared CRS. See [LICENSE_NOTES.md](LICENSE_NOTES.md) for source rights.
