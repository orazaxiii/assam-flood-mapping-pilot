# Assam flood satellite and ground report audit

Omar Raza | Sivasagar district, Assam | July 2026 observations

This opportunity audit tests how satellite radar could help surveyors identify places worth investigating and strengthen checks on flood reporting. It is a research prototype using fixed rules, with field verification required before any damage or compensation decision.

## Start here

1. [Project brief](docs/Assam_Flood_Audit_Brief.docx): the question, findings and proposed use.
2. [Presentation](docs/Assam_Flood_Audit_Deck.pptx): maps, comparisons and workflow.
3. [Working methods](docs/Assam_Flood_Audit_Methods.docx): calculations, rules and limitations.
4. [Results guide](results/README.md): numerical outputs and data fields.
5. [Input and reproduction guide](data/README.md): sources and how to reproduce the analysis.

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

The classification uses approximately 30 metre pixels. Each eligible 500 metre square is flagged only if strictly more than half of its valid district pixels are candidates. An unflagged square does not establish absence of flooding. Ranking and learned AI models are proposed extensions, not implemented outputs.

## Evidence and scope

Radar can include normal cultivation and miss real flooding. Candidate changes are neither confirmed water nor confirmed damage. River masks are partial, the OSM boundary differs from the official area, and exact zero readings are treated as missing. Internal checks confirm accounting consistency, not field accuracy. See [checks](results/checks.json) and the methods.

The survey context uses dated August to October 2026 reporting. A web review on 4 November did not identify a newer consolidated payment total. Eligibility and announced assistance are distinguished from completed payments. See [sources](data/SOURCES.md).

## Reproduction

Download `Assam_Flood_Raw_Inputs.zip` from this repository's release assets and extract it at the repository root. Follow [data/README.md](data/README.md). The analytical script reproduces the radar classifications, two tributary masks, histogram and sensitivity calculations using retained grid eligibility records. The original WorldCover raster and acquisition catalogue metadata are not included, so this package does not independently reproduce the original land cover overlay or verify satellite orbit metadata.

## Files and reuse

[FILE_GUIDE.md](FILE_GUIDE.md) explains every included file in plain language. Geographic files marked UTM46N use metres in EPSG:32646; river guides marked WGS84 use longitude and latitude. Open them in GIS software using the declared CRS. See [LICENSE_NOTES.md](LICENSE_NOTES.md) for source rights.
